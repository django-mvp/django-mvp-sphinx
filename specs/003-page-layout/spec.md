# FS-003: A page's layout: On this page, the edit link, previous and next

**Serves**: G2 (Readers can reach every page from the sidebar and always see where they are), G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar)

A page of a documentation app is laid out the way the sphinx-daisyui theme lays out its own, so the docs read the same whether they are built with the theme or served by this package. The page is centred at the theme's reading width. "On this page" lists the page's own headings, nested as the page nests them, in a column beside it from 1280 pixels wide and in a closed panel above its title on a narrower screen, and marks the heading being read as the reader scrolls. Every page ends with links to the page before and after it in the order the docs build records. A developer gives the documentation app an edit address once, and every page made from a source file links to its source from a row above its title, a row the developer can add their own things to. Everything comes from the page's data in the docs build, read on the request, so a rebuild shows on the next request and serving never needs Sphinx. The contents in the sidebar is FS-002, the breadcrumbs in the app header are FS-001, and the styling of the page body is FS-004.

## User stories

### US-1 — A reader jumps to a section of a long page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with sections, **When** a reader opens it, **Then** the page carries an "On this page" list holding every section heading of that page, in the order they appear on the page.
2. **Given** a page whose sections have sub-sections, **When** a reader opens it, **Then** each sub-section's entry is nested under its parent section's entry.
3. **Given** an entry in the list, **When** a reader selects it, **Then** it leads to that heading on the same page.
4. **Given** a page with sections, **When** a reader opens it, **Then** the list does not repeat the page's own title.
5. **Given** a page with no headings below its title, **When** a reader opens it, **Then** the page carries no "On this page" list, in a column or a panel.
6. **Given** any page, and a front page holding only a toctree in particular, **When** a reader opens it, **Then** the list holds no heading from any other page.
7. **Given** a page with sections, **When** the list is read by assistive technology, **Then** it is a navigation region with a name of its own, distinct from the sidebar's navigation.
8. **Given** a page with sections on a screen narrower than 1280 pixels, **When** the reader opens the closed "On this page" panel above the page's title, **Then** it lists the same headings.
9. **Given** a page with only one section, **When** a reader opens it, **Then** the list holds that one entry.
10. **Given** a heading whose text holds markup, such as inline code, **When** the list is drawn, **Then** its entry reads as the heading reads on the page.
11. **Given** a server where Sphinx cannot be imported, **When** a reader opens a page with sections, **Then** the list is drawn.

### US-2 — A reader sees in "On this page" which section they are reading — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with sections, **When** the reader scrolls, **Then** the list marks the heading being read: the last one whose top has passed a reading line near the top of the window.
2. **Given** a page scrolled to its foot, **When** the last heading never reached the reading line, **Then** the last heading is the one marked.
3. **Given** a marked heading nested under others, **When** it is marked, **Then** its parent headings are marked as on its path.
4. **Given** the column and the panel on one page, **When** a heading is marked, **Then** both mark the same heading.
5. **Given** the open panel on a narrow screen, **When** the reader follows a heading from it, **Then** the panel closes and the page moves to that heading.
6. **Given** a page reached through a boosted link, **When** the reader scrolls, **Then** the marking follows that page's headings.

### US-3 — A reader carries on to the next page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with a page before and after it in reading order, **When** a reader reaches its end, **Then** it links to both, and each link names the page it leads to.
2. **Given** the first page in reading order, **When** a reader opens it, **Then** it links to the next page and has no previous link.
3. **Given** the last page in reading order, **When** a reader opens it, **Then** it links to the previous page and has no next link.
4. **Given** a page whose previous page is the front page, **When** a reader follows the previous link, **Then** it leads to the documentation app's own address.
5. **Given** a documentation app mounted at any URL prefix, **When** a reader follows a previous or next link, **Then** it leads to that page under the same documentation app.
6. **Given** a page the docs build places in no reading order, such as a page no toctree lists, or a page Sphinx makes for itself such as the general index, **When** a reader opens it, **Then** the page is served with no previous or next link.
7. **Given** a page with previous and next links, **When** they are read by a browser or assistive technology, **Then** they are marked as the previous and next page, inside a navigation region with a name of its own.
8. **Given** the front page, **When** a reader follows only next links, **Then** every page in reading order is visited once, ending on the last page.
9. **Given** a page listed only in a hidden toctree, **When** a reader opens its neighbour, **Then** the neighbour links to it like any other page.
10. **Given** a docs build of one page, **When** a reader opens it, **Then** it has neither link.

### US-4 — A reader sees a rebuilt page's headings and neighbours without a restart — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a served page, **When** the docs build is rebuilt with a section added to it, **Then** the next request for that page lists the new section, with no restart.
2. **Given** a served page, **When** the docs build is rebuilt with a page inserted after it, **Then** the next request for that page links to the inserted page as its next page, with no restart.

### US-5 — A developer links each page to its source for editing — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app with an `edit_url`, **When** a reader opens a page made from a source file, **Then** the page links to the address with the page's source file, below the Sphinx source directory, put in for `{path}`.
2. **Given** an app with no `edit_url`, **When** a reader opens any page, **Then** it has no edit link.
3. **Given** an app with an `edit_url`, **When** a reader opens a page Sphinx made without a source file, such as the general index, **Then** it has no edit link.
4. **Given** an edit link, **When** a reader follows it, **Then** it opens in a new tab, and the link has an accessible name of its own.
5. **Given** an edit address on any host, **When** a page links to it, **Then** the link is the address with the path put in and nothing else changed, so it need not be GitHub.
6. **Given** a source file whose name holds characters an address can't carry, such as a space, **When** the address is made, **Then** the name is quoted for an address.

### US-6 — A developer puts their own things above a page's title — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an app with no edit address and no override, **When** a reader opens a page, with or without sections, **Then** the page has no row above its title.
2. **Given** an override of `mvp_sphinx/page.html` that fills the `mvp_sphinx.page_header` block and keeps `{{ block.super }}`, **When** a reader opens a page with an edit address, **Then** the row holds the project's content and the edit link.
3. **Given** an override that fills the block, **When** a reader opens a page with no sections, **Then** the project's content is drawn above the page's body.
4. **Given** an override that leaves the block empty, **When** a reader opens a page, **Then** the page has no row above its title, even with an edit address.

### US-7 — A reader reads a page laid out as the theme lays out its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with headings on a screen at least 1280 pixels wide, **When** a reader opens it, **Then** the page is centred, its text at the theme's reading width, with "On this page" as a column beside it that stays in view under the header as the page scrolls.
2. **Given** a screen narrower than 1280 pixels, or a page with no headings, **When** a reader opens the page, **Then** the page is as wide as its text, centred, and the "On this page" panel, the text and the links under it share one column.
3. **Given** a link to a heading, **When** a reader follows it, **Then** the heading lands below the header, whatever the header's height.

### US-8 — A developer changes the width of a page's text — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a host stylesheet that sets `--daisy-sphinx-max-width` on `:root` or on any element around the page, **When** a reader opens a page, **Then** the text is that wide, and the page's container grows or shrinks with it so the "On this page" column keeps its place.
2. **Given** a host that sets nothing, **When** a reader opens a page, **Then** the text is 46rem wide.

### US-9 — A developer draws a page their own way and keeps its navigation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an override of `mvp_sphinx/page.html` that replaces the `content` block, **When** a page is drawn, **Then** the template receives the edit address as `edit_url`, the headings as `headings`, and the neighbours as `previous_page` and `next_page`, and the page draws none of them unless the override does.
2. **Given** such an override, **When** it uses `<c-mvp_sphinx.on_this_page>`, `<c-mvp_sphinx.on_this_page_panel>`, `<c-mvp_sphinx.heading_list>`, `<c-mvp_sphinx.edit_link>` or `<c-mvp_sphinx.page_links>`, **Then** each draws its part of the page as the package's own template does.
3. **Given** a page's `toc` value from the build, **When** a developer calls `PageHeadings.from_toc(toc)`, **Then** it returns the headings below the page's title as nested dicts of `title`, `anchor` and `children`, and an empty list for a page with none.

## Behaviour

### On this page

- `PageView.get_headings()` (`mvp_sphinx/views.py`) reads the page's `toc` value, the heading tree Sphinx writes into every page's JSON, with `PageHeadings.from_toc()` (`mvp_sphinx/headings.py`), a standard-library `HTMLParser`. It drops the single outer entry, the page's title, and returns the headings below it, each `{"title", "anchor", "children"}`; a second outer entry, from a page with two top-level sections, follows the first one's children. Each title is sliced out of the fragment by offset, so its inline markup comes back exactly as the build wrote it, as safe markup. A page has a list when that tree is not empty, which also covers a title holding an empty list. Sphinx's `:tocdepth:` decides how deep the tree goes, and a toctree inside a section adds nothing to it.
- `page.html` draws the list twice when there are headings: `<c-mvp_sphinx.on_this_page_panel>`, a closed `<details>` panel at the top of the page's column whose `<nav>` is named "On this page", and, in the layout's `side` slot, `<c-mvp_sphinx.on_this_page>`, django-mvp's `c-mvp.page.side` with the id `mvp-sphinx-on-this-page`, from the `xl` breakpoint, stacking below it, whose `<nav>` is labelled by the side panel's own "On this page" label (`mvp-sphinx-on-this-page-label`). Both draw `<c-mvp_sphinx.heading_list>`: nested lists with the `mvp-sphinx-toc-list` class and links with `mvp-sphinx-toc-link`. `mvp_sphinx/static/mvp_sphinx/page.css` hides the column below 80rem and the panel from 80rem.
- `mvp_sphinx/static/mvp_sphinx/on_this_page.js`, ported from sphinx-daisyui's `page-toc.js` and loaded only on a page with headings, marks the heading being read on scroll, load, resize and `htmx:afterSettle`: the last heading of the column whose top is above 120 pixels from the top of the window, or the last heading once the window reaches the foot of the page. It sets `aria-current="location"` on the matching links in the column and the panel and adds `mvp-sphinx-toc-on-path` to each list item around them. A click on a link in the panel closes the panel. The listeners go on once per document.

### Previous and next

- `PageView.get_neighbour("prev")` and `get_neighbour("next")` read the `prev` and `next` keys Sphinx writes into a page's JSON, derived from the toctrees, hidden ones included, and return `{"title", "href"}`, with `href` the build's relative link resolved against the request's path (`urljoin`), so it stays under the app's prefix and the front page resolves to the app's own address. Any empty value gives no neighbour: the first and last pages, a page no toctree lists, and Sphinx's own pages. The title is the build's rendered markup, trusted as the body is.
- `<c-mvp_sphinx.page_links>` draws nothing when the page has neither neighbour; otherwise a `<nav>` named "Previous and next page" at the foot of the page's column holding a card for each, `rel="prev"` or `rel="next"`, labelled "Previous" or "Next" over the page's title.
- An incremental Sphinx build rewrites only the pages that changed and the pages whose toctrees changed, so a page's links follow a newly inserted neighbour once that page is rebuilt (README "The page's own headings").

### The row above the title and the edit link

- `DocumentationApp` takes `edit_url`, a pattern holding `{path}`, empty by default. `DocumentationApp.edit_address(source)` (`mvp_sphinx/mounted.py`) returns `edit_url` with the source, quoted for an address, put in for `{path}`, or `""` without an `edit_url` or a source. `PageView.get_edit_url()` gives it the page's `current_page_name` plus `page_source_suffix` when the page has a `sourcename`, which a page Sphinx makes for itself does not.
- `page.html` puts the `mvp_sphinx.page_header` block in the header slot of django-mvp's `c-mvp.page.layout`. Its own content, drawn only when there is an `edit_url`, is the `mvp-sphinx-article-header` row with `<c-mvp_sphinx.edit_link>` at its end: a pencil icon linking to the address with `target="_blank"`, `rel="noopener"`, and the translated "Edit this page" as its `aria-label` and tooltip. django-mvp's layout draws its `mvp-page-header` only when the header slot is not empty, so a block that draws nothing loses no space to it.

### The page

- `page.html` fills the `content` block: django-mvp's `c-mvp.page`, a full-width `c-mvp.container` with the `mvp-sphinx-page` class, and `c-mvp.page.layout` holding the header row, the page's column (`min-w-0 w-full`: the panel, the `article.daisy-sphinx-content` body and the previous and next links) and the "On this page" column.
- `page.css` makes `.mvp-sphinx-page` `max-width: calc(var(--daisy-sphinx-max-width, 46rem) + 18.5rem)` (the column's 14rem, its 2.5rem gap and 2rem of gutters), centred with `margin-inline: auto`; below 80rem, or when the page holds no `#mvp-sphinx-on-this-page`, the width is the reading width plus 2rem. The values follow sphinx-daisyui's `layout.html`, `page-toc.html` and `frame.css`. The property is read outside the theme's scope, so a host sets it on `:root` or any element around the page, not on the element holding the body.
- A followed link lands its heading below the header because django-mvp measures the header (`--mvp-header-height`) and leaves that much room.
- A `PageView` subclass may override `get_headings()`, `get_neighbour(key)` and `get_edit_url()` (FS-001). An override of the `content` block takes over drawing the edit link, "On this page" and the previous and next links; to add to the row above the title alone, a project fills `mvp_sphinx.page_header` instead.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The page is laid out as sphinx-daisyui lays out its own**, so the docs read the same built with the theme or served by the package.
- **"On this page" lists every heading the build records**, nested, without the page's title; a page with no headings has no list, a page with one heading has a list of one.
- **The heading tree is parsed from Sphinx's `toc`**, not injected, so the title entry can be dropped and the list drawn with the package's own classes.
- **On a narrower screen the list is a closed panel above the title**, and the heading being read is marked in both places as the reader scrolls.
- **Reading order is the previous and next page the build records**, which Sphinx derives from the toctrees, so it matches the contents in the sidebar; a page outside it has no link for it.
- **Previous and next links are resolved against the request's path**, as the breadcrumbs are, so they stay under the app's prefix with no `reverse`.
- **Heading and page titles show as the build renders them**, trusted as the page body beside them is.
- **The edit link is off until a project sets an address**, because a project's repository may not be public; any host works.
- **The row above the title is a template block**, and is left out when it draws nothing.
- **Both lists are navigation regions with names of their own**, and the links are marked as previous and next.
- **Everything is read from the build on the request**, never from Sphinx (ADR 0001, `CONSTITUTION.md` Article XII).
- **Placement, widths and how the links look are judged by eye** and follow the host's django-mvp theme (`CONSTITUTION.md` Article XIII); no test pins them. "On this page" is the name `CONTEXT.md` gives the list, not a required label: what the list and the links say is wording, and no test pins it either.

## Out of scope

- The contents in the sidebar: FS-002.
- Serving the page, its tab title, the breadcrumbs in the app header, and subclassing `PageView` through `view_class`: FS-001.
- Styling the page body, the links a reader can copy from each heading, the page-body stylesheet and contents lists written into the body: FS-004.
- Maths on the page: FS-005. Live examples in the body: FS-008.
- The search button in the top bar and `mvp_sphinx/base.html`: FS-007.

## Code

- `mvp_sphinx/views.py` (`PageView.get_context_data`, `get_headings`, `get_neighbour`, `get_edit_url`)
- `mvp_sphinx/headings.py` (`PageHeadings`, `PageHeadings.from_toc`)
- `mvp_sphinx/mounted.py` (`DocumentationApp.edit_url`, `DocumentationApp.edit_address`)
- `mvp_sphinx/templates/mvp_sphinx/page.html` (blocks `content` and `mvp_sphinx.page_header`)
- `mvp_sphinx/templates/cotton/mvp_sphinx/on_this_page.html`, `on_this_page_panel.html`, `heading_list.html`, `page_links.html`, `edit_link.html`
- `mvp_sphinx/static/mvp_sphinx/on_this_page.js`, `mvp_sphinx/static/mvp_sphinx/page.css` (`.mvp-sphinx-page`, `--daisy-sphinx-max-width`, `.mvp-sphinx-article-header`, `.mvp-sphinx-toc-panel`, `#mvp-sphinx-on-this-page`, `.mvp-sphinx-toc-list`)
- Docs: `README.md` ("The page's own headings", "Linking each page to its source", "Adding something above each page's title", "How pages look and the page template", "Views", "Templates a project may override", "Components"), `CONTEXT.md` (**On this page**), `CONSTITUTION.md` Articles XII and XIII, and `docs/adr/0001-read-the-docs-build-per-request-and-serve-only-images-and-downloads.md`
