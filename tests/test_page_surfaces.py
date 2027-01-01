"""The surfaces the package sets for a page keep the text readable on them."""

import re
from pathlib import Path

import pytest
from contrast import contrast_ratio

import mvp_sphinx

STYLESHEET = (
    Path(mvp_sphinx.__file__).parent / "static" / "mvp_sphinx" / "page.css"
).read_text()
TEXT = "var(--color-base-content)"
SURFACES = ["--daisy-sphinx-page-bg", "--daisy-sphinx-surface"]


def declared(name: str) -> str:
    """Return the value page.css gives a custom property."""
    found = re.search(rf"{re.escape(name)}:\s*([^;]+);", STYLESHEET)
    assert found, f"page.css does not set {name}"
    return found[1].strip()


class TestPageSurfaceContrast:
    @pytest.mark.parametrize("theme", ["light", "dark"])
    @pytest.mark.parametrize("surface", SURFACES)
    def test_the_text_reads_on_each_surface_at_4_5_to_1(self, theme, surface) -> None:
        assert contrast_ratio(TEXT, declared(surface), theme) >= 4.5
