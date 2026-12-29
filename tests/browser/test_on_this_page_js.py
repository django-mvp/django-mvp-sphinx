"""on_this_page.js: the heading being read is marked, in the column and the panel."""

import pytest
from playwright.sync_api import expect

LISTS = ['[data-mvp-sphinx-toc="column"]', '[data-mvp-sphinx-toc="panel"]']


def anchor(page, title: str) -> str:
    """Return the id of the heading with this text, from its link in the column."""
    link = page.locator(LISTS[0]).get_by_role("link", name=title, exact=True)
    return link.get_attribute("href").removeprefix("#")


def marked(page, scope: str):
    return page.locator(f'{scope} a[aria-current="location"]')


def scroll_to(page, title: str) -> None:
    page.evaluate(
        "id => document.getElementById(id).scrollIntoView()", anchor(page, title)
    )


class TestMarkingTheHeadingBeingRead:
    @pytest.mark.parametrize("scope", LISTS)
    def test_the_heading_above_the_reading_line_is_marked(
        self, page, served, tall_page_app, scope
    ) -> None:
        page.goto(served("/docs/"))

        scroll_to(page, "Section 3")

        expect(marked(page, scope)).to_have_attribute(
            "href", "#" + anchor(page, "Section 3")
        )
        expect(marked(page, scope)).to_have_count(1)

    def test_the_heading_marked_follows_the_reader_down(
        self, page, served, tall_page_app
    ) -> None:
        page.goto(served("/docs/"))
        scroll_to(page, "Section 1")
        expect(marked(page, LISTS[0])).to_have_attribute(
            "href", "#" + anchor(page, "Section 1")
        )

        scroll_to(page, "Section 4")

        expect(marked(page, LISTS[0])).to_have_attribute(
            "href", "#" + anchor(page, "Section 4")
        )
        expect(marked(page, LISTS[0])).to_have_count(1)

    def test_every_list_item_around_the_heading_is_on_the_path(
        self, page, served, tall_page_app
    ) -> None:
        page.goto(served("/docs/"))

        scroll_to(page, "Subsection 2.1")

        on_path = page.locator(f"{LISTS[0]} li.mvp-sphinx-toc-on-path")
        expect(on_path).to_have_count(2)
        expect(on_path.first.locator("a").first).to_have_attribute(
            "href", "#" + anchor(page, "Section 2")
        )
        expect(
            page.locator(f"{LISTS[0]} li:not(.mvp-sphinx-toc-on-path)")
        ).not_to_have_count(0)

    def test_the_last_heading_is_marked_at_the_foot_of_the_page(
        self, page, served, tall_page_app
    ) -> None:
        page.goto(served("/docs/"))

        page.evaluate("window.scrollTo(0, document.documentElement.scrollHeight)")

        expect(marked(page, LISTS[0])).to_have_attribute(
            "href", "#" + anchor(page, "Last section")
        )

    def test_a_page_opened_at_a_heading_marks_it_on_load(
        self, page, served, tall_page_app
    ) -> None:
        page.goto(served("/docs/"))
        target = anchor(page, "Section 3")

        page.goto(served(f"/docs/#{target}"))

        expect(marked(page, LISTS[0])).to_have_attribute("href", f"#{target}")

    def test_the_mark_is_drawn_again_after_htmx_settles(
        self, page, served, tall_page_app
    ) -> None:
        page.goto(served("/docs/"))
        scroll_to(page, "Section 3")
        expect(marked(page, LISTS[0])).to_have_count(1)
        page.evaluate(
            "document.querySelectorAll('[data-mvp-sphinx-toc] a')"
            ".forEach(link => link.removeAttribute('aria-current'))"
        )
        expect(marked(page, LISTS[0])).to_have_count(0)

        page.evaluate("document.dispatchEvent(new Event('htmx:afterSettle'))")

        expect(marked(page, LISTS[0])).to_have_attribute(
            "href", "#" + anchor(page, "Section 3")
        )

    def test_the_mark_is_drawn_again_when_the_window_is_resized(
        self, page, served, tall_page_app
    ) -> None:
        page.goto(served("/docs/"))
        target = anchor(page, "Section 3")
        scroll_to(page, "Section 3")
        expect(marked(page, LISTS[0])).to_have_count(1)
        page.evaluate(
            "document.querySelectorAll('[data-mvp-sphinx-toc] a')"
            ".forEach(link => link.removeAttribute('aria-current'))"
        )

        page.set_viewport_size({"width": 1100, "height": 700})

        expect(marked(page, LISTS[0])).to_have_attribute("href", f"#{target}")


class TestFollowingAHeadingFromThePanel:
    def test_the_panel_closes(self, page, served, tall_page_app) -> None:
        page.set_viewport_size({"width": 800, "height": 700})
        page.goto(served("/docs/"))
        panel = page.locator("details.mvp-sphinx-toc-panel")
        panel.locator("summary").click()
        expect(panel).to_have_attribute("open", "")

        panel.locator("a").first.click()

        expect(panel).not_to_have_attribute("open", "")
