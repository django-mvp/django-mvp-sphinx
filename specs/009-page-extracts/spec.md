# FS-009: Showing a page somewhere else

**Serves**: G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar)

A developer can take a page of a documentation app, or one section of a page, and show it anywhere on the host project's site. The main use is django-mvp's page info dialog: the info icon beside a view's title opens the documentation itself, not a link to it, with a button at the foot of the dialog that opens the full page. The developer asks the documentation app with `page_extract(address, request)`, naming the page by the address it is served at below the app's prefix and a section by its anchor, or places it from a template with the `page_extract` tag. They get back a page extract: the page's body without its title, drawn in the documentation app's styles, with every link and image leading into the documentation app, plus the title as plain text and the page's address. It follows the documentation app's reader rule, it is read from the docs build each time it is asked for, and Sphinx is never needed to read it. When the extract can't be had, the developer gets nothing, never an error, so the host page renders as if it had set no explanation. Under it sits `page_markup`, which gives the same page as plain markup for code that reshapes it, such as the assistant's read tool (FS-012).

## User stories

### US-1 — A developer shows a documentation page in a view's info dialog — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page of a mounted documentation app, **When** a developer asks for its extract by the page's address and the current request, **Then** they get its content, its title as plain text, and the page's address in the documentation app.
2. **Given** a view whose `get_page_info` returns `{"text": extract.content}`, **When** the view renders, **Then** its info dialog holds the page's content as markup, not as escaped text.
3. **Given** a page extract, **When** it is read, **Then** the page's own title heading, with the eyebrow the theme writes above it, is not part of its content, and everything else of the page is, a second top-level section included.
4. **Given** the empty address, **When** a developer asks for its extract, **Then** they get the front page's.
5. **Given** an address without its trailing slash, **When** a developer asks for its extract, **Then** they get the page at the address with it, as a reader requesting it is redirected there.
6. **Given** a page that changes in a rebuild of the docs, **When** its extract is asked for after the rebuild, **Then** it has the rebuilt content, without the site being restarted.
7. **Given** an environment where Sphinx cannot be imported, **When** a developer asks for an extract, **Then** they get it.

### US-2 — A reader reads the documentation in a screen's info dialog without leaving the screen — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a screen whose info dialog holds a page extract, **When** the reader opens the info icon, **Then** the dialog shows the page's content in the styles the documentation app's own pages use, admonitions included.
2. **Given** an extract whose page links to another page of the documentation, **When** the reader follows the link, **Then** it leads to that page in the documentation app.
3. **Given** an extract whose page shows an image or embeds a file from the docs build, **When** it is shown outside the documentation app, **Then** the image's address is the one the documentation app serves it at.
4. **Given** an extract whose page links to one of its own sections, **When** the reader follows the link, **Then** it leads to that section of the page in the documentation app.
5. **Given** an extract whose page links to another site, **When** it is shown, **Then** that link is as the author wrote it.
6. **Given** an extract whose page holds a table, **When** it is shown, **Then** the table scrolls in its own focusable region, as on the page itself.
7. **Given** an extract whose page holds maths or a live example, **When** it is shown, **Then** the maths is left as Sphinx wrote it, the live example is left out, and the rest of the page is shown.

### US-3 — A developer shows one section of a page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with several sections, **When** a developer asks for one by the page's address and the section's anchor, as in `reference/accounts#sharing`, **Then** the extract holds that section and nothing from the sections before or after it.
2. **Given** a section that holds a subsection, **When** a developer asks for the section, **Then** the subsection is part of it; and **given** the subsection's own anchor, **then** the extract ends where the subsection does.
3. **Given** a section extract, **When** it is read, **Then** the section's own heading is not part of its content, its title is the heading's text as a reader sees it, entity references such as an ampersand included, and its address is the page's address with the anchor.
4. **Given** the last section of a page, **When** a developer asks for it, **Then** they get it.
5. **Given** a section that links to another section of the same page, **When** its extract is shown outside the documentation app, **Then** the link leads to that other section in the documentation app.
6. **Given** an anchor that names no section, such as a label's own target on the line before a heading, **When** a developer asks for the extract, **Then** they get none, and a warning naming the documentation app and the address is logged.

### US-4 — A developer's page keeps working when the documentation can't be shown — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app whose docs build does not exist on this machine, **When** a developer asks for an extract, **Then** they get `None`, and no error is raised.
2. **Given** an address that names no page, **When** a developer asks for its extract, **Then** they get `None`, and a warning naming the documentation app and the address is logged by `mvp_sphinx.mounted`.
3. **Given** an address that leaves the docs build, such as one holding `..`, or one with a leading `/`, **When** a developer asks for its extract, **Then** they get `None`, and no file outside the build is read.
4. **Given** a page file that is not valid JSON or can't be read, **When** a developer asks for its extract, **Then** they get `None`, and a warning is logged.
5. **Given** a page holding nothing once its title is gone, such as one holding only a table of contents, **When** a developer asks for its extract, **Then** the extract is false; one holding text, or only an image, is true.
6. **Given** a view whose page info comes from an extract that could not be had, **When** the view renders, **Then** it renders successfully with no info icon.

### US-5 — A reader the documentation is closed to sees none of it on the host's pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app whose reader rule excludes the current reader, anonymous or signed in, **When** a developer asks for one of its extracts for that reader's request, **Then** they get `None`, and the screen shows no info icon.
2. **Given** a documentation app whose reader rule admits the current reader, **When** a developer asks for one of its extracts, **Then** they get it, and the screen shows the dialog.

### US-6 — A developer offers the full page from the dialog — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a view whose `get_page_info_actions` returns a button linking to an extract's `url`, **When** the view renders, **Then** the dialog's foot holds the button, and following it opens the page in the documentation app.
2. **Given** a section extract, **When** its `url` is followed, **Then** it opens the page at that section.
3. **Given** a documentation app mounted under a prefix, **When** an extract's address, or a link in its content, is read, **Then** it begins with that prefix, so it works wherever the host page is.
4. **Given** two documentation apps mounted in one project, **When** a developer asks each for an extract, **Then** each gives addresses under its own prefix and extracts of its own pages only.

### US-7 — A developer places a page from a template — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a template that loads `mvp_sphinx` and writes `{% page_extract "docs" "reference/accounts" %}`, **When** it renders with its request, **Then** it holds the page's extract content.
2. **Given** the tag with a section's anchor, **When** the template renders, **Then** it holds that section's content and nothing else of the page.
3. **Given** the tag with the address in a context variable, **When** the template renders, **Then** it places that page.
4. **Given** `{% page_extract "docs" address as name %}`, **When** the template renders, **Then** the name holds the extract, with its `title` and `url`.
5. **Given** several documentation apps, **When** the tag names one by its URL namespace, **Then** it reads from the app mounted under that namespace.
6. **Given** a reader the reader rule excludes, a missing build, or an address that names no page or section, **When** the template renders, **Then** the tag places nothing, and a name it binds holds an empty string.
7. **Given** a namespace under which no documentation app is mounted, or a template rendered without `request` in its context, **When** it renders, **Then** `ImproperlyConfigured` is raised, naming the mistake.

### US-8 — A developer reads a page as plain markup to reshape it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page of a mounted documentation app, **When** a developer calls `page_markup(address, request)`, **Then** they get its title, its address in the documentation app and its body without the title heading, with no styles around it.
2. **Given** an address without its trailing slash, **When** it is read, **Then** the page is the one at the address with it.
3. **Given** an address with a section's anchor, **When** it is read, **Then** the markup is that section alone, without its heading, and the address carries the anchor.
4. **Given** a page's markup, **When** it is read, **Then** its relative links lead under the app's prefix.
5. **Given** a missing page, or a reader the reader rule excludes, **When** it is read, **Then** the result is `None`.

## Behaviour

### Reading a page

- `DocumentationApp.page_markup` (`mvp_sphinx/mounted.py`) asks `has_permission(request)` first, django-mvp's `MountedApp` check that is the documentation app's reader rule (FS-006), and gives `None` when it does not admit the request. It splits the address at `#`, adds the trailing slash to a page path without one, and reads the page with `DocsBuild(self.build_dir_for(request)).page(...)`, so the build for the request's language is the one read (FS-011).
- An `OSError` or `ValueError` while reading, a page that is not in the build, and a section that is not found each give `None` and log a warning from the `logger` of `mvp_sphinx.mounted`, naming the app's namespace and the address. A docs build that has not been made gives `None` too: on disk it looks the same as a page that is not there.
- `SectionFinder` (`mvp_sphinx/extracts.py`), an `HTMLParser`, finds the first `section` of the body, or the one whose `id` is the anchor, and records where its first heading starts and ends, with the `hgroup.daisy-sphinx-title-group` that sphinx-daisyui writes around a page's eyebrow and title. A section's content runs from after its heading to its own end tag; a whole page is its body less the title. The title is the heading's text up to its heading link, through `plain_text`.
- `LinkRewriter.rewrite` joins every relative `href`, `src` and `data` value on a start tag to the page's address with `urljoin`, recording offsets so every other byte comes back as written. An address with a scheme, a host or a leading `/` is left alone.
- The page's address comes from `DocumentationApp.address`, with `#` and the anchor for a section. `page_markup` returns a `PageMarkup` with `title`, `url`, `markup` and the `build` it read.

### The extract

- `DocumentationApp.page_extract` builds on `page_markup`. It keeps the markup parts of `LiveExamples.parts` (FS-008), so live examples are left out, and wraps the rest: the build's theme stylesheet link from `theme_stylesheet_link` when the build has one, a link to `mvp_sphinx/page.css`, and a `div.daisy-sphinx-content` holding the page. The stylesheet links sit in the content because the host's pages do not load the documentation app's styles, and every rule they carry is scoped to the content.
- `PageExtract` (`mvp_sphinx/extracts.py`) is a frozen dataclass with `content`, `title` and `url`. `__str__` and `__html__` return the content, so Django writes it unescaped. `__bool__` is false when the content holds no text and no image.
- Maths keeps the notation Sphinx wrote, because typesetting needs the scripts only the documentation app's own page loads (FS-005). Table regions and heading link names are written into the body by the theme, so an extract has them as the page does.
- Using extracts changes nothing about how the documentation app's own pages are served.

### The template tag

- `page_extract` in `mvp_sphinx/templatetags/mvp_sphinx.py` is a simple tag taking the context, the URL namespace and the address. It finds the `DocumentationApp` with that namespace among `MountedApp.mounts(request)` and returns `app.page_extract(address, request) or ""`. It raises `ImproperlyConfigured` when the context holds no `request`, which needs the `django.template.context_processors.request` context processor, and when no documentation app is mounted under the namespace.

### In the demo project

- `demo/views.py` has the screens under "Info dialogs" in the demo's sidebar (`InfoDialogView` and its subclasses `WholePageView`, `SectionView`, `AdmonitionsView`, `StaffOnlyView`, `MissingPageView`), each setting `get_page_info` and `get_page_info_actions` from an extract, at the URL names `info_whole_page`, `info_section`, `info_admonitions`, `info_staff` and `info_moved`.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A page is named by the address it is served at below the app's prefix**, and a section by its anchor, the address a reader follows to reach it. The trailing slash may be left out.
- **A section holds its subsections**, and its own heading becomes the extract's title.
- **Nothing to show gives nothing, never an error**, so the host page always renders; a mistyped address logs a warning, because on disk it looks the same as a page not yet built.
- **The extract is a method on the documentation app**, which already owns the reader rule, the build and the URL namespace.
- **The content carries its own stylesheet links**, so a developer writes no template for it.
- **Links lead to where the content lives in the documentation app**, links to the page's own sections included.
- **Maths and live examples are not supported inside an extract.** The rest of the page is.
- **A template tag places an extract without view code**, and raises for a mistake in code rather than in the documentation.
- **One reader of a page serves the extract and the assistant's read tool** (`page_markup`).

## Out of scope

- The dialog itself, its width, the info icon and the action buttons: django-mvp's (`page_info`, `page_info_actions`).
- Typeset maths and running live examples inside an extract: not supported. Maths: FS-005; live examples: FS-008.
- Serving pages and reading the docs build: FS-001. The reader rule: FS-006. The build for the reader's language: FS-011.
- The assistant's read tool, which reads pages through `page_markup` and converts them to Markdown: FS-012.
- The demo project as a whole: FS-013.

## Code

- `mvp_sphinx/mounted.py` (`PageMarkup`; `DocumentationApp`: `page_markup`, `page_extract`, `address`, `theme_stylesheet_link`, `build_dir_for`)
- `mvp_sphinx/extracts.py` (`plain_text`, `PageExtract`, `SectionFinder`, `LinkRewriter`)
- `mvp_sphinx/templatetags/mvp_sphinx.py` (`page_extract`)
- `mvp_sphinx/examples.py` (`LiveExamples.parts`, used to leave examples out)
- Demo: `demo/views.py` (`InfoDialogView` and its subclasses), `demo/urls.py` (`info_whole_page`, `info_section`, `info_admonitions`, `info_staff`, `info_moved`), `demo/templates/demo/info_dialog.html`
- Tests: `tests/test_extracts.py`, `tests/test_templatetags/test_mvp_sphinx.py`, `tests/test_mounted.py` (`TestPageMarkup`), `tests/test_demo.py` (`TestInfoDialog`), fixtures `tests/sphinx/extracts/`
- Docs: `README.md` ("Showing a page somewhere else", "Public surface": "The documentation app" and "Template tags"), `CONTEXT.md` (**Page extract**)
