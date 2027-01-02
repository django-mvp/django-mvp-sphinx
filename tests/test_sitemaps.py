"""The documentation app's sitemap lists the pages a search engine should find."""

import json
import os
import shutil
import sys
from datetime import UTC, datetime
from urllib.parse import urlsplit
from xml.etree import ElementTree

import pytest
from django.contrib.sitemaps.views import index, sitemap
from django.contrib.sites.models import Site
from django.urls import path, reverse
from flex_menu.checks import user_is_authenticated

from mvp_sphinx.sitemaps import DocumentationSitemap
from tests.urls import urlpatterns as suite_urlpatterns

NAMESPACE = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}

#: What the sitemap view is given. Each test fills it with the sections it serves.
SITEMAPS: dict = {}

urlpatterns = [
    *suite_urlpatterns,
    path(
        "sitemap-test.xml", index, {"sitemaps": SITEMAPS, "sitemap_url_name": "pages"}
    ),
    path("sitemap-test-all.xml", sitemap, {"sitemaps": SITEMAPS}),
    path("sitemap-test-<section>.xml", sitemap, {"sitemaps": SITEMAPS}, name="pages"),
]

CONTENTS_PAGES = {
    "/docs/",
    "/docs/install/",
    "/docs/explicit/",
    "/docs/chain/one/",
    "/docs/chain/two/",
    "/docs/chain/three/",
    "/docs/markup/",
    "/docs/shared/",
    "/docs/standalone/",
    "/docs/reference/api/",
    "/docs/hidden-page/",
}


@pytest.fixture(autouse=True)
def sitemap_urls(settings, db):
    settings.ROOT_URLCONF = __name__
    Site.objects.filter(pk=settings.SITE_ID).update(domain="testserver")
    Site.objects.clear_cache()
    SITEMAPS.clear()
    yield
    SITEMAPS.clear()


def parsed(content: bytes) -> ElementTree.Element:
    """Return the XML a sitemap view wrote."""
    return ElementTree.fromstring(content)  # noqa: S314 - the test's own response


def listed(client, url="/sitemap-test-all.xml", **extra) -> list[str]:
    """Return the paths the sitemap at ``url`` lists, in order."""
    response = client.get(url, **extra)
    assert response.status_code == 200
    root = parsed(response.content)
    return [urlsplit(loc.text).path for loc in root.findall("s:url/s:loc", NAMESPACE)]


class TestTheListedPages:
    def test_every_page_of_the_contents_is_listed_once_and_nothing_else(
        self, client, contents_app
    ) -> None:
        SITEMAPS["docs"] = contents_app.sitemap

        paths = listed(client)

        assert sorted(paths) == sorted(CONTENTS_PAGES)

    def test_an_entry_the_contents_hide_is_listed_with_the_rest(
        self, client, contents_app, contents_build, monkeypatch, tmp_path
    ) -> None:
        build = tmp_path / "build"
        shutil.copytree(contents_build, build)
        navigation = json.loads((build / "navigation.json").read_text())
        for group in navigation["groups"]:
            for entry in group["entries"]:
                entry["hidden"] = True
        (build / "navigation.json").write_text(json.dumps(navigation))
        monkeypatch.setattr(contents_app, "build_dir", build)
        SITEMAPS["docs"] = contents_app.sitemap

        assert sorted(listed(client)) == sorted(CONTENTS_PAGES)

    def test_every_listed_address_is_answered_with_a_page(
        self, client, contents_app
    ) -> None:
        SITEMAPS["docs"] = contents_app.sitemap

        statuses = {
            address: client.get(address).status_code for address in listed(client)
        }

        assert {a: s for a, s in statuses.items() if s != 200} == {}

    def test_addresses_are_absolute_on_the_sites_domain(
        self, client, contents_app
    ) -> None:
        SITEMAPS["docs"] = contents_app.sitemap
        root = parsed(client.get("/sitemap-test-all.xml").content)

        locations = [loc.text for loc in root.findall("s:url/s:loc", NAMESPACE)]

        assert "http://testserver/docs/install/" in locations

    def test_a_mounted_app_lists_its_pages_under_its_prefix(
        self, client, handbook_app
    ) -> None:
        SITEMAPS["handbook"] = handbook_app.sitemap

        paths = listed(client)

        assert sorted(paths) == ["/manuals/admin/", "/manuals/admin/backups/"]

    def test_two_apps_each_list_only_their_own_pages(
        self, client, contents_app, handbook_app
    ) -> None:
        SITEMAPS["docs"] = contents_app.sitemap
        SITEMAPS["handbook"] = handbook_app.sitemap

        paths = listed(client)

        assert sorted(paths) == sorted(
            [*CONTENTS_PAGES, "/manuals/admin/", "/manuals/admin/backups/"]
        )


class TestLastModification:
    def test_it_is_the_time_of_the_file_that_serves_the_page(
        self, contents_app, contents_build, tmp_path, monkeypatch
    ) -> None:
        build = tmp_path / "build"
        shutil.copytree(contents_build, build)
        monkeypatch.setattr(contents_app, "build_dir", build)
        stamps = {"index.fjson": 1_700_000_000, "install.fjson": 1_600_000_000}
        stamps["chain/one.fjson"] = 1_500_000_000
        for name, stamp in stamps.items():
            os.utime(build / name, (stamp, stamp))

        urls = contents_app.sitemap().get_urls(site=Site.objects.get_current())
        times = {urlsplit(url["location"]).path: url["lastmod"] for url in urls}

        assert times["/docs/"] == datetime.fromtimestamp(1_700_000_000, tz=UTC)
        assert times["/docs/install/"] == datetime.fromtimestamp(1_600_000_000, tz=UTC)
        assert times["/docs/chain/one/"] == datetime.fromtimestamp(
            1_500_000_000, tz=UTC
        )

    def test_a_page_in_the_document_is_dated_in_the_xml(
        self, client, contents_app
    ) -> None:
        SITEMAPS["docs"] = contents_app.sitemap

        root = parsed(client.get("/sitemap-test-all.xml").content)

        assert len(root.findall("s:url/s:lastmod", NAMESPACE)) == len(CONTENTS_PAGES)


class TestWhatItLists:
    def test_an_app_that_turns_anonymous_readers_away_lists_nothing(
        self, client, contents_app, monkeypatch
    ) -> None:
        monkeypatch.setattr(contents_app, "check", user_is_authenticated)
        SITEMAPS["docs"] = contents_app.sitemap

        assert listed(client) == []

    def test_an_app_no_one_may_read_lists_nothing(
        self, client, contents_app, monkeypatch
    ) -> None:
        monkeypatch.setattr(contents_app, "check", False)
        SITEMAPS["docs"] = contents_app.sitemap

        assert listed(client) == []

    def test_a_missing_build_lists_nothing_and_the_sitemap_still_renders(
        self, client, contents_app, handbook_app, monkeypatch, tmp_path
    ) -> None:
        monkeypatch.setattr(contents_app, "build_dir", tmp_path / "absent")
        SITEMAPS["docs"] = contents_app.sitemap
        SITEMAPS["handbook"] = handbook_app.sitemap

        paths = listed(client)

        assert sorted(paths) == ["/manuals/admin/", "/manuals/admin/backups/"]

    def test_a_build_whose_navigation_file_is_unusable_lists_nothing(
        self, client, contents_app, contents_build, monkeypatch, tmp_path
    ) -> None:
        build = tmp_path / "build"
        shutil.copytree(contents_build, build)
        (build / "navigation.json").write_text("{not json")
        monkeypatch.setattr(contents_app, "build_dir", build)
        SITEMAPS["docs"] = contents_app.sitemap

        assert listed(client) == []

    def test_an_entry_of_the_contents_with_no_page_in_the_build_is_not_listed(
        self, client, contents_app, contents_build, monkeypatch, tmp_path
    ) -> None:
        build = tmp_path / "build"
        shutil.copytree(contents_build, build)
        (build / "install.fjson").unlink()
        monkeypatch.setattr(contents_app, "build_dir", build)
        SITEMAPS["docs"] = contents_app.sitemap

        assert sorted(listed(client)) == sorted(CONTENTS_PAGES - {"/docs/install/"})


class TestARebuild:
    def test_a_page_added_by_a_rebuild_is_listed_without_a_restart(
        self, client, contents_app, contents_build, monkeypatch, tmp_path
    ) -> None:
        build = tmp_path / "build"
        shutil.copytree(contents_build, build)
        monkeypatch.setattr(contents_app, "build_dir", build)
        SITEMAPS["docs"] = contents_app.sitemap
        before = listed(client)

        navigation = json.loads((build / "navigation.json").read_text())
        added = {"title": "Added", "url": "added/", "children": []}
        navigation["groups"][0]["entries"].append(added)
        (build / "navigation.json").write_text(json.dumps(navigation))
        shutil.copy(build / "install.fjson", build / "added.fjson")
        after = listed(client)

        assert (set(after) - set(before), set(before) - set(after)) == (
            {"/docs/added/"},
            set(),
        )


SITE_HOSTS = {"guide.example.test": "guide", "search.example.test": "search"}


class TestABuildChosenForTheSite:
    @pytest.fixture
    def chosen(
        self, contents_app, contents_build, handbook_build, settings, monkeypatch
    ):
        del settings.SITE_ID
        settings.ALLOWED_HOSTS = [*SITE_HOSTS, "testserver"]
        Site.objects.all().delete()
        for host in SITE_HOSTS:
            Site.objects.create(domain=host, name=host)
        Site.objects.clear_cache()
        builds = {
            "guide.example.test": contents_build,
            "search.example.test": handbook_build,
        }
        monkeypatch.setattr(
            contents_app, "build_dir", lambda request: builds[request.get_host()]
        )
        SITEMAPS["docs"] = contents_app.sitemap
        return contents_app

    def test_each_site_lists_the_pages_of_its_own_build(self, client, chosen) -> None:
        guide = listed(client, HTTP_HOST="guide.example.test")
        other = listed(client, HTTP_HOST="search.example.test")

        assert (sorted(guide), sorted(other)) == (
            sorted(CONTENTS_PAGES),
            ["/docs/", "/docs/backups/"],
        )


class TestTheSitemapIndex:
    def test_the_app_is_one_section_of_one_page_that_is_answered(
        self, client, contents_app
    ) -> None:
        SITEMAPS["docs"] = contents_app.sitemap

        response = client.get("/sitemap-test.xml")
        root = parsed(response.content)
        locations = [loc.text for loc in root.findall("s:sitemap/s:loc", NAMESPACE)]

        assert response.status_code == 200
        assert [urlsplit(loc).path for loc in locations] == [
            reverse("pages", kwargs={"section": "docs"})
        ]
        assert sorted(listed(client, urlsplit(locations[0]).path)) == sorted(
            CONTENTS_PAGES
        )


class TestWithoutSphinx:
    def test_the_pages_are_listed_when_sphinx_cannot_be_imported(
        self, client, contents_app, monkeypatch
    ) -> None:
        for name in [
            name
            for name in sys.modules
            if name == "sphinx" or name.startswith("sphinx.")
        ]:
            monkeypatch.setitem(sys.modules, name, None)
        SITEMAPS["docs"] = contents_app.sitemap

        assert sorted(listed(client)) == sorted(CONTENTS_PAGES)


class TestTheRequestMadeForASite:
    @pytest.mark.parametrize(
        ("domain", "host", "port"),
        [
            ("example.org", "example.org", "80"),
            ("example.org:8000", "example.org", "8000"),
            ("[::1]:8000", "[::1]", "8000"),
            ("[::1]", "[::1]", "80"),
        ],
    )
    def test_the_domain_is_split_into_its_host_and_port(
        self, domain, host, port
    ) -> None:
        request = DocumentationSitemap.request_for(domain, "http")

        assert request.META["HTTP_HOST"] == domain
        assert (request.META["SERVER_NAME"], request.get_port()) == (host, port)
