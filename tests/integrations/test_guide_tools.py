"""What the assistant's tools make of links, maths, languages and failures."""

import re
import tomllib
from pathlib import Path

import pytest

from mvp_sphinx.integrations.mcpz import GuideTools
from tests.integrations.test_mcpz import call, results, text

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


@pytest.fixture
def empty_build(tmp_path, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", tmp_path)
    return docs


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
