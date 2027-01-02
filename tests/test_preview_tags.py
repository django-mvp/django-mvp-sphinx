"""The preview tags a page carries, computed from the request and the page."""

import pytest

from mvp_sphinx.preview_tags import PreviewTags


def preview(rf, path="/docs/page/", title="A page", author_tags=(), site="Site"):
    return PreviewTags(
        request=rf.get(path),
        title=title,
        author_tags=list(author_tags),
        site_name=site,
    )


def by_key(tags):
    return {tag.get("property") or tag.get("name"): tag["content"] for tag in tags}


class TestCanonicalUrl:
    def test_it_is_the_absolute_address_of_the_request(self, rf) -> None:
        assert preview(rf).canonical_url == "http://testserver/docs/page/"

    def test_it_leaves_out_the_query_string(self, rf) -> None:
        tags = preview(rf, path="/docs/page/?q=fish&page=2")

        assert tags.canonical_url == "http://testserver/docs/page/"

    def test_a_folders_address_keeps_its_trailing_slash(self, rf) -> None:
        assert preview(rf, path="/docs/").canonical_url == "http://testserver/docs/"

    def test_it_follows_the_requests_scheme_and_host(self, rf, settings) -> None:
        settings.ALLOWED_HOSTS = ["docs.example.com"]
        request = rf.get("/docs/page/", secure=True, HTTP_HOST="docs.example.com")
        tags = PreviewTags(request=request, title="", author_tags=[], site_name="")

        assert tags.canonical_url == "https://docs.example.com/docs/page/"


class TestTags:
    def test_a_page_with_no_metadata_gets_every_tag(self, rf) -> None:
        tags = preview(rf, title="Fish and chips", site="Kitchen").tags()

        assert tags == [
            {"property": "og:url", "content": "http://testserver/docs/page/"},
            {"property": "og:site_name", "content": "Kitchen"},
            {"property": "og:type", "content": "article"},
            {"property": "og:title", "content": "Fish and chips"},
            {"name": "twitter:card", "content": "summary"},
        ]

    def test_the_address_is_the_canonical_one_without_the_query_string(
        self, rf
    ) -> None:
        tags = preview(rf, path="/docs/page/?q=fish").tags()

        assert by_key(tags)["og:url"] == "http://testserver/docs/page/"

    def test_a_page_with_no_title_gets_no_title_tag(self, rf) -> None:
        tags = by_key(preview(rf, title="").tags())

        assert "og:title" not in tags
        assert tags["og:type"] == "article"

    def test_the_title_is_kept_as_the_text_it_is(self, rf) -> None:
        tags = by_key(preview(rf, title='Fish & <chips> "hot"').tags())

        assert tags["og:title"] == 'Fish & <chips> "hot"'

    @pytest.mark.parametrize(
        ("author_tag", "left_out"),
        [
            ({"property": "og:title", "content": "Mine"}, "og:title"),
            ({"name": "og:title", "content": "Mine"}, "og:title"),
            ({"property": "OG:Title", "content": "Mine"}, "og:title"),
            ({"property": "og:type", "content": "website"}, "og:type"),
            ({"name": "twitter:card", "content": "player"}, "twitter:card"),
            ({"property": "og:url", "content": "https://elsewhere/"}, "og:url"),
            ({"property": "og:site_name", "content": "Mine"}, "og:site_name"),
        ],
    )
    def test_an_authors_tag_keeps_the_packages_of_that_name_out(
        self, rf, author_tag, left_out
    ) -> None:
        tags = by_key(preview(rf, author_tags=[author_tag]).tags())

        assert left_out not in tags
        assert len(tags) == 4

    def test_an_authors_tag_of_another_name_leaves_every_tag(self, rf) -> None:
        author = {"name": "description", "content": "Hot"}

        assert len(preview(rf, author_tags=[author]).tags()) == 5

    def test_an_authors_tag_with_neither_name_nor_property_leaves_every_tag(
        self, rf
    ) -> None:
        author = {"charset": "utf-8"}

        assert len(preview(rf, author_tags=[author]).tags()) == 5
