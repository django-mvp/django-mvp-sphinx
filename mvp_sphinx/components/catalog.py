"""The components a project can render, read through daisy-cotton's catalog.

daisy-cotton walks the template folders the way django-cotton's loader does and
parses each file's annotations with the parser it copied from
django-cotton-gallery. This module only caches the walk for a few seconds, so
typing in the picker doesn't re-read 200 files on every key, and ranks a search.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

from daisy_cotton.catalog import Component, ComponentCatalog, ComponentNotFound

CACHE_SECONDS = 5.0
SEARCH_LIMIT = 60

# Friendlier names for the package labels daisy-cotton reports.
PACKAGE_NAMES = {
    "mvp": "django-mvp",
    "daisy_cotton": "daisy-cotton",
    "daisy_cotton_ext": "daisy-cotton-ext",
    "mvp_layout": "django-mvp-layout",
    "mvp_forms": "django-mvp-forms",
    "mvp_sphinx": "django-mvp-sphinx",
    "project": "This project",
}

_cache: dict[str, object] = {"at": 0.0, "components": []}


def package_name(label: str) -> str:
    """Return the name a reader knows a package by."""
    return PACKAGE_NAMES.get(label, label.replace("_", "-"))


def components() -> list[Component]:
    """Every component, from a walk at most a few seconds old."""
    now = time.monotonic()
    if now - float(_cache["at"]) > CACHE_SECONDS or not _cache["components"]:  # type: ignore[arg-type]
        _cache["components"] = ComponentCatalog().components()
        _cache["at"] = now
    return _cache["components"]  # type: ignore[return-value]


def get(name: str) -> Component:
    """Find one component by the name its tag writes.

    Raises:
        ComponentNotFound: carrying the closest names.
    """
    catalog = ComponentCatalog()
    for component in components():
        if catalog.renders_as(component.name, name):
            return component
    return catalog.get(name)  # raises with suggestions


@dataclass(frozen=True)
class Hit:
    """One search result for the picker."""

    name: str
    package: str
    summary: str

    def as_option(self) -> dict[str, str]:
        """The option Tom Select draws: value, text, the group and a line under it."""
        return {
            "value": self.name,
            "text": self.name,
            "optgroup": self.package,
            "summary": self.summary if self.summary != "—" else "",
        }


def search(term: str) -> list[Hit]:
    """Components whose name or description holds every word of the term.

    Name matches come first: an exact name, then a name starting with the term,
    then one holding it, then a match in the description only. Within a rank
    the order is by package and name, so the picker's groups stay together.
    """
    words = [w for w in term.lower().replace("<c-", "").replace(">", "").split() if w]
    ranked: list[tuple[int, str, str, Component]] = []
    for component in components():
        name = component.name.lower()
        flat = name.replace("_", "-")
        description = component.documentation.description.lower()
        if not words:
            rank = 0
        elif all(w in flat or w in description for w in words):
            joined = " ".join(words)
            if flat == joined:
                rank = 0
            elif flat.startswith(joined):
                rank = 1
            elif all(w in flat for w in words):
                rank = 2
            else:
                rank = 3
        else:
            continue
        ranked.append((rank, component.package, component.name, component))
    ranked.sort(key=lambda row: (row[0], row[1] != "project", row[1], row[2]))
    return [
        Hit(c.name, package_name(c.package), c.summary)
        for *_, c in ranked[:SEARCH_LIMIT]
    ]


def package_counts() -> list[tuple[str, int]]:
    """Each package with the number of components it provides, largest first."""
    counts: dict[str, int] = {}
    for component in components():
        label = package_name(component.package)
        counts[label] = counts.get(label, 0) + 1
    return sorted(counts.items(), key=lambda item: (-item[1], item[0]))


__all__ = [
    "Component",
    "ComponentNotFound",
    "components",
    "get",
    "package_counts",
    "search",
]
