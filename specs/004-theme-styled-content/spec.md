# FS-004: Page content in the site's theme

**Serves**: G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar) · G4 (What a user guide is written with renders properly in the host's theme: admonitions, code, tables, images, glossaries and cross-references) · G9 (Developer docs look right too: API reference pages and maths render properly in the host's theme)

Everything Sphinx, MyST and sphinx-design write into a page's body reads as the host project's own: headings, lists and links, admonitions told apart by meaning, highlighted code, tables, images, glossaries, cross-references, keys and menu paths, and the reference entries Sphinx writes for classes, functions and other objects. Every colour comes from the host project's django-mvp theme, so a page follows a change of theme and dark mode with nothing to configure. The look is the sphinx-daisyui theme's. A docs build made with its `daisyui` theme holds a page-body stylesheet and page bodies carrying the markup that stylesheet draws: scrolling regions around tables, named links beside headings, terms and entries, and icons on admonitions. The page template links the build's own copy of that stylesheet, which a documentation app serves from the build, and adds `page.css`, which tells the theme which surfaces the page sits on. Nothing reaches the host project's other pages. Maths is FS-005.

## User stories

### US-1 — A reader reads a page's text and admonitions in the site's theme — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with headings, paragraphs, lists, block quotes, links and inline code, **When** a reader opens it, **Then** each is drawn with the site's styling for that kind of content.
2. **Given** a page written in Markdown with MyST, with task lists, definition and field lists, strikethrough and text given a class with inline attributes, and with sphinx-design's grids, cards, tabs, dropdowns, badges and buttons, **When** a reader opens it, **Then** each is drawn the way daisyUI draws its nearest component.
3. **Given** a page with a note, a tip, a hint, an important notice, a warning, a caution, an attention, a danger and an error, **When** a reader opens it, **Then** each is drawn as an admonition with an icon before its title, admonitions of the same meaning look alike, and a warning is plainly different from a tip.
4. **Given** an admonition with a title of its own, or a kind with no meaning of its own, **When** a reader opens the page, **Then** it is drawn as an informational admonition and keeps its title.
5. **Given** a page with a "see also" box and notes for an added, changed, deprecated and removed version, **When** a reader opens it, **Then** each stands apart from the prose around it, and the deprecation carries the cautionary meaning.
6. **Given** a reader viewing a page in the light theme, **When** they switch the site to the dark theme, **Then** every part of the page's content follows without a reload and without any setting in the host project.
7. **Given** text on the page surface or the sunken surface the package sets, **When** a reader views it in django-mvp's default light or dark theme, **Then** it meets WCAG 2.2 AA contrast (4.5:1) against that surface.
8. **Given** a host project with a documentation app and ordinary pages of its own, **When** a reader opens one of the ordinary pages, **Then** it links neither the theme's stylesheet nor `page.css`.

### US-2 — A reader reads highlighted code in the site's theme — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with a highlighted code block, **When** a reader opens it, **Then** the code is highlighted with colours from the site's theme, on the theme's neutral colour, and no Sphinx stylesheet is loaded other than the theme's page-body stylesheet.
2. **Given** a highlighted code block, **When** the reader switches between light and dark themes, **Then** the highlighting follows the theme.
3. **Given** a code block with a caption, line numbers or emphasised lines, **When** a reader opens the page, **Then** the caption is the block's title bar and the numbers and emphasis are shown, readable in both themes.
4. **Given** code in a language Sphinx could not highlight, **When** a reader opens the page, **Then** it is shown as plain code, readable in both themes.

### US-3 — A reader on a narrow screen reaches wide content without the page scrolling sideways — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with a table wider than the reading area, **When** a reader opens it on a narrow screen, **Then** the page does not scroll sideways and the table scrolls within its own region to reach every column.
2. **Given** a table, **When** a keyboard-only reader moves focus through the page, **Then** they reach the table's scrolling region, which carries the table's caption as its name, or "Table" when it has none, and they can scroll it.
3. **Given** a page with a code line longer than the reading area, **When** a reader opens it on a narrow screen, **Then** the page does not scroll sideways and the line scrolls within its own block.
4. **Given** a page with an image or figure wider than the reading area, **When** a reader opens it, **Then** the image is scaled down to fit and keeps its proportions, and a figure's caption stays with it.
5. **Given** a reference entry whose signature is wider than the reading area, **When** a reader opens the page on a narrow screen, **Then** the page does not scroll sideways and every part of the signature can be read.
6. **Given** entries nested inside a class's entry, **When** a reader opens the page on a narrow screen, **Then** the nesting is still apparent and the nested entries' text stays inside the reading area.

### US-4 — A reader copies a link to a section, a term or a reference entry — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page, **When** a reader opens it, **Then** every section heading, every glossary term and every reference entry Sphinx gave an anchor carries a link whose address is the page's address with that anchor.
2. **Given** such a link, **When** the reader is not pointing at its heading, term or signature and the link does not have keyboard focus, **Then** it is kept out of the way, and **When** they point at it or move keyboard focus to the link, **Then** it is revealed.
3. **Given** a heading's or a term's link, **When** a screen-reader user reaches it, **Then** its name is Sphinx's own title for the link followed by the heading's or term's text, such as "Link to this heading: Tables".
4. **Given** an entry's link, **When** a screen-reader user reaches it, **Then** its name is "Link to this definition: " followed by the entry's full dotted name for a top-level entry, or by the member's own name for a member of a class.
5. **Given** the address of a heading, term or entry, **When** a reader opens it, **Then** the page opens with that element in view, below the shell's top bar.
6. **Given** a reader who has asked their browser for reduced motion, **When** a link is revealed, **Then** it appears without a transition.

### US-5 — A reader tells one reference entry from the next — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

Reference entries are what `autodoc` writes and what an author writes by hand with directives such as `.. py:function::`, in any language Sphinx documents.

**Acceptance scenarios**

1. **Given** a page with several reference entries, **When** a reader opens it, **Then** each entry is a unit of its own, with its signature distinguishable from its description and from the entries around it.
2. **Given** a signature with a name, parameters, default values and type annotations, **When** a reader opens the page, **Then** the documented name is distinguishable from the other parts of the signature.
3. **Given** an entry that documents parameters, a return value and raised errors, **When** a reader opens the page, **Then** each group is a labelled list in which every item's name is distinguishable from its description.
4. **Given** a class entry with methods, attributes, properties and a class nested inside it, **When** a reader opens the page, **Then** each member is an entry inside the class's entry, at every depth, and a reader can tell which class a member belongs to.
5. **Given** an entry with no description, **When** a reader opens the page, **Then** it is still drawn as an entry, with no empty gap where the description would be.
6. **Given** an entry marked as deprecated, **When** a reader opens the page, **Then** the deprecation is drawn inside the entry with the cautionary meaning, as deprecations are elsewhere on a page.
7. **Given** a reference entry written by hand and one generated from code, or entries of two languages, **When** a reader opens the page, **Then** they are drawn the same way.
8. **Given** a reader viewing a reference page in the light theme, **When** they switch the site to the dark theme, **Then** every part of every entry follows without a reload and without any setting in the host project.

### US-6 — A reader moves from a reference entry to related entries, the summary and the source — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** text in an entry's description that refers to another documented object, **When** a reader opens the page, **Then** the reference is one of the site's links and leads to that object's entry.
2. **Given** a docs build that links entries to their source code, **When** a reader opens the page, **Then** each entry carries its link to the source, reachable by keyboard, and the source listing it leads to is a page of the same documentation app.
3. **Given** a summary table of documented objects, **When** a reader opens the page, **Then** it is drawn as the site's tables are, in a scrolling region, and each name leads to its entry on the page.

### US-7 — A reader finds glossary terms, cross-references and interface references marked out — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with a glossary, **When** a reader opens it, **Then** each term is drawn as a defined term with its definition beneath it.
2. **Given** a cross-reference to another page or to a glossary term, **When** a reader opens the page, **Then** it is drawn as one of the site's links and leads to its target under the same documentation app.
3. **Given** a page that refers to a keyboard key, an interface label or a menu path, **When** a reader opens it, **Then** each is marked out from the surrounding text, a key drawn as daisyUI's `kbd`.

### US-8 — A reader opens and closes a contents list written into a page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page holding a `toctree`, **When** a reader opens it, **Then** the list is drawn as a menu, a row per entry, each level indented under its parent.
2. **Given** an entry of that list with pages under it, **When** the reader presses its toggle, **Then** the pages under it close or open, and the toggle's `aria-expanded` says which.
3. **Given** a reader who has asked their browser for reduced motion, **When** a toggle turns, **Then** its arrow turns without a transition.

### US-9 — A developer gets page content styled from the docs build, with nothing to add to the site — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a docs build made with the `daisyui` theme, by `build_docs` or by `sphinx-build` with `html_theme = "daisyui"` in `conf.py`, **When** any page is served, **Then** it links the build's `_static/styles/sphinx-daisyui-content.css` and then the package's `mvp_sphinx/page.css`, and the host project has added no stylesheet, run no asset build and changed no setting.
2. **Given** that build, **When** the stylesheet's address under the documentation app is requested, **Then** the response is the file the build holds, byte for byte, as `text/css`.
3. **Given** any served page, **When** it renders, **Then** no other file of the build's `_static/` is linked.
4. **Given** a docs build made with another theme, **When** a page is served, **Then** it links no theme stylesheet, still links `page.css`, and is served as any other page.
5. **Given** a page, **When** it renders, **Then** its body is in an element with the `daisy-sphinx-content` class inside the element `page.css` sizes, so the theme's rules reach the body and nothing outside it.

### US-10 — A developer adds styles of their own to the page and keeps the theme's — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an override of `mvp_sphinx/page.html` whose `styles` block keeps `{{ block.super }}` and adds a stylesheet, **When** a page renders, **Then** it links the theme's stylesheet, `page.css` and the added stylesheet, in that order.
2. **Given** an override that renders `{{ body }}` in an element of its own with the `daisy-sphinx-content` class, **When** a page renders, **Then** the theme's stylesheet draws the body as it does in the package's template.
3. **Given** markup of the developer's own inside that element with the `daisy-sphinx-escape` class, **When** a page renders, **Then** the theme's rules leave it alone.

### US-11 — A developer loads a Sphinx extension's own stylesheet or script on the pages that need it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

An extension that needs its own stylesheet or script, such as a diagram extension that draws in the browser, gets neither from a JSON build, and the package loads nothing for it.

**Acceptance scenarios**

1. **Given** an override of `mvp_sphinx/page.html` whose `styles` or `extra_js` block keeps `{{ block.super }}` and adds the extension's files, **When** a page renders, **Then** it loads those files as well as the package's own.
2. **Given** such an override that tests `body` for the extension's markup, **When** a page with that markup renders, **Then** the files are loaded, and **When** a page without it renders, **Then** they are not.

## Behaviour

### The theme's stylesheet

- `DocsBuild.THEME_STYLESHEET` (`mvp_sphinx/docs_build.py`) is `_static/styles/sphinx-daisyui-content.css`. `DocsBuild.file` serves that one path from `_static/`, confined to that folder like images and downloads, and no other file of `_static/` (FS-001).
- `DocumentationApp.theme_stylesheet(build)` (`mvp_sphinx/mounted.py`) returns that file's address under the app, or an empty string when the build has no such file. `PageView.get` passes it to the template as `theme_stylesheet`. `DocumentationApp.theme_stylesheet_link(build)` gives the same file as a `<link>` for markup drawn outside a page (FS-009).
- `mvp_sphinx/templates/mvp_sphinx/page.html` extends the `styles` block with `{{ block.super }}`, then the theme's stylesheet when there is one, then `mvp_sphinx/page.css`, then `mvp_sphinx/example.css` on a page with a live example (FS-008). The host project's own pages extend none of this, so nothing reaches them.
- The theme is selected at build time. `build_docs` adds `-D html_theme=daisyui` unless `conf.py` assigns `html_theme` (FS-010), the demo's `conf.py` names it (FS-013), and a project that runs `sphinx-build` itself sets `html_theme = "daisyui"` (README, Quickstart step 2). sphinx-daisyui is a dependency of the package.
- The stylesheet uses CSS `@scope`, which needs Chrome 118, Firefox 146 or Safari 17.4. An older browser shows the page's text with the shell's own styles and none of the theme's.

### The body

- The body reaches the page exactly as Sphinx and the theme wrote it. `PageView.get` marks it safe as the host's own build and passes it as `body` and `body_parts` (FS-001, FS-008). The template renders it inside `article.daisy-sphinx-content`, inside `.mvp-sphinx-page`, the element `page.css` sizes (FS-003).
- The theme's markup carries what a stylesheet cannot add. Each table, and each equation set out on its own line (FS-005), is in `div.daisy-sphinx-scroll` with `role="region"`, `tabindex="0"` and an `aria-label`: a table's caption, or `Table`. Each `a.headerlink`, beside a heading, a glossary term, a caption, an equation's number or a signature, has an `aria-label` made of its `title` and the text it belongs to. An entry's link is named by the `id` Sphinx gave it for a top-level entry and by its `sig-name` for a member of a class. Admonition and version-note titles carry an inline SVG icon chosen by kind.
- The theme draws each element the way daisyUI draws its nearest component, from the theme's colours, radii and border width: admonitions as soft alerts (note: informational, tip and hint: helpful, warning, caution and attention: cautionary, danger and error: dangerous, `seealso` and `todo` with colours of their own, a titled or unknown kind informational, a box inside another keeping its own colour), version notes as a thin line in the colour of the change, code on the theme's neutral colour with a caption as its title bar, tables in a bordered box, keys as `kbd`, `:guilabel:` and `:menuselection:` marked out, sphinx-design's components as card, tabs, collapse, badge and btn. Signatures sit on a raised strip with an edge in the primary colour, and nested entries read as inside their parent. Headings and signatures carry `scroll-margin-top`, and django-mvp's own `scroll-padding-top`, from its measured header height, keeps a linked element clear of the top bar. Transitions are dropped under `prefers-reduced-motion`.
- Sphinx's own stylesheets, and those of sphinx-design and sphinx-copybutton, are never loaded by the package.

### What the package sets

- `mvp_sphinx/static/mvp_sphinx/page.css` declares, in the theme's own `@scope (.daisy-sphinx-content)` block and after the theme's file so it wins the tie, `--daisy-sphinx-page-bg` as django-mvp's `base-200` and `--daisy-sphinx-surface` as 6% of `base-content` mixed into `base-200`. Its other rules lay out the page and "On this page" (FS-003).
- The package makes no other colour for page content. Every colour the theme's stylesheet applies is a daisyUI token or a mix of tokens, so the page follows the host's themes and dark mode.

### Contents lists in a page

- A `toctree` in a page is written by the theme as `.toctree-wrapper .daisy-nav-list`, with a `daisy-nav-toggle` button carrying `aria-expanded` on each entry that has pages under it. It sits outside the theme's scope, so `page.css` draws it: no bullets, each level indented, a toggle's arrow turned when open, the list after a closed toggle hidden, and no transition under `prefers-reduced-motion`.
- `mvp_sphinx/static/mvp_sphinx/toctree.js`, loaded with `defer` on every page, listens for clicks on such a toggle and flips its `aria-expanded`.

### Extensions with their own files

- The package loads nothing for a Sphinx extension beyond what Sphinx, MyST and sphinx-design write. A project adds an extension's files by overriding `mvp_sphinx/page.html` and extending `styles` or `extra_js`, keeping `{{ block.super }}`, and may test `body`, which holds the page's markup, to load them only where needed. The README advises serving them from the project's own static files.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The sphinx-daisyui theme draws page content** (ADR 0009): its stylesheet and the markup it writes into the body, served from the build that wrote them. The package's own stylesheet and body rewrite (ADR 0003, ADR 0008) are gone.
- **Every colour comes from the host's theme.** The theme's stylesheet reads only daisyUI's tokens. The package sets two surfaces in `page.css` and no other colour.
- **Admonitions are grouped by meaning**, and a kind with no meaning of its own reads as information.
- **Only the theme's stylesheet is served from `_static/`**, and Sphinx's own stylesheets never reach the page.
- **Every table and display equation sits in a focusable, named scrolling region**, wide or not, because the server cannot know the reader's screen.
- **Headings, terms and entries carry a link a reader can copy**, named for a screen reader and landing below the top bar.
- **Every reference entry is drawn the same way**, whatever its language and however it was written.
- **The look is settled by eye, not in requirements.** The spec names what a reader can tell apart and reach.

## Out of scope

- Serving the stylesheet as a file, and the page template's other blocks: FS-001.
- The page's column and reading width (`--daisy-sphinx-max-width`), On this page, the edit link and previous and next: FS-003.
- Maths, the equation region's use for notation and the typesetting: FS-005.
- The search box and results page: FS-007. Live examples and `example.css`: FS-008. The stylesheet linked into a page extract: FS-009.
- The `build_docs` command and its default theme: FS-010. The demo's kitchen sink: FS-013.
- Sphinx's general index and module index as pages of their own, a copy button for code blocks, signatures or equations, collapsing entries, print styles: not part of the package.
- Component documentation pages: a prototype with no spec yet (issue 184).

## Code

- `mvp_sphinx/docs_build.py` (`DocsBuild.THEME_STYLESHEET`, `DocsBuild.file`)
- `mvp_sphinx/mounted.py` (`DocumentationApp.theme_stylesheet`, `DocumentationApp.theme_stylesheet_link`)
- `mvp_sphinx/views.py` (`PageView.get`: `theme_stylesheet`, `body`)
- `mvp_sphinx/templates/mvp_sphinx/page.html` (blocks `styles`, `content`, `extra_js`; `article.daisy-sphinx-content`)
- `mvp_sphinx/static/mvp_sphinx/page.css` (`--daisy-sphinx-page-bg`, `--daisy-sphinx-surface`, `.toctree-wrapper .daisy-nav-*`)
- `mvp_sphinx/static/mvp_sphinx/toctree.js`
- `pyproject.toml` (`sphinx-daisyui` in `dependencies`)
- Tests: `tests/test_views.py` (`TestContentStyling`, `TestEntryLinks`), `tests/test_demo.py` (`TestDemoGuideStates`), fixtures `tests/sphinx/guide/content.rst` and `tests/sphinx/reference/api.rst`
- Docs: `README.md` ("How pages look and the page template", "Sphinx extensions with their own CSS or JavaScript"), `CONTEXT.md` (**Reference entry**, **Signature**), `CONSTITUTION.md` Article XIII, `docs/adr/0003-style-page-content-with-a-scoped-theme-stylesheet-and-rewrite-only-what-css-cannot.md`, `docs/adr/0008-draw-page-content-from-daisyui-tokens-in-an-scope-block.md`, `docs/adr/0009-draw-page-content-with-the-sphinx-daisyui-theme.md`
