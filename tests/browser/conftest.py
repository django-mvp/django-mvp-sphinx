"""A real browser for the scripts the package ships, and the live server it reads."""

import os
import subprocess
import sys

import pytest
from playwright.sync_api import expect

# Playwright's synchronous API runs an event loop on the test's thread, and
# Django refuses database calls from a thread with a running loop, including the
# flush that ends each test that uses the live server.
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")


def pytest_collection_modifyitems(items):
    for item in items:
        if "tests/browser/" in item.nodeid:
            item.add_marker(pytest.mark.e2e)


@pytest.fixture(autouse=True)
def patient_expectations():
    """Wait up to 15 seconds for a page to settle while the suite loads the machine."""
    expect.set_options(timeout=15_000)
    yield
    expect.set_options(timeout=None)


@pytest.fixture
def page(page):
    """Return the page, which has loaded its fonts and images once ``goto`` returns.

    A test that scrolls before the layout settles reads a position that then moves.
    """
    goto = page.goto

    def settled(*args, **kwargs):
        response = goto(*args, **kwargs)
        page.wait_for_load_state("networkidle")
        return response

    page.goto = settled
    return page


@pytest.fixture(scope="session", autouse=True)
def chromium():
    """Install Chromium once per session where the ``CI`` variable is set.

    A browser that cannot start fails the test that needs it, never skips it.
    """
    if os.environ.get("CI"):
        subprocess.run(
            [sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"],
            check=True,
        )


@pytest.fixture
def served(live_server):
    """Return the address of a path on the live server."""

    def address(path: str) -> str:
        return f"{live_server.url}{path}"

    return address


@pytest.fixture(scope="session")
def long_contents_build(sphinx_json_build):
    return sphinx_json_build("long-contents")


@pytest.fixture(scope="session")
def tall_page_build(sphinx_json_build):
    return sphinx_json_build("tall-page")


@pytest.fixture
def long_contents_app(db, long_contents_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", long_contents_build)
    return docs


@pytest.fixture
def tall_page_app(db, tall_page_build, monkeypatch):
    from demo.mounted import docs

    monkeypatch.setattr(docs, "build_dir", tall_page_build)
    return docs
