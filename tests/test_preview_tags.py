"""The preview tags a page carries, computed from the request and the page."""

import pytest

from mvp_sphinx.preview_tags import PreviewTags


def preview(
    rf,
    path="/docs/page/",
    title="A page",
    author_tags=(),
    site="Site",
    meta=None,
    image="",
):
    return PreviewTags(
        request=rf.get(path),
        title=title,
        author_tags=list(author_tags),
        site_name=site,
        meta=meta,
        image=image,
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
        author = {"name": "keywords", "content": "fish, chips"}

        assert len(preview(rf, author_tags=[author]).tags()) == 5

    def test_an_authors_tag_with_neither_name_nor_property_leaves_every_tag(
        self, rf
    ) -> None:
        author = {"charset": "utf-8"}

        assert len(preview(rf, author_tags=[author]).tags()) == 5


def described(rf, description, **kwargs):
    return by_key(preview(rf, meta={"description": description}, **kwargs).tags())


class TestImage:
    def test_an_absolute_address_is_the_open_graph_image_as_given(self, rf) -> None:
        image = "https://cdn.example.com/docs.png"

        assert by_key(preview(rf, image=image).tags())["og:image"] == image

    def test_an_address_below_the_site_is_made_absolute_against_the_request(
        self, rf
    ) -> None:
        tags = by_key(preview(rf, image="/static/docs.png").tags())

        assert tags["og:image"] == "http://testserver/static/docs.png"

    def test_no_image_writes_no_open_graph_image(self, rf) -> None:
        assert "og:image" not in by_key(preview(rf).tags())

    def test_an_authors_image_keeps_the_apps_out(self, rf) -> None:
        author = {"property": "og:image", "content": "https://cdn.example.com/a.png"}

        tags = preview(rf, author_tags=[author], image="/static/docs.png").tags()

        assert "og:image" not in by_key(tags)


class TestCard:
    def test_an_app_with_an_image_asks_for_a_large_image(self, rf) -> None:
        tags = by_key(preview(rf, image="/static/docs.png").tags())

        assert tags["twitter:card"] == "summary_large_image"

    def test_an_app_with_no_image_asks_for_a_summary(self, rf) -> None:
        assert by_key(preview(rf).tags())["twitter:card"] == "summary"

    def test_an_authors_image_asks_for_a_large_image(self, rf) -> None:
        author = {"property": "og:image", "content": "https://cdn.example.com/a.png"}

        tags = by_key(preview(rf, author_tags=[author]).tags())

        assert tags["twitter:card"] == "summary_large_image"

    def test_an_authors_card_is_kept_whatever_the_image(self, rf) -> None:
        author = {"name": "twitter:card", "content": "player"}

        tags = preview(rf, author_tags=[author], image="/static/docs.png").tags()

        assert "twitter:card" not in by_key(tags)


class TestDescription:
    def test_a_front_matter_description_fills_both_descriptions(self, rf) -> None:
        tags = preview(rf, meta={"description": "Hot fish"}).tags()

        assert {"name": "description", "content": "Hot fish"} in tags
        assert {"property": "og:description", "content": "Hot fish"} in tags

    def test_an_authors_description_tag_is_the_open_graph_description(self, rf) -> None:
        author = {"name": "description", "content": "Written by the author"}

        tags = preview(
            rf, author_tags=[author], meta={"description": "From front matter"}
        ).tags()

        assert {
            "property": "og:description",
            "content": "Written by the author",
        } in tags
        assert all(tag.get("name") != "description" for tag in tags)

    def test_an_authors_open_graph_description_is_kept(self, rf) -> None:
        author = {"property": "og:description", "content": "Mine"}

        tags = preview(rf, author_tags=[author], meta={"description": "Hot"}).tags()

        assert {"name": "description", "content": "Hot"} in tags
        assert "og:description" not in by_key(tags)

    def test_a_page_with_no_description_writes_neither(self, rf) -> None:
        keys = by_key(preview(rf, meta={"level": "B2"}).tags())

        assert {"description", "og:description"}.isdisjoint(keys)

    def test_a_page_with_no_front_matter_writes_neither(self, rf) -> None:
        keys = by_key(preview(rf, meta=None).tags())

        assert {"description", "og:description"}.isdisjoint(keys)

    @pytest.mark.parametrize(
        "description",
        ["", "   ", '["fish", "chips"]', '{"fish": 1}', "null", "42", None, 3],
    )
    def test_a_blank_or_non_text_description_is_ignored(self, rf, description) -> None:
        keys = described(rf, description)

        assert {"description", "og:description"}.isdisjoint(keys)

    def test_a_description_is_kept_as_the_text_it_is(self, rf) -> None:
        description = 'Fish & <chips> "hot"'

        assert described(rf, description)["og:description"] == description

    def test_a_description_that_only_opens_like_a_list_is_text(self, rf) -> None:
        assert described(rf, "[Fish] and chips")["description"] == "[Fish] and chips"
