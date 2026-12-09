"""Give a project's AI assistant its guides, through django-mcpz.

Imported only when a ``DocumentationApp`` is given an ``mcp_server``, so a
project without django-mcpz never imports it.
"""

from typing import TYPE_CHECKING, Any
from urllib.parse import quote, unquote, urlsplit

import msgspec
from django.http import HttpRequest
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _
from django_mcpz.server import ToolError
from mvp.mounted import MountedApp

from mvp_sphinx.docs_build import DocsBuild
from mvp_sphinx.markdown import to_markdown
from mvp_sphinx.search import DocsSearch

if TYPE_CHECKING:
    from mvp_sphinx.mounted import DocumentationApp


class SearchArgs(msgspec.Struct):
    """What the search tool is called with.

    Attributes:
        query: The words to look for.
    """

    query: str


class ReadArgs(msgspec.Struct):
    """What the read tool is called with.

    Attributes:
        page: The page's path, as search returns it, or its address on the
            site with or without host, anchor or trailing slash. Empty for the
            guide's contents.
    """

    page: str = ""


class GuideTools:
    """The search and read tools of one documentation app, on one MCP server.

    The tools are registered when the instance is created.

    Args:
        app: The documentation app whose guide the tools serve.
        server: The django-mcpz ``MCPServer`` to register them on.

    Raises:
        ImproperlyConfigured: The server already holds a tool of the same name,
            which is what two guides under one namespace come to.
    """

    # First path segments of the pages Sphinx generates, which hold no section of
    # the guide's own and so cannot be read.
    GENERATED = ("_modules", "genindex", "py-modindex", "search")

    def __init__(self, app: "DocumentationApp", server: Any) -> None:
        self.app = app
        self.server = server
        search_name, read_name = self.names(app.namespace)
        about = app.description or app.name
        server.tool(
            name=search_name,
            description=format_lazy(_("Search the guide: {about}"), about=about),
            read_only=True,
            idempotent=True,
            open_world=False,
        )(self.search)
        server.tool(
            name=read_name,
            description=format_lazy(
                _("Read a page of the guide, as Markdown: {about}"), about=about
            ),
            read_only=True,
            idempotent=True,
            open_world=False,
        )(self.read)

    @staticmethod
    def names(namespace: str) -> tuple[str, str]:
        """Return the names of a guide's search and read tools.

        Args:
            namespace: The documentation app's namespace.

        Returns:
            ``("search_guides", "read_guide")`` for ``docs``, and otherwise
            ``search_<namespace>_guides`` and ``read_<namespace>_guide``, with
            each hyphen and full stop turned into an underscore.
        """
        if namespace == "docs":
            return ("search_guides", "read_guide")
        safe = namespace.replace("-", "_").replace(".", "_")
        return (f"search_{safe}_guides", f"read_{safe}_guide")

    def build(self, request: HttpRequest) -> DocsBuild:
        """Return the build that serves ``request``, once the reader may read it.

        Args:
            request: The assistant's request.

        Returns:
            The docs build for the request.

        Raises:
            ToolError: The reader rule refuses the request, or the build has no
                ``globalcontext.json``.
        """
        if not self.app.has_permission(request):
            raise ToolError(_("This guide is not available to you."))
        build = DocsBuild(self.app.build_dir_for(request))
        if not (build.root / DocsBuild.CONTEXT_FILE).is_file():
            raise ToolError(_("This guide has not been built."))
        return build

    def search(self, request: HttpRequest, params: SearchArgs) -> dict[str, Any]:
        """Search the guide, as the assistant's search tool.

        Args:
            request: The assistant's request.
            params: The query.

        Returns:
            ``{"results": [...]}``, one entry per matching page with its
            ``title``, its ``path`` (with ``#anchor`` when the match is in a
            section) and a ``passage``. The list is empty when nothing matches.

        Raises:
            ToolError: The reader may not read the guide, or it is not built.
        """
        found = DocsSearch(self.build(request)).results(params.query)
        if found is None:
            raise ToolError(_("This guide has not been built."))
        return {
            "results": [
                {
                    "title": hit["title"],
                    "path": f"{hit['path']}#{hit['anchor']}"
                    if hit["anchor"]
                    else hit["path"],
                    "passage": hit["passage"],
                }
                for hit in found
            ]
        }

    def read(self, request: HttpRequest, params: ReadArgs) -> str:
        """Read a page of the guide, as the assistant's read tool.

        Args:
            request: The assistant's request.
            params: The page's path or address, or nothing for the contents.

        Returns:
            The page as Markdown, headed by its title, or the guide's contents
            as a nested list of ``[title](path)`` when no page is given.

        Raises:
            ToolError: The reader may not read the guide, it is not built, it
                has no such page, or the address belongs to another guide.
        """
        build = self.build(request)
        if not params.page.strip():
            return self.contents(build)
        address = self.page_address(params.page.strip(), request)
        page = self.app.page_markup(address, request)
        if page is None and "#" in address:
            # The anchor may name a place in the page that is not a section.
            page = self.app.page_markup(address.partition("#")[0], request)
        if page is None:
            raise ToolError(_("There is no such page in this guide."))
        body = to_markdown(page.markup, lambda href: self.link(href, build, request))
        return f"# {page.title}\n\n{body}"

    def locate(
        self, path: str, request: HttpRequest
    ) -> tuple["DocumentationApp | None", str]:
        """Find the guide a site path belongs to, and the path below its prefix.

        Args:
            path: A path on the site, starting with ``/``.
            request: The assistant's request.

        Returns:
            The guide whose prefix is the longest one ``path`` starts with, among
            this guide and the others on the same server, and the rest of the
            path. ``None`` and the whole path when no guide's prefix matches.
        """
        found = [(self.app.address(""), self.app)]
        for mount in MountedApp.mounts(request):
            other = mount.app
            if (
                other is not self.app
                and hasattr(other, "mcp_server")
                and other.mcp_server is self.server
            ):
                found.append((other.address(""), other))
        for prefix, app in sorted(found, key=lambda pair: len(pair[0]), reverse=True):
            if path.startswith(prefix):
                return app, path[len(prefix) :]
        return None, path

    def page_address(self, given: str, request: HttpRequest) -> str:
        """Turn what the assistant passed to read into a page address of this guide.

        Args:
            given: A page path, or a site address with or without host and anchor.
            request: The assistant's request.

        Returns:
            The path below this guide's prefix, with ``#`` and the anchor when
            there was one. The front page is the empty string.

        Raises:
            ToolError: The address is another guide's, or no guide's.
        """
        parts = urlsplit(given)
        path = unquote(parts.path)
        if parts.scheme or parts.netloc or path.startswith("/"):
            app, path = self.locate(path, request)
            if app is None:
                raise ToolError(_("There is no such page in this guide."))
            if app is not self.app:
                raise ToolError(
                    format_lazy(
                        _("That page is in another guide: read it with {tool}."),
                        tool=self.names(app.namespace)[1],
                    )
                )
        if path.rstrip("/") == "index":
            path = ""
        return f"{path}#{parts.fragment}" if parts.fragment else path

    def link(self, href: str, build: DocsBuild, request: HttpRequest) -> str:
        """Return what a link in a page becomes for the assistant.

        Args:
            href: An address from the page, a path on the site when it was
                relative.
            build: The docs build the page was read from.
            request: The assistant's request.

        Returns:
            The page path, with its anchor, for a page of this guide, and the
            full address for a file of the guide, a page Sphinx generates (the
            source listings and the indexes) that the read tool cannot read, a
            page of another guide, or anything outside the site.
        """
        parts = urlsplit(href)
        if parts.scheme or parts.netloc or not parts.path.startswith("/"):
            return href
        app, rest = self.locate(unquote(parts.path), request)
        if (
            app is not self.app
            or build.file(rest) is not None
            or rest.split("/", 1)[0] in self.GENERATED
        ):
            return request.build_absolute_uri(href)
        path = quote(rest) if rest else "index"
        return f"{path}#{parts.fragment}" if parts.fragment else path

    def contents(self, build: DocsBuild) -> str:
        """Return the guide's contents as a nested Markdown list.

        Args:
            build: The docs build to read the contents of.

        Returns:
            One ``[title](path)`` item for the front page, then one for each
            page in the guide's navigation, indented under the page above it.
        """
        lines = [f"- [{build.front_page_title() or self.app.name}](index)"]

        def add(entries: list[dict[str, Any]], depth: int) -> None:
            for entry in entries:
                lines.append(f"{'  ' * depth}- [{entry['title']}]({entry['url']})")
                add(entry["children"], depth + 1)

        for group in build.navigation() or []:
            add(group["entries"], 0)
        return "\n".join(lines) + "\n"
