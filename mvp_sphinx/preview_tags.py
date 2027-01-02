"""The tags that make a shared link to a page show a preview of that page."""

import json
from dataclasses import dataclass
from typing import Any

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
        meta: The page's front matter, as the docs build holds it; ``None`` or
            empty when the page has none.
        image: The address of the image every page of the app is previewed with,
            absolute or starting with a slash; empty for none.
    """

    request: HttpRequest
    title: str
    author_tags: list[dict[str, str]]
    site_name: str
    meta: dict[str, Any] | None = None
    image: str = ""

    @property
    def canonical_url(self) -> str:
        """Return the page's absolute address, without its query string."""
        return self.request.build_absolute_uri(self.request.path)

    @property
    def description(self) -> str:
        """Return the page's description.

        The description is the content of the author's ``description`` tag when
        there is one, otherwise the front matter's ``description``. A front matter
        description that is blank, is not text, or is the JSON of a list or a
        mapping (as the build writes every front matter value that is not text)
        is ignored.

        Returns:
            The description, or an empty string when the page has none.
        """
        for tag in self.author_tags:
            if "description" in self.keys(tag) and tag.get("content"):
                return tag["content"]
        value = (self.meta or {}).get("description")
        if not isinstance(value, str) or not value.strip():
            return ""
        try:
            parsed = json.loads(value)
        except ValueError:
            return value
        return "" if isinstance(parsed, list | dict) else value

    def tags(self) -> list[dict[str, str]]:
        """Return the preview tags the author has not written, in drawing order.

        Returns:
            The attributes of each tag: the address, site name and type, the title
            and description when the page has them, the image when there is one,
            and the card. The card asks for a large image when the app has an
            image or the author wrote an ``og:image``, otherwise for a summary.
        """
        tags = [
            {"property": "og:url", "content": self.canonical_url},
            {"property": "og:site_name", "content": self.site_name},
            {"property": "og:type", "content": "article"},
        ]
        if self.title:
            tags.append({"property": "og:title", "content": self.title})
        description = self.description
        if description:
            tags.append({"name": "description", "content": description})
            tags.append({"property": "og:description", "content": description})
        written = set().union(*(self.keys(tag) for tag in self.author_tags))
        if self.image:
            tags.append(
                {
                    "property": "og:image",
                    "content": self.request.build_absolute_uri(self.image),
                }
            )
        large = self.image or "og:image" in written
        card = "summary_large_image" if large else "summary"
        tags.append({"name": "twitter:card", "content": card})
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
