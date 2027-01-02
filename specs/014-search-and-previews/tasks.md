---
description: "Task list for getting the documentation found by search engines and previewed well when shared"
---

# Tasks: Get the documentation found by search engines and previewed well when shared

**Input**: `specs/014-search-and-previews/` (spec.md, plan.md, research.md, decisions.md)

**Format**: `[ID] [Story] Description`. Tests come first in every story and fail first.

## Phase 1: User Story 1 — A developer lists the documentation in the site's sitemap (P1)

**Goal**: One sitemap entry in the project's sitemaps lists every page of the docs.

**Independent Test**: A test build with a front page, two contents groups and a page left out of the
contents, read through Django's sitemap view.

### Group 1

- [x] T001 [US1] Write the failing tests in `tests/test_sitemaps.py` for scenarios 1 to 10: each page once at the address the app serves and every address answered with a page, the mount prefix, pages left out of the contents, the page's file's time as its last modification, an anonymous-refusing reader rule giving nothing, a missing build giving nothing with the site's sitemap still rendering, a rebuild without a restart, two apps each listing their own, a per-site `build_dir`, the app's sitemap as a section of Django's sitemap index (one page, answered 200), and no Sphinx import. The per-site test removes `SITE_ID`, creates a `Site` row for each host and allows those hosts (FR-001 to FR-004)
- [x] T002 [US1] Split `DocsBuild.page_file` out of `DocsBuild.page()` in `mvp_sphinx/docs_build.py`, and add `mvp_sphinx/sitemaps.py` with `DocumentationSitemap` and the `DocumentationApp.sitemap` method in `mvp_sphinx/mounted.py`, with their docstrings (D1, D2, D3, D9)
- [x] T003 [US1] Serve `sitemap.xml` from the demo: `django.contrib.sitemaps` in `demo/settings.py` and the route with both guides in `demo/urls.py`
- [x] T004 [US1] Add the README section "Getting found and shared" with the sitemap part, the public surface entry for `DocumentationApp.sitemap`, what the sitemap's request carries (D10), the `CONTEXT.md` term **Sitemap**, and the changelog fragment `changelog.d/20270101_120000_search_and_previews.md`

## Phase 2: User Story 2 — A reader shares a link to a page and the preview shows that page (P1)

**Goal**: Every page carries a canonical link and Open Graph and card tags that yield to the author's.

**Independent Test**: Pages with a title and no metadata, with their own `og:title`, and Sphinx's general
index, each requested with and without a query string.

### Group 2

- [x] T005 [US2] Write the failing tests in `tests/test_preview_tags.py` for `PreviewTags` (absolute canonical address without the query string, site name, type, title as plain text, none without a title, the author's tag by `name` or by `property` keeping the package's out, escaping once) and in `tests/test_views.py` for the head of a served page (scenarios 1 to 9, the results page bare, one canonical link and one tag of each name, a per-app prefix on the address) and one test that sets `MVP_CONFIG["site_name"]` and expects it as the Open Graph site name (D8), and in `tests/test_demo.py` one collected test over the existing guide pages checking that every tag the page's build metadata holds, less the viewport, is in its head as written (SC-005) (FR-005 to FR-009, FR-012, FR-013)
- [x] T006 [US2] Restate `TestPageMetadata.test_a_page_without_metadata_adds_no_tags` in `tests/test_views.py`: a page with no metadata carries the host's tags and the preview tags, and no others
- [x] T007 [US2] Add `mvp_sphinx/preview_tags.py` (the site's name from D8), the view's `canonical_url` and `preview_tags`, and the page template's canonical link and tags (D4)
- [x] T008 [US2] Update the README's "Page metadata" section and the getting-found section for the tags the package writes beside the author's, the `CONTEXT.md` term **Preview tags**, and the changelog fragment

## Phase 3: User Story 3 — A developer gives the documentation's previews an image and its pages a description (P2)

**Goal**: An app's preview image reaches every page's preview; a front matter description fills both descriptions.

**Independent Test**: An app with an image and one without, and pages with a front matter
description, a metadata description, both and neither.

### Group 3

- [x] T009 [US3] Write the failing tests for scenarios 1 to 8 and the edge cases in `tests/test_preview_tags.py` and `tests/test_views.py`: the image absolute or made absolute from a path, a large card with an image and a summary card without, the description from the metadata first and the front matter second filling both descriptions, each subject to the author's own tag, a blank or non-text front matter description ignored, two apps with one image (FR-008, FR-010, FR-011)
- [x] T010 [US3] Add `DocumentationApp.preview_image` in `mvp_sphinx/mounted.py` and the image, the large card and the description in `mvp_sphinx/preview_tags.py` (D5, D6, D7)
- [x] T011 [US3] Document `preview_image` and the front matter description in the README, the public surface and the changelog fragment
