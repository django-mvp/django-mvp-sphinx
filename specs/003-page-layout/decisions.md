# FS-003 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/003-page-headings-and-links/decisions.md (all of it: the opening, the agreed reading, the self-resolved decisions, the prototype and D1 to D8)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/003-page-headings-and-links/spec.md (its Clarifications, session 2026-09-30, every question and answer)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/003-page-headings-and-links/research.md (only as quoted in "Where the code differs": R3, R4 and R5; the whole file is in [research.md](research.md))

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line: 003, a page's headings and the links to the previous and next page, now FS-003. A T-number names a task in that specification's task list, and a file the text names beside it (`plan.md`, `tasks.md`) belonged to its own folder. Where the text names another specification as FS-001 (serving pages), FS-002 (the contents in the sidebar) or FS-004 (page content in the site's theme), it means the specification of that number now. "#4" to "#7" are issues of this repository: #6 is the issue 003 was written for, #4 serving pages, #5 the contents and #7 the styling of page content. An "Article" is an article of `CONSTITUTION.md`. The text was written before the page was laid out as sphinx-daisyui lays out its own; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 003.

The maintainer delegated this specification without a review conversation, so the reading of the
issue below was written and taken as agreed. Every place the issue was silent is recorded here with
the choice made and why it holds.

### The agreed reading

On a long page, a reader can jump to any section from "On this page", a list of the current page's
headings shown beside it on wide screens, nested as the page nests them and without the page's own
title. A page with no headings below its title has no list. Every page ends with links to the
previous and next page in the order the docs build records, each naming its page, with no previous
link on the first page and no next link on the last. Both read from the docs build on every request,
so a rebuild shows without a restart, and neither imports Sphinx. The contents in the sidebar (#5)
and the styling of the page body, heading links included (#7), stay with their own issues. It
serves G2.

### Self-resolved decisions

| # | The gap | Chosen | Why it holds |
|---|---|---|---|
| 1 | How deep "On this page" goes | Every section heading the build records, nested, without the page title | Sphinx already decides what a section is. Cutting at a depth would be a second rule to explain. The prototype listed the build's own heading tree the same way |
| 2 | What "reading order" is | The previous and next page the docs build records for each page | Sphinx derives them from the toctrees, so they match the order of the contents in the sidebar. Inventing an order would let the two disagree |
| 3 | A page with no sections | No list at all, not an empty one | An empty list is noise. Sphinx themes and the prototype both hide it |
| 4 | A page with one section | Still gets the list | The rule is whether headings exist below the title. A count threshold would be arbitrary |
| 5 | Narrow screens | An "On this page" button in the top bar opens the list as a drawer | The top bar stays in view down a long page, so the list is in reach anywhere. A page with no headings shows no button. Where it appears is judged by eye, so it is an assumption, not a requirement |
| 6 | Marking the section being read while scrolling | Out of scope | Not asked for, and it needs script following the scroll position. It can be requested on its own |
| 7 | Pages outside every toctree (orphans) | Served without previous or next links | Sphinx gives them no neighbours, and linking them in would put them in an order the docs never gave them |
| 8 | Pages listed only in a hidden toctree | In reading order like any other | Sphinx treats them so, and the sidebar contents in #5 include them too |
| 9 | Accessibility | Both are navigation regions with names of their own, and the links are marked as previous and next | The sidebar is already a navigation region. Distinct names let a screen-reader user tell three navigation regions apart, and the previous/next relation is what browsers and assistive technology read |
| 10 | Rebuilds | Read from the build on every request, no restart | Matches the ruling that serving reads the build and never runs Sphinx, and what #5 asks of the sidebar |
| 11 | Titles holding markup | Shown as the build renders them | The docs build is the host project's own output, trusted like the page body it sits beside |

### D1. Re-read against the features delivered since the spec landed

**Decided**: FS-001 (#4) and FS-002 (#5) were delivered after this spec merged. Neither contradicts
it. FS-002's FR-014 shows sidebar titles as text; this spec shows heading and page titles "as the
build renders them". The two rules govern different surfaces (the sidebar menu and the page's own
navigation), and the page body beside the list is rendered as the build wrote it too, so both stand.

**Why**: the check of this spec against the specs delivered since; no contradiction to put to the owner.

**Revisit if**: a later feature puts titles from this list into the sidebar.

**ADR:** none — a check, not a design choice

## On this page

From 003.

### Clarification, session 2026-09-30

- Q: Which headings does "On this page" list: only the page's top-level sections, or every level?
  → A: Every section heading the docs build records for the page, nested as the page nests them,
  without the page's own title. Sphinx already decides which headings make a section, so the list
  follows the build rather than cutting it at a depth of its own.

### Clarification, session 2026-09-30

- Q: What happens to "On this page" on narrow screens? → A: The list is in a closed panel under
  the edit-link row, above the page's title. Following a heading from the
  panel closes it and moves to that heading. A page with no sections shows no panel. Where the list
  sits and at what width it moves beside the page is judged by eye, not by a test.

### Clarification, session 2026-09-30

- Q: Does the list mark the section being read as the reader scrolls? → A: Yes, as sphinx-daisyui
  marks it: the last heading whose top has passed a reading line near the top of the window, and
  the last heading at the foot of the page. The column and the panel mark the same heading.

### D2. Parse Sphinx's `toc` into a heading tree rather than inject it

**Decided**: `PageHeadings`, a standard-library `HTMLParser`, reads the page's `toc` fragment into
`{title, anchor, children}` entries without the title entry; the list is drawn by this package's
components with daisyUI `menu` classes. Whether a page has a list is whether that tree is empty, not
Sphinx's `display_toc`.

**Why**: FR-003 excludes the title, which is the fragment's outer entry; the shell's menu classes
must sit on the lists; and a page whose title holds an empty list (the demo's front page) makes
`display_toc` and the drawn tree two readings of one fact (research R2).

**Revisit if**: Sphinx changes the shape of `toc`, or a Sphinx release adds the title-less tree to
the page context.

**ADR:** none — how this feature reads one key of the page JSON; nothing else in the package inherits it

## Previous and next

From 003.

### Clarification, session 2026-09-30

- Q: What does "reading order" mean when the issue does not define it? → A: The previous and next
  page the docs build records for each page. Sphinx derives them from the toctrees, so reading
  order is the order the contents list the pages in, front page first.

### Clarification, session 2026-09-30

- Q: Do the previous and next links sit on pages outside reading order, or lead outside the
  documentation app? → A: Neither. A page with no previous or next page in the build has no link
  for it, and every link leads to a page of the same documentation app.

### D3. Previous and next links resolved against the request path

**Decided**: `urljoin(request.path, link)` on Sphinx's relative `prev`/`next` link, as the FS-001
breadcrumbs do with `parents`.

**Why**: Sphinx's link is relative to the page's own address, which is the address the request was
routed to, so the result stays under whatever prefix the app is mounted at with no `reverse`
(research R3).

**Revisit if**: pages are ever served at an address other than the JSON builder's own.

**ADR:** none — follows the breadcrumbs' existing precedent (ADR 0001 covers reading the build per request)

### D7. The hidden-page test asserts one link, not two

**Decision**: `TestPreviousAndNextPage` tests the hidden-toctree case as "`hidden-page/` has a
previous link to `reference/api/`, and that page's next link leads back to `hidden-page/`". It
does not assert a next link on `hidden-page/`.

**Why**: tasks.md T004 says `hidden-page/` has both links. In `tests/sphinx/contents/` its hidden
toctree is the last one in `index.rst`, so `hidden-page` is the last page in reading order and
Sphinx writes `next: null` for it (read from the built `hidden-page.fjson`). The source is not in
this story's files, so it was not edited. The assertion still shows that a hidden toctree feeds
the links, which is what the edge case is about.

**Revisit if**: a later story adds a page after `hidden-page` in the contents source; the test can
then assert both links.

**ADR:** none — a test-scope choice

## The edit link

From 003.

### Clarification, session 2026-09-30

- Q: Where does the edit address come from, and is the link on by default? → A: The project gives
  it once, on its documentation app, as a pattern holding `{path}`. It is off until the project
  sets one, since a project's repository may not be public.

## Layout and the page's parts

From 003.

### Prototype the plan may start from

A working prototype of this page was built inside django-mvp before this repository existed:
branch `wip/sphinx-docs-in-sidebar` on github.com/django-mvp/django-mvp, under
`mvp/integrations/sphinx_view/` and `mvp/templates/mvp/sphinx_view/`. Its page template already
draws "On this page" beside the article at wide widths and the previous and next links below it.
It depended on django-sphinx-view, which this package does not. The plan may start from it.

### D4. Layout from the shell's emitted utilities only

**Decided**: the two-column layout uses only classes present in django-mvp's packaged stylesheet
(research R4). The prototype's arbitrary grid template is not emitted there and is dropped.

**Why**: the package compiles no Tailwind, and an unemitted class does nothing silently.

**Revisit if**: layout needs something the shell does not emit. FS-004's `content.css` is scoped
to the page body (`.mvp-sphinx-content`) and is the place a page-level rule would go.

**ADR:** none — the rule that an unemitted class silently does nothing is already recorded in AGENTS.md; this applies it

### D5. The new components are parts of the page, not a published API

**Decided**: `on_this_page`, `heading_list` and `page_links` exist to draw the page. The README does
not offer them to host templates, and their classes are not tested.

**Why**: the spec makes placement and look a matter for the eye and the host's theme; publishing
the markup would turn every visual adjustment into a contract.

**Revisit if**: a host project asks to place the list itself.

**ADR:** none — local to this feature's three components; revisit only if a host asks to place them

## Reviews

From 003.

### D6. Design review: approved, five low findings applied as plan edits

**Decided**: the one-round design review approved with no critical or high finding. All five low
findings removed work and were applied: ARCH-001, the title is sliced from the fragment by offset
(as `BodyRewriter` does) instead of re-emitted tag by tag; ARCH-002, one emptiness guard for "On
this page", in `page.html`; ARCH-003, `get_neighbour` treats only a missing or `null` key as absent,
with no shape validation; SPEC-001, only `settings.rst` changes in the demo guide, since FS-004's
content tour already has nested sections and an inline-code heading; ARCH-004, the hidden-toctree
and orphan cases run on the existing `contents` source. Notes swept: the stale FS-004 wording in
T002, the demo reading order now including Content tour, and a README sentence about incremental
Sphinx builds.

**Why**: each remedy was checked against its stated evidence (`mvp_sphinx/page_body.py`
`position()`/`splice()` with `convert_charrefs=False`; `demo/docs/content-tour.rst`;
`tests/sphinx/contents/hidden-page.rst`, `orphan.rst`; `sphinx/builders/html/__init__.py:572-590`).

**Revisit if**: n/a — a record.

**ADR:** none — a record of the review, not a decision

### D8. Review approved; three small fixes made directly before the pull request was handed over

**Decided**: the code review approved with no findings. Three edits were made directly rather than
handed back. In `heading_list.html` each title sits in a `<span class="text-wrap">`: daisyUI's
menu lays a link's children out as grid columns and sets `white-space: nowrap` on nested lists, so
a long title or one holding `<code>` scrolled sideways instead of wrapping. The page's first
column is `w-full max-w-prose` instead of `flex-1`, so "On this page" sits beside the text rather
than at the far edge, and the page foot is the same width on every page. The README's override
paragraph now names `headings`, `previous_page` and `next_page` (review note).

**Why**: found by looking at the running pages at a wide width before handing them over. Each is a
line with no design content, and every class is in django-mvp's shipped stylesheet. Layout is judged
by eye (spec Assumptions), so no test covers it.

**Revisit if**: the maintainer's review of the pull request asks for a different placement.

**ADR:** none — template adjustments local to this feature

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### On a narrower screen

- **A closed panel above the page's title, not a button in the top bar opening a drawer** (self-resolved decision 5: "An 'On this page' button in the top bar opens the list as a drawer"). `mvp_sphinx/templates/cotton/mvp_sphinx/on_this_page_panel.html` draws the headings in a closed `<details>` panel at the top of the page's column, under the row above the title, and `mvp_sphinx/static/mvp_sphinx/page.css` hides it from 80rem (1280 pixels) wide, where the column (`on_this_page.html`, django-mvp's side panel with `collapse="stack"`) is shown instead. Following a heading from the panel closes it (`mvp_sphinx/static/mvp_sphinx/on_this_page.js`). Why: the page was laid out as sphinx-daisyui lays out its own (#161, CHANGELOG v0.11.0), which also stopped a long translation of the button's label widening the top bar past a phone's screen. 003's clarification on narrow screens was rewritten to match.

### The heading being read

- **It is marked as the reader scrolls** (self-resolved decision 6: "Marking the section being read while scrolling | Out of scope"). `on_this_page.js`, ported from sphinx-daisyui's `page-toc.js`, puts `aria-current="location"` on the link of the last heading whose top has passed a line 120 pixels from the top of the window, or the last heading once the foot of the page is reached, in the column and the panel alike, and the `mvp-sphinx-toc-on-path` class on each list item around it. It runs again after a boosted page settles. Why: #161, CHANGELOG v0.11.0; 003's specification gained the clarification and the scenario at the same time.

### The page's width and layout

- **The page is sized by `mvp_sphinx/page.css`, from sphinx-daisyui's reading width, not from the shell's emitted utilities alone** (R4 and D4, "the two-column layout uses only classes present in django-mvp's packaged stylesheet"; D8, "The page's first column is `w-full max-w-prose` instead of `flex-1`"). `page.html` puts the page in django-mvp's full-width container with the `mvp-sphinx-page` class, and `page.css` gives it a `max-width` of `--daisy-sphinx-max-width` (46rem when the host sets none) plus 18.5rem for the column, its gap and the gutters, centred; below 80rem, or on a page with no headings, the page is the reading width and the gutters, so the panel, the text and the links under it share one centred column. The page's own column is `min-w-0 w-full`. Why: #147 and #161 (CHANGELOG v0.10.0, v0.11.0), and #163 (CHANGELOG v0.11.1), which stopped a narrower page keeping room for a column it no longer showed. D4's "Revisit if" named `content.css` as the place a page-level rule would go; the package's page-level rules are in `page.css`.
- **The headings are drawn with the package's own list classes inside django-mvp's side panel** (R5: "'On this page' is drawn with daisyUI's `menu` classes directly on a `<nav>` + nested `<ul>`"; D8, "each title sits in a `<span class=\"text-wrap\">`"). `heading_list.html` draws each list with `mvp-sphinx-toc-list` and each link with `mvp-sphinx-toc-link`, styled in `page.css`, with no `menu` class and no inner `<span>`. The column is django-mvp's `c-mvp.page.side` (#97, CHANGELOG v0.4.0), labelled by its own heading; the panel's `<nav>` is named "On this page".
- **The breadcrumbs are in django-mvp's app header and the edit link in a row of its own above the title** (R3 and D3 name "the FS-001 breadcrumbs" as the precedent for resolving links, which still holds). The row above the title is the `mvp_sphinx.page_header` block of `page.html`, drawn only when it holds something (#179, CHANGELOG v0.12.0); the breadcrumbs moved out of that row into the header (#175, CHANGELOG v0.11.5).

### The components

- **They are offered to host templates** (D5: "The README does not offer them to host templates"). The README's "Components" section lists `mvp_sphinx.on_this_page`, `mvp_sphinx.on_this_page_panel`, `mvp_sphinx.heading_list`, `mvp_sphinx.edit_link` and `mvp_sphinx.page_links` for a project's own templates, with what each takes, and its "How pages look and the page template" section says an override of the `content` block takes over drawing them from `edit_url`, `headings`, `previous_page` and `next_page`. Their classes are still not tested.
- **`get_neighbour()` treats any empty value as no neighbour** (D6's ARCH-003: "treats only a missing or `null` key as absent"). `PageView.get_neighbour()` (`mvp_sphinx/views.py`) returns `None` for any falsy value of the key. Sphinx writes either a mapping or `null`, so the two readings agree on every build.
