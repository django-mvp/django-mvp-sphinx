# FS-005: Maths

**Serves**: G9 (Developer docs look right too: API reference pages and maths render properly in the host's theme) · G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar)

Notation an author writes with Sphinx's `math` role or directive is typeset in the reader's browser by MathJax 4, inside a sentence or set out on its own line, in the colours of the host project's theme and following dark mode. A docs build made with Sphinx's default settings for maths leaves the notation in the page for the browser, and the package does the rest. Only a page that holds maths loads the library, from the jsDelivr CDN as Sphinx's own HTML build does, with a small settings file that limits MathJax to what Sphinx marked as maths. Every other page, and the host project's own pages, load neither. Where the library cannot load, the reader sees the notation as the author wrote it. A wide equation scrolls in its own focusable region, and a numbered equation's number links to it. How the rest of a page's content looks is FS-004.

## User stories

### US-1 — A reader reads typeset maths in the site's theme — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with maths inside a sentence, **When** a reader opens it, **Then** the maths is typeset as notation within the line of text.
2. **Given** a page with maths set out on its own line, **When** a reader opens it, **Then** the maths is typeset as notation, set apart from the prose around it.
3. **Given** maths inside an admonition, a table cell, a list item or a heading, **When** a reader opens the page, **Then** it is typeset like maths anywhere else.
4. **Given** typeset maths, **When** the reader switches between the light and dark themes, **Then** the notation follows the theme and stays the colour of the text around it.
5. **Given** typeset maths, **When** a screen-reader user reaches it, **Then** it is available to them as maths, not skipped or read as markup.
6. **Given** a page with maths, **When** it is typeset, **Then** only what Sphinx marked as maths is read as notation, and a dollar sign or backslash elsewhere on the page, in the host project's shell included, is left as it is.

### US-2 — A reader whose browser cannot typeset maths still reads it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with maths, **When** the library cannot load, because scripts are off, the reader's network has no outside access or the site's content security policy does not allow `cdn.jsdelivr.net`, **Then** each piece of notation is shown as the author wrote it, in the code font, and the rest of the page is shown as usual.
2. **Given** a formula holding a command MathJax does not know, **When** the page is typeset, **Then** the command's name is shown in the theme's error colour, not MathJax's own red, and the rest of the formula and the other maths on the page are typeset.
3. **Given** a formula MathJax cannot parse at all, **When** the page is typeset, **Then** that formula is marked as an error drawn from the theme's colours, and the other maths on the page is still typeset.

### US-3 — A reader of a page with no maths loads nothing for it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page of the documentation app with no maths, an API reference page included, **When** a reader opens it, **Then** neither the settings file nor the library is loaded.
2. **Given** a page of the host project's own, **When** a reader opens it, **Then** neither is loaded.
3. **Given** a page whose only `\(` or `\[` is in a code sample, **When** a reader opens it, **Then** neither is loaded.

### US-4 — A reader on a narrow screen reaches every part of a wide equation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an equation set out on its own line and wider than the reading area, **When** a reader opens the page on a narrow screen, **Then** the page does not scroll sideways and every part of the equation can be reached by scrolling the equation's own region.
2. **Given** an equation set out on its own line, **When** a keyboard-only reader moves focus through the page, **Then** they reach its scrolling region, named "Equation", or "Equation" and its number, and can scroll it, before typesetting and after.
3. **Given** a numbered equation, **When** its region scrolls, **Then** the number stays outside the region, beside the equation.

### US-5 — A reader follows a reference to a numbered equation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a numbered equation, **When** a reader opens the page, **Then** its number is shown with it, distinguishable from the notation, and the equation carries an `id`.
2. **Given** the number's link, **When** a screen-reader user reaches it, **Then** its name holds the number, such as "Link to this equation: (1)", so two equations' links have different names.
3. **Given** a reference in the text to a numbered equation, **When** the reader follows it, **Then** the page shows that equation, below the shell's top bar.

### US-6 — A developer gets maths typeset from a default Sphinx build, with nothing to add — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a docs build made with Sphinx's default settings for maths (`html_math_renderer` left alone), **When** a page with maths is served, **Then** its notation reaches the page as written, each piece inside an element with the `math` class, and the page loads the settings file and the library with no step by the host project beyond those needed to serve the pages.
2. **Given** a page with maths, **When** it renders, **Then** the settings file is loaded as a plain script before the library, which is loaded with `defer`, so the settings are in place when the library runs.
3. **Given** an environment where Sphinx cannot be imported, **When** a page with maths is requested, **Then** it is served with the library, as anywhere else.
4. **Given** a build that renders maths as images, **When** a page with maths is served, **Then** the images are shown, and the library is loaded and finds nothing to typeset.

### US-7 — A developer loads the typesetting library from a source of their own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

A project that does not accept a third-party script in its pages, which run with the reader's session, or that needs the library from another source, replaces the two script tags.

**Acceptance scenarios**

1. **Given** an override of `mvp_sphinx/page.html` whose own `extra_js` block loads the settings file and a copy of the library from the project's static files in place of the CDN's, **When** a page with maths renders, **Then** it loads the project's copy and nothing from the CDN.

## Behaviour

### Knowing a page holds maths

- `has_maths(markup)` (`mvp_sphinx/page_body.py`) parses the page body with the standard library's `HTMLParser` and returns `True` when a start tag's class list includes `math`. Sphinx marks inline notation as `span.math` and displayed notation as `div.math`. A code sample's text is escaped, so it never counts.
- `PageView.get` (`mvp_sphinx/views.py`) passes `has_maths` to the template for every page. The `has_maths_elements` key Sphinx writes into a page's file is not read.

### Loading the library

- `mvp_sphinx/templates/mvp_sphinx/page.html` adds two tags to the `extra_js` block when `has_maths` is true: `<script src="{% static 'mvp_sphinx/maths.js' %}">` and `<script defer src="https://cdn.jsdelivr.net/npm/mathjax@4/tex-mml-chtml.js">`, the address Sphinx's own HTML build uses. It follows MathJax's newest 4.x release and carries no integrity check.
- MathJax fetches its fonts and speech rules from the same CDN once it runs. A content security policy has to allow `cdn.jsdelivr.net` for scripts and fonts, and inline styles, for typeset maths to show.

### The settings

- `mvp_sphinx/static/mvp_sphinx/maths.js` sets `window.MathJax` before the library runs: `startup.elements` is `[".math:not(:has(.math))"]`, the innermost elements Sphinx and the theme marked as maths, so nothing else on the page is scanned and notation inside two nested `math` elements is set once. `options.ignoreHtmlClass` is `daisy-sphinx-content`, the class on the element holding the body, and `options.processHtmlClass` is `math`. `tex.noundefined.color` is the theme's error colour mixed 60% toward its text colour, `color-mix(in oklab, var(--color-error) 60%, var(--color-base-content))`, so an unknown command is drawn in the theme's error colour at 4.5:1 or better on the page, in both default themes.

### What the theme draws

- The sphinx-daisyui theme (FS-004) wraps each displayed equation's notation in `div.daisy-sphinx-scroll` with `role="region"`, `tabindex="0"` and `aria-label` "Equation" or "Equation" and its number. A numbered equation's `div.math` carries `id="equation-<label>"` and a `span.eqno` holding the number and its `a.headerlink`, outside the region. Its stylesheet sets `.math` in the monospace font, which is how untypeset notation reads, and draws `mjx-merror` on a tint of the error colour with the theme's text colour.
- MathJax 4 gives each typeset container keyboard focus, speech text and Braille, which is how a screen-reader user reaches it as maths. Inside a focused container the arrow keys explore the expression, so scrolling is the region's job.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The reader's browser typesets the maths, with MathJax 4 from the jsDelivr CDN**, at the address Sphinx uses. The maintainer accepted the CDN "for now". Shipping the library with the package stays open.
- **Only a page with maths loads anything for it**, and a page knows from its own markup, not from a key Sphinx happens to write.
- **MathJax reads only what Sphinx marked as maths**, never the host project's shell.
- **Without typesetting, the notation shows as written.** One bad formula does not stop the others.
- **A wide equation scrolls in the same focusable, named region a table does**, so a keyboard reader can scroll it before and after typesetting.
- **Typeset maths takes the colour of the text around it**, and an unknown command the theme's error colour.

## Out of scope

- How the rest of a page's content looks, the theme's stylesheet and the scrolling region's look: FS-004.
- Which headings On this page lists, including a heading that holds maths: FS-003.
- Shipping MathJax with the package, typesetting at build or request time, and a setting for the library's address: not part of the package.
- Images of maths from a build that renders maths as images: shown as any image (FS-004).

## Code

- `mvp_sphinx/page_body.py` (`has_maths`)
- `mvp_sphinx/views.py` (`PageView.get`: `has_maths`)
- `mvp_sphinx/templates/mvp_sphinx/page.html` (block `extra_js`)
- `mvp_sphinx/static/mvp_sphinx/maths.js` (`startup.elements`, `options.ignoreHtmlClass`, `options.processHtmlClass`, `tex.noundefined.color`)
- Tests: `tests/test_page_body.py` (`TestMathsDetection`), `tests/test_static/test_maths_js.py` (`TestMathsSettings`), `tests/test_views.py` (`TestMaths`, `TestNumberedEquations`), `tests/test_demo.py` (`TestDemoGuideStates`), fixtures `tests/sphinx/reference/maths.rst` and `tests/sphinx/reference/plain.rst`
- Docs: `README.md` ("Maths"), `CONTEXT.md` (**Maths**), `docs/adr/0009-draw-page-content-with-the-sphinx-daisyui-theme.md`
