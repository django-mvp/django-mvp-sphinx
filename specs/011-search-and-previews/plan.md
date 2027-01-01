# Implementation Plan: Get the documentation found by search engines and previewed well when shared

**Branch**: `011-search-and-previews` | **Date**: 2027-01-01 | **Spec**: [spec.md](spec.md)

## Summary

Three additions to the documentation app. A sitemap class the project adds to its own sitemaps,
listing the pages of the contents read from the build on disk. A small module that works out the
preview tags of one page (canonical address, Open Graph and card tags, description) from the
request, the page's title, the author's own tags and the page's front matter, which the page view
hands to the page template. Two attributes on the app: the preview image and the sitemap.

## Technical Context

**Language/Version**: Python 3.12+, Django 5.2, 6.0 and 6.1

**Primary Dependencies**: django-mvp (`mvp.utils.site_name`, `MountedApp.has_permission`),
`django.contrib.sitemaps` (shipped with Django), no new dependency

**Storage**: none. The docs build on disk is read on every request.

**Testing**: pytest with the suite's Sphinx builds (`tests/sphinx/`), BeautifulSoup for the head

**Target Platform**: a Django host project serving a Sphinx JSON docs build

**Project Type**: library

**Performance Goals**: none beyond reading the navigation file once per sitemap request

**Constraints**: never import Sphinx while serving (FR-004, FR-014); values escaped by the template
layer (Article V)

**Scale/Scope**: one sitemap section per documentation app; one section holds at most 50,000
addresses, Django's own limit, far above any documentation

## Constitution Check

- Article I: each requirement has a test, written first, in the file that mirrors its module.
- Article II and III: one new class for each computation, each with its own test. No base class, no
  registry. `PreviewTags` has two uses at once: every page and the test for it. Django's `Sitemap`
  is subclassed and not wrapped.
- Article IV: acceptance tests request the sitemap through Django's sitemap view and a page through
  the test client, as a host project does.
- Article V: no value is joined into markup by hand. The template writes each attribute through
  Django's escaping, as it does for the author's tags today. The sitemap's addresses go through
  Django's own sitemap template.
- Article VI: the README, the CHANGELOG fragment and the glossary land in the group that adds each
  name.
- Article VII: no dependency added. `django.contrib.sitemaps` is part of Django.
- Article VIII: the package writes no text a reader sees.

No violations.

## Design

### The preview tags (`mvp_sphinx/preview_tags.py`, new)

`PreviewTags` is given the request, the page's title as plain text, the author's tags (the list
`PageView.get_meta_tags` already returns), the page's front matter `meta`, the site's name and the
app's preview image. Its `canonical_url` is `request.build_absolute_uri(request.path)`. Its `tags()`
returns the tags of `og:url`, `og:site_name`, `og:type` (`article`), `og:title` (when the page has a
title), the description and `og:description` (when the page has a description), `og:image` (when the
app has an image) and `twitter:card`, each a dict of attributes like the author's, **leaving out any
tag whose `name` or `property` an author's tag already holds** (D4).

The page's description is the author's `description` tag's content when there is one, otherwise the
front matter's `description` when it is a non-blank string that is not the JSON of a list or
mapping (D5). The card is `summary_large_image` when the app has an image or the author's tags hold
an `og:image`, otherwise `summary` (D6). An image address is made absolute with
`build_absolute_uri`.

### The page view and template

`PageView.get_context_data` adds `canonical_url` and `preview_tags`. The site's name is
`MVP_CONFIG["site_name"] or mvp.utils.site_name(request)`: the configured name, otherwise the current
site's name, otherwise the host, as django-mvp names the site in its context processor and as the
spec's clarification asks. `page.html` writes
`<link rel="canonical" href="{{ canonical_url }}">` and one `<meta>` per preview tag in its `head`
block, **before** the author's tags, inside the same block. `search.html` does not extend
`page.html`, so the results page carries none (FR-013).

### The sitemap (`mvp_sphinx/sitemaps.py`, new)

`DocumentationSitemap` subclasses `django.contrib.sitemaps.Sitemap` and holds `app`.
`DocumentationApp.sitemap` is a method that returns a new `DocumentationSitemap` for the app, which
Django's views call once for each request (D2). `get_urls(page, site,
protocol)` builds the request for the site (D3), lists nothing when `app.has_permission` refuses it
or the build's navigation is unusable, and otherwise lists the front page then each distinct
address of the navigation file (D1). `location` is `app.address(path)`. `lastmod` is the modification time of the file that serves the address, found by a new
`DocsBuild.page_file(path)` that `DocsBuild.page()` also uses, so the two never disagree about which
file serves an address. Django's index view reads the page count and the latest modification before any site is
known, so `items()` returns an empty list when it has no site, which is one page and no time.

Nothing in either module imports Sphinx.

### The app

`DocumentationApp.preview_image: str = ""` (D7) and the `sitemap()` method, both documented in the class's
docstring.

### The demo

The demo adds `django.contrib.sitemaps`, and serves `sitemap.xml` with the user guide's sitemap and the staff
guide's, so the sitemap is there to read and the reader rule shows (the staff guide lists nothing
to an anonymous reader). The demo gives the user guide a preview image only if one already ships
in the demo's static files; none is added.

### Documentation

The README gets a section "Getting found and shared" after "Page metadata", its "Page metadata"
section says which tags the package writes beside the author's, its public surface lists
`DocumentationApp.preview_image` and `DocumentationApp.sitemap`, and the changelog fragment
`changelog.d/20270101_120000_search_and_previews.md` lists each story's addition under "Added".
`CONTEXT.md` gains **Preview tags** and **Sitemap**.

## Project Structure

```text
mvp_sphinx/
├── preview_tags.py     # new: the tags of one page
├── sitemaps.py         # new: the sitemap
├── docs_build.py       # page_file, split out of page()
├── mounted.py          # preview_image, sitemap()
├── views.py            # context: canonical_url, preview_tags
└── templates/mvp_sphinx/page.html
tests/
├── test_preview_tags.py   # new
├── test_sitemaps.py       # new
└── test_views.py          # new classes for the head of a page; TestPageMetadata's last test restated
demo/                       # settings, urls
tests/test_demo.py          # the demo guides' metadata reaches each head
README.md  CHANGELOG fragment  CONTEXT.md
```

## Dispatch groups

- **Group 1 (US1)**: the sitemap, the app's `sitemap`, the demo's route, README section, glossary
  entry and changelog line.
- **Group 2 (US2)**: `PreviewTags` with the canonical address, Open Graph address, site name, type,
  title and a summary card, the view and template, the author's tags winning, the results page
  bare; README and changelog.
- **Group 3 (US3)**: the preview image, the large card, and the description from the metadata or
  the front matter; README and changelog.

Groups run one after another on this branch's worktree: each edits `mounted.py` and the README.
