"""The tools a documentation app adds to a project's django-mcpz server."""

import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _

from mvp_sphinx.docs_build import DocsBuild
from mvp_sphinx.integrations.mcpz import GuideTools
from mvp_sphinx.mounted import DocumentationApp


class TestGuideToolsNames:
    @pytest.mark.parametrize(
        ("namespace", "names"),
        [
            ("docs", ("search_guides", "read_guide")),
            ("handbook", ("search_handbook_guides", "read_handbook_guide")),
            ("staff-guide", ("search_staff_guide_guides", "read_staff_guide_guide")),
            ("v1.2", ("search_v1_2_guides", "read_v1_2_guide")),
        ],
    )
    def test_names_come_from_the_namespace(self, namespace, names) -> None:
        assert GuideTools.names(namespace) == names


class TestToolsListedByAServer:
    def test_a_guide_given_a_server_lists_a_search_and_a_read_tool(
        self, assistant, server, tmp_path
    ) -> None:
        DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)

        assert set(assistant.tools()) == {"search_guides", "read_guide"}

    def test_two_guides_on_one_server_each_list_their_pair(
        self, assistant, server, tmp_path
    ) -> None:
        DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)
        DocumentationApp(build_dir=tmp_path, namespace="handbook", mcp_server=server)

        assert set(assistant.tools()) == {
            "search_guides",
            "read_guide",
            "search_handbook_guides",
            "read_handbook_guide",
        }

    def test_a_guide_without_a_server_lists_nothing(
        self, assistant, server, tmp_path
    ) -> None:
        DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)
        DocumentationApp(build_dir=tmp_path, namespace="private")

        assert not {name for name in assistant.tools() if "private" in name}
        assert len(assistant.tools()) == 2

    def test_the_description_holds_the_apps_description(
        self, assistant, server, tmp_path
    ) -> None:
        DocumentationApp(
            build_dir=tmp_path,
            namespace="docs",
            mcp_server=server,
            description=_("How to run the lantern shop."),
        )

        for tool in assistant.tools().values():
            assert "How to run the lantern shop." in tool["description"]

    def test_the_description_falls_back_to_the_apps_name(
        self, assistant, server, tmp_path
    ) -> None:
        DocumentationApp(
            build_dir=tmp_path,
            namespace="docs",
            mcp_server=server,
            name=_("Administrator's handbook"),
        )

        for tool in assistant.tools().values():
            assert "Administrator's handbook" in tool["description"]

    def test_tools_are_annotated_read_only(self, assistant, server, tmp_path) -> None:
        DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)

        for tool in assistant.tools().values():
            assert tool["annotations"]["readOnlyHint"] is True
            assert tool["annotations"]["idempotentHint"] is True
            assert tool["annotations"]["openWorldHint"] is False

    def test_the_search_tool_takes_a_query_and_the_read_tool_a_page(
        self, assistant, server, tmp_path
    ) -> None:
        DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)

        tools = assistant.tools()

        assert list(tools["search_guides"]["inputSchema"]["properties"]) == ["query"]
        assert list(tools["read_guide"]["inputSchema"]["properties"]) == ["page"]

    def test_a_namespace_used_twice_on_one_server_is_refused(
        self, server, tmp_path
    ) -> None:
        DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)

        with pytest.raises(ImproperlyConfigured):
            DocumentationApp(build_dir=tmp_path, namespace="docs", mcp_server=server)


class TestWithoutDjangoMcpz:
    SCRIPT = """
import sys
from pathlib import Path

sys.modules["django_mcpz"] = None  # an import of it now raises ImportError

import django

django.setup()

from mvp_sphinx.mounted import DocumentationApp

DocumentationApp(build_dir="/nonexistent", namespace="plain")
DocumentationApp(build_dir="/nonexistent", namespace="other", mcp_server=None)
loaded = [
    name
    for name, module in sys.modules.items()
    if name.split(".")[0] == "django_mcpz" and module is not None
]
assert loaded == [], loaded
print("ok")
"""

    def test_apps_without_a_server_work_and_never_import_it(self) -> None:
        result = subprocess.run(  # noqa: S603 our own interpreter and script
            [sys.executable, "-c", self.SCRIPT],
            env={**os.environ, "DJANGO_SETTINGS_MODULE": "tests.settings"},
            capture_output=True,
            text=True,
            check=False,
        )

        assert result.returncode == 0, result.stderr[-800:]
        assert result.stdout.strip() == "ok"


def call(assistant, tool, **arguments):
    """Call a tool as a client does and return the result of ``tools/call``."""
    return assistant.call("tools/call", {"name": tool, "arguments": arguments})[
        "result"
    ]


def text(result):
    return result["content"][0]["text"]


def results(result):
    return json.loads(text(result))["results"]


@pytest.fixture
def tools(server, docs_app):
    """The guide's tools, on this test's server, over the guide build."""
    GuideTools(docs_app, server)
    return docs_app


@pytest.fixture
def empty_build(tmp_path, monkeypatch):
    """Point the demo guide at a directory that holds no build."""
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", tmp_path)
    return docs


class TestSearchTool:
    def test_a_match_returns_its_title_path_and_passage(
        self, assistant, search_app, server
    ) -> None:
        GuideTools(search_app, server)

        found = results(call(assistant, "search_guides", query="quetzal"))

        assert [hit["path"] for hit in found] == ["lanterns/"]
        assert found[0]["title"]
        assert "quetzal" in found[0]["passage"].lower()

    def test_a_match_in_a_section_carries_the_anchor(
        self, assistant, search_app, server
    ) -> None:
        GuideTools(search_app, server)

        found = results(call(assistant, "search_guides", query="gasket"))

        assert found
        assert all("#" in hit["path"] for hit in found)

    def test_no_match_is_an_empty_list_not_an_error(self, assistant, tools) -> None:
        result = call(assistant, "search_guides", query="zzzqqq")

        assert result["isError"] is False
        assert results(result) == []

    def test_a_missing_build_directory_is_the_not_built_error(
        self, assistant, server, tmp_path
    ) -> None:
        app = DocumentationApp(build_dir=tmp_path / "nowhere", namespace="gone")
        GuideTools(app, server)

        result = call(assistant, "search_gone_guides", query="word")

        assert result["isError"] is True
        assert "not been built" in text(result)

    def test_a_directory_without_globalcontext_is_the_not_built_error(
        self, assistant, server, empty_build
    ) -> None:
        GuideTools(empty_build, server)

        result = call(assistant, "search_guides", query="word")

        assert result["isError"] is True
        assert "not been built" in text(result)


MARKDOWN_LINK = re.compile(r"!?\[(?:\\.|[^\]\\])*\]\(([^)\s]*)\)")


def targets(markdown):
    return MARKDOWN_LINK.findall(markdown)


@pytest.fixture
def extracts_app(extracts_build, server, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", extracts_build)
    GuideTools(docs, server)
    return docs


@pytest.fixture
def examples_tools(examples_app, server):
    GuideTools(examples_app, server)
    return examples_app


class TestReadTool:
    def test_a_page_path_reads_the_page_headed_by_its_title(
        self, assistant, tools
    ) -> None:
        body = text(call(assistant, "read_guide", page="page/"))

        assert body.startswith("# Top-level page\n")
        assert "This page sits beside the front page." in body

    @pytest.mark.parametrize(
        "address",
        [
            "page",
            "/docs/page/",
            "/docs/page",
            "http://testserver/docs/page/",
            "https://example.test:8000/docs/page/#top-level-page",
            "/docs/page/#top-level-page",
        ],
    )
    def test_a_site_address_reads_the_same_page(
        self, assistant, tools, address
    ) -> None:
        result = call(assistant, "read_guide", page=address)

        assert result["isError"] is False
        assert text(result).startswith("# Top-level page\n")

    def test_an_anchor_reads_the_whole_page(self, assistant, extracts_app) -> None:
        body = text(call(assistant, "read_guide", page="/docs/screens/#details"))

        assert body.startswith("# Screens\n")

    def test_the_front_page_is_read_from_its_site_address(
        self, assistant, tools
    ) -> None:
        body = text(call(assistant, "read_guide", page="/docs/"))

        assert body.startswith("# The guide front page\n")

    def test_an_unknown_page_is_the_no_such_page_error(self, assistant, tools) -> None:
        result = call(assistant, "read_guide", page="nowhere/")

        assert result["isError"] is True
        assert "no such page" in text(result)

    def test_an_address_outside_every_guide_is_the_no_such_page_error(
        self, assistant, tools
    ) -> None:
        result = call(assistant, "read_guide", page="/elsewhere/page/")

        assert result["isError"] is True
        assert "no such page" in text(result)

    def test_another_guides_address_names_its_read_tool(
        self, assistant, tools, handbook_app, server, monkeypatch
    ) -> None:
        monkeypatch.setattr(handbook_app, "mcp_server", server)
        GuideTools(handbook_app, server)

        result = call(assistant, "read_guide", page="/manuals/admin/backups/")

        assert result["isError"] is True
        assert "read_handbook_guide" in text(result)

    def test_an_address_of_a_guide_on_another_server_is_no_such_page(
        self, assistant, tools, handbook_app
    ) -> None:
        result = call(assistant, "read_guide", page="/manuals/admin/backups/")

        assert result["isError"] is True
        assert "read_handbook_guide" not in text(result)

    def test_no_page_returns_the_contents_as_a_nested_list(
        self, assistant, tools
    ) -> None:
        body = text(call(assistant, "read_guide"))

        assert body == (
            "- [The guide front page](index)\n"
            "- [Top-level page](page/)\n"
            "- [The section folder](section/)\n"
            "  - [Nested page](section/nested/page/)\n"
        )

    def test_a_link_within_the_guide_is_a_page_path(
        self, assistant, extracts_app
    ) -> None:
        body = text(call(assistant, "read_guide", page="screens/"))

        assert "(other/)" in body
        assert "(screens/#details)" in body
        assert "(#details)" not in body

    def test_a_link_to_the_front_page_reads_back_the_front_page(
        self, assistant, tools
    ) -> None:
        links = targets(text(call(assistant, "read_guide", page="page/")))

        assert "index" in links
        assert text(call(assistant, "read_guide", page="index")).startswith(
            "# The guide front page\n"
        )

    def test_an_image_and_a_download_are_full_addresses(self, assistant, tools) -> None:
        links = targets(text(call(assistant, "read_guide", page="page/")))

        assert "http://testserver/docs/_images/pixel.png" in links
        assert any(
            link.startswith("http://testserver/docs/_downloads/") for link in links
        )

    def test_a_link_to_another_site_is_a_full_address(
        self, assistant, extracts_app
    ) -> None:
        links = targets(text(call(assistant, "read_guide", page="screens/")))

        assert "https://example.com/a?b=1&c=2" in links

    def test_a_link_to_another_guide_is_a_full_address(
        self, assistant, tools, tmp_path
    ) -> None:
        # A guide page links to the other guide by its site address.
        page = Path(tools.build_dir) / "page.fjson"
        data = json.loads(page.read_text())
        data["body"] += '<p><a href="/manuals/admin/backups/">backups</a></p>'
        page.write_text(json.dumps(data))

        links = targets(text(call(assistant, "read_guide", page="page/")))

        assert "http://testserver/manuals/admin/backups/" in links

    def test_a_live_example_arrives_as_its_code(
        self, assistant, examples_tools
    ) -> None:
        body = text(call(assistant, "read_guide", page="single/"))

        assert "class ContactForm" in body
        assert "```" in body

    def test_a_rebuild_is_read_without_a_restart(
        self, assistant, tools, tmp_path, guide_build, monkeypatch
    ) -> None:
        build = shutil.copytree(guide_build, tmp_path / "build")
        monkeypatch.setattr(tools, "build_dir", build)
        before = text(call(assistant, "read_guide", page="page/"))
        page = build / "page.fjson"
        data = json.loads(page.read_text())
        data["body"] = data["body"].replace(
            "This page sits beside", "This page was rebuilt beside"
        )
        page.write_text(json.dumps(data))

        after = text(call(assistant, "read_guide", page="page/"))

        assert "sits beside" in before
        assert "was rebuilt beside" in after

    def test_a_missing_build_is_the_not_built_error(
        self, assistant, server, empty_build
    ) -> None:
        GuideTools(empty_build, server)

        for page in ["", "page/"]:
            result = call(assistant, "read_guide", page=page)

            assert result["isError"] is True
            assert "not been built" in text(result)


class TestEveryPageOfTheDemoGuides:
    """FS-012 US-4 and US-5 (scenario 2): no markup left, page paths find pages."""

    # Pages Sphinx makes for itself, which hold no section of the guide's own.
    GENERATED = ("genindex/", "py-modindex/", "search/", "_modules/")
    TAG = re.compile(r"(?<!\\)</?[A-Za-z][^>]*>")
    LEFTOVERS = re.compile(r"\{%|\{\{|\{#|^\s*:::|```\{|^\s*\.\. \w+::|:\w+:`")

    @staticmethod
    def addresses(build):
        for file in sorted(build.rglob("*.fjson")):
            name = file.relative_to(build).with_suffix("").as_posix()
            if name == "index":
                yield ""
            elif name.endswith("/index"):
                yield name[: -len("index")]
            else:
                yield f"{name}/"

    @staticmethod
    def without_code(markdown):
        fenced = re.sub(r"^(```|~~~).*?^\1", "", markdown, flags=re.S | re.M)
        return re.sub(r"(`+)[^`].*?\1", "", fenced)

    @pytest.mark.parametrize(
        ("build", "app"),
        [
            ("demo_docs_json_build", "docs"),
            ("demo_staff_guide_json_build", "staff_guide"),
        ],
    )
    def test_every_page_is_plain_markdown_and_every_page_path_reads_back(
        self, assistant, server, request, monkeypatch, build, app, user
    ) -> None:
        from demo import mounted

        directory = request.getfixturevalue(build)
        guide = getattr(mounted, app)
        monkeypatch.setattr(guide, "build_dir", directory)
        monkeypatch.setattr(guide, "check", True)
        read = GuideTools.names(guide.namespace)[1]
        GuideTools(guide, server)
        docs_build = DocsBuild(directory)
        problems = []
        pages = [
            address
            for address in self.addresses(directory)
            if docs_build.page(address) and not address.startswith(self.GENERATED)
        ]

        for address in pages:
            result = call(assistant, read, page=address or "index")
            body = text(result)
            if result["isError"]:
                problems.append(f"{address!r}: {body}")
                continue
            plain = self.without_code(body)
            for pattern in (self.TAG, self.LEFTOVERS):
                if found := pattern.search(plain):
                    problems.append(f"{address!r}: {found.group(0)!r}")
            for link in targets(body):
                if re.match(r"[a-z][a-z0-9+.-]*:|#|$", link):
                    continue
                path = link.partition("#")[0]
                if path == "index":
                    path = ""
                if path and docs_build.page(path) is None:
                    problems.append(f"{address!r}: {link!r} is no page")
                elif call(assistant, read, page=link or "index")["isError"]:
                    problems.append(f"{address!r}: {link!r} does not read")

        assert pages
        assert not problems, "\n".join(problems)


class TestReaderRule:
    @pytest.fixture
    def refused(self, tools, handbook_app, server, monkeypatch):
        monkeypatch.setattr(tools, "check", False)
        monkeypatch.setattr(handbook_app, "mcp_server", server)
        GuideTools(handbook_app, server)
        return tools

    @pytest.mark.parametrize(
        ("tool", "arguments"),
        [
            ("search_guides", {"query": "front"}),
            ("read_guide", {"page": "page/"}),
            ("read_guide", {}),
            ("read_guide", {"page": "/manuals/admin/backups/"}),
        ],
    )
    def test_a_refused_reader_gets_the_not_available_error_and_no_content(
        self, assistant, refused, tool, arguments
    ) -> None:
        result = call(assistant, tool, **arguments)

        assert result["isError"] is True
        assert text(result) == "This guide is not available to you."
        assert "structuredContent" not in result

    def test_a_reader_the_rule_admits_gets_the_page(
        self, assistant, tools, monkeypatch, user, client
    ) -> None:
        monkeypatch.setattr(tools, "check", lambda request: request.user.is_staff)
        user.is_staff = True
        user.save()
        client.force_login(user)

        result = call(assistant, "read_guide", page="page/")

        assert result["isError"] is False


class TestLanguage:
    def test_the_requests_language_picks_the_build(
        self, assistant, translated_app, server, client
    ) -> None:
        GuideTools(translated_app, server)

        english = text(call(assistant, "read_guide", page="page/"))
        client.defaults["HTTP_ACCEPT_LANGUAGE"] = "de"
        german = text(call(assistant, "read_guide", page="page/"))
        found = results(call(assistant, "search_guides", query="Katzen"))

        assert "Cats are welcome here." in english
        assert "Katzen sind hier willkommen." in german
        assert [hit["path"] for hit in found] == ["page/"]


class TestWithoutSphinx:
    SCRIPT = """
import sys

import django

django.setup()

from django.test import RequestFactory
from django_mcpz.server import MCPServer, public

from mvp_sphinx.integrations.mcpz import GuideTools, ReadArgs, SearchArgs
from mvp_sphinx.mounted import DocumentationApp

app = DocumentationApp(build_dir=sys.argv[1], namespace="docs")
tools = GuideTools(app, MCPServer(name="t", version="1", auth=public))
request = RequestFactory().get("/mcp/")
assert tools.search(request, SearchArgs(query="front"))["results"]
assert tools.read(request, ReadArgs(page="page/")).startswith("# ")
assert tools.read(request, ReadArgs())
assert "sphinx" not in sys.modules
print("ok")
"""

    def test_calling_both_tools_never_imports_sphinx(self, guide_build) -> None:
        result = subprocess.run(  # noqa: S603 our own interpreter and script
            [sys.executable, "-c", self.SCRIPT, str(guide_build)],
            env={**os.environ, "DJANGO_SETTINGS_MODULE": "tests.settings"},
            capture_output=True,
            text=True,
            check=False,
        )

        assert result.returncode == 0, result.stderr[-800:]
        assert result.stdout.strip() == "ok"


ESCAPE = re.compile(r"\\([!-/:-@\[-`{-~])")
LINK = re.compile(r"\]\(([^)\s]*)\)")
PYPROJECT = Path(__file__).parents[2] / "pyproject.toml"


@pytest.fixture
def generated_links_app(sphinx_json_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", sphinx_json_build("generated-links"))
    return docs


class TestLinksToPagesSphinxMakes:
    def test_each_becomes_a_full_address_and_an_ordinary_page_a_path(
        self, assistant, server, generated_links_app
    ) -> None:
        GuideTools(generated_links_app, server)

        links = LINK.findall(text(call(assistant, "read_guide", page="index")))

        assert links == [
            "http://testserver/docs/genindex/",
            "http://testserver/docs/search/",
            "http://testserver/docs/py-modindex/",
            "http://testserver/docs/_modules/package/module/",
            "other/",
        ]


class TestMaths:
    def test_notation_arrives_as_the_source_wrote_it(
        self, assistant, server, reference_app
    ) -> None:
        GuideTools(reference_app, server)

        body = text(call(assistant, "read_guide", page="maths/"))

        # Markdown writes each punctuation mark of the notation behind a backslash.
        body = ESCAPE.sub(r"\1", body)
        assert r"\(a^2 + b^2 = c^2\)" in body
        assert r"\[e^{i\pi} + 1 = 0\]" in body
        assert r"\frac{-b \pm \sqrt{b^2 - 4ac}}{2a}" in body
        assert "<span" not in body
        assert "MathJax" not in body


class TestLanguageFallbacks:
    @pytest.fixture
    def german(self, translated_app, server, client):
        GuideTools(translated_app, server)
        client.defaults["HTTP_ACCEPT_LANGUAGE"] = "de-at"

    def test_read_answers_from_the_german_build(self, assistant, german) -> None:
        assert "Katzen sind hier willkommen." in text(
            call(assistant, "read_guide", page="page/")
        )

    def test_search_answers_from_the_german_build(self, assistant, german) -> None:
        found = results(call(assistant, "search_guides", query="Katzen"))

        assert [hit["path"] for hit in found] == ["page/"]


class TestAfterTheNotBuiltError:
    def test_another_guide_still_answers(
        self, assistant, server, docs_app, empty_build, handbook_app
    ) -> None:
        GuideTools(empty_build, server)
        GuideTools(handbook_app, server)

        failed = call(assistant, "read_guide", page="index")
        answered = call(assistant, "read_handbook_guide", page="index")

        assert failed["isError"] is True
        assert "has not been built" in text(failed)
        assert answered["isError"] is False
        assert text(answered)


class TestDjangoMcpzIsOnlyForDevelopment:
    def test_it_is_not_a_dependency_of_the_package(self) -> None:
        config = tomllib.loads(PYPROJECT.read_text())

        required = [
            *config["project"]["dependencies"],
            *(
                each
                for group in config["project"].get("optional-dependencies", {}).values()
                for each in group
            ),
        ]
        assert [each for each in required if "mcpz" in each] == []
        assert any("django-mcpz" in each for each in config["dependency-groups"]["dev"])
