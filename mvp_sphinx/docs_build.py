"""The docs build on disk, and the lookups that never leave it."""

import json
from pathlib import Path
from typing import Any


class DocsBuild:
    """The directory ``sphinx-build -b json`` wrote, read without Sphinx.

    Every lookup is confined to the build: the root is resolved once, and a
    candidate that resolves outside it is treated as absent, so a symlinked
    build directory works and an address cannot reach files beside it.

    Args:
        root: The directory ``sphinx-build -b json`` wrote to. It need not exist.
    """

    FILE_FOLDERS = ("_images", "_downloads")
    THEME_STYLESHEET = "_static/styles/sphinx-daisyui-content.css"
    NAVIGATION_FILE = "navigation.json"
    #: The file every Sphinx JSON build writes, so a folder holding it is a build.
    CONTEXT_FILE = "globalcontext.json"

    def __init__(self, root: str | Path) -> None:
        self.root = Path(root).resolve()

    def page(self, path: str) -> dict[str, Any] | None:
        """Return the data of the page served at ``path``, or ``None``.

        A page is served at a slash-terminated address: ``""`` is the front
        page, and ``"a/b/"`` is the index page of folder ``a/b`` if there is
        one, otherwise the page ``a/b``. Every page has that one address only:
        ``"index/"``, ``"a/index/"``, empty, ``.`` or ``..`` segments and
        absolute paths are not pages. An address without a trailing slash is
        not a page.

        Args:
            path: The address below the documentation app's prefix.

        Returns:
            The page's JSON as Sphinx wrote it, or ``None`` when there is no
            page at ``path`` inside the build.

        Raises:
            json.JSONDecodeError: The page's file exists but is not valid JSON.
        """
        target = self.page_file(path)
        if target is None:
            return None
        data: dict[str, Any] = json.loads(target.read_text(encoding="utf-8"))
        return data

    def page_file(self, path: str) -> Path | None:
        """Return the file that serves the page at ``path``, or ``None``.

        The address rules are those of ``page()``, which reads this file.

        Args:
            path: The address below the documentation app's prefix.

        Returns:
            The file's resolved path, or ``None`` when there is no page at
            ``path`` inside the build.
        """
        if path == "":
            candidates = ["index.fjson"]
        elif path.endswith("/") and self.is_canonical(path[:-1]):
            if path[:-1].rsplit("/", 1)[-1] == "index":
                # The folder's own address serves its index page.
                return None
            candidates = [f"{path}index.fjson", f"{path[:-1]}.fjson"]
        else:
            return None
        for candidate in candidates:
            target = self.contained_file(candidate)
            if target is not None:
                return target
        return None

    def file(self, path: str) -> Path | None:
        """Return the image, download or theme stylesheet at ``path``, or ``None``.

        Only ``_images/`` and ``_downloads/`` are ever files, and the one
        stylesheet sphinx-daisyui writes for page bodies: the page data, search
        index, sources, other static files and pickles beside them never are.
        The target must resolve inside its own folder, so ``_images/../x`` and a
        symlink pointing out of the folder are absent.

        Args:
            path: The address below the documentation app's prefix.

        Returns:
            The file's resolved path, or ``None`` when ``path`` is not a file
            inside one of the two folders or the theme's stylesheet.
        """
        if path == self.THEME_STYLESHEET:
            return self.contained_file(path, within="_static")
        folder = path.split("/", 1)[0]
        if folder not in self.FILE_FOLDERS or not self.is_canonical(path):
            return None
        return self.contained_file(path, within=folder)

    def navigation_file(self) -> dict[str, Any] | None:
        """Return what the navigation file holds, or ``None``.

        The file is the one the Sphinx extension writes. It is read every time,
        and whatever is wrong with it (absent, unreadable, not JSON, not valid
        UTF-8, not a JSON object) gives ``None`` rather than an error, so a
        broken build never stops a page from being served. ``navigation()`` and
        ``front_page_title()`` check the parts they read.

        Returns:
            The file's JSON object, unchecked beyond being one.
        """
        target = self.contained_file(self.NAVIGATION_FILE)
        if target is None:
            return None
        try:
            data = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return data if isinstance(data, dict) else None

    def navigation(self) -> list[dict[str, Any]] | None:
        """Return the contents the navigation file holds, or ``None``.

        Anything wrong with the file, including contents of the wrong shape,
        gives ``None``.

        Returns:
            The file's ``groups``: each a mapping with a string ``caption`` and
            a list of ``entries``, whose entries carry a string ``title``, a
            string ``url`` and a list of ``children`` of the same shape. A file
            written by a recent extension adds ``hidden`` and ``style``.
        """
        data = self.navigation_file()
        groups = data.get("groups") if data is not None else None
        if isinstance(groups, list) and all(
            isinstance(group, dict)
            and isinstance(group.get("caption"), str)
            and self.valid_entries(group.get("entries"))
            for group in groups
        ):
            return groups
        return None

    def trails(self) -> dict[str, list[str]]:
        """Return the titles above each page in the contents, by its address.

        A page's trail is the caption of the part of the contents it is in, when
        that part has one, then the title of each entry above it, outermost
        first, as the contents give them. A page the contents list twice keeps
        the trail of the place nearest the top.

        Returns:
            For each address the contents list, its trail. Empty when the
            navigation file is unusable.
        """
        trails: dict[str, list[str]] = {}
        pending = [
            (group["entries"], [group["caption"]] if group["caption"] else [])
            for group in self.navigation() or []
        ]
        while pending:
            entries, above = pending.pop(0)
            for entry in entries:
                trails.setdefault(entry["url"], above)
                pending.append((entry["children"], [*above, entry["title"]]))
        return trails

    def front_page_title(self) -> str | None:
        """Return the front page's title as the navigation file holds it.

        Returns:
            The root document's title as plain text, or ``None`` when the file
            is unusable or holds no title, as one written before the extension
            recorded it does not.
        """
        data = self.navigation_file()
        title = data.get("title") if data is not None else None
        return title if isinstance(title, str) else None

    def navigation_stamp(self) -> tuple[int, int, int] | None:
        """Return a value that changes when the navigation file is replaced.

        Returns:
            The file's modification time, size and inode, or ``None`` when
            there is no readable file.
        """
        target = self.contained_file(self.NAVIGATION_FILE)
        if target is None:
            return None
        try:
            info = target.stat()
        except OSError:
            return None
        return (info.st_mtime_ns, info.st_size, info.st_ino)

    @staticmethod
    def valid_entries(entries: Any) -> bool:
        """Say whether ``entries`` is a list of well-formed navigation entries.

        Args:
            entries: A parsed ``entries`` or ``children`` value.

        Returns:
            ``True`` when every item is a mapping with a string ``title``, a
            string ``url`` and ``children`` that are valid entries too.
        """
        return isinstance(entries, list) and all(
            isinstance(entry, dict)
            and isinstance(entry.get("title"), str)
            and isinstance(entry.get("url"), str)
            and DocsBuild.valid_entries(entry.get("children"))
            for entry in entries
        )

    @staticmethod
    def is_canonical(relative: str) -> bool:
        """Say whether ``relative`` is a plain relative address.

        Args:
            relative: An address below the documentation app's prefix, without
                its trailing slash.

        Returns:
            ``False`` for an absolute path or one with an empty, ``.`` or ``..``
            segment, which would otherwise name the same file by a second
            address, or a path on the disk.
        """
        return not relative.startswith("/") and all(
            segment not in ("", ".", "..") for segment in relative.split("/")
        )

    def contained_file(self, relative: str, within: str = "") -> Path | None:
        """Return the file ``relative`` names inside the build, or ``None``.

        Args:
            relative: An address relative to the build root.
            within: A folder of the build the file must also sit in; the whole
                build when empty. The file must stay inside the build as well,
                even when the folder is a link to somewhere else.

        Returns:
            The resolved path when it is a file inside the build, otherwise
            ``None``, including for an address the filesystem rejects.
        """
        try:
            boundary = (self.root / within).resolve()
            target = (self.root / relative).resolve()
            inside = target.is_relative_to(self.root) and target.is_relative_to(
                boundary
            )
            if inside and target.is_file():
                return target
        except (ValueError, OSError):
            pass
        return None
