"""A project's own page view, passed to the app as ``view_class``."""

import pytest
from bs4 import BeautifulSoup

from mvp_sphinx.mounted import DocumentationApp
from tests.urls_view_class import guided, navigating, own


@pytest.fixture(scope="session")
def front_matter_build(sphinx_json_build):
    return sphinx_json_build("front-matter")


@pytest.fixture
def own_app(db, front_matter_build, monkeypatch):
    monkeypatch.setattr(own, "build_dir", front_matter_build)
    return own


@pytest.fixture
def guided_app(db, front_matter_build, monkeypatch):
    monkeypatch.setattr(guided, "build_dir", front_matter_build)
    return guided


@pytest.fixture
def navigating_app(db, front_matter_build, monkeypatch):
    monkeypatch.setattr(navigating, "build_dir", front_matter_build)
    return navigating


def parse(response) -> BeautifulSoup:
    return BeautifulSoup(response.content, "html.parser")


@pytest.mark.urls("tests.urls_view_class")
class TestAProjectsOwnPageView:
    def test_it_renders_the_front_page_and_a_nested_page(self, client, own_app) -> None:
        front = client.get("/own/")
        nested = client.get("/own/nested/")

        assert front.status_code == nested.status_code == 200

    def test_its_template_name_picks_the_template(self, client, own_app) -> None:
        response = client.get("/own/field-list/")

        assert parse(response).find(id="own-template") is not None

    def test_the_view_reads_the_page_it_serves(self, client, own_app) -> None:
        response = client.get("/own/nested/")

        assert response.context["view"].page_data["current_page_name"] == (
            "nested/index"
        )

    def test_the_template_reads_page_data(self, client, own_app) -> None:
        response = client.get("/own/field-list/")

        assert parse(response).find(id="own-template")["data-level"] == "A1"

    def test_its_page_title_is_the_tab(self, client, own_app) -> None:
        response = client.get("/own/plain/")

        assert parse(response).title.get_text(strip=True).startswith("read plain")

    def test_its_breadcrumbs_are_the_trail(self, client, own_app) -> None:
        response = client.get("/own/plain/")

        trail = response.context["page"]["breadcrumbs"]
        assert [crumb["text"] for crumb in trail] == ["start", "plain"]

    def test_its_meta_tags_are_in_the_head(self, client, own_app) -> None:
        response = client.get("/own/plain/")

        tag = parse(response).head.find("meta", attrs={"name": "read-page"})
        assert tag["content"] == "plain"

    def test_an_app_without_one_uses_the_package_view(self, tmp_path) -> None:
        from mvp_sphinx.views import PageView

        assert DocumentationApp(build_dir=tmp_path).view_class is PageView


@pytest.mark.urls("tests.urls_view_class")
class TestAPagesFrontMatter:
    def test_a_field_list_reaches_the_pages_meta(self, client, own_app) -> None:
        response = client.get("/own/field-list/")

        meta = response.context["page_data"]["meta"]
        assert (meta["level"], meta["hide_on_this_page"]) == ("A1", "")

    def test_a_myst_key_reaches_the_pages_meta(self, client, own_app) -> None:
        response = client.get("/own/myst-page/")

        meta = response.context["page_data"]["meta"]
        assert meta["level"] == "B2"

    def test_every_value_the_author_wrote_is_a_string(self, client, own_app) -> None:
        response = client.get("/own/myst-page/")

        meta = response.context["page_data"]["meta"]
        assert (meta["count"], meta["tags"]) == ("3", '["grammar", "articles"]')

    def test_a_page_asking_to_hide_its_contents_has_no_list(
        self, client, guided_app
    ) -> None:
        response = client.get("/guided/field-list/")

        assert response.context["headings"] == []
        assert not parse(response).select("[data-mvp-sphinx-toc]")

    def test_a_page_not_asking_keeps_its_contents_list(
        self, client, guided_app
    ) -> None:
        response = client.get("/guided/myst-page/")

        assert response.context["headings"]
        assert parse(response).select("[data-mvp-sphinx-toc]")

    def test_a_page_with_no_front_matter_keeps_its_contents_list(
        self, client, guided_app
    ) -> None:
        response = client.get("/guided/plain/")

        assert response.status_code == 200


@pytest.mark.urls("tests.urls_view_class")
class TestATemplateThatReplacesTheContentBlock:
    def test_the_headings_are_still_listed(self, client, navigating_app) -> None:
        response = client.get("/navigation/plain/")

        column = parse(response).select_one("#own-content #mvp-sphinx-on-this-page")
        anchors = [link["href"] for link in column.select("a")]
        assert anchors == [
            heading["anchor"] for heading in response.context["headings"]
        ]
        assert anchors

    def test_the_pages_either_side_are_linked(self, client, navigating_app) -> None:
        response = client.get("/navigation/plain/")

        soup = parse(response)
        assert soup.select_one("#own-content a[rel=prev]")["href"] == (
            "/navigation/myst-page/"
        )
        assert soup.select_one("#own-content a[rel=next]")["href"] == (
            "/navigation/nested/"
        )

    def test_the_edit_link_points_at_the_pages_source(
        self, client, navigating_app
    ) -> None:
        response = client.get("/navigation/plain/")

        link = parse(response).select_one("#own-content a[target=_blank]")
        assert link["href"] == "https://example.com/edit/plain.rst"

    def test_the_package_draws_no_content_of_its_own(
        self, client, navigating_app
    ) -> None:
        response = client.get("/navigation/plain/")

        assert not parse(response).select("article.daisy-sphinx-content")
