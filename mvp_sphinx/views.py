"""The views that render a page of the docs build, its search and its contents."""

import mimetypes
from typing import TYPE_CHECKING, Any
from urllib.parse import urljoin

from django.http import (
    FileResponse,
    Http404,
    HttpRequest,
    HttpResponse,
    HttpResponsePermanentRedirect,
)
from django.http.response import HttpResponseBase
from django.shortcuts import render
from django.urls import reverse
from django.utils.safestring import mark_safe
from django.utils.translation import gettext as _
from django.views import View
from django.views.generic import TemplateView
from flex_menu.renderers import get_renderer
from mvp.config import MVP_CONFIG
from mvp.utils import site_name
from mvp.views.base import PageMixin

from mvp_sphinx.docs_build import DocsBuild
from mvp_sphinx.examples import LiveExamples
from mvp_sphinx.extracts import plain_text
from mvp_sphinx.headings import PageHeadings
from mvp_sphinx.meta_tags import MetaTags
from mvp_sphinx.page_body import has_maths
from mvp_sphinx.preview_tags import PreviewTags
from mvp_sphinx.search import DocsSearch

if TYPE_CHECKING:
    from mvp_sphinx.mounted import DocumentationApp


class PageView(PageMixin, TemplateView):
    """Render the page a request names, inside the application shell.

    The documentation app binds itself through ``as_view(app=...)``, and the
    view reads the app's build directory on every request, so a rebuilt docs build
    is served without a restart.

    Attributes:
        app: The documentation app this view answers for.
    """

    template_name = "mvp_sphinx/page.html"
    app: "DocumentationApp" = None  # type: ignore[assignment]

    # A file answers with a streaming response, which is not an HttpResponse.
    def get(  # type: ignore[override]
        self, request: HttpRequest, *args: Any, **kwargs: Any
    ) -> HttpResponseBase:
        """Serve the file or page at the address, or redirect to its slashed form.

        An address without its trailing slash redirects permanently, query
        string kept, when the slashed address has a page; otherwise it is not
        found and the host's own 404 answers.

        Args:
            request: The request being served.
            *args: Positional URL arguments, unused.
            **kwargs: URL arguments; ``path`` is the address below the app's prefix.

        Returns:
            The file, the rendered page, or a permanent redirect.

        Raises:
            Http404: The docs build has no file or page at that address.
            json.JSONDecodeError: A page's file is not valid JSON, a server error.
        """
        build = DocsBuild(self.app.build_dir_for(request))
        path = kwargs.get("path", "")
        target = build.file(path)
        if target is not None:
            content_type = mimetypes.guess_type(target.name)[0]
            return FileResponse(
                target.open("rb"),
                content_type=content_type or "application/octet-stream",
            )
        page = build.page(path)
        if page is None:
            if path and not path.endswith("/") and build.page(f"{path}/") is not None:
                return HttpResponsePermanentRedirect(
                    request.get_full_path(force_append_slash=True)
                )
            raise Http404
        self.page_data = page
        # The body is the host's own docs build, trusted as it always was.
        markup = page.get("body", "")
        body = mark_safe(markup)  # noqa: S308
        body_parts = LiveExamples.parts(body)
        return self.render_to_response(
            self.get_context_data(
                page_data=page,
                body=body,
                has_maths=has_maths(markup),
                theme_stylesheet=self.app.theme_stylesheet(build),
                body_parts=body_parts,
                has_examples=any("example" in part for part in body_parts),
            )
        )

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        """Add the app's search address and whether the site's search stands in.

        Also adds the page's metadata, canonical address and preview tags,
        headings, neighbours, breadcrumbs and the address its source is edited
        at. The breadcrumbs are left in
        ``page.breadcrumbs`` for the shell's header to draw, with the app's icon
        on the front page's step. The front page's trail is the app's name
        alone, so it is emptied and the header draws none.
        """
        context = super().get_context_data(**kwargs)
        context["search_url"] = reverse(f"{self.app.namespace}:search")
        context["site_search"] = self.app.in_site_search()
        context["meta_tags"] = self.get_meta_tags()
        preview = PreviewTags(
            request=self.request,
            title=self.get_page_title(),
            author_tags=context["meta_tags"],
            site_name=MVP_CONFIG["site_name"] or site_name(self.request),
            meta=self.page_data.get("meta"),
            image=self.app.preview_image,
        )
        context["canonical_url"] = preview.canonical_url
        context["preview_tags"] = preview.tags()
        context["headings"] = self.get_headings()
        context["previous_page"] = self.get_neighbour("prev")
        context["next_page"] = self.get_neighbour("next")
        first, *rest = context["page"]["breadcrumbs"]
        context["page"]["breadcrumbs"] = (
            [{**first, "icon": self.app.icon}, *rest] if rest else []
        )
        context["edit_url"] = self.get_edit_url()
        return context

    def get_page_title(self) -> str:
        """Return the page's title as plain text, for the tab."""
        # Sphinx's general index and search pages carry no title.
        return plain_text(self.page_data.get("title", ""))

    def get_meta_tags(self) -> list[dict[str, str]]:
        """Return the metadata tags the page's author gave it, for its head.

        Sphinx also writes a ``viewport`` tag into every page. It is left out,
        because the application shell sets the viewport for every page of the site.

        Returns:
            The attributes of each tag, such as ``name`` or ``property`` and
            ``content``; empty when the page has none.
        """
        tags = MetaTags.from_markup(self.page_data.get("metatags") or "")
        return [tag for tag in tags if tag.get("name") != "viewport"]

    def get_headings(self) -> list[dict[str, Any]]:
        """Return the headings below the page's title, nested as the page nests them.

        Returns:
            The headings, each a dict with ``title``, ``anchor`` and ``children``;
            empty when the page has none.
        """
        return PageHeadings.from_toc(self.page_data.get("toc") or "")

    def get_edit_url(self) -> str:
        """Return where the page's source is edited, when the app links to it.

        Returns:
            The app's ``edit_url`` with the page's source file put in, or an
            empty string when the app sets none or the page has no source file,
            as for Sphinx's own pages.
        """
        source = ""
        if self.page_data.get("sourcename"):
            source = self.page_data.get("current_page_name", "") + self.page_data.get(
                "page_source_suffix", ""
            )
        return self.app.edit_address(source)

    def get_neighbour(self, key: str) -> dict[str, Any] | None:
        """Return the page before or after this one in reading order.

        Args:
            key: ``"prev"`` or ``"next"``, the keys Sphinx writes into a page's
                JSON.

        Returns:
            A dict with the neighbour's ``title`` and ``href`` under the app's
            own prefix, or ``None`` when the page has no such neighbour, as for
            the first and last pages, an orphan and Sphinx's own pages.
        """
        neighbour = self.page_data.get(key)
        if not neighbour:
            return None
        return {
            # The title comes from the host's own docs build, like the body.
            "title": mark_safe(neighbour["title"]),  # noqa: S308
            "href": urljoin(self.request.path, neighbour["link"]),
        }

    def get_breadcrumbs(self) -> list[dict[str, Any]]:
        """Return the trail from the app's front page down to this page.

        The front page's trail is the app's name alone. On any other page the
        app's name links to the front page, each parent links to its own page,
        and the page itself has no link.

        Returns:
            The breadcrumbs, each a dict with ``text`` and, except the last,
            ``href``.
        """
        if self.kwargs.get("path", "") == "":
            return [{"text": self.app.name}]
        crumbs: list[dict[str, Any]] = [
            {"text": self.app.name, "href": reverse(f"{self.app.namespace}:front_page")}
        ]
        for parent in self.page_data.get("parents", []):
            crumbs.append(
                {
                    "text": plain_text(parent["title"]),
                    "href": urljoin(self.request.path, parent["link"]),
                }
            )
        crumbs.append({"text": self.get_page_title()})
        return crumbs


class SearchView(PageMixin, TemplateView):
    """Render the results of a search of the documentation app's own pages.

    The documentation app binds itself through ``as_view(app=...)``, and every
    search reads the docs build as it is on disk, so a rebuilt docs build is
    searchable without a restart.

    Attributes:
        app: The documentation app this view answers for.
    """

    template_name = "mvp_sphinx/search.html"
    app: "DocumentationApp" = None  # type: ignore[assignment]

    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Render the pages holding the words of the ``q`` query parameter.

        Args:
            request: The request being served.
            *args: Positional URL arguments, unused.
            **kwargs: URL arguments, unused.

        Returns:
            The results page. Its ``results`` are ``None`` when the build has no
            usable search data, so the page can say search is unavailable.

        Raises:
            Http404: The docs build does not exist, as for every page address.
        """
        build = DocsBuild(self.app.build_dir_for(request))
        if not build.root.is_dir():
            raise Http404
        self.query = request.GET.get("q", "")
        found = DocsSearch(build).results(self.query)
        results = None
        if found is not None:
            results = [{**result, "href": self.href(result)} for result in found]
        return self.render_to_response(
            self.get_context_data(query=self.query, results=results)
        )

    def href(self, result: dict[str, str]) -> str:
        """Return the address of a result's page, at its section when it has one.

        Args:
            result: A result from ``DocsSearch.results``.

        Returns:
            The page's address under the documentation app, and ``#`` with the
            section's anchor when the result names one.
        """
        return self.app.address(result["path"], result["anchor"])

    def get_context_data(self, **kwargs: Any) -> dict[str, Any]:
        """Add the app's search address and whether the site's search stands in."""
        context = super().get_context_data(**kwargs)
        context["search_url"] = reverse(f"{self.app.namespace}:search")
        context["site_search"] = self.app.in_site_search()
        return context

    def get_page_title(self) -> str:
        """Return the title of the results page, naming the words searched for."""
        if self.query.strip():
            return _("Search: %(query)s") % {"query": self.query}
        return _("Search")

    def get_breadcrumbs(self) -> list[dict[str, Any]]:
        """Return the trail from the app's front page to the results page.

        Returns:
            The breadcrumbs: the app's name linking to its front page, then the
            results page itself.
        """
        return [
            {
                "text": self.app.name,
                "href": reverse(f"{self.app.namespace}:front_page"),
            },
            {"text": _("Search")},
        ]


class BranchView(View):
    """Answer with the pages under one entry of the contents, as sidebar markup.

    The sidebar asks for it the first time a reader opens an entry whose pages
    were not drawn with the page. The entry is named by its page address below
    the app's prefix, in the ``entry`` query parameter.

    Attributes:
        app: The documentation app this view answers for.
    """

    app: "DocumentationApp" = None  # type: ignore[assignment]

    def get(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponse:
        """Draw the entry's pages, each with its own pages closed.

        Args:
            request: The request being served.
            *args: Positional URL arguments, unused.
            **kwargs: URL arguments, unused.

        Returns:
            The entries' markup, drawn by the project's sidebar renderer.

        Raises:
            Http404: No entry with pages of its own has that address.
        """
        pages = self.app.menu.branch(request, request.GET.get("entry", ""))
        if pages is None:
            raise Http404
        return render(
            request,
            "mvp_sphinx/contents/branch.html",
            {"pages": pages, "renderer": get_renderer("sidebar")},
        )
