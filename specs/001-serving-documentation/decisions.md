# FS-001 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/001-serve-pages/decisions.md (all of it: the opening, "Starting point for the plan", D1 to D22 and the heading "Decisions made while planning")
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/001-serve-pages/spec.md (its Clarifications, session 2026-09-30, every question and answer; "Where the code differs" also quotes its FR-008, FR-013 and two of its Assumptions)

Each section below keeps its own numbers, and every one of them belongs to old specification 001 (serving pages), the one this spec was built from and named in each section's "From 001." line: a D-number is one of its decisions, an R-number from R1 to R6 a section of its research, an FR- or SC-number one of its requirements or success criteria, and "User Story n" or "US1" to "US6" one of its stories, which are not this spec's US-numbers. A T-number names a task in 001's task list, and DR-, COR- and SEC-numbers name findings of the reviews made while it was planned and built. A file named beside the text (`spec.md`, `plan.md`, `research.md`) belonged to 001's own folder. Issue numbers are this repository's: #4 is the issue 001 was written for, #5 the contents in the sidebar (FS-002), #6 On this page and previous and next (FS-003), #7 the styling of page content (FS-004), #8 the README quickstart and the demo (FS-013), #9 who may read (FS-006) and #10 search (FS-007). An "Article" is an article of `CONSTITUTION.md`, and G3 a goal in `GOALS.md`. The text was written before and while the feature was built; what the code does now where it differs is in "Where the code differs", below.

## How these decisions were taken

From 001.

Each entry is a point the issue left open, the reading the specification takes, and why. Any of
them can be reversed when the specification is reviewed.

### Starting point for the plan

A working prototype of this feature exists on the `wip/sphinx-docs-in-sidebar` branch of
[django-mvp](https://github.com/django-mvp/django-mvp), under `mvp/integrations/sphinx_view/`,
`mvp/templates/mvp/sphinx_view/` and `demo/sphinx_docs/`. It was built inside django-mvp as a
mounted app on top of django-sphinx-view, and the maintainer reviewed it favourably. This package
drops the django-sphinx-view dependency and owns its view (docs/brainstorm.md), so the plan may
start from the prototype but not from its dependency. Where the issue is silent, the prototype's
behaviour is the default reading, and the entries below follow it unless they say otherwise.

### Decisions made while planning

D13 to D22 below were taken while planning and building; D1 to D12 when the spec was written.

## What a docs build needs

From 001.

### Clarification, session 2026-09-30

- Q: Does serving pages require the one line of Sphinx configuration from G3? → A: No. A plain
  `sphinx-build -b json` build is enough to serve pages. The configuration line adds the navigation
  file, which the contents feature (#5) reads. Integrated into FR-002.

### D1. No Sphinx configuration needed to serve pages

**Ambiguous:** G3 promises "a mount and one line in the Sphinx config". It wasn't clear whether
this feature needs that line.

**Chosen:** No. A plain `sphinx-build -b json` build is enough to serve pages (FR-002). The
configuration line adds the navigation extension, which writes the navigation file. Only the
contents in the sidebar (#5) reads that file.

**Why:** Each feature then asks only for what it uses, and the pages can be tried on any existing
JSON build.

**ADR:** none — a property of what this feature needs from the build; #5 records its own configuration need

## A missing build, and reading the build on every request

From 001.

### Clarification, session 2026-09-30

- Q: What does a documentation app do before its docs build exists, for example on a fresh
  checkout that hasn't built the docs yet? → A: The site starts and every other page works. Each
  address under the documentation app answers with the site's ordinary not-found response until the
  build appears, and the first request after it appears is served from it, with no restart.
  Integrated into FR-011 and User Story 3.

### D2. A missing build is not found, never a failed start

**Ambiguous:** What a documentation app does when its build directory doesn't exist yet.

**Chosen:** The site starts normally. Every address under the app answers with the ordinary
not-found response, and the first request after the build appears is served from it (FR-011,
FR-012).

**Why:** The build is produced outside the site and often after it, on a fresh checkout or in a
deploy step. Refusing to start would take the whole site down over optional documentation, and a
startup check would also go stale when the build is removed later.

**ADR:** docs/adr/0001-read-the-docs-build-per-request-and-serve-only-images-and-downloads.md

## What is served as a file, and the boundary of the build

From 001.

### Clarification, session 2026-09-30

- Q: Which files in the docs build besides pages can a reader fetch? → A: Only the images and
  downloads Sphinx copies into the build for pages to link to. Everything else in the build, such
  as page data files, the build environment and the navigation file, is never served as a file,
  and no address can reach outside the build's image and download folders. Integrated into FR-007
  and FR-008.

### D3. Only images and downloads are served as files

**Ambiguous:** The issue says the images and downloads a page links to should work. It says
nothing about the rest of the build.

**Chosen:** Only the build's image and download folders are served as files. Nothing else in the
build, and nothing outside those folders, can be fetched by any address (FR-007, FR-008).

**Why:** The build also holds page data, the pickled build environment and the navigation file,
and none of those is for readers. The prototype's first version let `_images/../environment.pickle`
through before it was fixed, so the boundary is a stated requirement with its own scenarios
(User Story 2, scenarios 4 and 5).

**ADR:** docs/adr/0001-read-the-docs-build-per-request-and-serve-only-images-and-downloads.md

### D16. Page lookups are confined to the build like file lookups are

**Chosen:** The page lookup resolves its candidate `.fjson` and refuses anything outside the
build directory, the same check the file lookup makes against its folder.

**Why:** The prototype's upstream view joined the address onto the build directory unchecked, so
`../` could read any `.fjson` file on the disk. Only `.fjson` files were reachable and they are
rendered, not returned, but nothing about a page address should reach outside the build.

**ADR:** docs/adr/0001-read-the-docs-build-per-request-and-serve-only-images-and-downloads.md

## The page heading, the tab and the breadcrumbs

From 001.

### Clarification, session 2026-09-30

- Q: What name identifies the documentation in the browser tab and the breadcrumbs? → A: The
  documentation app's name. It has a default, and the host project can give each documentation app
  its own. Integrated into FR-004, FR-005 and FR-015.

### D4. The page's own title is the single page heading

**Ambiguous:** Sphinx's page body always opens with the document's title as a heading, and the
application shell can also draw a page title.

**Chosen:** The page has exactly one top-level heading, carrying the page's title (FR-004).

**Why:** Two top-level headings saying the same thing would fail an accessibility review. The
prototype kept the document's own heading, restyled to match the site's other page titles. How it
looks is left to the plan.

**ADR:** none — a template detail of this feature, stated in the template itself

### D5. The documentation app's name heads the breadcrumbs and the tab

**Ambiguous:** What "breadcrumbs back to the front page" start with, and what names the docs in
the browser tab.

**Chosen:** The documentation app's name, which has a default and can be set per app (FR-005,
FR-015). The breadcrumbs then pass through the page's parents to the page itself. The front page's
breadcrumbs hold the app's name alone.

**Why:** django-mvp's mounted apps already name themselves in the tab and breadcrumbs, and the
prototype followed that. A host with two documentation apps needs to tell them apart.

**ADR:** none — follows django-mvp's own mounted-app title rule

## Finding the documentation, and several documentation apps

From 001.

### D6. The menu entry is part of this feature

**Ambiguous:** The issue doesn't mention how readers find the docs, and #8 and #9 both refer to "the
menu entry" without saying which feature provides it.

**Chosen:** This feature provides a menu entry the host adds to its own menu, leading to the front
page (FR-014, User Story 4).

**Why:** Without it the pages are only reachable by typing their address, and #9's rule that
excluded readers don't see "the menu entry" needs an entry to exist first. The prototype offered it
the same way.

**ADR:** none — local to this feature

### D7. Several documentation apps side by side

**Ambiguous:** The issue speaks of one docs build.

**Chosen:** A host can mount several documentation apps, each with its own prefix, build and name,
and none affects another (FR-016).

**Why:** CONTEXT.md and CONSTITUTION.md Article XII both say a project needing two builds mounts two
documentation apps. That only works if this feature allows more than one.

**ADR:** none — Django's instance namespaces already decide how several mounts coexist; the requirement is FR-016

### D15. Every documentation app has its own namespace

**Chosen:** `DocumentationApp` has a `namespace` attribute, `docs` by default. A host mounting a
second app gives it a different one. The app's empty sidebar menu is named from it.

**Why:** Two mounts under one instance namespace make `reverse()` pick one of them for both (Django
warns with `urls.W005`), and django-flex-menus registers every `Menu` by a global name. Deriving
both from one attribute the host already sets for the second app keeps FR-016 to one keyword.

**ADR:** none — follows from Django's instance namespaces; documented in the README

## Addresses

From 001.

### D8. The trailing-slash redirect is permanent, keeps the query string, and skips files

**Ambiguous:** The issue says a missing trailing slash "should find the page".

**Chosen:** A permanent redirect to the slashed address, keeping any query string. Image and
download addresses are never redirected (FR-009).

**Why:** This matches Django's own trailing-slash behaviour. Pages must live at slashed addresses
for the relative links Sphinx writes into them to resolve, and a file address with a slash
appended would no longer name the file.

**ADR:** none — Django's own APPEND_SLASH behaviour, nothing a reader would ask about

### D14. A slashless address redirects only when the slashed one is a page

**Chosen:** The trailing-slash redirect fires only when the slashed address has a page behind it.
A slashless address with nothing behind it is not found straight away.

**Why:** That is how Django's own `APPEND_SLASH` behaves, and it keeps FR-010 true for
slashless typos: redirecting first would answer an unknown address with a 301 and then a 404.

**ADR:** none — matches Django's APPEND_SLASH

### D9. A page file that can't be read is a server error

**Ambiguous:** What happens when a page's data file exists but can't be read as page data.

**Chosen:** It fails loudly, as a server error (Edge Cases).

**Why:** A corrupt file is a broken build, and the host project needs to see it in its error
reporting. Answering "not found" would hide the fault behind a response that looks like a typo.

**ADR:** none — local to the view; the docstring states it

### D12. Sphinx's own index and search pages get no special handling

**Chosen:** If the build contains Sphinx's general index or search page, they are served like any
other page. Nothing makes them work as an index or a search.

**Why:** Search is #10. A working general index hasn't been asked for, and it would need its own
feature request.

**ADR:** none — nothing built

### D21. Review fixes

**Chosen:** Fixed in the one review cycle, directly (each a few lines, test first):

- COR-001 (high): Sphinx's general index and search pages carry no `title`, and answered 500.
  The title now defaults to empty, and both answer 200 (spec Edge Cases, D12).
- SEC-001 (medium): an address that was an absolute filesystem path reached the build when it
  pointed inside it. It could reveal where the build sits on disk, and at a root mount the
  slash redirect sent a browser off-site. Addresses with an absolute path or an empty, `.` or `..`
  segment are now refused before any lookup, for pages and files alike.
- COR-002 (low): `index/`, `a/index/` and `a//` rendered a page at a second address, where its
  relative links break. A page now has its one address only.

**Why:** All three were reachable from the package's own surface, and each fix is a guard at the
point every lookup already passes through.

**ADR:** none — tightens the boundary docs/adr/0001 already states

## The page body

From 001.

### D11. The page body is trusted HTML

**Chosen:** A page's body is displayed as the HTML Sphinx wrote, without escaping.

**Why:** The docs build is produced by the host project's own tooling from its own sources, the
same trust level as its templates. Escaping it would break every page. Uploading builds through
the site, the case where this would be unsafe, is ruled out by CONSTITUTION.md Article XII.

**ADR:** none — the trust boundary is CONSTITUTION Article XII (no uploaded builds)

### D13. The page body sits in the shell's `prose` styles

**Chosen:** The body is wrapped in an `<article>` carrying the `prose` class django-mvp's
stylesheet already emits. No stylesheet of this package's own, and no styling of Sphinx-specific
markup.

**Why:** Without it the shell's CSS reset leaves headings, lists and paragraphs indistinguishable,
and the maintainer's look at the running page would judge an unreadable page. `prose` is the host's own typography, so
Article XIII holds. Admonitions, code blocks and tables are #7's (D10).

**ADR:** none — a styling choice #7 will revisit

## What this feature leaves to others

From 001.

### Clarification, session 2026-09-30

- Q: Who may read the pages? → A: This feature adds no access rule of its own. Anyone the host
  project's existing configuration lets reach the address can read the page. Choosing who may read
  is #9. Recorded under Assumptions.

### D10. No access rule and no styling in this feature

**Chosen:** The pages are readable by whoever the host's existing configuration lets through
(access is #9). This feature adds no styling of Sphinx's markup (#7), and no contents, On this
page, or previous and next links (#5, #6).

**Why:** Each has its own feature request, and each depends on this one. Folding any of them in
would make this feature wait on decisions that belong to them.

**ADR:** none — scope split between features, recorded in their specs

## Building the tests and the demo with Sphinx

From 001.

### D17. Tests and the demo build real docs with Sphinx

**Chosen:** Sphinx is added to the development dependency group. The suite builds its fixture docs
with it once per session, and the demo's guide is built with it. The package never imports it.

**Why:** A hand-written `.fjson` fixture would drift from what Sphinx writes. Article VII's
"tooling from the shared bundle" rule is about shared development tools; Sphinx here is test input
specific to this package. FR-013 is covered by serving with Sphinx blocked from import.

**ADR:** none — CONSTITUTION Article XII already states that serving never needs Sphinx

## Records made while planning and building

From 001.

### D18. Design review outcome

One review, three lenses, verdict approve with no critical or high findings. Applied to the
plan, each checked against the finding's own evidence:

- DR-001: `section/index.rst` gets a title with inline code, so a breadcrumb carries markup and
  T004's plain-text assertion can fail.
- DR-002: django-flex-menus declared directly (the package imports `flex_menu`); the stale
  `DEP002` ignore for django-mvp removed.
- DR-003: django-mvp floor raised to 0.25.0, the version the plan was read against.
- DR-004: the build root and file folders are `resolve()`d before containment checks.
- DR-005: the bare prefix's slash redirect is Django's `CommonMiddleware`; T008 asserts it and the
  README says so.
- DR-006: subprocess import test dropped; deptry already fails on a dev-only import.
- DR-007: the fixture-shape test and the menu-current test dropped (no spec provenance).
- DR-008: URL name `front_page` and context key `page_data`, not `index` and `doc`, which
  CONTEXT.md avoids. These become public names at the first release.

Editorial notes swept in the same edit (#5 not #3, #8 not 005, menu names unique by
convention, `db` fixture for page tests, docstring notes on `namespace` and the `index/` alias).

**ADR:** none — a record of the design review, not a decision

### D19. `tests/urls.py` changed by US4, as planned

**Chosen:** The US4 change to `tests/urls.py`, flagged by the check that watches for changes to
existing test files, is accepted.

**Why:** The file is the suite's urlconf, not a test. T009 names it for the second documentation
app's mount, and the change only adds that mount. No assertion anywhere was altered or removed.

**ADR:** none — a triage record for this branch

### D20. Cleanup done directly at the end of building

**Chosen:** Three small cleanups made directly rather than as another round of implementation: a file lookup must now stay inside the
build as well as its folder, so a `_images` folder that is itself a symlink cannot widen the
boundary (test first); the handbook fixture moved to `tests/conftest.py` in place of two copies;
the scaffold's "not yet doing anything" changelog line removed and US3's behaviour added.

**Why:** Each is a few lines inside this feature's own diff, found reading it once every story was
built. Another round would cost more than the change.

**ADR:** none — a record of cleanup, not a decision

### D22. No leading-underscore names

**Chosen:** `DocsBuild._contained_file` and `DocsBuild._is_canonical` are now `contained_file` and
`is_canonical`. The throwaway `_encoding` local in `PageView.get` is gone. Two kinds of underscore
name stay: `_images`, `_downloads`, `_build`, `_sources` and `_static` are folder names Sphinx
writes, and `_` is the `gettext_lazy` alias CONSTITUTION Article VIII requires.

**Why:** Asked for when the maintainer looked over the built feature. The maintainer's standard is that the code this project
writes never uses leading-underscore names: helpers, methods, templates or constants.

**ADR:** none — a naming standard, not a decision of this feature

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### What is served as a file

- **The theme's page-body stylesheet is served from the build as well as images and downloads** (D3, "Only the build's image and download folders are served as files"; the clarification on files, "Only the images and downloads Sphinx copies into the build"; FR-008; R5, "No other build file is returned as a file"). `DocsBuild.file()` (`mvp_sphinx/docs_build.py`) also returns `DocsBuild.THEME_STYLESHEET`, `_static/styles/sphinx-daisyui-content.css`, confined to `_static/` by `contained_file(path, within="_static")`; no other file of `_static/` is served (`tests/test_views.py::TestFiles::test_nothing_but_images_downloads_and_the_theme_stylesheet_is_a_file`, `::TestContentStyling::test_the_themes_stylesheet_is_served_from_the_build`). Why: ADR 0009, which adds that one folder path the way ADR 0001's "Revisit if" asked (FS-004).

### Sphinx's own pages

- **Sphinx's search page is no longer served at its address** (D12, "If the build contains Sphinx's general index or search page, they are served like any other page"; R1, "`genindex.fjson` and `search.fjson` are ordinary page files"; D21, COR-001, "both answer 200"). `DocumentationApp.__init__()` (`mvp_sphinx/mounted.py`) routes `search/` to `SearchView` before the catch-all page route, so that address is the results page (FS-007, ADR 0005). The general index is still served as an ordinary page, with an empty title (`PageView.get_page_title()`; `tests/test_views.py::TestSphinxsOwnPages::test_the_general_index_and_search_pages_are_served`, which requests `genindex/` only).

### The page template

- **The template extends the package's own base, and the page sits in django-mvp's page layout** (R4, "it extends `base.html` and fills `content` with `c-page` + `c-container` + the body"). `mvp_sphinx/page.html` extends `mvp_sphinx/base.html`, which extends the host's `base.html` and adds the search button (FS-007), and fills `content` with `<c-mvp.page>`, `<c-mvp.container width="full" class="mvp-sphinx-page">` and `<c-mvp.page.layout>` (FS-003). django-mvp 0.27 moved its components under the `mvp.` prefix (`CHANGELOG.md`, v0.2.0).
- **The body is not in `prose`** (D13, "The body is wrapped in an `<article>` carrying the `prose` class"; R4, "django-mvp's stylesheet already emits `.prose`"). The body is in `<article class="daisy-sphinx-content">`, drawn by the sphinx-daisyui stylesheet the build holds and the package's `mvp_sphinx/page.css`, and no element carries `prose`. Why: ADR 0003, superseded by ADR 0008, superseded by ADR 0009 (FS-004).

### The app's menu and namespace

- **The app's sidebar menu is the contents, not an empty menu** (D15, "The app's empty sidebar menu is named from it"; R3, "every documentation app needs a real `flex_menu.Menu`"; the spec's assumption that "the sidebar shows whatever the application shell shows for a mounted app with no contents of its own"). `DocumentationApp.__init__()` sets `menu` to a `DocumentationMenu` (`mvp_sphinx/menus.py`) named `mvp_sphinx-<namespace>`, which draws the contents (FS-002, ADR 0002 and 0006). The name is still derived from `namespace`, as D15 decided, and so is the app's kind in the site's search, `search_kind` (FS-007, ADR 0007).
- **The Sphinx configuration line does more than the contents** (D1 and the clarification on configuration, "The configuration line adds the navigation file, which the contents feature (#5) reads"). The extension `mvp_sphinx.navigation` also adds the `live-example` directive (FS-008), and the search reads the navigation file for each result's trail (`DocsBuild.trails()`, FS-007). Serving pages still needs no configuration.

### The breadcrumbs

- **The front page's trail is emptied, and the first step carries the app's icon** (D5, "The front page's breadcrumbs hold the app's name alone"). `PageView.get_breadcrumbs()` (`mvp_sphinx/views.py`) still returns the name alone for the front page, and `PageView.get_context_data()` empties it so the header draws no trail, as FR-005 says, and adds the app's `icon` to the first step of every other trail (`tests/test_views.py::TestBreadcrumbs::test_the_front_page_has_no_trail`, `::test_the_front_pages_step_carries_the_apps_icon`). The trail moved into a row above the title with the sphinx-daisyui layout and back into django-mvp's app header in v0.11.5 (`CHANGELOG.md`).

### The build for a request

- **A folder may hold one build for each language** (the spec's assumption that "serving one build for each language is not part of this spec"). `DocumentationApp.build_dir_for()` returns, for a folder, the language build for Django's active language through `LanguageBuilds.build_for()` (`mvp_sphinx/languages.py`), and the folder itself when it holds a single build (FS-011). CONSTITUTION.md Article XII now reads "One current build per request".

### Versions and dependencies

- **django-mvp 0.51 or later is required** (R3, "django-mvp's mounted apps (0.25.0)"; D18, DR-003, "django-mvp floor raised to 0.25.0"). `pyproject.toml` requires `django-mvp>=0.51.0,<0.53`.
- **Installing the package installs Sphinx** (FR-013, "Sphinx MUST NOT become a runtime dependency of the package"; R6, "Sphinx goes in the `dev` dependency group"; D17, "The package never imports it"). Serving still never imports Sphinx (`tests/test_views.py::TestServingWithoutSphinx::test_pages_are_served_when_sphinx_cannot_be_imported`), and `sphinx` is still only in the `dev` group, but `pyproject.toml` lists `sphinx-daisyui` as a runtime dependency (ADR 0009), and sphinx-daisyui depends on Sphinx. CONSTITUTION.md Article XII still says Sphinx is never a runtime dependency. Nothing later settles which holds.
