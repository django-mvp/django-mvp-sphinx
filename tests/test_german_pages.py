"""A page of the translated build in German carries the package's own words in German."""

import pytest
from bs4 import BeautifulSoup
from django.utils import translation

# Words the page's templates mark for translation, in the order they appear in the
# catalogue, each one drawn on a page that has headings and neighbours.
PAGE_WORDS = [
    "On this page",
    "Previous and next page",
    "Previous",
    "Next",
    "Search this documentation",
    "Search the docs",
]


def get_as(client, language: str, address: str, **query):
    return client.get(address, query, headers={"Accept-Language": language})


def german(text: str) -> str:
    with translation.override("de"):
        return translation.gettext(text)


def drawn_text(response) -> str:
    page = BeautifulSoup(response.content, "html.parser")
    parts = [page.get_text(" ")]
    parts += [
        value
        for tag in page.find_all(True)
        for name, value in tag.attrs.items()
        if name in {"aria-label", "placeholder"}
    ]
    return " ".join(parts)


def hrefs_under(response, prefix: str) -> list[str]:
    main = BeautifulSoup(response.content, "html.parser").find("main")
    return [
        link["href"] for link in main.find_all("a", href=True) if prefix in link["href"]
    ]


@pytest.mark.usefixtures("translated_app", "without_site_search")
class TestThePackagesOwnWordsInGerman:
    @pytest.mark.parametrize("word", PAGE_WORDS)
    def test_a_german_reader_sees_the_word_in_german_and_not_in_english(
        self, client, db, word
    ) -> None:
        assert german(word) != word

        page = drawn_text(get_as(client, "de", "/docs/page/"))

        assert german(word) in page

    def test_an_english_reader_sees_the_words_in_english(self, client, db) -> None:
        page = drawn_text(get_as(client, "en", "/docs/page/"))

        assert all(word in page for word in PAGE_WORDS)


@pytest.mark.usefixtures("translated_app")
class TestGermanStopwordsInSearch:
    def test_a_german_stopword_beside_a_real_word_does_not_stop_the_match(
        self, client, db
    ) -> None:
        plain = get_as(client, "de", "/docs/search/", q="Katze")
        with_stopword = get_as(client, "de", "/docs/search/", q="und Katze")

        assert hrefs_under(plain, "/docs/page/") != []
        assert hrefs_under(with_stopword, "/docs/page/") == hrefs_under(
            plain, "/docs/page/"
        )
