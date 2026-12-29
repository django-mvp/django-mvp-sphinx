"""search.js: Ctrl+K, or Cmd+K on a Mac, opens the search from anywhere on a page."""

import pytest
from playwright.sync_api import expect

MAC = "Object.defineProperty(navigator, 'platform', {get: () => 'MacIntel'})"
DIALOG = "dialog#mvp-sphinx-search"


@pytest.fixture
def docs_page(page, served, contents_app, without_site_search):
    return page


class TestTheSearchShortcut:
    def test_control_k_opens_the_search(self, docs_page, served) -> None:
        docs_page.goto(served("/docs/"))

        docs_page.keyboard.press("Control+k")

        expect(docs_page.locator(DIALOG)).to_be_visible()

    def test_a_key_pressed_alone_opens_nothing(self, docs_page, served) -> None:
        docs_page.goto(served("/docs/"))

        docs_page.keyboard.press("k")

        expect(docs_page.locator(DIALOG)).to_be_hidden()

    def test_the_shortcut_is_not_passed_on_to_the_page(self, docs_page, served) -> None:
        docs_page.goto(served("/docs/"))
        docs_page.evaluate(
            "window.defaultPrevented = null;"
            "document.addEventListener('keydown', event => {"
            "  window.defaultPrevented = event.defaultPrevented; });"
        )

        docs_page.keyboard.press("Control+k")

        assert docs_page.evaluate("window.defaultPrevented") is True

    def test_other_platforms_keep_the_key_the_page_gave(
        self, docs_page, served
    ) -> None:
        docs_page.goto(served("/docs/"))

        key = docs_page.locator("[data-mvp-sphinx-modifier]").first
        assert key.text_content() != "⌘"

    def test_command_k_does_nothing_off_a_mac(self, docs_page, served) -> None:
        docs_page.goto(served("/docs/"))

        docs_page.keyboard.press("Meta+k")

        expect(docs_page.locator(DIALOG)).to_be_hidden()


class TestTheShortcutOnAMac:
    def test_the_modifier_reads_command(self, docs_page, served) -> None:
        docs_page.add_init_script(MAC)

        docs_page.goto(served("/docs/"))

        expect(docs_page.locator("[data-mvp-sphinx-modifier]").first).to_have_text("⌘")

    def test_command_k_opens_the_search(self, docs_page, served) -> None:
        docs_page.add_init_script(MAC)
        docs_page.goto(served("/docs/"))

        docs_page.keyboard.press("Meta+k")

        expect(docs_page.locator(DIALOG)).to_be_visible()

    def test_control_k_does_not(self, docs_page, served) -> None:
        docs_page.add_init_script(MAC)
        docs_page.goto(served("/docs/"))

        docs_page.keyboard.press("Control+k")

        expect(docs_page.locator(DIALOG)).to_be_hidden()
