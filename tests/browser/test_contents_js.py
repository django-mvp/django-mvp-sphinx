"""contents.js: a sidebar entry opens in place, and the page read sits mid-sidebar."""

from playwright.sync_api import expect

BRANCHES = "**/docs/contents/**"

# The box the sidebar scrolls in is the nearest scrolling ancestor of the entry.
IS_CENTRED = """() => {
  const current = document.querySelector(".mvp-sphinx-entry > [aria-current=page]");
  let box = current.parentElement;
  while (box && box !== document.body) {
    const overflow = getComputedStyle(box).overflowY;
    if ((overflow === "auto" || overflow === "scroll")
        && box.scrollHeight > box.clientHeight) break;
    box = box.parentElement;
  }
  if (!box || box === document.body) return false;
  const link = current.getBoundingClientRect();
  const area = box.getBoundingClientRect();
  const offset = link.top + link.height / 2 - (area.top + area.height / 2);
  return box.scrollTop > 0 && Math.abs(offset) < area.height / 4;
}"""

SCROLL_SIDEBAR_TO_TOP = """() => {
  const current = document.querySelector(".mvp-sphinx-entry > [aria-current=page]");
  let box = current.parentElement;
  while (box && getComputedStyle(box).overflowY !== "auto") box = box.parentElement;
  box.scrollTop = 0;
}"""


def entry_toggle(page):
    return page.locator("[data-mvp-sphinx-branch]").first


def entry_list(page):
    return entry_toggle(page).locator("xpath=following-sibling::*[1]")


class TestOpeningAClosedEntry:
    def test_a_click_fetches_the_pages_and_opens_the_entry(
        self, page, served, contents_app
    ) -> None:
        page.goto(served("/docs/"))
        toggle = entry_toggle(page)
        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(entry_list(page).locator("a")).to_have_count(0)

        toggle.click()

        expect(toggle).to_have_attribute("aria-expanded", "true")
        expect(entry_list(page).locator("a")).to_have_attribute(
            "href", "/docs/chain/two/"
        )
        expect(toggle).not_to_have_attribute("aria-busy", "true")

    def test_a_second_click_hides_the_list_without_fetching_again(
        self, page, served, contents_app
    ) -> None:
        fetched = []
        page.on(
            "request",
            lambda request: (
                fetched.append(request.url) if "/contents/" in request.url else None
            ),
        )
        page.goto(served("/docs/"))
        toggle = entry_toggle(page)
        toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "true")

        toggle.click()

        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(entry_list(page)).to_be_hidden()
        assert len(fetched) == 1

    def test_opening_it_again_shows_the_list_it_already_has(
        self, page, served, contents_app
    ) -> None:
        fetched = []
        page.on(
            "request",
            lambda request: (
                fetched.append(request.url) if "/contents/" in request.url else None
            ),
        )
        page.goto(served("/docs/"))
        toggle = entry_toggle(page)
        toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "true")
        toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "false")

        toggle.click()

        expect(toggle).to_have_attribute("aria-expanded", "true")
        expect(entry_list(page).locator("a")).to_have_count(1)
        assert len(fetched) == 1

    def test_an_answer_that_is_not_ok_leaves_the_entry_closed(
        self, page, served, contents_app
    ) -> None:
        answered = []

        def refuse(route):
            answered.append(route.request.url)
            route.fulfill(status=500, body="")

        page.route(BRANCHES, refuse)
        page.goto(served("/docs/"))
        toggle = entry_toggle(page)

        toggle.click()

        expect(toggle).not_to_have_attribute("aria-busy", "true")
        assert len(answered) == 1
        expect(toggle).to_have_attribute("aria-expanded", "false")
        expect(entry_list(page).locator("a")).to_have_count(0)


class TestScrollingThePageReadIntoTheMiddle:
    def test_a_page_deep_in_the_contents_is_centred_when_it_loads(
        self, page, served, long_contents_app, without_site_search
    ) -> None:
        page.set_viewport_size({"width": 1280, "height": 600})

        page.goto(served("/docs/page-30/"))

        page.wait_for_function(IS_CENTRED)

    def test_it_is_centred_again_after_htmx_settles(
        self, page, served, long_contents_app, without_site_search
    ) -> None:
        page.set_viewport_size({"width": 1280, "height": 600})
        page.goto(served("/docs/page-30/"))
        page.wait_for_function(IS_CENTRED)
        page.evaluate(SCROLL_SIDEBAR_TO_TOP)
        assert not page.evaluate(IS_CENTRED)

        page.evaluate("document.dispatchEvent(new Event('htmx:afterSettle'))")

        page.wait_for_function(IS_CENTRED)

    def test_it_stays_centred_when_the_sidebar_opens_on_a_phone(
        self, page, served, long_contents_app, without_site_search
    ) -> None:
        page.set_viewport_size({"width": 390, "height": 700})
        page.goto(served("/docs/page-30/"))

        page.get_by_role("button", name="Open sidebar").click()

        page.wait_for_function(IS_CENTRED)
