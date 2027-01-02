"""The documentation app's pages, as a section of the site's sitemap."""

from datetime import UTC, datetime
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any

from django.conf import settings
from django.contrib.auth.models import AnonymousUser
from django.contrib.sitemaps import Sitemap
from django.core.handlers.wsgi import WSGIRequest
from django.http import HttpRequest
from django.http.request import split_domain_port
from django.utils.translation import get_language

from mvp_sphinx.docs_build import DocsBuild

if TYPE_CHECKING:
    from mvp_sphinx.mounted import DocumentationApp


class DocumentationSitemap(Sitemap):
    """The front page and every page of the contents of one documentation app.

    Each page is listed once, at the address the app serves it at, with the
    time its file in the docs build was last written. The sitemap lists nothing
    when the app's reader rule turns an anonymous reader away, or when the docs
    build is missing or its navigation file is unusable.

    Build one with ``DocumentationApp.sitemap()``. Django's sitemap views
    make one for each request. It reads the docs build as it is when
    ``get_urls()`` is called, so a rebuild needs no restart, and it never
    imports Sphinx.

    Args:
        app: The documentation app whose pages are listed.
    """

    def __init__(self, app: "DocumentationApp") -> None:
        self.app = app
        self.files: dict[str, Path] = {}

    def get_urls(
        self, page: int | str = 1, site: Any = None, protocol: str | None = None
    ) -> list[dict[str, Any]]:
        """Return the entries of one page of the sitemap for ``site``.

        The app's reader rule and its choice of build are asked about a request
        made for the site. It carries the site's domain as its host, the
        protocol as its scheme, an anonymous user and the active language, and
        nothing else.

        Args:
            page: The page of the sitemap, counted from 1.
            site: The site the sitemap is for, a ``Site`` or a ``RequestSite``.
            protocol: The protocol the sitemap was requested with.

        Returns:
            The entries Django writes, each with its address and last
            modification.
        """
        protocol = self.get_protocol(protocol)
        self.files = self.page_files(self.request_for(self.get_domain(site), protocol))
        return super().get_urls(page=page, site=site, protocol=protocol)

    def items(self) -> list[str]:
        """Return the address of each page found by the last ``get_urls()`` call.

        Django's index view asks before any site is known, and is then given
        no pages, which is one page of the sitemap and no time.

        Returns:
            The addresses below the app's prefix, the front page's first.
        """
        return list(self.files)

    def location(self, item: str) -> str:
        """Return the address the app serves a page at.

        Args:
            item: The page's address below the app's prefix.

        Returns:
            The address, with the app's prefix.
        """
        return self.app.address(item)

    def lastmod(self, item: str) -> datetime:
        """Return when a page's file in the docs build was last written.

        Args:
            item: The page's address below the app's prefix.

        Returns:
            The file's modification time.
        """
        return datetime.fromtimestamp(self.files[item].stat().st_mtime, tz=UTC)

    def page_files(self, request: HttpRequest) -> dict[str, Path]:
        """Return the file that serves each page ``request`` may be shown.

        Args:
            request: The request made for the site.

        Returns:
            The front page's file and the file of each distinct address in the
            navigation file, by address. Empty when the app's reader rule
            refuses ``request`` or the navigation file is unusable.
        """
        if not self.app.has_permission(request):
            return {}
        build = DocsBuild(self.app.build_dir_for(request))
        groups = build.navigation()
        if groups is None:
            return {}
        addresses: dict[str, None] = {"": None}
        pending = [entry for group in groups for entry in group["entries"]]
        while pending:
            entry = pending.pop(0)
            addresses[entry["url"]] = None
            pending.extend(entry["children"])
        found = {address: build.page_file(address) for address in addresses}
        return {address: file for address, file in found.items() if file is not None}

    @staticmethod
    def request_for(domain: str, protocol: str) -> HttpRequest:
        """Return the request a reader of the site's sitemap would have made.

        Args:
            domain: The site's domain, with its port if it has one.
            protocol: ``"http"`` or ``"https"``.

        Returns:
            An anonymous request for the site's front page in the active
            language.
        """
        host, port = split_domain_port(domain)
        request = WSGIRequest(
            {
                "REQUEST_METHOD": "GET",
                "PATH_INFO": "/",
                "SERVER_NAME": host,
                "SERVER_PORT": port or ("443" if protocol == "https" else "80"),
                "HTTP_HOST": domain,
                "wsgi.url_scheme": protocol,
                "wsgi.input": BytesIO(),
            }
        )
        request.user = AnonymousUser()
        request.LANGUAGE_CODE = get_language() or settings.LANGUAGE_CODE
        return request
