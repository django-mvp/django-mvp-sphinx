"""What reaches a docs page of the content the sphinx-daisyui theme writes."""

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser
from django.templatetags.static import static

from mvp_sphinx.views import PageView
from tests.templating import project_templates

PAGE_STYLES = "mvp_sphinx/page.css"
THEME_STYLES = "/docs/_static/styles/sphinx-daisyui-content.css"


def soup_of(response) -> BeautifulSoup:
    return BeautifulSoup(response.content, "html.parser")


def link_text(owner) -> str:
    """Return what an element reads as, without its permalink."""
    link = owner.select_one("a.headerlink")
    return owner.get_text().removesuffix(link.get_text())


@pytest.fixture(scope="module")
def page_content_build(sphinx_json_build):
    return sphinx_json_build("page-content")


@pytest.fixture
def page_content_app(page_content_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", page_content_build)
    return docs


@pytest.mark.usefixtures("docs_app")
class TestPermalinkNames:
    def test_a_heading_or_term_link_is_named_with_its_title_and_the_text(
        self, client, db
    ) -> None:
        page = soup_of(client.get("/docs/content/"))

        owners = [
            *page.select("article :is(h1, h2, h3, h4, h5, h6):has(a.headerlink)"),
            *page.select("article dl.glossary dt:has(a.headerlink)"),
        ]
        assert len(owners) >= 6
        assert any(owner.name == "dt" for owner in owners)
        for owner in owners:
            link = owner.select_one("a.headerlink")
            assert link["aria-label"].startswith(link["title"])
            assert link["aria-label"].endswith(link_text(owner))


class TestEntryLinkNames:
    @pytest.fixture
    def entries(self, client, db, reference_app) -> list:
        page = soup_of(client.get("/docs/api/"))
        entries = page.select("dt.sig-object[id]")
        assert entries
        return entries

    def test_a_top_level_entry_is_named_with_its_id(self, entries) -> None:
        top = [entry for entry in entries if entry.find_parent("dd") is None]

        assert top
        for entry in top:
            label = entry.select_one("a.headerlink")["aria-label"]
            assert label.endswith(f": {entry['id']}")

    def test_a_class_member_is_named_with_its_own_name(self, entries) -> None:
        members = [entry for entry in entries if entry.find_parent("dd") is not None]

        assert members
        for entry in members:
            label = entry.select_one("a.headerlink")["aria-label"]
            assert label.endswith(f": {entry['id'].rpartition('.')[2]}")


@pytest.mark.usefixtures("docs_app")
class TestTableRegions:
    def test_every_table_sits_in_a_region_named_for_its_caption(
        self, client, db
    ) -> None:
        tables = soup_of(client.get("/docs/content/")).select("article table")

        assert len(tables) == 3
        names = []
        for table in tables:
            region = table.find_parent("div", class_="daisy-sphinx-scroll")
            assert region["role"] == "region"
            assert region["tabindex"] == "0"
            caption = table.select_one("caption .caption-text")
            assert region["aria-label"] == (caption.get_text() if caption else "Table")
            names.append(region["aria-label"])
        assert "Table" in names
        assert len(set(names)) == 2


@pytest.mark.usefixtures("page_content_app")
class TestVersionNotes:
    @pytest.mark.parametrize(
        "kind", ["versionadded", "versionchanged", "deprecated", "versionremoved"]
    )
    def test_each_kind_of_note_is_a_block_with_an_icon(self, client, db, kind) -> None:
        notes = soup_of(client.get("/docs/")).select(f"article div.{kind}")

        assert len(notes) == 1
        assert notes[0].select_one("svg[aria-hidden='true']") is not None
        assert notes[0].select_one("span.versionmodified") is not None


@pytest.mark.usefixtures("page_content_app")
class TestCodeAndKeys:
    def test_a_code_block_carries_its_caption_numbers_and_emphasis(
        self, client, db
    ) -> None:
        article = soup_of(client.get("/docs/")).select_one("article")

        caption = article.select_one("div.code-block-caption .caption-text")
        assert caption.get_text() == "settings.py"
        assert len(article.select("div.highlight span.linenos")) == 3
        emphasised = article.select("div.highlight span.hll")
        assert len(emphasised) == 1
        assert emphasised[0].select_one("span.linenos").get_text() == "2"

    def test_keys_labels_and_menu_paths_are_marked(self, client, db) -> None:
        article = soup_of(client.get("/docs/")).select_one("article")

        assert [kbd.get_text() for kbd in article.select("kbd.kbd")] == ["Ctrl", "K"]
        assert [each.get_text() for each in article.select("span.guilabel")] == [
            "Search"
        ]
        assert [each.get_text() for each in article.select("span.menuselection")] == [
            "File ‣ Open"
        ]


@pytest.mark.usefixtures("demo_guide_app")
class TestMystAndDesignContent:
    def test_task_and_definition_lists_reach_the_page(self, client, db) -> None:
        article = soup_of(client.get("/docs/kitchen-sink/lists/")).select_one(
            "article.daisy-sphinx-content"
        )

        boxes = article.select("li.task-list-item input[type=checkbox]")
        assert {box.has_attr("checked") for box in boxes} == {True, False}
        assert article.select("dl.myst > dt + dd")

    def test_cards_tabs_and_dropdowns_reach_the_page(self, client, db) -> None:
        article = soup_of(client.get("/docs/kitchen-sink/design/")).select_one(
            "article.daisy-sphinx-content"
        )

        assert article.select("div.sd-row div.sd-card")
        tabs = article.select("div.sd-tab-set")
        assert tabs
        assert len(tabs[0].select("input[type=radio]")) == 3
        assert len(tabs[0].select("label")) == 3
        assert article.select("details.sd-dropdown > summary")


class TestOverridingThePageTemplate:
    @staticmethod
    def response(docs_app, rf, template_name):
        class Override(PageView):
            pass

        Override.template_name = template_name
        request = rf.get("/docs/content/")
        request.user = AnonymousUser()
        response = Override.as_view(app=docs_app)(request, path="content/")
        response.render()
        return response

    def test_an_override_keeping_block_super_links_the_themes_sheet_first(
        self, db, rf, docs_app, tmp_path
    ) -> None:
        source = (
            '{% extends "mvp_sphinx/page.html" %}'
            "{% block styles %}{{ block.super }}"
            '<link rel="stylesheet" href="/extra/project.css">{% endblock styles %}'
        )

        with project_templates(tmp_path, {"project/page.html": source}):
            response = self.response(docs_app, rf, "project/page.html")

        sheets = [
            tag["href"]
            for tag in soup_of(response).find_all("link", rel="stylesheet")
            if tag["href"] in {THEME_STYLES, static(PAGE_STYLES), "/extra/project.css"}
        ]
        assert sheets == [THEME_STYLES, static(PAGE_STYLES), "/extra/project.css"]

    def test_body_lets_an_extensions_script_load_only_where_its_marker_is(
        self, db, rf, docs_app, tmp_path
    ) -> None:
        source = (
            '{% extends "mvp_sphinx/page.html" %}'
            "{% block extra_js %}{{ block.super }}"
            '{% if "Styled content" in body %}'
            '<script src="/extra/marker.js"></script>{% endif %}'
            "{% endblock extra_js %}"
        )

        def scripts(path):
            request = rf.get(f"/docs/{path}")
            request.user = AnonymousUser()
            response = view(request, path=path)
            response.render()
            return [
                tag["src"] for tag in soup_of(response).find_all("script", src=True)
            ]

        class Override(PageView):
            template_name = "project/page.html"

        view = Override.as_view(app=docs_app)
        with project_templates(tmp_path, {"project/page.html": source}):
            with_marker = scripts("content/")
            without_marker = scripts("page/")

        assert "/extra/marker.js" in with_marker
        assert "/extra/marker.js" not in without_marker
        assert static("mvp_sphinx/toctree.js") in without_marker
