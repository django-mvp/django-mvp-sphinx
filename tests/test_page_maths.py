"""How a docs page holds maths: regions, images and the library's source."""

import os
import stat
import sys

import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import AnonymousUser
from django.templatetags.static import static
from sphinx.cmd.build import build_main

from mvp_sphinx.views import PageView
from tests.conftest import SPHINX_SOURCES
from tests.templating import project_templates

LIBRARY_HOST = "cdn.jsdelivr.net"
# Stand-ins for the two programs imgmath runs, which a host may not have: the
# first leaves the file the second reads, the second leaves a picture and says
# how far its baseline sits below the formula.
LATEX = "from pathlib import Path\nPath('math.dvi').write_bytes(b'dvi')\n"
DVIPNG = (
    "import sys\nfrom pathlib import Path\n"
    "Path(sys.argv[sys.argv.index('-o') + 1]).write_bytes(bytes(64))\n"
    "print('depth=3')\n"
)


def soup_of(response) -> BeautifulSoup:
    return BeautifulSoup(response.content, "html.parser")


def script_sources(soup) -> list[str]:
    return [tag["src"] for tag in soup.find_all("script", src=True)]


@pytest.fixture(scope="module")
def image_maths_build(tmp_path_factory):
    tools = tmp_path_factory.mktemp("imgmath-tools")
    for name, source in (("latex", LATEX), ("dvipng", DVIPNG)):
        (tools / name).write_text(f"#!{sys.executable}\n{source}")
        os.chmod(tools / name, stat.S_IRWXU)
    out = tmp_path_factory.mktemp("image-maths-build")
    status = build_main(
        [
            "-b",
            "json",
            "-D",
            "html_theme=daisyui",
            "-D",
            "extensions=mvp_sphinx.navigation,sphinx.ext.imgmath",
            "-D",
            "html_math_renderer=imgmath",
            "-D",
            "imgmath_image_format=png",
            "-D",
            f"imgmath_latex={tools / 'latex'}",
            "-D",
            f"imgmath_dvipng={tools / 'dvipng'}",
            "-q",
            str(SPHINX_SOURCES / "reference"),
            str(out),
        ]
    )
    assert status == 0
    return out


@pytest.fixture
def image_maths_app(image_maths_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", image_maths_build)
    return docs


class TestEquationRegions:
    @pytest.fixture
    def equations(self, client, db, reference_app) -> list:
        page = soup_of(client.get("/docs/maths/"))
        # A displayed equation's block holds a second, inner one for the notation.
        return [
            each
            for each in page.select("article div.math")
            if each.find_parent("div", role="region") is None
        ]

    def test_every_displayed_equation_holds_one_region(self, equations) -> None:
        assert len(equations) == 3
        for equation in equations:
            [region] = equation.select("div.daisy-sphinx-scroll")
            assert region["role"] == "region"
            assert region["tabindex"] == "0"

    def test_a_region_is_named_equation_and_its_number_when_it_has_one(
        self, equations
    ) -> None:
        names = {}
        for equation in equations:
            region = equation.select_one("div.daisy-sphinx-scroll")
            eqno = equation.select_one("span.eqno")
            number = eqno.contents[0].strip() if eqno else ""
            names[number] = region["aria-label"]

        assert names == {"": "Equation", "(1)": "Equation (1)", "(2)": "Equation (2)"}

    def test_a_number_sits_outside_the_region_it_names(self, equations) -> None:
        numbered = [each for each in equations if each.select_one("span.eqno")]

        assert len(numbered) == 2
        for equation in numbered:
            assert equation.select_one("div.daisy-sphinx-scroll span.eqno") is None


class TestMathsAsImages:
    def test_the_build_writes_pictures_in_place_of_notation(
        self, client, db, image_maths_app
    ) -> None:
        article = soup_of(client.get("/docs/maths/")).select_one("article")

        assert article.select("img.math[src]")
        assert not article.select("span.math")

    def test_the_page_still_loads_the_settings_then_the_library(
        self, client, db, image_maths_app
    ) -> None:
        sources = script_sources(soup_of(client.get("/docs/maths/")))

        settings = sources.index(static("mvp_sphinx/maths.js"))
        library = next(i for i, src in enumerate(sources) if LIBRARY_HOST in src)
        assert settings < library

    def test_a_page_without_maths_loads_neither(
        self, client, db, image_maths_app
    ) -> None:
        sources = script_sources(soup_of(client.get("/docs/plain/")))

        assert static("mvp_sphinx/maths.js") not in sources
        assert not [src for src in sources if LIBRARY_HOST in src]


class TestTheLibraryFromTheProjectsFiles:
    LOCAL = "/static/vendor/mathjax/tex-mml-chtml.js"
    SOURCE = (
        '{% extends "mvp_sphinx/page.html" %}{% load static %}'
        "{% block extra_js %}"
        '<script src="{% static "mvp_sphinx/maths.js" %}"></script>'
        f'<script defer src="{LOCAL}"></script>'
        "{% endblock extra_js %}"
    )

    def test_an_override_of_extra_js_loads_no_script_from_the_cdn(
        self, db, rf, reference_app, tmp_path
    ) -> None:
        class Override(PageView):
            template_name = "project/page.html"

        request = rf.get("/docs/maths/")
        request.user = AnonymousUser()
        with project_templates(tmp_path, {"project/page.html": self.SOURCE}):
            response = Override.as_view(app=reference_app)(request, path="maths/")
            response.render()

        sources = script_sources(soup_of(response))
        assert response.context_data["has_maths"] is True
        assert self.LOCAL in sources
        assert not [src for src in sources if LIBRARY_HOST in src]
