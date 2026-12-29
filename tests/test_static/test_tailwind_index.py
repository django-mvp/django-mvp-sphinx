"""The Tailwind source file a project's own build imports holds no rules of its own."""

import re
from pathlib import Path

import pytest

import mvp_sphinx

PACKAGE = Path(mvp_sphinx.__file__).parent
INDEX = PACKAGE / "tailwind" / "index.css"


@pytest.fixture(scope="module")
def statements() -> list[str]:
    text = re.sub(r"/\*.*?\*/", "", INDEX.read_text(encoding="utf-8"), flags=re.DOTALL)
    return [each.strip() for each in text.split(";") if each.strip()]


class TestTheTailwindSourceFile:
    def test_it_only_names_a_source_to_scan(self, statements) -> None:
        assert statements
        assert all(each.startswith("@source ") for each in statements)

    def test_it_defines_no_rule_theme_or_plugin(self) -> None:
        text = INDEX.read_text(encoding="utf-8")

        assert "{" not in text
        assert "@plugin" not in text
        assert "@import" not in text

    def test_the_source_it_names_is_the_installed_package(self, statements) -> None:
        (source,) = statements
        named = re.fullmatch(r'@source "(.+)"', source).group(1)

        assert (INDEX.parent / named).resolve() == PACKAGE
