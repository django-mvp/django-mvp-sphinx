"""The tools a documentation app adds to a project's django-mcpz server."""

import os
import subprocess
import sys

import pytest
from django.core.exceptions import ImproperlyConfigured
from django.utils.translation import gettext_lazy as _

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
