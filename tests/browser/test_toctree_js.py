"""toctree.js: a contents list written into a page opens and closes."""

from playwright.sync_api import expect

TOGGLE = ".toctree-wrapper .daisy-nav-toggle"


class TestOpeningAndClosingAContentsList:
    def test_a_click_flips_the_toggle(self, page, served, contents_app) -> None:
        page.goto(served("/docs/"))
        toggle = page.locator(TOGGLE).first
        expect(toggle).to_have_attribute("aria-expanded", "true")

        toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "false")

        toggle.click()
        expect(toggle).to_have_attribute("aria-expanded", "true")

    def test_a_closed_toggle_hides_the_list_after_it(
        self, page, served, contents_app
    ) -> None:
        page.goto(served("/docs/"))
        toggle = page.locator(TOGGLE).first
        pages = toggle.locator(
            "xpath=following-sibling::*[contains(@class, 'daisy-nav-list')]"
        )
        expect(pages).to_be_visible()

        toggle.click()

        expect(pages).to_be_hidden()

    def test_a_click_elsewhere_changes_no_toggle(
        self, page, served, contents_app
    ) -> None:
        page.goto(served("/docs/"))
        toggle = page.locator(TOGGLE).first

        page.locator(".toctree-wrapper .daisy-nav-link").first.evaluate(
            "link => link.addEventListener('click', event => event.preventDefault())"
        )
        page.locator(".toctree-wrapper .daisy-nav-link").first.click()

        expect(toggle).to_have_attribute("aria-expanded", "true")


class TestUnderReducedMotion:
    ARROW = f"{TOGGLE} svg"

    @staticmethod
    def transition(page) -> str:
        return page.locator(TestUnderReducedMotion.ARROW).first.evaluate(
            "arrow => getComputedStyle(arrow).transitionProperty"
        )

    def test_the_toggle_turns_without_a_transition_unless_motion_is_reduced(
        self, page, served, contents_app
    ) -> None:
        page.goto(served("/docs/"))
        assert self.transition(page) != "none"

        page.emulate_media(reduced_motion="reduce")

        assert self.transition(page) == "none"
