"""Which search button a documentation page draws, and where the site's search is."""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse
from mvp.config import MVP_CONFIG

from tests.templating import project_templates

BASE = '{% extends "mvp_sphinx/base.html" %}'
ICON = '<c-mvp_sphinx.search_icon :action="search_url" />'
FIELD = '<c-mvp_sphinx.search_toggle :action="search_url" />'


def toggles(response) -> list:
    page = BeautifulSoup(response.content, "html.parser")
    return page.find_all("button", attrs={"data-mvp-sphinx-search": True})


def is_field_like(toggle) -> bool:
    """The field-like button shows the shortcut, whose modifier key a script reads."""
    return toggle.select_one("[data-mvp-sphinx-modifier]") is not None


def dialog_of(response, toggle):
    page = BeautifulSoup(response.content, "html.parser")
    return page.find("dialog", id=toggle["commandfor"]).find("form", role="search")


def get_with_base(client, tmp_path, override, address="/docs/"):
    """Request a page through a project's own copy of the documentation base."""
    with project_templates(tmp_path, {"mvp_sphinx/base.html": BASE + override}):
        return client.get(address)


@pytest.mark.usefixtures("without_site_search", "search_app")
class TestTheDefaultButton:
    def test_it_is_the_one_drawn_like_a_search_field(self, client, db) -> None:
        [toggle] = toggles(client.get("/docs/"))

        assert is_field_like(toggle)


@pytest.mark.usefixtures("without_site_search", "search_app")
class TestAnOverrideOfTheBase:
    def test_filling_the_block_with_the_icon_swaps_the_button(
        self, client, db, tmp_path
    ) -> None:
        override = "{% block mvp_sphinx.search_toggle %}" + ICON + "{% endblock %}"

        [toggle] = toggles(get_with_base(client, tmp_path, override))

        assert not is_field_like(toggle)

    def test_emptying_the_block_lets_a_button_sit_in_another_block(
        self, client, db, tmp_path
    ) -> None:
        override = (
            "{% block mvp_sphinx.search_toggle %}{% endblock %}"
            "{% block app.navbar.center %}{{ block.super }}" + ICON + "{% endblock %}"
        )

        response = get_with_base(client, tmp_path, override)

        [toggle] = toggles(response)
        assert not is_field_like(toggle)
        assert dialog_of(response, toggle)["action"] == reverse("docs:search")
        assert toggle.find_parent("nav") or toggle.find_parent("header")

    def test_two_buttons_on_one_page_open_their_own_dialogs(
        self, client, db, tmp_path
    ) -> None:
        override = (
            "{% block mvp_sphinx.search_toggle %}"
            '<c-mvp_sphinx.search_toggle id="first-search" action="/first/" />'
            '<c-mvp_sphinx.search_icon id="second-search" action="/second/" />'
            "{% endblock %}"
        )

        response = get_with_base(client, tmp_path, override)

        opened = {
            toggle["commandfor"]: dialog_of(response, toggle)["action"]
            for toggle in toggles(response)
        }
        assert opened == {"first-search": "/first/", "second-search": "/second/"}


class TestSiteSearchInTheContext:
    def test_it_is_true_while_the_sites_search_finds_the_apps_pages(
        self, client, db, search_app
    ) -> None:
        assert client.get("/docs/").context["site_search"] is True

    def test_it_is_false_for_a_site_without_the_search_in_its_bar(
        self, client, db, search_app, without_site_search
    ) -> None:
        assert client.get("/docs/").context["site_search"] is False

    def test_it_is_false_when_the_sites_kinds_leave_the_app_out(
        self, client, db, search_app, handbook_app, monkeypatch
    ) -> None:
        monkeypatch.setitem(MVP_CONFIG["search"], "kinds", [handbook_app.search_kind])

        assert client.get("/docs/").context["site_search"] is False

    def test_the_results_page_has_it_as_well(self, client, db, search_app) -> None:
        assert client.get("/docs/search/").context["site_search"] is True


class TestTheResultsPageAndTheSiteSearch:
    def test_the_results_page_has_the_sites_search_and_no_button_of_its_own(
        self, client, db, search_app
    ) -> None:
        response = client.get("/docs/search/", {"q": "quetzal"})

        page = BeautifulSoup(response.content, "html.parser")
        assert toggles(response) == []
        assert page.find("dialog", id="mvp-search") is not None

    def test_a_site_search_that_leaves_the_app_out_lists_none_of_its_pages(
        self, client, db, search_app, handbook_app, monkeypatch
    ) -> None:
        monkeypatch.setitem(MVP_CONFIG["search"], "kinds", [handbook_app.search_kind])

        def hrefs(query):
            main = BeautifulSoup(
                client.get(reverse("mvp-search"), {"q": query}).content, "html.parser"
            ).find("main")
            return [link["href"] for link in main.find_all("a", href=True)]

        assert [each for each in hrefs("backups") if each.startswith("/manuals/")]
        assert [each for each in hrefs("quetzal") if each.startswith("/docs/")] == []
