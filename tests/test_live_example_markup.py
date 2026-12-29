"""The live example's frame, its stylesheet's rules and the page it frames."""

import os
import re
import shutil
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from django.contrib.messages.storage.base import Message
from django.template import engines
from django.test import RequestFactory
from sphinx.cmd.build import build_main

from mvp_sphinx.docs_build import DocsBuild
from tests.conftest import SPHINX_SOURCES

STYLESHEET = (
    Path(__file__).parents[1] / "mvp_sphinx" / "static" / "mvp_sphinx" / "example.css"
).read_text()


def rule(selector: str) -> str:
    found = re.search(rf"^{re.escape(selector)}\s*{{([^}}]*)}}", STYLESHEET, re.M)
    assert found, f"no rule for {selector}"
    return found[1]


class TestTheFrameHoldsItsPlace:
    @pytest.fixture
    def frame(self, client, db, examples_app):
        page = BeautifulSoup(client.get("/docs/single/").content, "html.parser")
        return page.select_one("div.mvp-sphinx-example-holder iframe")

    def test_the_frame_sits_in_a_skeleton_holder(self, frame) -> None:
        assert "skeleton" in frame.parent["class"]

    def test_the_frame_loads_lazily(self, frame) -> None:
        assert frame["loading"] == "lazy"

    def test_the_frame_is_not_sandboxed(self, frame) -> None:
        assert not frame.has_attr("sandbox")

    def test_the_holder_and_the_frame_keep_a_height_while_loading(self) -> None:
        assert "min-height: 28rem" in rule(".mvp-sphinx-example-holder")
        assert "min-height: 28rem" in rule(".mvp-sphinx-example-frame")


class TestSideBySideFollowsTheExamplesOwnWidth:
    def test_the_example_is_a_container(self) -> None:
        assert "container-type: inline-size" in rule(".mvp-sphinx-example")

    def test_two_columns_are_set_inside_a_container_query_only(self) -> None:
        columns = [
            at
            for at in re.finditer(r"@(container|media)([^{]*){", STYLESHEET)
            if "[data-layout=" in STYLESHEET[at.end() :].split("\n}\n")[0]
        ]

        assert [(each[1], each[2].strip()) for each in columns] == [
            ("container", "(min-width: 64rem)")
        ]

    def test_only_the_side_by_side_layout_gets_two_columns(self) -> None:
        inside = STYLESHEET.split("@container (min-width: 64rem) {")[1]

        assert re.findall(r"^\s*(\[data-layout=[^\]]+\])", inside, re.M) == [
            '[data-layout="side-by-side"]',
            '[data-layout="side-by-side"]',
        ]
        assert "repeat(2" in inside

    def test_a_source_pane_is_capped(self) -> None:
        assert "max-height: 26rem" in rule(".mvp-sphinx-example-code")


class TestAnIncrementalBuild:
    def build(self, source: Path, out: Path) -> None:
        assert (
            build_main(
                ["-b", "json", "-D", "html_theme=daisyui", "-q", str(source), str(out)]
            )
            == 0
        )

    def test_a_changed_source_file_is_found_by_the_next_build(self, tmp_path) -> None:
        source = shutil.copytree(SPHINX_SOURCES / "examples", tmp_path / "source")
        out = tmp_path / "out"
        self.build(source, out)
        file = source / "sources" / "contact.py"
        file.write_text(file.read_text() + "\n# a line added after the first build\n")
        os.utime(file, (file.stat().st_atime + 10, file.stat().st_mtime + 10))

        self.build(source, out)

        body = DocsBuild(out).page("single/")["body"]
        assert "a line added after the first build" in body


class TestThePageAnExampleFrames:
    def test_the_base_for_a_framed_page_draws_content_and_messages_without_the_shell(
        self, db
    ) -> None:
        template = engines["django"].from_string(
            '{% extends "mvp_sphinx/example.html" %}'
            '{% block content %}<p id="marker">framed</p>{% endblock %}'
        )
        request = RequestFactory().get("/")
        request.user = None

        page = BeautifulSoup(
            template.render(
                {"messages": [Message(25, "Saved")], "request": request}, request
            ),
            "html.parser",
        )

        assert page.select_one("main #marker")
        assert "Saved" in page.select_one("main").text
        assert page.find(attrs={"aria-label": "Main navigation"}) is None

    def test_a_page_of_the_site_can_be_framed_with_its_shell(
        self, client, db, sphinx_json_build, monkeypatch
    ) -> None:
        from demo.mounted import docs

        monkeypatch.setattr(docs, "build_dir", sphinx_json_build("shell-example"))

        page = BeautifulSoup(client.get("/docs/").content, "html.parser")
        framed = client.get(page.select_one("iframe")["src"])

        assert framed.status_code == 200
        assert 'aria-label="Main navigation"' in framed.content.decode()
