# FS-008: Live examples

**Serves**: G8 (A page can show a working example running live next to its source code) · G3 (Adopting it takes a mount and two lines in the Sphinx config, the extension and the theme, with no templates to write)

An author can put a live example on a page of the documentation: a page of the host project itself, running in a frame inside the documentation page, with the code that makes it beside or under it. The reader uses the example where it sits. They fill in its form, send it and see what the site answers, and the documentation page keeps its address. The author writes one `live-example` directive naming the page's address and the files to show, and the extension the host project already names in `conf.py` provides it. The example is the host project's own page at its own address, written without the application shell on a template this package ships, and the host project's own rule for that address decides who sees it. The package runs no code written in the documentation and ships no examples. The source is copied into the docs build when the docs are built, so serving a page with an example still reads only the docs build and never imports Sphinx.

## User stories

### US-1 — A developer puts a live example on a page with one directive — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page whose source holds a `live-example` directive naming an address of the site and one source file, **When** the docs are built and the page is requested, **Then** the page renders inside the application shell with a frame whose address is the example's address on the same site, and with the named file's code.
2. **Given** a host project whose `conf.py` already names the package's extension, **When** an author adds a live example to a page, **Then** the build succeeds with no further setting and no template written by the author.
3. **Given** a directive placed between two paragraphs, **When** the page renders, **Then** the example sits between those paragraphs, and the page's other content, its contents in the sidebar and its On this page list are the same as without the example.
4. **Given** a page with two live examples, **When** it renders, **Then** each has its own frame, with names that differ, and its own controls.
5. **Given** a page with a live example, **When** it renders, **Then** it links the stylesheet `mvp_sphinx/example.css`, and a page with no example does not.
6. **Given** a docs build with no live examples in it, **When** its pages are requested, **Then** each page's body is served as Sphinx wrote it.
7. **Given** an environment where Sphinx cannot be imported, **When** a page with a live example is requested, **Then** it renders the same as where Sphinx is installed.

### US-2 — A reader uses a live example without leaving the documentation page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a live example holding a form, **When** the reader sends it, **Then** the site's answer, its errors or the page it redirects to with its message, appears in the frame, and the documentation page's address and content are unchanged.
2. **Given** a page with two live examples, **When** the reader uses one, **Then** the other is unchanged.
3. **Given** an example the reader has used, **When** they choose "Start again", **Then** the frame loads the example's address again, as it was when the page was opened, and the documentation page does not reload.
4. **Given** a live example, **When** the reader chooses "Open on its own", **Then** the browser opens the example's address as a page of its own, where it shows as it does in the frame.
5. **Given** an example that is still loading, **When** the page is shown, **Then** the frame's place is held at its full height, and the source is already readable.
6. **Given** a page read in the host's dark theme, **When** the example shows, **Then** it is in the dark theme too, because it is a page of the same site.

### US-3 — A reader reads the code that makes the example — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an example with one source file, **When** the page renders, **Then** the code shown is the file's text as it was when the docs were built, under the file's name, with characters that mean something in HTML shown as written.
2. **Given** an example with several source files, **When** the page renders, **Then** the reader sees one file's code at a time, can tell which file it is by a name that differs from the others', and can move between them in the order the author gave, scripts on or off.
3. **Given** a source in a language Sphinx highlights, **When** the page renders, **Then** its code is highlighted as a code block of that language is on the same page, and a `.html` file is highlighted as a Django template.
4. **Given** a documentation app serving a docs build, **When** the host project changes a source file and rebuilds the docs, **Then** the next request for the page shows the new code without the site being restarted.

### US-4 — A developer shows several files, or part of a file, beside an example — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a directive whose content names several files, one to a line, **When** the docs are built, **Then** every file's code is written for the example, in that order.
2. **Given** a line that ends with `first-last` or one line number, **When** the docs are built, **Then** only those lines are shown, counted from 1, with the indentation they all share removed.
3. **Given** a path relative to the documentation page's own file, or one starting with `/`, **When** the docs are built, **Then** it is read from beside the page, or from the documentation's source directory.
4. **Given** a path holding a space and no line range, **When** the docs are built, **Then** the whole line is read as the path, and a last word is read as lines only when it is a number or two numbers joined by a hyphen.
5. **Given** two files of one example with the same name in different folders, **When** the page renders, **Then** each is named with as many parent folders as tell it from the other, and a file named once keeps its plain name.
6. **Given** one file named twice with different lines, **When** the page renders, **Then** each is named with its lines added, as `views.py 12-25`.
7. **Given** an example whose source file changes, **When** the docs are rebuilt incrementally, **Then** the page is written again with the new code.

### US-5 — A reader reaches both the example and its source at any width — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an example whose own width on the page is at least 64rem, **When** the page renders, **Then** the source is beside the frame.
2. **Given** an example with less room than that, on a narrow screen or in a wide window with the sidebar and On this page showing, **When** the page renders, **Then** the source is under the frame, both can be reached, and neither makes the page scroll sideways.
3. **Given** an example asked to be stacked, **When** the page renders at any width, **Then** the source is under the frame.
4. **Given** an example taller than its frame, or code taller than its pane, **When** the reader scrolls inside it, **Then** all of it can be read and used.

### US-6 — A developer stacks one example, or every example of a build — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a directive with `:layout: stacked`, **When** the docs are built, **Then** the example is written stacked.
2. **Given** `mvp_sphinx_live_example_layout = "stacked"` in `conf.py`, **When** the docs are built, **Then** every example without the option is stacked, and one with `:layout: side-by-side` is not.
3. **Given** neither the option nor the setting, **When** the docs are built, **Then** every example is side by side.
4. **Given** a `:layout:` value that is neither layout, **When** the docs are built, **Then** the build reports it on that page and the page gets no example.
5. **Given** a setting that is neither layout, **When** the docs are built, **Then** Sphinx warns and every example without the option is side by side.
6. **Given** a docs build made before layouts existed, whose examples carry none, **When** a page is served, **Then** its examples are side by side.

### US-7 — A developer writes the example's page without the application shell — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an example's template that extends `mvp_sphinx/example.html` and fills the `content` block, **When** its address is requested, **Then** it answers with its content and the host's theme, stylesheets and scripts, and without the application shell.
2. **Given** such an example holding a form, **When** the form is sent invalid, **Then** the answer shows the form's errors without the shell.
3. **Given** such an example whose view redirects to `request.path` after a valid post and adds a message, **When** the form is sent, **Then** the page it redirects to shows the message without the shell.
4. **Given** a page of the site whose template has the shell, **When** it is named as an example, **Then** it shows with the shell inside the frame.
5. **Given** a host project's own `base.html` that extends `mvp/base.html`, **When** it uses live examples, **Then** that template does not change.

### US-8 — A developer hears about a mistake in a directive when the docs are built — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a directive naming a source file that does not exist, or one that is not UTF-8 text, **When** the docs are built, **Then** Sphinx warns at the directive's line, naming the file, and the example keeps its other sources.
2. **Given** a line range that is reversed, zero or past the end of the file, **When** the docs are built, **Then** Sphinx warns, naming the file, and that source is left out.
3. **Given** a directive left with no source at all, or with no content lines, **When** the docs are built, **Then** Sphinx warns and the page gets no example.
4. **Given** a directive whose address is not a path of the site, such as `https://host/x`, `//host/x`, `/\host/x` or `host/x`, **When** the docs are built, **Then** Sphinx warns and the page gets no example and none of its sources.
5. **Given** any of these, **When** Sphinx is run with `-W`, **Then** the build fails.

### US-9 — A reader still has a working page when an example can't be shown — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an example naming an address the site does not have, **When** the page is requested, **Then** it renders successfully, says in the frame's place that the example isn't available on this site, and still shows the source.
2. **Given** an example at an address the reader is not allowed to see, **When** the page is requested, **Then** the page renders with the source, and the frame gets the same answer from the site, a sign-in page or a refusal, as that reader gets by requesting the address directly.
3. **Given** an example whose view fails, **When** the page is requested, **Then** the documentation page itself responds successfully, and the frame shows the site's own error page.
4. **Given** a docs build whose example names an address on another site, made by an older or altered extension, **When** the page is requested, **Then** no frame is drawn and the example is treated as unavailable.
5. **Given** a browser with scripts turned off, **When** a page with a live example is requested, **Then** the frame, the source, "Start again", "Open on its own" and the tabs between source files all work.
6. **Given** a documentation app whose reader rule excludes a reader, **When** that reader requests a page with a live example, **Then** they get what the reader rule gives for any page, and none of the source.

## Behaviour

### The directive

- `LiveExample` (`mvp_sphinx/live_example.py`) is a `SphinxDirective` that `setup` in `mvp_sphinx/navigation.py` registers as `live-example`, with the setting `mvp_sphinx_live_example_layout` (`side-by-side` unless `conf.py` sets it, checked by Sphinx against the two layouts). Its one argument is the address; its options are `:title:` and `:layout:` (`side-by-side` or `stacked`); each content line is a source.
- The whole address must match `LiveExample.ADDRESS`: it starts with a `/` that is not followed by a second `/`, and holds no backslash and no whitespace.
- `LiveExample.source` resolves a path with `env.relfn2path`, as `literalinclude` does, records it with `env.note_dependency`, reads it as UTF-8 and cuts the lines a range names, dedented. `LiveExample.LINES` splits a range off the last word only when it has that shape.
- `LiveExample.language` takes the first alias of the Pygments lexer for the file's name (`find_lexer_class_for_filename`), with `.html` read as `html+django` (`LANGUAGE_OVERRIDES`), and `text` when Pygments has none. Each source is an ordinary `literal_block`, so Sphinx highlights it as it does a code block.
- `LiveExample.names` names each source by its file, adding parent folders one at a time until its tail differs from every other file of the example, and adds the lines only to a source with lines whose file is named more than once.
- The directive writes `raw` HTML nodes around the blocks: a `div.mvp-sphinx-example` carrying `data-address`, `data-title` and `data-layout`, and inside it one `div.mvp-sphinx-example-source` with `data-name` per source, each value escaped with `html.escape`. A build read by anything that does not know about examples shows the sources as plain code blocks.
- `mvp_sphinx.navigation` and `mvp_sphinx.live_example` are the only modules that import Sphinx. `mvp_sphinx.examples` owns the class and attribute names both sides use, and the directive imports them from it.

### Serving a page with examples

- `PageView.get` (`mvp_sphinx/views.py`) passes every page body to `LiveExamples.parts` (`mvp_sphinx/examples.py`) and gives the template `body_parts` and `has_examples`. A body that does not contain `mvp-sphinx-example` is returned as one markup part without being parsed.
- `ExampleReader`, an `HTMLParser`, counts `div` elements from each wrapper to its matching close and records offsets, so the body is cut into markup and examples and the source passes through byte for byte. A self-closed `div` counts as an opening and a stray closing `div` never takes the depth below zero. An example whose wrapper never closes stays in the markup.
- `LiveExamples.parts` always alternates markup and example, starting and ending with markup that may be empty. Each example is a dict with `id` (`mvp-sphinx-example-<n>`), `title`, `address`, `layout`, `available` and `sources` (`name` and `html`).
- `LiveExamples.available` checks the address with Django's `url_has_allowed_host_and_scheme(address, allowed_hosts=None)`, takes off the query, the fragment and the script prefix, decodes the path and asks `django.urls.resolve` for it. It never requests the example's page, so a slow or failing example costs the documentation page nothing.
- `mvp_sphinx/templates/mvp_sphinx/page.html` draws each markup part as written and each example with the component `<c-mvp_sphinx.live_example>`, and links `mvp_sphinx/example.css` in its `styles` block when `has_examples` is true.

### How an example is drawn

- `mvp_sphinx/templates/cotton/mvp_sphinx/live_example.html` draws a `section` labelled by the example's title, or "Live example" translated, with "Start again" (a link to the address aimed at the frame's name) and "Open on its own" (the same address with no target) in its title bar. The frame is an `iframe` with `loading="lazy"`, no `sandbox`, and the title as its own title, in a holder with daisyUI's `skeleton` class. An unavailable example shows a warning `c-alert` in the frame's place and no links.
- One source shows its name above its code. Several are daisyUI tabs made of radio inputs, named per example and the first checked. The component holds no script.
- `mvp_sphinx/static/mvp_sphinx/example.css` makes each example a size container, puts the two panes side by side for `data-layout="side-by-side"` only when the example is at least 64rem wide, gives the frame and its holder a minimum height of 28rem and lets a source taller than 26rem scroll. The package's own page keeps its text to the theme's reading width, narrower than 64rem, so on it every example is stacked; a page template with a wider column gets them side by side.
- The title bar and the frame's pane carry `daisy-sphinx-escape`, so the theme's page-content stylesheet (FS-004) stops short of them, and the source is drawn as any code block.

### The example's page

- `mvp_sphinx/templates/mvp_sphinx/example.html` extends the host's `base.html` and replaces its `app` block, the one that holds django-mvp's shell, with a `main` element holding `{% block content %}` and `<c-mvp.messages>`. The page has no shell wherever it is opened.
- A form in an example posts to the example's own address, so its answer appears in the frame.

### Letting the site frame itself

- Django sends `X-Frame-Options: DENY` by default, and a browser then shows nothing in the frame. A host project that uses live examples sets `X_FRAME_OPTIONS = "SAMEORIGIN"`, which also covers the sign-in and error pages an example may show, and includes `'self'` in any `frame-ancestors` of its `Content-Security-Policy`. The README documents both. The package cannot check either: a system check cannot tell whether a docs build holds examples, and a view can exempt itself.

### Who sees what

- The frame is requested by the reader's own browser with their session, so the host project's rule for the example's address decides what appears in it. The documentation app's reader rule (FS-006) decides who gets the documentation page and with it the source, and the page makes no example reachable that the site would refuse at its own address.

### In the demo project

- The demo guide's "Live examples" pages, `demo/docs/examples/a-working-form.rst` and `demo/docs/examples/when-an-example-cannot-run.rst`, hold a contact form with three sources, a stacked example showing part of a template, a slow example, one whose address is gone, one for staff only and one that fails. Their pages are in `demo/examples/` and `demo/templates/demo/examples/`, written on `mvp_sphinx/example.html`, and `demo/settings.py` sets `X_FRAME_OPTIONS`. The demo's page column is the package's own, so it shows no example side by side, and the first of those pages says why its examples are stacked.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). The maintainer's planning notes: [planning-notes.md](planning-notes.md).

- **An example is a page the host project already serves, on the same site.** The package never runs code written in the documentation and ships no examples. An address on another site is refused when the docs are built and checked again when the page is served.
- **The source is a copy made when the docs are built.** Serving reads only the docs build. The example is live, so the two can drift until the next build.
- **Using the example never moves the documentation page.** The reader can start it again and open it on its own.
- **The host project's own rule decides who sees an example.** The documentation app's reader rule covers the page and its source and nothing else.
- **A broken example never breaks the page**, and a mistake in a directive is a warning when the docs are built.
- **The example's page is written without the shell**, on `mvp_sphinx/example.html`, which replaces django-mvp's public `app` block. The host's `base.html` keeps extending `mvp/base.html`, and nothing is asked of django-mvp.
- **Framing is a documented setup step**, `X_FRAME_OPTIONS = "SAMEORIGIN"`, that the package cannot check.
- **Part of a file is a range of lines**, and nothing more until a host asks.
- **The build writes an example as elements with ordinary code blocks between them**, and the page reads them with a parser.
- **Side by side depends on the example's own width**, not the window's. The frame keeps one fixed minimum height and a taller example scrolls inside it.
- **`example.css` is a file of its own**, linked only by a page with an example.

## Out of scope

- An example whose code is written in the documentation page and run by the package, with its result under the code: issue 80, a request with no spec yet. It would change the rule that the package runs no code written in the documentation.
- Pages that document a component by drawing it in the page from a form of its properties, without a frame: issue 184, a prototype with no spec yet.
- Editing an example's code in the browser, running code typed into the page, examples from other sites, and growing the frame to fit the example: not part of the package.
- Serving pages, the application shell and the docs build being read per request: FS-001.
- How highlighted code and the rest of a page's content look: FS-004.
- Who may read the documentation: FS-006.
- A live example inside a page extract, which leaves it out: FS-009.
- The demo project's other pages and the demo as a whole: FS-013.

## Code

- `mvp_sphinx/live_example.py` (`LiveExample`: `ADDRESS`, `LINES`, `LANGUAGE_OVERRIDES`, `run`, `layout`, `opening`, `closing`, `language`, `names`, `source`; `Source`)
- `mvp_sphinx/navigation.py` (`setup`: the `live-example` directive and the `mvp_sphinx_live_example_layout` setting)
- `mvp_sphinx/examples.py` (`ExampleReader`; `LiveExamples`: `EXAMPLE_CLASS`, `SOURCE_CLASS`, `ADDRESS_ATTRIBUTE`, `TITLE_ATTRIBUTE`, `NAME_ATTRIBUTE`, `LAYOUT_ATTRIBUTE`, `LAYOUTS`, `parts`, `example`, `available`)
- `mvp_sphinx/views.py` (`PageView.get`: `body_parts`, `has_examples`)
- `mvp_sphinx/templates/mvp_sphinx/page.html` (blocks `styles` and `content`)
- `mvp_sphinx/templates/cotton/mvp_sphinx/live_example.html` (component `mvp_sphinx.live_example`)
- `mvp_sphinx/templates/mvp_sphinx/example.html` (block `app`, block `content`)
- `mvp_sphinx/static/mvp_sphinx/example.css`
- Demo: `demo/docs/examples/`, `demo/examples/views.py`, `demo/templates/demo/examples/`, `demo/urls.py` (`example_contact`, `example_status`, `example_slow`, `example_staff`, `example_broken`), `demo/settings.py` (`X_FRAME_OPTIONS`)
- Tests: `tests/test_live_example.py`, `tests/test_examples.py`, `tests/test_views.py` (`TestLiveExamples`, `TestUnavailableExample`, `TestRefusedExample`, `TestFailingExample`, `TestReaderRule`, `TestRebuild`), `tests/test_demo.py` (the live example tests, `TestExamplePage`), fixtures `tests/sphinx/examples/`
- Docs: `README.md` ("Live examples"), `CONTEXT.md` (**Live example**, **Example source**), `docs/adr/0009-draw-page-content-with-the-sphinx-daisyui-theme.md`
