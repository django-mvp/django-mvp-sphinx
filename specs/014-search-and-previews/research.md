# Research: Get the documentation found by search engines and previewed well when shared

## Assumptions checked

Run on `main` at 9f154b3, 2026-11-17, before the spec gate.

- **Front matter reaches the docs build with no extension configured.** A scratch Sphinx project
  with `myst_parser` and `mvp_sphinx.navigation`, built with `sphinx-build -b json`. A page whose
  front matter is `description: A page about things.` writes it into the page's `meta` as
  `{"description": "A page about things.", ...}`, and its `metatags` holds only the viewport tag.
  A page with both a front matter `description` and `myst.html_meta.description` writes the front
  matter one into `meta` and the metadata one into `metatags` as a rendered `<meta>` tag, so the
  two are told apart when a page is served. Holds.
- **The author's metadata already reaches the head.** `PageView.get_meta_tags` reads `metatags`
  through `MetaTags.from_markup` and drops the viewport tag. `uv run pytest tests -k meta` is green
  (7 passed). The demo guide's front page sets `.. meta::` metadata, and its build
  carries it in `metatags`. Holds.
- **The site's name is available from django-mvp.** The installed django-mvp has
  `MVP_CONFIG["site_name"]` (default `None`) and `mvp.utils.site_name(request)`, which gives the
  current site's name and otherwise the request's host and never reads the configured name. django-mvp's
  context processor uses `MVP_CONFIG["site_name"] or site_name(request)` (`mvp/context_processors.py:48-49`),
  and the preview tags do the same. Holds.
- **Django's sitemap framework takes a site, not a request.** `Sitemap.get_urls(page, site,
  protocol)` is called with the `Site` (or `RequestSite`) the sitemap is served for, and `items()`
  takes no arguments. A documentation app whose `build_dir` is a function of the request has no
  request to call it with inside the sitemap. This is a planning question, not a defect: the build
  has to be chosen from the site the sitemap is given (User Story 1, scenario 9). The demo installs
  `django.contrib.sites` and its middleware, so the demo can serve a sitemap.
- **The results page is a template of its own.** `mvp_sphinx/search.html` does not extend
  `mvp_sphinx/page.html`, so tags added to the page template do not reach it (FR-013). Holds.

## Checked again on main at 1c6b65e, 2027-01-01

- **A front matter value that is not text reaches `meta` as a JSON string.** A scratch build with
  `description: [a, b]` wrote `'["a", "b"]'` into the page's `meta`, and Sphinx's own `wordcount`
  sits in `meta` as a mapping. A description is therefore read only when it is a string, and a
  string that is valid JSON for a list or a mapping is the mark of a value that was not text.
- **Django's sitemap view builds one instance per request from a class, and the index view reads
  the page count before any site is known.** `django.contrib.sitemaps.views` calls a callable
  section to get its instance, so a class bound to the documentation app gives each request a fresh
  object. `Sitemap.get_urls(page, site, protocol)` is the only call that is handed the site, so the
  build for a site is chosen there.
- **Every page of the contents is a page the package serves.** `DocsBuild.navigation()` lists each
  page once per place it appears, including entries a contents group hides from the sidebar, each
  with its address below the app's prefix. The front page is not an entry.
- **The head already ends with the author's tags.** `mvp_sphinx/page.html` writes `meta_tags` at the
  end of its `head` block. `tests/test_views.py::TestPageMetadata` pins that a page with no
  metadata carries exactly the host's own tags, which spec 001 now restates.

## What already exists

Searched `mvp_sphinx/`, `tests/` and the installed `mvp`, `django.contrib.sitemaps`, and
`django.contrib.sites` for each new piece.

- **Sitemap of the pages** (new `mvp_sphinx/sitemaps.py`): `django.contrib.sitemaps.Sitemap` is
  the base, with `DocsBuild.navigation()` for the pages and `DocumentationApp.has_permission` for
  the reader rule. Nothing in the package lists pages with their files' times. New code subclasses
  Django's class and reads what `DocsBuild` already reads.
- **Preview tags** (new `mvp_sphinx/preview_tags.py`): `MetaTags.from_markup` reads the author's
  tags and `mvp.utils.site_name` names the site. Nothing writes Open Graph tags. The class is the
  computation that combines them and is tested by itself, as `MetaTags` is.
- **The file that serves an address** (new `DocsBuild.page_file`): `DocsBuild.page()` already
  chooses among `index.fjson` and `<path>.fjson` candidates. The choice is split out and reused, never
  written twice.
- **A request for a site's sitemap**: built by hand from the `Site`'s domain, as Django's own
  `RequestSite` is. Nothing in the package or in django-mvp builds one.
- **A page's description from front matter**: `page_data["meta"]` is already in the view's context
  (spec 001 US6). Only the choice between it and the metadata is new.
- **Absolute addresses**: `HttpRequest.build_absolute_uri`, as Django gives it. No helper is added.
- **A preview image setting**: a plain attribute on `DocumentationApp`, as `edit_url` is.
