"""The tags that make a shared link to a page show a preview of that page."""

from dataclasses import dataclass

from django.http import HttpRequest


@dataclass
class PreviewTags:
    """The canonical address and the preview tags of one page.

    Every tag is a dict of attributes, like the tags a page's author writes, so the
    page template writes both through the same escaping. A tag is left out when an
    author's tag already holds its ``name`` or ``property``, compared without regard
    to case, so an author's tag always wins.

    Attributes:
        request: The request the page is served for.
        title: The page's title as plain text; empty when the page has none.
        author_tags: The attributes of each tag the page's author wrote.
        site_name: The name of the site the page belongs to.
    """

    request: HttpRequest
    title: str
    author_tags: list[dict[str, str]]
    site_name: str

    @property
    def canonical_url(self) -> str:
        """Return the page's absolute address, without its query string."""
        return self.request.build_absolute_uri(self.request.path)

    def tags(self) -> list[dict[str, str]]:
        """Return the preview tags the author has not written, in drawing order.

        Returns:
            The attributes of each tag: the address, site name and type, the title
            when the page has one, and the card.
        """
        tags = [
            {"property": "og:url", "content": self.canonical_url},
            {"property": "og:site_name", "content": self.site_name},
            {"property": "og:type", "content": "article"},
        ]
        if self.title:
            tags.append({"property": "og:title", "content": self.title})
        tags.append({"name": "twitter:card", "content": "summary"})
        written = set().union(*(self.keys(tag) for tag in self.author_tags))
        return [tag for tag in tags if not written & self.keys(tag)]

    @staticmethod
    def keys(tag: dict[str, str]) -> set[str]:
        """Return the lowercased ``name`` and ``property`` a tag holds.

        Args:
            tag: The attributes of one tag.

        Returns:
            The values of its ``name`` and ``property``, those it has.
        """
        return {tag[key].lower() for key in ("name", "property") if key in tag}
