"""The README promises what the package ships: absolute links, and real names."""

import importlib
import re
from pathlib import Path

import pytest
from django.contrib.staticfiles import finders
from django.template.loader import get_template

import mvp_sphinx

PACKAGE = Path(mvp_sphinx.__file__).parent
README = (PACKAGE.parent / "README.md").read_text()
SECTION = README.split("\n## Public surface\n")[1].split("\n## ")[0]

FENCE = re.compile(r"^```.*?^```", re.DOTALL | re.MULTILINE)
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)")
REFERENCE_DEFINITION = re.compile(r"^\[[^\]]+\]:\s*(\S+)", re.MULTILINE)
CODE = re.compile(r"`([^`\n]+)`")


def listed_names() -> list[str]:
    """Every name under "Public surface" that starts with the package's own."""
    names = {
        re.split(r"[(\s]", each)[0]
        for each in CODE.findall(SECTION)
        if re.match(r"mvp_sphinx[./]", each)
    }
    return sorted(names)


def block_names() -> set[str]:
    templates = PACKAGE.glob("templates/**/*.html")
    return {
        name
        for template in templates
        for name in re.findall(r"{% block (\S+) %}", template.read_text())
    }


def resolves_as_a_python_name(name: str) -> bool:
    parts = name.split(".")
    for end in range(len(parts), 0, -1):
        try:
            found = importlib.import_module(".".join(parts[:end]))
        except ImportError:
            continue
        for attribute in parts[end:]:
            if not hasattr(found, attribute):
                return False
            found = getattr(found, attribute)
        return True
    return False


def is_listed_and_present(name: str) -> bool:
    if name.endswith(".html"):
        return bool(get_template(name))
    if "/" in name:
        return (
            bool(finders.find(name))
            or (PACKAGE / name.removeprefix("mvp_sphinx/")).exists()
        )
    component = (
        PACKAGE
        / "templates"
        / "cotton"
        / "mvp_sphinx"
        / f"{name.split('.', 1)[1]}.html"
    )
    return (
        resolves_as_a_python_name(name)
        or component.is_file()
        or name in block_names()
        or f'id="{name}"' in (PACKAGE / "checks.py").read_text()
    )


class TestLinks:
    def test_every_link_and_image_is_absolute(self) -> None:
        prose = CODE.sub("", FENCE.sub("", README))
        targets = LINK.findall(prose) + REFERENCE_DEFINITION.findall(prose)

        assert targets
        assert [each for each in targets if not each.startswith("https://")] == []


class TestPublicSurface:
    def test_the_section_lists_names(self) -> None:
        assert len(listed_names()) > 20

    @pytest.mark.parametrize("name", listed_names())
    def test_every_name_listed_is_in_the_package(self, name) -> None:
        assert is_listed_and_present(name)
