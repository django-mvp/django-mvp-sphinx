"""The demo project's pages, asserted as rendered."""

# Everything in the demo fails quietly: an unresolvable component renders empty
# and a menu entry whose URL will not resolve is dropped from the tree.

import re
import subprocess
import sys
from pathlib import Path
from textwrap import dedent
from urllib.parse import urldefrag, urljoin, urlsplit
from xml.etree import ElementTree

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth import get_user_model
from django.contrib.sites.models import Site
from django.core.management import call_command
from django.core.management.base import CommandError
from django.templatetags.static import static
from django.urls import reverse
from mvp.menus import MenuGroup

from demo.apps import name_the_site
from demo.management.commands.seed_demo import ACCOUNTS, PASSWORD
from demo.mounted import docs
from demo.settings import BASE_DIR
from mvp_sphinx.docs_build import DocsBuild
from mvp_sphinx.menus import ContentsEntry
from mvp_sphinx.meta_tags import MetaTags
from tests.factories import UserFactory
from tests.test_views import results_under, search_dialog, site_search_dialog


class TestOverviewPage:
    def test_it_responds(self, client, db) -> None:
        assert client.get(reverse("overview")).status_code == 200

    def test_the_shell_wraps_it(self, overview_page: str) -> None:
        # A template that fails to extend the shell still returns 200.
        assert 'aria-label="Main navigation"' in overview_page

    def test_the_sidebar_links_the_pages_that_exist(
        self, overview_page: str, sidebar
    ) -> None:
        assert f'href="{reverse("overview")}"' in sidebar(overview_page)


class TestDocumentationEntry:
    def test_the_sidebar_links_the_documentation(
        self, overview_page: str, sidebar
    ) -> None:
        assert 'href="/docs/"' in sidebar(overview_page)


class TestDocumentationSearch:
    def test_the_front_page_offers_the_sites_search(
        self, client, db, sphinx_build, monkeypatch
    ) -> None:
        monkeypatch.setattr(docs, "build_dir", sphinx_build(BASE_DIR / "demo" / "docs"))

        response = client.get("/docs/")

        assert search_dialog(response) is None
        assert site_search_dialog(response) is not None

    def test_the_staff_guide_offers_the_sites_search(
        self, client, db, staff_guide_app
    ) -> None:
        client.force_login(UserFactory(is_staff=True))

        response = client.get("/staff-guide/")

        assert search_dialog(response) is None
        assert site_search_dialog(response) is not None

    def test_without_the_sites_search_the_staff_guide_offers_its_own(
        self, client, db, staff_guide_app, without_site_search
    ) -> None:
        client.force_login(UserFactory(is_staff=True))

        form = search_dialog(client.get("/staff-guide/"))

        assert form["action"] == reverse("staff_guide:search")

    def test_the_sites_search_finds_the_guides_pages(
        self, client, db, sphinx_build, monkeypatch
    ) -> None:
        monkeypatch.setattr(docs, "build_dir", sphinx_build(BASE_DIR / "demo" / "docs"))

        response = client.get(reverse("mvp-search"), {"q": "signing"})

        assert "/docs/first-visit/signing-in/" in results_under(response, "/docs/")


class TestStaffGuideEntry:
    def test_the_entry_is_absent_for_an_anonymous_reader(
        self, sidebar, overview_page: str
    ) -> None:
        assert 'href="/staff-guide/"' not in sidebar(overview_page)

    def test_the_entry_is_absent_for_a_regular_user(
        self, sidebar, client, user
    ) -> None:
        client.force_login(user)
        page = client.get(reverse("overview")).content.decode()

        assert 'href="/staff-guide/"' not in sidebar(page)

    def test_the_entry_is_present_for_a_staff_user(self, sidebar, client, db) -> None:
        client.force_login(UserFactory(is_staff=True))
        page = client.get(reverse("overview")).content.decode()

        assert 'href="/staff-guide/"' in sidebar(page)

    def test_a_staff_user_gets_the_front_page(
        self, client, db, staff_guide_app
    ) -> None:
        client.force_login(UserFactory(is_staff=True))

        assert client.get("/staff-guide/").status_code == 200


class TestDemoGuide:
    def test_building_the_guide_writes_the_navigation_file(self, sphinx_build) -> None:
        out = sphinx_build(BASE_DIR / "demo" / "docs")

        assert (out / DocsBuild.NAVIGATION_FILE).is_file()

    def test_building_the_staff_guide_writes_the_navigation_file(
        self, sphinx_build
    ) -> None:
        out = sphinx_build(BASE_DIR / "demo" / "staff_guide")

        assert (out / DocsBuild.NAVIGATION_FILE).is_file()


@pytest.fixture(scope="module")
def guide_languages(tmp_path_factory) -> dict[str, Path]:
    # One process for each language, as the build command runs them.
    source = BASE_DIR / "demo" / "docs"
    out = tmp_path_factory.mktemp("demo-guide")
    for language in ("en", "de"):
        command = [sys.executable, "-m", "sphinx", "-b", "json", "-q"]
        command += ["-D", "html_theme=daisyui", "-D", f"language={language}"]
        subprocess.run(  # noqa: S603 - fixed arguments
            [*command, str(source), str(out / language)], check=True
        )
    return {language: out / language for language in ("en", "de")}


class TestTranslatedGuide:
    def test_the_german_build_translates_the_front_page_title(
        self, guide_languages
    ) -> None:
        assert (
            DocsBuild(guide_languages["de"]).front_page_title()
            != DocsBuild(guide_languages["en"]).front_page_title()
        )

    def test_the_german_build_translates_the_contents(self, guide_languages) -> None:
        def titles(folder):
            groups = DocsBuild(folder).navigation()
            return [entry["title"] for group in groups for entry in group["entries"]]

        assert titles(guide_languages["de"]) != titles(guide_languages["en"])

    def test_both_builds_hold_the_same_pages(self, guide_languages) -> None:
        def pages(folder):
            return sorted(path.relative_to(folder) for path in folder.rglob("*.fjson"))

        assert pages(guide_languages["de"]) == pages(guide_languages["en"])

    def test_the_navbar_offers_a_language_switcher(self, client, db) -> None:
        response = client.get(reverse("overview"))

        assert reverse("set_language") in response.content.decode()


def entries(items) -> list:
    """Every item below ``items``, the pages under each entry of the contents too."""
    found = []
    for item in items:
        below = item.pages if isinstance(item, ContentsEntry) else item.children
        found += [item, *entries(below)]
    return found


def leaves(items) -> list[str]:
    """The address of every page the contents links to, the front page first."""
    return [
        "/docs/",
        *(
            each.extra_context["page_url"]
            for each in entries(items)
            if isinstance(each, ContentsEntry) and each.has_url
        ),
    ]


def admonition_classes(pages) -> set[str]:
    return {
        name
        for soup in pages.values()
        for each in soup.select("div.admonition")
        for name in each["class"]
    }


WORKING_FORM = "/docs/examples/a-working-form/"
CANNOT_RUN = "/docs/examples/when-an-example-cannot-run/"
SOURCE_LINE = re.compile(r"^(?P<path>.+?)(?:\s+(?P<first>\d+)(?:-(?P<last>\d+))?)?$")


def written_sources(address: str) -> list[list[tuple[Path, int | None, int | None]]]:
    page = (
        BASE_DIR / "demo" / "docs" / f"{address.removeprefix('/docs/').rstrip('/')}.rst"
    )
    examples: list[list[tuple[Path, int | None, int | None]]] = []
    inside = False
    for line in page.read_text(encoding="utf-8").splitlines():
        if line.startswith(".. live-example::"):
            examples.append([])
            inside = True
        elif inside and line and not line.startswith(" "):
            inside = False
        elif inside and line.strip() and not line.strip().startswith(":"):
            found = SOURCE_LINE.match(line.strip())
            first, last = found["first"], found["last"]
            examples[-1].append(
                (
                    (page.parent / found["path"]).resolve(),
                    int(first) if first else None,
                    int(last or first) if first else None,
                )
            )
    return examples


def shown_examples(soup: BeautifulSoup) -> list:
    return soup.select("section.mvp-sphinx-example")


@pytest.fixture
def guide_menu(demo_guide_app, rf):
    # Processing brings the menu up to date with the build.
    demo_guide_app.menu.process(rf.get("/docs/"))
    return demo_guide_app.menu


@pytest.fixture
def guide_responses(guide_menu, client, db):
    return {address: client.get(address) for address in leaves(guide_menu.children)}


@pytest.fixture
def guide_pages(guide_responses):
    return {
        address: BeautifulSoup(response.content, "html.parser")
        for address, response in guide_responses.items()
    }


@pytest.fixture
def link_helpers(guide_pages):
    return guide_pages["/docs/reference/link-helpers/"]


@pytest.fixture
def maths_page(guide_pages):
    return guide_pages["/docs/kitchen-sink/media/"]


def description(page, entry_id):
    return page.select_one(f'dt.sig-object[id="{entry_id}"]').find_next_sibling("dd")


class TestDemoGuidePageMetadata:
    def test_every_tag_a_pages_build_holds_is_in_its_head_as_written(
        self, guide_responses, demo_guide_app, rf
    ) -> None:
        build = DocsBuild(demo_guide_app.build_dir_for(rf.get("/docs/")))
        missing = {}
        for address, response in guide_responses.items():
            written = MetaTags.from_markup(
                build.page(address.removeprefix("/docs/"))["metatags"]
            )
            head = BeautifulSoup(response.content, "html.parser").head
            served = [dict(tag.attrs) for tag in head.find_all("meta")]
            lost = [
                tag
                for tag in written
                if tag.get("name") != "viewport" and tag not in served
            ]
            if lost:
                missing[address] = lost

        assert missing == {}


class TestDemoGuideStates:
    ADMONITION_KINDS = {
        "note",
        "tip",
        "hint",
        "important",
        "warning",
        "caution",
        "attention",
        "danger",
        "error",
        "seealso",
    }

    def test_every_page_in_the_contents_answers(self, guide_responses) -> None:
        assert {each.status_code for each in guide_responses.values()} == {200}

    def test_the_contents_holds_two_or_more_captioned_groups(self, guide_menu) -> None:
        groups = [
            each for each in entries(guide_menu.children) if isinstance(each, MenuGroup)
        ]

        assert len(groups) >= 2

    def test_the_contents_holds_a_page_styled_as_a_group(self, guide_menu) -> None:
        help_section = next(
            each
            for each in entries(guide_menu.children)
            if each.extra_context["label"] == "Getting help"
        )

        assert help_section.extra_context["style"] == "group"

    def test_the_contents_holds_a_section_with_its_own_page_hidden(
        self, guide_menu
    ) -> None:
        assert any(
            isinstance(each, ContentsEntry) and each.pages and not each.has_url
            for each in entries(guide_menu.children)
        )

    def test_the_contents_holds_a_page_with_pages_of_its_own(self, guide_menu) -> None:
        nested = [
            each
            for each in entries(guide_menu.children)
            if isinstance(each, ContentsEntry) and each.pages and each.has_url
        ]

        assert nested

    def test_a_page_lists_three_headings_with_a_nested_list(self, guide_pages) -> None:
        landmarks = [
            soup.find("nav", attrs={"aria-labelledby": "mvp-sphinx-on-this-page-label"})
            for soup in guide_pages.values()
        ]

        assert any(
            landmark and len(landmark.find_all("a")) >= 3 and landmark.select("ul ul")
            for landmark in landmarks
        )

    def test_a_page_links_both_its_previous_and_its_next_page(
        self, guide_pages
    ) -> None:
        assert any(
            soup.find("a", rel="prev") and soup.find("a", rel="next")
            for soup in guide_pages.values()
        )

    def test_each_admonition_kind_is_drawn(self, guide_pages) -> None:
        classes = admonition_classes(guide_pages)

        assert classes >= self.ADMONITION_KINDS

    def test_a_generic_admonition_is_drawn(self, guide_pages) -> None:
        classes = admonition_classes(guide_pages)

        assert any(name.startswith("admonition-") for name in classes)

    def test_code_is_highlighted(self, guide_pages) -> None:
        assert any(soup.select("div.highlight") for soup in guide_pages.values())

    def test_a_table_sits_in_the_scroll_region(self, guide_pages) -> None:
        assert any(
            soup.select("div.daisy-sphinx-scroll table")
            for soup in guide_pages.values()
        )

    def test_an_image_is_served_as_an_image(self, guide_pages, client) -> None:
        found = []
        for address, soup in guide_pages.items():
            for image in soup.select("img[src]"):
                response = client.get(urljoin(address, image["src"]))
                found.append((response.status_code, response.headers["Content-Type"]))
                response.close()

        assert any(
            status == 200 and kind.startswith("image/") for status, kind in found
        )

    def test_a_download_is_served(self, guide_pages, client) -> None:
        statuses = []
        for address, soup in guide_pages.items():
            for link in soup.select("a.download[href]"):
                response = client.get(urljoin(address, link["href"]))
                statuses.append(response.status_code)
                response.close()

        assert 200 in statuses

    def test_a_glossary_is_drawn(self, guide_pages) -> None:
        assert any(soup.select("dl.glossary") for soup in guide_pages.values())

    def test_a_reference_links_another_page_of_the_guide(self, guide_pages) -> None:
        targets = {
            (address, urldefrag(urljoin(address, link["href"]))[0])
            for address, soup in guide_pages.items()
            for link in soup.select("a.reference.internal[href]")
        }

        assert any(
            target in guide_pages and target != address for address, target in targets
        )

    def test_an_address_with_no_page_answers_not_found(
        self, demo_guide_app, client, db
    ) -> None:
        assert client.get("/docs/no-such-page/").status_code == 404

    def test_the_demo_menu_entry_leads_to_the_front_page(
        self, demo_guide_app, sidebar, client, db
    ) -> None:
        page = client.get(reverse("overview")).content.decode()
        entry = BeautifulSoup(sidebar(page), "html.parser").find(
            "a", href=lambda href: href and href.startswith("/docs/")
        )

        response = client.get(entry["href"])

        assert response.resolver_match.view_name == "docs:front_page"

    def test_a_function_entry_holds_a_field_list(self, link_helpers) -> None:
        entry = description(link_helpers, "demo.links.page_address")

        assert entry.select_one("dl.field-list > dt")

    def test_a_class_entry_holds_entries_of_its_own(self, link_helpers) -> None:
        entry = description(link_helpers, "demo.links.SharedLink")

        assert entry.select("dl > dt.sig-object[id]")

    def test_a_class_nested_in_a_class_holds_an_entry(self, link_helpers) -> None:
        outer = description(link_helpers, "demo.links.SharedLink")
        inner = description(link_helpers, "demo.links.SharedLink.Reader")

        assert inner in outer.descendants
        assert inner.select_one("dl > dt.sig-object[id]")

    def test_an_entry_can_have_an_empty_description(self, link_helpers) -> None:
        entry = description(link_helpers, "demo.links.strip_heading")

        assert not entry.get_text(strip=True)

    def test_an_entry_holds_a_deprecation(self, link_helpers) -> None:
        entry = description(link_helpers, "demo.links.old_address")

        assert entry.select_one("div.deprecated")

    def test_the_page_links_the_themes_stylesheet_then_the_packages_settings(
        self, link_helpers
    ) -> None:
        sheets = [
            link["href"] for link in link_helpers.select('link[rel="stylesheet"]')
        ]

        theme = "/docs/_static/styles/sphinx-daisyui-content.css"
        assert theme in sheets
        assert sheets.index(theme) < sheets.index(static("mvp_sphinx/page.css"))
        assert [each for each in sheets if "_static" in each] == [theme]

    def test_a_source_link_leads_to_a_page_of_the_app(
        self, link_helpers, client
    ) -> None:
        address = "/docs/reference/link-helpers/"
        links = link_helpers.select("dt.sig-object a:has(> span.viewcode-link)")

        assert links
        for link in links:
            response = client.get(urldefrag(urljoin(address, link["href"]))[0])
            assert response.status_code == 200
            response.close()

    def test_every_name_in_the_summary_table_links_to_an_entry_of_the_page(
        self, link_helpers
    ) -> None:
        links = link_helpers.select("table.autosummary td:first-child a[href]")

        assert len(links) >= 4
        for link in links:
            assert urldefrag(link["href"])[0] == ""
            assert link_helpers.find(id=urldefrag(link["href"])[1])

    def test_the_summary_table_sits_in_a_scroll_region(self, link_helpers) -> None:
        table = link_helpers.select_one("table.autosummary")

        region = table.find_parent("div", class_="daisy-sphinx-scroll")
        assert region["role"] == "region"
        assert region["tabindex"] == "0"

    def test_a_deprecation_in_an_entry_is_one_the_theme_draws(
        self, link_helpers
    ) -> None:
        entry = description(link_helpers, "demo.links.old_address")

        notice = entry.select_one("div.deprecated")
        assert notice.select_one(".versionmodified")

    def test_the_maths_page_loads_the_settings_then_the_library(
        self, maths_page
    ) -> None:
        sources = [script["src"] for script in maths_page.select("script[src]")]

        library = [source for source in sources if "cdn.jsdelivr.net" in source]
        assert len(library) == 1
        assert sources.index(static("mvp_sphinx/maths.js")) < sources.index(library[0])

    def test_each_numbered_equation_of_the_maths_page_holds_a_region(
        self, maths_page
    ) -> None:
        equations = maths_page.select("article div.math[id]")

        assert equations
        for equation in equations:
            regions = equation.select('[role="region"]')
            assert len(regions) == 1
            assert regions[0]["tabindex"] == "0"
            assert regions[0]["aria-label"]

    @pytest.mark.parametrize("address", [WORKING_FORM, CANNOT_RUN])
    def test_each_source_shown_is_the_named_file_or_the_named_lines_of_it(
        self, guide_pages, address
    ) -> None:
        written = written_sources(address)
        shown = shown_examples(guide_pages[address])

        assert len(shown) == len(written)
        for example, sources in zip(shown, written, strict=True):
            panes = example.select(".mvp-sphinx-example-code pre")
            assert len(panes) == len(sources)
            for pane, (file, first, last) in zip(panes, sources, strict=True):
                text = file.read_text(encoding="utf-8")
                if first:
                    text = dedent("\n".join(text.splitlines()[first - 1 : last]))
                assert pane.get_text().splitlines() == text.splitlines()

    def test_the_working_form_page_holds_an_example_of_three_sources_and_one_of_part_of_a_file(
        self, guide_pages
    ) -> None:
        form, status = shown_examples(guide_pages[WORKING_FORM])

        file, first, last = written_sources(WORKING_FORM)[1][0]
        assert len(form.select("input[type=radio]")) == 3
        assert len(form.select(".mvp-sphinx-example-code")) == 3
        assert status.select("input[type=radio]") == []
        assert len(status.select(".mvp-sphinx-example-code")) == 1
        assert first is not None
        assert last - first + 1 < len(file.read_text(encoding="utf-8").splitlines())

    def test_the_cannot_run_page_holds_three_frames_and_one_notice(
        self, guide_pages
    ) -> None:
        examples = shown_examples(guide_pages[CANNOT_RUN])

        framed = [example for example in examples if example.select("iframe")]
        gone = [example for example in examples if not example.select("iframe")]
        assert [example.select_one("iframe")["src"] for example in framed] == [
            "/examples/slow/",
            "/examples/staff/",
            "/examples/broken/",
        ]
        assert len(gone) == 1
        assert len(gone[0].select("[role=alert]")) == 1
        assert all(example.select("[role=alert]") == [] for example in framed)

    @pytest.mark.parametrize("address", [WORKING_FORM, CANNOT_RUN])
    def test_both_example_pages_answer_200_to_an_anonymous_reader(
        self, guide_responses, address
    ) -> None:
        assert guide_responses[address].status_code == 200


class TestExamplePage:
    ADDRESS = "/examples/contact/"
    VALID = {
        "name": "Ada",
        "email": "ada@example.com",
        "message": "A message of some length.",
    }

    @staticmethod
    def has_shell(response) -> bool:
        return 'aria-label="Main navigation"' in response.content.decode()

    def test_the_example_answers_with_its_form_and_without_the_shell(
        self, client, db, overview_page
    ) -> None:
        response = client.get(self.ADDRESS)

        soup = BeautifulSoup(response.content, "html.parser")
        assert response.status_code == 200
        assert soup.select_one("form:has(input[name=email])") is not None
        assert not self.has_shell(response)
        assert 'aria-label="Main navigation"' in overview_page

    def test_a_form_sent_invalid_answers_with_its_errors_and_without_the_shell(
        self, client, db
    ) -> None:
        response = client.post(self.ADDRESS, {})

        assert response.status_code == 200
        assert response.context["form"].has_error("name", code="required")
        assert not self.has_shell(response)

    def test_a_form_sent_valid_redirects_to_its_own_address(self, client, db) -> None:
        response = client.post(self.ADDRESS, self.VALID)

        assert response.status_code == 302
        assert response.url == self.ADDRESS

    def test_the_page_it_redirects_to_carries_the_message(self, client, db) -> None:
        response = client.post(self.ADDRESS, self.VALID, follow=True)

        soup = BeautifulSoup(response.content, "html.parser")
        assert [message.level_tag for message in response.context["messages"]] == [
            "success"
        ]
        assert soup.select("[role=alert]")
        assert not self.has_shell(response)


class TestInfoDialog:
    def dialog(self, client, name):
        response = client.get(reverse(f"info_{name}"))
        assert response.status_code == 200
        page = BeautifulSoup(response.content, "html.parser")
        return page.find(id="pageInfoModal")

    @pytest.mark.parametrize("name", ["whole_page", "admonitions"])
    def test_the_dialog_holds_the_extract_of_the_page(
        self, client, db, demo_guide_app, rf, name
    ) -> None:
        address = {
            "whole_page": "first-visit/finding-your-way/",
            "admonitions": "kitchen-sink/admonitions/",
        }[name]
        request = rf.get("/")
        request.user = UserFactory.build()
        extract = demo_guide_app.page_extract(address, request)

        dialog = self.dialog(client, name)

        wanted = BeautifulSoup(str(extract), "html.parser")
        assert dialog.select_one("div.daisy-sphinx-content")
        for tag, attribute in [("a", "href"), ("img", "src")]:
            assert [
                each[attribute]
                for each in dialog.select(f".daisy-sphinx-content {tag}[{attribute}]")
            ] == [each[attribute] for each in wanted.select(f"{tag}[{attribute}]")]

    def test_the_admonitions_page_shows_its_admonitions(
        self, client, db, demo_guide_app
    ) -> None:
        dialog = self.dialog(client, "admonitions")

        assert dialog.select(".daisy-sphinx-content div.admonition")

    @pytest.mark.parametrize("name", ["whole_page", "admonitions"])
    def test_the_dialog_offers_the_full_page(
        self, client, db, demo_guide_app, name
    ) -> None:
        address = {
            "whole_page": "first-visit/finding-your-way/",
            "admonitions": "kitchen-sink/admonitions/",
        }[name]

        dialog = self.dialog(client, name)

        assert dialog.find("a", href=reverse("docs:page", kwargs={"path": address}))

    @pytest.fixture
    def built_staff_guide(self, sphinx_build, monkeypatch):
        from demo.mounted import staff_guide

        monkeypatch.setattr(
            staff_guide, "build_dir", sphinx_build(BASE_DIR / "demo" / "staff_guide")
        )

    def test_the_staff_screen_has_no_dialog_for_an_anonymous_reader(
        self, client, db, built_staff_guide
    ) -> None:
        assert self.dialog(client, "staff") is None

    def test_the_staff_screen_has_no_dialog_for_a_regular_user(
        self, client, user, built_staff_guide
    ) -> None:
        client.force_login(user)

        assert self.dialog(client, "staff") is None

    def test_the_staff_screen_has_a_dialog_for_staff(
        self, client, db, built_staff_guide
    ) -> None:
        client.force_login(UserFactory(is_staff=True))

        assert self.dialog(client, "staff").select_one("div.daisy-sphinx-content")

    def test_the_moved_screen_renders_without_a_dialog(
        self, client, db, demo_guide_app
    ) -> None:
        assert self.dialog(client, "moved") is None

    def test_the_section_screen_holds_its_section_and_nothing_around_it(
        self, client, db, demo_guide_app
    ) -> None:
        dialog = self.dialog(client, "section")

        assert dialog.select_one(".daisy-sphinx-content")
        assert not dialog.find(id="the-sidebar")
        assert not dialog.find(id="on-this-page")
        assert not dialog.select(".daisy-sphinx-content h2")

    def test_the_section_screen_offers_the_page_at_that_section(
        self, client, db, demo_guide_app
    ) -> None:
        dialog = self.dialog(client, "section")

        buttons = [
            link
            for link in dialog.find_all("a", href=True)
            if not link.find_parent(class_="daisy-sphinx-content")
        ]
        assert [link["href"] for link in buttons] == [
            "/docs/first-visit/finding-your-way/#searching-the-guide"
        ]


User = get_user_model()
FLAGS = {
    "regular.user@example.com": (False, False),
    "staff.user@example.com": (True, False),
    "super.user@example.com": (True, True),
}


def accounts() -> dict[str, tuple[bool, bool]]:
    return {
        each.get_username(): (each.is_staff, each.is_superuser)
        for each in User.objects.all()
    }


@pytest.fixture
def debug(settings) -> None:
    settings.DEBUG = True


class TestSeedDemo:
    def test_it_creates_the_three_accounts(self, db, debug) -> None:
        call_command("seed_demo", verbosity=0)

        assert accounts() == FLAGS

    def test_each_account_signs_in_with_the_password(self, db, debug, client) -> None:
        call_command("seed_demo", verbosity=0)

        assert all(
            client.login(username=email, password=PASSWORD) for email, _ in ACCOUNTS
        )

    def test_a_second_run_restores_what_was_changed(self, db, debug) -> None:
        call_command("seed_demo", verbosity=0)
        changed = User.objects.get(username="staff.user@example.com")
        changed.is_staff = False
        changed.is_superuser = True
        changed.set_password("another")
        changed.save()

        call_command("seed_demo", verbosity=0)

        assert accounts() == FLAGS
        assert User.objects.get(username="staff.user@example.com").check_password(
            PASSWORD
        )

    def test_it_refuses_without_debug(self, db, settings) -> None:
        settings.DEBUG = False

        with pytest.raises(CommandError, match="DEBUG"):
            call_command("seed_demo", verbosity=0)

        assert User.objects.count() == 0


class TestTheSiteName:
    def test_migrating_names_the_site(self, db, settings) -> None:
        assert Site.objects.get(pk=settings.SITE_ID).name == "django-mvp-sphinx"

    def test_the_hook_renames_a_site_that_has_another_name(self, db, settings) -> None:
        Site.objects.filter(pk=settings.SITE_ID).update(name="example.com")

        name_the_site(sender=None)

        assert Site.objects.get(pk=settings.SITE_ID).name == "django-mvp-sphinx"

    def test_a_pages_title_carries_the_name(self, client, db) -> None:
        response = client.get(reverse("overview"))

        assert "django-mvp-sphinx" in response.content.decode().split("</title>")[0]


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


class TestSitemap:
    def listed(self, client) -> list[str]:
        response = client.get("/sitemap.xml")
        assert response.status_code == 200
        root = ElementTree.fromstring(response.content)  # noqa: S314 - our own response
        locs = root.iterfind(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}url"
            "/{http://www.sitemaps.org/schemas/sitemap/0.9}loc"
        )
        return [urlsplit(loc.text).path for loc in locs]

    def test_the_user_guides_pages_are_listed_and_answered(
        self, client, db, demo_guide_app
    ) -> None:
        paths = self.listed(client)

        assert "/docs/" in paths
        assert len(paths) > 1
        assert {p for p in paths if client.get(p).status_code != 200} == set()

    def test_the_staff_guides_pages_are_not_listed_to_an_anonymous_reader(
        self, client, db, demo_guide_app, staff_guide_app
    ) -> None:
        client.force_login(UserFactory(is_staff=True))
        assert client.get(STAFF_GUIDE).status_code == 200
        client.logout()

        paths = self.listed(client)

        assert [p for p in paths if p.startswith(STAFF_GUIDE)] == []
        assert [p for p in paths if p.startswith("/docs/")] != []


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
