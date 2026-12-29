"""What the demo's sidebars hold, and who is let through to the staff guide."""

import pytest
from bs4 import BeautifulSoup
from django.urls import reverse

from mvp_sphinx.docs_build import DocsBuild
from tests.factories import UserFactory

STAFF_GUIDE = "/staff-guide/"
KITCHEN_SINK_PAGES = {
    "typography",
    "admonitions",
    "code",
    "tables",
    "lists",
    "media",
    "design",
    "api",
    "deeper",
}


def hrefs(markup: str) -> list[str]:
    return [
        each["href"] for each in BeautifulSoup(markup, "html.parser")("a", href=True)
    ]


class TestSidebarOfTheSite:
    @pytest.mark.parametrize(
        "name", ["whole_page", "section", "admonitions", "staff", "moved", "in_page"]
    )
    def test_the_sidebar_links_the_screen(
        self, client, db, sidebar, overview_page, name
    ) -> None:
        view_name = name if name == "in_page" else f"info_{name}"

        assert reverse(view_name) in hrefs(sidebar(overview_page))

    def test_the_section_screen_places_a_section_of_the_guide(
        self, client, db, demo_guide_app
    ) -> None:
        response = client.get(reverse("in_page"))

        page = BeautifulSoup(response.content, "html.parser")
        assert response.status_code == 200
        assert "/docs/first-visit/finding-your-way/" in [
            each["href"].split("#")[0] for each in page.select("main a[href]")
        ]
        assert page.select_one("main .daisy-sphinx-content")


def guide_sidebar(client) -> list[str]:
    page = client.get("/docs/first-visit/finding-your-way/").content
    nav = BeautifulSoup(page, "html.parser").find(
        "nav", attrs={"aria-label": "Documentation"}
    )
    assert nav is not None, "the page has no sidebar for the documentation"
    return hrefs(str(nav))


class TestStaffGuideEntryInTheGuide:
    def entry(self, client) -> bool:
        return STAFF_GUIDE in guide_sidebar(client)

    def test_it_is_absent_for_an_anonymous_reader(
        self, client, db, demo_guide_app
    ) -> None:
        assert not self.entry(client)

    def test_it_is_absent_for_a_regular_user(self, client, db, demo_guide_app) -> None:
        client.force_login(UserFactory())

        assert not self.entry(client)

    def test_it_follows_the_contents_for_staff(
        self, client, db, demo_guide_app
    ) -> None:
        client.force_login(UserFactory(is_staff=True))
        links = guide_sidebar(client)

        assert STAFF_GUIDE in links
        assert links.index(STAFF_GUIDE) > max(
            index for index, link in enumerate(links) if link.startswith("/docs/")
        )


class TestStaffGuideAccess:
    def test_an_anonymous_reader_is_sent_to_sign_in(self, client, db) -> None:
        response = client.get(STAFF_GUIDE)

        assert response.status_code == 302
        assert response["Location"] == f"{reverse('account_login')}?next={STAFF_GUIDE}"

    def test_a_regular_user_is_refused(self, client, db) -> None:
        client.force_login(UserFactory())

        assert client.get(STAFF_GUIDE).status_code == 403


class TestKitchenSink:
    def test_the_contents_lead_to_the_kitchen_sink_and_its_nine_pages(
        self, demo_guide_build
    ) -> None:
        groups = DocsBuild(demo_guide_build).navigation()
        entries = next(
            group["entries"] for group in groups if group["caption"] == "Page styles"
        )

        (sink,) = entries
        assert sink["url"] == "kitchen-sink/"
        assert {each["url"].split("/")[1] for each in sink["children"]} == (
            KITCHEN_SINK_PAGES
        )
        assert len(sink["children"]) == len(KITCHEN_SINK_PAGES)


class TestLanguageWithoutATranslation:
    def test_an_italian_reader_gets_the_english_front_page(
        self, client, db, translated_app, settings
    ) -> None:
        settings.LANGUAGES = [
            ("en", "English"),
            ("de", "Deutsch"),
            ("it", "Italiano"),
        ]
        english = client.get("/docs/", headers={"accept-language": "en"})

        german = client.get("/docs/", headers={"accept-language": "de"})
        italian = client.get("/docs/", headers={"accept-language": "it"})

        assert italian.status_code == 200
        assert (
            german.context["page_data"]["title"]
            != (english.context["page_data"]["title"])
        )
        assert (
            italian.context["page_data"]["title"]
            == (english.context["page_data"]["title"])
        )
