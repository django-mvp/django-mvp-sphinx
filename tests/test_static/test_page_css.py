"""The page stylesheet's contracts: the width property and the contents list rules."""

import re
from pathlib import Path

import pytest

import mvp_sphinx

STYLESHEET = Path(mvp_sphinx.__file__).parent / "static" / "mvp_sphinx" / "page.css"
PROPERTY = "--daisy-sphinx-max-width"
SIZE = re.compile(
    r"calc\(var\(" + PROPERTY + r", (?P<default>[^)]+)\) \+ (?P<extra>[^)]+)\)"
)


@pytest.fixture(scope="module")
def css() -> str:
    text = STYLESHEET.read_text(encoding="utf-8")
    return re.sub(r"/\*.*?\*/", "", text, flags=re.DOTALL)


def declarations(css: str, selector: str) -> list[str]:
    """Return the body of every rule whose selector list holds ``selector``."""
    bodies = []
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", css):
        selectors = [part.strip() for part in match.group(1).split(",")]
        if selector in selectors:
            bodies.append(match.group(2))
    return bodies


def widths(css: str) -> dict[str, tuple[str, str]]:
    """Return each width rule's default and extra, keyed by where it applies."""
    found = {}
    for selector, key in [
        (".mvp-sphinx-page", "with a column"),
        (".mvp-sphinx-page:not(:has(#mvp-sphinx-on-this-page))", "without"),
    ]:
        bodies = [each for each in declarations(css, selector) if "max-width" in each]
        match = SIZE.search(bodies[0]) if bodies else None
        assert match, f"no width from {PROPERTY} for {selector}"
        found[key] = (match["default"], match["extra"])
    narrow = re.search(
        r"@media \(width < 80rem\) \{\s*\.mvp-sphinx-page \{([^}]*)\}", css
    )
    assert narrow, "no width for a narrow window"
    match = SIZE.search(narrow.group(1))
    assert match
    found["narrow"] = (match["default"], match["extra"])
    return found


class TestTheTextWidth:
    def test_every_width_reads_the_hosts_property(self, css) -> None:
        assert set(widths(css)) == {"with a column", "without", "narrow"}

    def test_the_default_width_is_46rem_everywhere(self, css) -> None:
        assert {default for default, _ in widths(css).values()} == {"46rem"}

    def test_the_column_adds_18_5rem(self, css) -> None:
        assert widths(css)["with a column"][1] == "18.5rem"

    @pytest.mark.parametrize("case", ["without", "narrow"])
    def test_no_column_adds_only_the_gutters(self, css, case) -> None:
        assert widths(css)[case][1] == "2rem"


class TestAContentsListInAPage:
    def test_a_list_after_a_closed_toggle_is_hidden(self, css) -> None:
        selector = (
            '.toctree-wrapper .daisy-nav-toggle[aria-expanded="false"] + '
            ".daisy-nav-list"
        )

        assert any("display: none" in body for body in declarations(css, selector))

    def test_an_open_toggle_hides_nothing(self, css) -> None:
        assert not declarations(
            css,
            '.toctree-wrapper .daisy-nav-toggle[aria-expanded="true"] + '
            ".daisy-nav-list",
        )

    def test_the_toggle_stops_turning_under_reduced_motion(self, css) -> None:
        block = re.search(
            r"@media \(prefers-reduced-motion: reduce\) \{(.*?)\n\}", css, re.DOTALL
        )

        assert block
        bodies = declarations(block.group(1), ".toctree-wrapper .daisy-nav-toggle svg")
        assert any("transition: none" in body for body in bodies)
