# FS-001: Serving documentation in the application shell

**Serves**: G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar) · G3 (Adopting it takes a mount and two lines in the Sphinx config, the extension and the theme, with no templates to write)

A host project builds its Sphinx documentation with `sphinx-build -b json` into a docs build, creates a `DocumentationApp` pointed at that build and mounts it at an address of its choosing. From then on every page of the build is a page of the site: it renders through the host project's own base template inside the application shell, the browser tab names the page and the documentation, and the breadcrumbs in the app header lead back through the page's parents to the front page. The images and downloads a page links to load, a missing trailing slash finds the page, an unknown address gets the site's own not-found page, and the metadata an author writes into a page reaches its head. The build is read on every request, so a first build or a rebuild shows without a restart, a site starts before its docs are built, and serving never imports Sphinx. A project can name each documentation app, mount several side by side, choose the build for each request, draw pages with a view of its own, and read a page's front matter. The contents in the sidebar, the page's layout, how page content looks, who may read and search are other specs (see Out of scope).

## User stories

### US-1 — A reader reads a documentation page as a page of the site — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app mounted at a prefix and pointed at a docs build, **When** a reader requests the prefix itself, **Then** the response is the front page, rendered inside the host project's application shell.
2. **Given** the same app, **When** a reader requests the address of any other page in the build, including a page in a sub-folder of the docs source, **Then** the response is that page, rendered inside the shell.
3. **Given** a page built from a folder's index document, **When** a reader requests the folder's address, **Then** that page is served.
4. **Given** a link in one page's body to another page of the build, **When** a reader follows it, **Then** they reach that page under the same documentation app.
5. **Given** a build holding Sphinx's general index page, **When** a reader requests its address, **Then** it is served as an ordinary page, though it carries no title.

### US-2 — A reader sees which page they are on and the way back to the front page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** any served page, **When** it renders, **Then** it has exactly one top-level heading, and that heading carries the page's title.
2. **Given** any served page, **When** it renders, **Then** the browser tab's title names the page and the documentation app, and a page title containing markup appears there as plain text.
3. **Given** the front page, **When** it renders, **Then** it has no breadcrumbs, and the app header draws no trail.
4. **Given** a page nested under other pages, **When** it renders, **Then** the breadcrumbs lead from the documentation app's name (linking to the front page) through each parent page (each linking to that page, its title as plain text) to the current page, which is not a link.
5. **Given** the same page, **When** its trail is drawn, **Then** the first step carries the documentation app's icon and no other step does.
6. **Given** the same page, **When** it renders, **Then** the trail is drawn once, in django-mvp's app header above the page's body.

### US-3 — A reader sees the images and downloads a page links to — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page containing an image from the docs source, **When** the page renders, **Then** the image's address answers with the image file and a content type matching its kind.
2. **Given** a page with a download link, **When** a reader follows it, **Then** the response is the file Sphinx copied into the build.
3. **Given** an address that names an image or download file the build does not contain, **When** it is requested, **Then** the response is the site's ordinary not-found response.
4. **Given** an address built to climb out of the image or download folder, written plainly or percent-encoded, **When** it is requested, **Then** the response is not found and no file outside those folders is returned.
5. **Given** an address that names any other file in the docs build, such as a page's data file, the search data, a source file, a static file or the pickled build environment, **When** it is requested, **Then** that file's contents are not returned. The one exception is the page-body stylesheet a build made with the sphinx-daisyui theme holds (FS-004).

### US-4 — A reader's addresses behave as the rest of the site's do — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page's address without its trailing slash, **When** it is requested, **Then** the response is a permanent redirect to the address with the slash, keeping any query string.
2. **Given** the documentation app's prefix without its trailing slash, **When** it is requested, **Then** it is redirected permanently to the slashed prefix, query string kept, by Django's own trailing-slash handling.
3. **Given** an address without its trailing slash whose slashed form has no page, **When** it is requested, **Then** the response is not found straight away, with no redirect first.
4. **Given** an address under the documentation app with no page behind it, **When** it is requested, **Then** the response is the host project's ordinary not-found page, with the not-found status.
5. **Given** the address of an image or download file, **When** it is requested, **Then** it is served as the file and never redirected to a slashed address.
6. **Given** a page, **When** it is asked for at a second address, such as `index/`, `a/index/`, `a//`, or an address holding a `.` or `..` segment or an absolute path on the disk, **Then** no page is served there, so a page renders at its one address only.

### US-5 — A reader reaches the documentation from the site's menu — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app whose menu entry the host project has added to its menu, **When** a reader follows the entry from any page of the site, **Then** they reach the documentation's front page.
2. **Given** a second documentation app whose entry the host project has added too, **When** a reader follows it, **Then** they reach that app's own front page.

### US-6 — A documentation author gives a page the metadata search engines and link previews read — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

An author writes a description, keywords or Open Graph properties with MyST's `html_meta` front matter or the reStructuredText `meta` directive.

**Acceptance scenarios**

1. **Given** a page whose source gives it metadata, **When** it renders, **Then** its head carries one tag per entry, with the entry's name or property and its value exactly as the author wrote it, markup characters included.
2. **Given** any served page, **When** it renders, **Then** its head carries exactly one viewport tag, the one the host project's base template sets.
3. **Given** a page whose source gives it no metadata, **When** it renders, **Then** its head carries the same tags as the host project's own pages, the preview tags of `specs/014-search-and-previews` and no others.

### US-7 — A developer serves a docs build by mounting one documentation app — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a `DocumentationApp` created with the folder `sphinx-build -b json` wrote as `build_dir`, **When** the host project mounts it at a prefix, of one segment or several, **Then** every page of the build is served under that prefix, and the app's landing is the prefix.
2. **Given** a build made by `sphinx-build -b json` with no other Sphinx configuration, **When** it is served, **Then** every page is served. Adding the extension to the Sphinx configuration adds the contents in the sidebar (FS-002).
3. **Given** a host project that mounts the app, **When** its pages are served, **Then** the project has written no template.
4. **Given** a `DocumentationApp` created without `build_dir`, **When** it is created, **Then** it raises `ImproperlyConfigured` naming what `build_dir` should be.

### US-8 — A developer's site starts before its docs are built, and shows each rebuild with no restart — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app whose docs build does not exist yet, **When** the site starts and serves its other pages, **Then** they work as before, and every address under the documentation app, files included, answers with the ordinary not-found response.
2. **Given** that same app, **When** the docs build is then produced, **Then** the next request is served from it without a restart.
3. **Given** a served page, **When** the host project rebuilds the docs with changed content for that page, **Then** the next request for it shows the changed content without the site being restarted.
4. **Given** a page file in the build that cannot be read as page data, **When** its page is requested, **Then** the response is a server error, never not found, so the host project's error reporting sees a broken build.

### US-9 — A developer serves the pages where Sphinx cannot be imported — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** an environment where Sphinx cannot be imported, **When** any page, image or download is requested, **Then** it is served exactly as it is where Sphinx can be imported.

### US-10 — A developer names a documentation app — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app the host project has created with a `name`, **When** any of its pages renders, **Then** the browser tab and the first breadcrumb carry that name instead of the default, "Documentation".
2. **Given** the same app, **When** its menu entry is drawn, **Then** it carries that name.

### US-11 — A developer mounts several documentation apps side by side — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** two documentation apps with different `namespace`s, mounted at different prefixes and pointed at different builds, **When** a reader requests a page under each, **Then** each is served from its own build, and a page only the other build has is not found.
2. **Given** the same two apps, **When** a nested page of each renders, **Then** its breadcrumbs link only within its own prefix, and its tab names only its own app.
3. **Given** the same two apps, **When** the host project adds both apps' menu entries, **Then** each leads to its own app's front page.

### US-12 — A developer serves a build of its own to each site — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

A developer whose one instance serves several sites, each with its own build of the same documentation at the same prefix, gives `build_dir` a function of the request that returns the build folder.

**Acceptance scenarios**

1. **Given** a function that chooses a build for each request, **When** pages are requested on two hosts, **Then** each gets its own build's page, and a page only the other build has is not found.
2. **Given** the same, **When** an image, a search, a page extract or the sidebar is asked for on each host, **Then** each is read from that host's build, however the requests alternate.
3. **Given** a function that returns a folder that does not exist, **When** a page is requested, **Then** it is not found, as for any missing build.
4. **Given** an app whose build is chosen for each request, **When** `build_docs` runs, **Then** the app is left out, and naming it is an error that says why (FS-010).
5. **Given** a `DocumentationApp` created with a function as its `build_dir`, **When** it is created, **Then** it is accepted, and an app given a folder as before works unchanged.

### US-13 — A developer draws pages with a view of its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a subclass of `PageView` passed to a documentation app as `view_class`, **When** any page of the app, the front page included, is requested, **Then** the subclass renders it.
2. **Given** a subclass that overrides `get_page_title()`, `get_breadcrumbs()`, `get_meta_tags()`, `get_context_data()` or `template_name`, **When** a page renders, **Then** the tab title, the trail, the head's metadata tags, the template's context or the template follow the override.
3. **Given** the same subclass, **When** it handles a request, **Then** it reads the page's data, as Sphinx wrote it, from `self.page_data`, and the template reads the same data as `page_data`.

### US-14 — A developer acts on a page's front matter — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a Markdown page whose front matter holds a top-level key beside `myst:`, or a reStructuredText page opening with a field list, **When** the page is served, **Then** each key reaches the page's data under `meta`, which a template reads as `page_data.meta` and a `PageView` subclass as `self.page_data["meta"]`.
2. **Given** the same page, **When** its `meta` is read, **Then** every value is a string, and a field with no value is an empty string.
3. **Given** a page with no front matter, or Sphinx's general index page, **When** a subclass reads `meta` with a default, **Then** the page is served as any other.

### US-15 — A developer's Tailwind build produces every class the package writes — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the package in `INSTALLED_APPS`, **When** the project builds its stylesheet with django-mvp's `mvp_tailwind` command, **Then** the build reads `MvpSphinxConfig.tailwind_css`, the package's Tailwind source file, with nothing to configure.
2. **Given** that build, **When** any page, results page or search button of a documentation app is drawn, **Then** every class the package writes has a rule in the stylesheet.
3. **Given** a project with a Tailwind build of its own, **When** its entry stylesheet imports `mvp_sphinx/tailwind/index.css`, **Then** it gets the same classes, and the file adds no rules, theme or daisyUI of its own.

### US-16 — A developer gets the address of a page of the documentation app — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app, **When** a developer calls `address(path)` with a page's address below the app's prefix, **Then** it returns the page's address under the app, and `address("")` returns the front page's.
2. **Given** the same app, **When** `address(path, anchor)` is called with a section's anchor, **Then** the address ends with `#` and the anchor.

## Behaviour

### Mounting

- `DocumentationApp` (`mvp_sphinx/mounted.py`) is a django-mvp `MountedApp`. The host creates it once and mounts it with django-mvp's `mount(prefix, app)`. Its keyword options are `build_dir` (required), `source_dir` (FS-010, FS-011), `name` (default "Documentation", translated), `icon` (default `document`), `namespace` (default `docs`), `view_class` (default `PageView`), `check` (FS-006), `edit_url` (FS-003), `preview_image` (`specs/014-search-and-previews`) and `mcp_server` (FS-012).
- `__init__` raises `ImproperlyConfigured` when `build_dir` is missing, then builds the app's URL patterns under `namespace`: `<namespace>:front_page` at the prefix, `<namespace>:search` (FS-007), `<namespace>:branch` (FS-002) and `<namespace>:page`, which takes `path` and catches every other address. The app's landing is `<namespace>:front_page`, and `menu_item()`, inherited from `MountedApp`, is the entry the host adds to its own menus. The app's `menu` is its `DocumentationMenu`, named `mvp_sphinx-<namespace>` (FS-002). Each of these is derived from `namespace` when the instance is created, so `urls`, `landing` or `menu` passed by keyword are overwritten.
- `build_dir` is not read until a request arrives, so it need not exist when the app is created.

### Reading the docs build

- `PageView.get` makes a `DocsBuild` (`mvp_sphinx/docs_build.py`) from `DocumentationApp.build_dir_for(request)` on every request. There is no cache and no check at start-up, so a first build or a rebuild is served by the next request.
- `build_dir_for` returns what `build_dir` returns for the request when it is a function, and otherwise the folder, or the language build for the active language when the folder holds one per language (FS-011). Every part of the app reads its build through it: pages, files, search (FS-007), page extracts (FS-009) and the sidebar (FS-002), so a function's choice covers the whole request.
- `DocsBuild` resolves its root once, so a build reached through a symlink works, and never imports Sphinx.

### Pages

- `DocsBuild.page(path)` reads a page from its `.fjson` file. The empty address is the front page (`index.fjson`). A slash-terminated address `a/b/` is the folder's `a/b/index.fjson` when there is one, otherwise `a/b.fjson`. An address without its trailing slash, one ending in `index/`, and one whose `DocsBuild.is_canonical` check fails (an absolute path, or an empty, `.` or `..` segment) is no page, so a page has its one address, where the relative links Sphinx writes into it resolve.
- Each candidate passes `DocsBuild.contained_file`, which resolves it and refuses it unless it lies inside the build. An address the filesystem rejects, such as one holding a NUL byte, is no page. A file that is not valid JSON raises `json.JSONDecodeError`, a server error.
- `PageView.get` renders `mvp_sphinx/page.html`, which extends `mvp_sphinx/base.html`, which extends the host's own `base.html`. The page's data reaches the template as `page_data`, and its body, trusted as the host project's own docs build and never escaped, as `body` and `body_parts` (live examples, FS-008). The body keeps Sphinx's own `<h1>`, and the template draws no second title.

### The tab and the breadcrumbs

- `PageView.get_page_title` returns the page's title as plain text through `plain_text` (`mvp_sphinx/extracts.py`), empty for Sphinx's general index, which has none. django-mvp's shell puts it in the tab with the app's `name`.
- `PageView.get_breadcrumbs` returns the app's `name` alone on the front page. On any other page it returns the app's `name` linking to the front page, each of the page's `parents` as plain text linking to its page (made absolute against the request's path), then the page's own title without a link.
- `PageView.get_context_data` leaves the trail in `page.breadcrumbs` for django-mvp's app header to draw, adds the app's `icon` to the first step, and empties the front page's trail, so its header draws none. A trail too long for the header is folded by django-mvp.

### Files

- `PageView.get` asks `DocsBuild.file(path)` before looking for a page, and streams what it finds with `FileResponse`, its content type guessed from its name (`application/octet-stream` when unknown). A file is never redirected.
- `DocsBuild.file` serves only `_images/` and `_downloads/` (`DocsBuild.FILE_FOLDERS`), plus `DocsBuild.THEME_STYLESHEET`, the page-body stylesheet sphinx-daisyui writes (FS-004). The address must pass `is_canonical`, and the file must resolve inside its own folder and inside the build, so a symlink out of a folder, or a folder that is itself a link out of the build, serves nothing. Page data, the search data, sources, every other file of `_static/`, `.doctrees/` and the pickled environment are never served.

### Addresses

- An address with no file and no page is not found, raised as `Http404`, so the host's own 404 page answers. An address without its trailing slash redirects permanently to `request.get_full_path(force_append_slash=True)` only when the slashed address has a page. The bare prefix without its slash is redirected by Django's `CommonMiddleware` (`APPEND_SLASH`), as for any mount.
- A missing build has no pages and no files, so every address under the app answers not found and the rest of the site is untouched.

### Metadata

- `PageView.get_meta_tags` reads the page's `metatags`, which Sphinx writes as rendered `<meta>` tags from the `meta` directive or MyST's `html_meta`, with `MetaTags.from_markup` (`mvp_sphinx/meta_tags.py`), and drops the viewport tag Sphinx adds, because the shell sets one. The template writes each tag again at the end of its `head` block through Django's escaping, so a value keeps its markup characters as text. A template override keeps `{{ block.super }}` in `head` for the tags to reach the page.
- The preview tags `specs/014-search-and-previews` adds stand beside them, and give way to any tag of the same name or property that the source sets.

### A view of the project's own

- `DocumentationApp.view_class` is the view bound to both page routes, `as_view(app=self)`. A subclass of `PageView` may override `template_name`, `get_context_data()`, `get_page_title()`, `get_meta_tags()` and `get_breadcrumbs()`, and the hooks other specs describe: `get_headings()`, `get_neighbour(key)` and `get_edit_url()` (FS-003). `self.page_data` holds the page's JSON once `get` has found the page.
- A page's front matter, other than MyST's own settings under `myst:`, is in that JSON under `meta`, as Sphinx writes it: every value a string, a list or mapping as JSON, a valueless field as `""`, and Sphinx's own keys such as `wordcount` beside the author's. Sphinx's general index has no `meta`.

### Addresses for code

- `DocumentationApp.address(path, anchor="")` reverses `<namespace>:page` with `path`, or `<namespace>:front_page` for `""`, and adds `#anchor` when one is given. Search results (FS-007), page extracts (FS-009) and the assistant's tools (FS-012) build their addresses with it.

### Styles for a project's Tailwind build

- `MvpSphinxConfig.tailwind_css` (`mvp_sphinx/apps.py`) names `tailwind/index.css`, a Tailwind source holding one `@source ".."` line that scans the installed package for every class its templates and Python write. It defines no rules and carries no theme or daisyUI. The package's own stylesheets under `static/` are linked by its templates, not built.

### Sphinx

- Nothing in `mvp_sphinx` imports Sphinx to serve. The only module that imports it is the extension that runs during the host's build (`mvp_sphinx/navigation.py`, FS-002). Sphinx is in the development dependency group, and the tests build their fixture docs with it. The package's runtime dependency sphinx-daisyui depends on Sphinx, so installing the package installs Sphinx too (`pyproject.toml`).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **A plain `sphinx-build -b json` build is enough to serve pages**; the extension in the Sphinx configuration is for the contents (FS-002).
- **The build is read on every request** (ADR 0001): no cache, no start-up check, and a missing build is not found rather than a failed start.
- **Only images and downloads are served as files** (ADR 0001), and later the theme's page-body stylesheet (ADR 0009). Every lookup is confined to the build, and a file to its folder.
- **The page's own title is its single heading**, and the app's name heads the tab and the breadcrumbs.
- **A page has one address**, slash-terminated; a slashless address redirects only when the slashed one is a page.
- **A page file that cannot be read is a server error**, never not found.
- **Each documentation app has its own namespace**, from which its URLs, menu and search kind are named.
- **The page body is trusted HTML**: the build is the host project's own (CONSTITUTION.md Article XII rules out uploaded builds).
- **A function of the request may choose the build**, and then the whole request is served from it.

## Out of scope

- The contents in the sidebar, the project's own sidebar entries and the sidebar renderer check: FS-002.
- On this page, the edit link, previous and next, the row above the title and the page's column: FS-003.
- How page content looks, the sphinx-daisyui stylesheet the build holds, `page.css` and in-page contents lists: FS-004. Maths: FS-005.
- Who may read the documentation, and the menu entry hidden from a reader the rule excludes: FS-006.
- Searching, and the results page at `search/`, which answers in place of Sphinx's own search page: FS-007.
- Live examples: FS-008. Page extracts and `page_markup`: FS-009.
- The `build_docs` command: FS-010. A language build for each language: FS-011. The assistant's tools: FS-012.
- The README quickstart, the public surface list and the demo project: FS-013.
- A sitemap of the docs and canonical and preview tags on every page: specified in `specs/014-search-and-previews` (issue 137).
- Versions of a build side by side, a version picker, a working general index, uploading builds through the site: not part of the package (CONSTITUTION.md Article XII).

## Code

- `mvp_sphinx/mounted.py` (`DocumentationApp`: `name`, `icon`, `namespace`, `build_dir`, `view_class`, `__init__`, `landing`, `menu_item` (inherited from `MountedApp`), `address`, `build_dir_for`; URL names `front_page`, `page`)
- `mvp_sphinx/views.py` (`PageView`: `template_name`, `get`, `get_context_data`, `get_page_title`, `get_meta_tags`, `get_breadcrumbs`, `page_data`)
- `mvp_sphinx/docs_build.py` (`DocsBuild`: `page`, `file`, `is_canonical`, `contained_file`, `FILE_FOLDERS`, `THEME_STYLESHEET`)
- `mvp_sphinx/meta_tags.py` (`MetaTags.from_markup`), `mvp_sphinx/extracts.py` (`plain_text`)
- `mvp_sphinx/templates/mvp_sphinx/page.html` (blocks `title`, `head`, `content`), `mvp_sphinx/templates/mvp_sphinx/base.html`
- `mvp_sphinx/apps.py` (`MvpSphinxConfig.tailwind_css`), `mvp_sphinx/tailwind/index.css`
- `pyproject.toml` (`dependencies`, the `dev` group's `sphinx`, `[tool.deptry]`)
- Docs: `README.md` (Quickstart steps 1, 4 and 5, "Naming the documentation", "Page metadata", "Reading a page's front matter", "Several documentation apps", "A build for each site", "Addresses and files served", "How pages look and the page template", "Public surface"), `CONTEXT.md` (**Host project**, **Docs build**, **Documentation app**, **Page**, **Front page**), `CONSTITUTION.md` Articles XII and XIII, `docs/adr/0001-read-the-docs-build-per-request-and-serve-only-images-and-downloads.md`, `docs/adr/0009-draw-page-content-with-the-sphinx-daisyui-theme.md`
