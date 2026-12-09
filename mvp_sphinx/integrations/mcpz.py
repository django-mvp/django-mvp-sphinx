"""Give a project's AI assistant its guides, through django-mcpz.

Imported only when a ``DocumentationApp`` is given an ``mcp_server``, so a
project without django-mcpz never imports it.
"""

from typing import TYPE_CHECKING, Any

import msgspec
from django.http import HttpRequest
from django.utils.text import format_lazy
from django.utils.translation import gettext_lazy as _
from django_mcpz.server import ToolError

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
        page: The page's path, as search returns it.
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
            params: The page's path, as search returns it.

        Returns:
            The page as Markdown, headed by its title.

        Raises:
            ToolError: The reader may not read the guide, it is not built, or
                it has no such page.
        """
        self.build(request)
        page = self.app.page_markup(params.page, request)
        if page is None:
            raise ToolError(_("There is no such page in this guide."))
        return f"# {page.title}\n\n{to_markdown(page.markup, lambda href: href)}"
