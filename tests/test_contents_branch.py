"""Fetched branches, hidden pages and the lock that keeps the contents whole."""

import json
import shutil
import threading

import pytest
from bs4 import BeautifulSoup
from django.test import override_settings

from mvp_sphinx.docs_build import DocsBuild

ENTRY_OVERRIDE = """{% extends "mvp_sphinx/contents/entry.html" %}
{% block mvp_sphinx.entry_end %}<b data-marker="drawn"></b>{% endblock %}
"""


@pytest.fixture(scope="session")
def all_hidden_build(sphinx_json_build):
    return sphinx_json_build("all-hidden")


@pytest.fixture
def all_hidden_app(all_hidden_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", all_hidden_build)
    return docs


def addresses(menu, rf, address="/docs/") -> list[str]:
    """Return the address of every link the processed menu draws, in order."""
    found = []
    pending = list(menu.process(rf.get(address)).visible_children)
    while pending:
        item = pending.pop(0)
        found += [item.url] if item.url else []
        pending = [*getattr(item, "pages", item.visible_children), *pending]
    return found


class TestTheEntryEndBlockInAFetchedBranch:
    def test_every_fetched_entry_carries_the_projects_block(
        self, client, db, contents_app, tmp_path
    ) -> None:
        override = tmp_path / "mvp_sphinx" / "contents"
        override.mkdir(parents=True)
        (override / "entry.html").write_text(ENTRY_OVERRIDE)
        from django.conf import settings

        templates = [{**settings.TEMPLATES[0], "DIRS": [tmp_path]}]

        with override_settings(TEMPLATES=templates):
            response = client.get("/docs/contents/", {"entry": "chain/one/"})

        soup = BeautifulSoup(response.content, "html.parser")
        links = soup.select("li.mvp-sphinx-entry > a")
        assert [link["href"] for link in links] == ["/docs/chain/two/"]
        assert links[0].select_one("b[data-marker]") is not None

    def test_without_an_override_the_entries_carry_no_such_marker(
        self, client, db, contents_app
    ) -> None:
        response = client.get("/docs/contents/", {"entry": "chain/one/"})

        assert response.status_code == 200
        assert b"data-marker" not in response.content


class TestAHiddenPage:
    def test_it_is_served_at_its_address(self, client, db, menu_settings_app) -> None:
        response = client.get("/docs/hidden/")

        assert response.status_code == 200
        assert response.context["page_data"]["current_page_name"] == "hidden"

    def test_it_has_no_entry_in_the_contents(self, menu_settings_app, rf) -> None:
        assert "/docs/hidden/" not in addresses(menu_settings_app.menu, rf)

    def test_a_shown_page_beside_it_keeps_its_entry(
        self, menu_settings_app, rf
    ) -> None:
        assert "/docs/shown/" in addresses(menu_settings_app.menu, rf)


class TestAHiddenPageWhoseOwnPagesAreAllHidden:
    def test_it_is_left_out_of_the_contents(self, all_hidden_app, rf) -> None:
        found = addresses(all_hidden_app.menu, rf)

        assert "/docs/shown/" in found
        assert not [address for address in found if "vanished" in address]

    def test_both_pages_are_still_served(self, client, db, all_hidden_app) -> None:
        assert client.get("/docs/vanished/").status_code == 200
        assert client.get("/docs/vanished/quiet/").status_code == 200


class TestTheLockAroundARebuild:
    def test_a_request_waits_while_another_holds_the_lock(
        self, contents_app, rf
    ) -> None:
        menu = contents_app.menu
        waiting = threading.Thread(target=menu.process, args=(rf.get("/docs/"),))

        with menu.lock:
            waiting.start()
            waiting.join(timeout=0.5)
            blocked = waiting.is_alive()
        waiting.join()

        assert blocked

    def test_a_request_after_a_rebuild_draws_each_entry_once(
        self, contents_app, contents_build, tmp_path, monkeypatch, rf
    ) -> None:
        build = tmp_path / "rebuilt"
        shutil.copytree(contents_build, build)
        monkeypatch.setattr(contents_app, "build_dir", build)
        menu = contents_app.menu
        menu.process(rf.get("/docs/"))
        target = build / DocsBuild.NAVIGATION_FILE
        data = json.loads(target.read_text())
        data["groups"][1]["entries"].append(
            {"title": "Added", "url": "added/", "children": []}
        )
        target.write_text(json.dumps(data))
        results: list[list[str]] = []

        def read() -> None:
            processed = menu.process(rf.get("/docs/"))
            results.append([child.name for child in processed.children])

        readers = [threading.Thread(target=read) for _ in range(6)]
        for reader in readers:
            reader.start()
        for reader in readers:
            reader.join()

        assert len(results) == 6
        assert all(len(names) == len(set(names)) for names in results)
