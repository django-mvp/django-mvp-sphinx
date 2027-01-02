# FS-013: Getting started, the public surface and the demo

**Serves**: G3 (Adopting it takes a mount and two lines in the Sphinx config, the extension and the theme, with no templates to write), G4 (What a user guide is written with renders properly in the host's theme: admonitions, code, tables, images, glossaries and cross-references)

The package's documentation is its README. A developer with a django-mvp project and a Sphinx source directory reads the README alone and ends with their user guide served as pages of their own site: the front page at an address they chose, inside the application shell, with the contents in the app sidebar and an entry in the site's menu leading there. Five steps take them there, install, set up Sphinx, build, mount and add the menu entry, and they write no template. The README also lists, in one section, every name a host project can use, and says that anything it does not list is internal. Beside the package, the repository holds a demo project for contributors and for anyone judging the package in a browser: a site on django-mvp's application shell that serves a user guide written for the demo site, in English and German, and a second guide for staff only, with sign-in accounts made by one command, so that every state the package draws can be reached from the sidebar and looked at, the theme's kitchen sink included.

## User stories

### US-1 — A developer follows the quickstart to a documentation page in their own shell — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a django-mvp project and a Sphinx source directory, **When** a developer carries out every step of the quickstart as written, **Then** the front page is served at the address they chose, inside the application shell, with the contents in the app sidebar.
2. **Given** a project that has followed the quickstart, **When** a person opens the site's menu, **Then** the documentation app's entry is there and leads to the front page.
3. **Given** the quickstart, **When** a developer reads its code, **Then** every step is complete code that runs as written, with nothing left to fill in except the project's own names and paths, and no step asks them to write or override a template.
4. **Given** a project that has followed the quickstart, **When** it changes its Sphinx sources and builds the docs again as the README describes, **Then** the site serves the new pages and contents on the next request, without a restart.
5. **Given** the README, **When** a developer reads it, **Then** it says that serving reads the files the build left behind and never imports Sphinx or starts a build, and that until a build exists every address under the prefix answers 404 while the rest of the site is unaffected.
6. **Given** a developer whose sidebar shows no contents, **When** they read step 2, **Then** it says what the extension line is for, so they can find the step they missed.
7. **Given** a project whose docs build lives outside the project or comes from a CI step, **When** it follows the quickstart, **Then** the output folder is one the project chooses, and the build works the same once step 4 points at it.
8. **Given** a developer without a Sphinx source directory, **When** they read "Before you start", **Then** it points them to Sphinx's own `sphinx-quickstart`.
9. **Given** a developer checking whether their project can use the package, **When** they read "Requirements" and "Before you start", **Then** the Python, Django and django-mvp versions named are the ones the package accepts.

### US-2 — A developer looks up everything a project can use, in one list — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the package, **When** a developer reads the README's "Public surface" section, **Then** every name a host project can use (what it adds to `INSTALLED_APPS` and `conf.py`, what it mounts, the options it can pass, the methods it may call, the views it may subclass, the template tags, the management command, the templates it may override, the components, the static files and the settings it reads) appears there with what it does.
2. **Given** the "Public surface" section, **When** each listed name is checked against the package, **Then** it exists and behaves as described.
3. **Given** the "Public surface" section, **When** a developer reaches its end, **Then** it says that anything not listed is internal and may change without notice.
4. **Given** the README, **When** a developer reads it, **Then** it describes no feature as available that has not shipped.
5. **Given** the README on the package index, **When** a developer follows a link in it, **Then** the link resolves, because every link is absolute.

### US-3 — A contributor runs the demo from the README's instructions — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the README's "The demo" instructions, **When** a contributor runs them (`uv sync`, `migrate`, `seed_demo`, `build_docs`, `runserver`), **Then** the demo site's sidebar has an entry for its user guide, and the guide's front page is served at `/docs/` inside the application shell.
2. **Given** the demo's two guides, **When** they are built, **Then** each build holds its navigation file, and the builds are not committed to the repository.
3. **Given** a page of the user guide edited under `demo/docs/`, **When** the contributor runs `build_docs docs` and reloads, **Then** the page shows the change with no restart.
4. **Given** the demo site, **When** a contributor opens its overview page, **Then** it is drawn inside the application shell and the sidebar links the overview, the user guide, the staff guide for staff, the info dialog screens and a screen that places a section of the guide in the page.
5. **Given** a page of the demo, **When** its tab title is read, **Then** it carries the site's name, django-mvp-sphinx, not `example.com`.

### US-4 — A contributor signs in to the demo as a regular user, a member of staff or a superuser — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a migrated demo database, **When** a contributor runs `seed_demo`, **Then** it creates `regular.user@example.com` (signed in, not staff), `staff.user@example.com` (staff) and `super.user@example.com` (superuser and staff), each with the password `password`.
2. **Given** accounts already made, **When** `seed_demo` runs again, **Then** it updates the three accounts, restoring their flags and password, and creates no others.
3. **Given** `DEBUG` turned off, **When** `seed_demo` runs, **Then** it refuses with an error saying it only runs with `DEBUG` on.

### US-5 — A contributor reaches every state the package draws from the demo guide's sidebar — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the demo's user guide, **When** a contributor browses it from the sidebar, **Then** every page in the contents answers, and they reach two or more captioned contents groups, a page drawn as a group, a section whose own page is hidden, a page with pages of its own, and a page listing several headings under "On this page", nested.
2. **Given** the demo's user guide, **When** a contributor browses its pages, **Then** between them they show each kind of admonition and a generic one, highlighted code, a table in its scrolling region, an image, a download, a glossary, a cross-reference to another page, reference entries, maths and live examples.
3. **Given** a page of the user guide, **When** it is read, **Then** it links both its previous and its next page.
4. **Given** the demo, **When** a contributor opens an address under the user guide with no page behind it, **Then** they get the site's ordinary not-found page.

### US-6 — A contributor judges the theme page by page in the kitchen sink — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the demo's user guide, **When** a contributor opens "Page styles" in the sidebar, **Then** the kitchen sink lists one page for each kind of content a page can hold: typography, admonitions, code, tables, lists, media, design components, API reference and a deeper nest of pages.
2. **Given** the kitchen sink, **When** a contributor compares it with sphinx-daisyui's own, **Then** the two match page for page.

### US-7 — A member of staff opens the demo's staff guide, which others can't see — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the demo's staff guide, **When** an anonymous reader or a regular user opens the demo, **Then** neither the site's sidebar nor the user guide's sidebar holds an entry for it.
2. **Given** a member of staff, **When** they open the demo, **Then** both sidebars hold the staff guide's entry, the user guide's after its contents, and the staff guide's front page is served at `/staff-guide/`.
3. **Given** a reader who is not staff, **When** they open an address of the staff guide, **Then** an anonymous one is asked to sign in, on django-mvp's sign-in page, and a signed-in one is shown the forbidden page.

### US-8 — A reader of the demo switches to German and reads the guide in German — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the demo site, **When** a reader looks at the navbar, **Then** it offers a language switcher that posts to Django's `set_language`.
2. **Given** the user guide built with its German catalogues, **When** a reader switches to Deutsch, **Then** the front page's title and the contents in the sidebar are German, and the German build holds the same pages as the English one.
3. **Given** a reader who switches to Italiano, which the demo offers without a catalogue, **When** they open the guide, **Then** they read the English build.

## Behaviour

### The quickstart

- README "Quickstart", before any step, says what the project needs: a django-mvp project whose application shell works, a Sphinx source directory (`sphinx-quickstart` for one that has none), and `yourproject` and `yourapp` standing for the project's own names. "Requirements" names the Python, Django, django-mvp and django-flex-menus versions.
- Step 1, "Install": `pip install django-mvp-sphinx`, `mvp_sphinx` in `INSTALLED_APPS` after `mvp`, `mvp_sphinx.renderers.SidebarRenderer` as the `sidebar` renderer in `FLEX_MENUS` (FS-002), and the package's classes in the project's Tailwind build through `mvp_sphinx/tailwind/index.css` (FS-001).
- Step 2, "Set up Sphinx": `extensions = ["mvp_sphinx.navigation"]` and `html_theme = "daisyui"` in `docs/conf.py`, with what each is for (FS-002, FS-004).
- Step 3, "Build the docs": `sphinx-build -b json docs docs/_build/json`, an output folder the project chooses, and a pointer to `build_docs` (FS-010) once the docs are mounted.
- Step 4, "Mount the docs": `DocumentationApp(build_dir=settings.BASE_DIR / "docs" / "_build" / "json")` in a module of its own, mounted with django-mvp's `mount("docs/", docs)` (FS-001).
- Step 5, "Add the menu entry": `AppMenu.append(docs.menu_item())` in the `menus.py` of an installed app, which django-flex-menus imports when Django starts.
- "What you now have" and "Changing the docs" say what the reader sees and that a rebuild shows on the next request with no restart.

### The public surface

- README "Public surface" groups the names the way a project meets them: installed app and Sphinx extension, the documentation app (its options, methods, attributes and URL names), the assistant's tools, Markdown, template tags, the management command, views and their overridable members, building blocks for a view or template of the project's own, templates a project may override with their blocks and context, components, static files and settings. It ends: "Anything not listed here is internal and may change without notice."
- What a host project mounts, passes, subclasses, overrides, adds to `conf.py` or calls from a view or template is listed; what only Sphinx or Django calls (`write_navigation`, `setup`, `MvpSphinxConfig` itself) is internal. Every public change updates the README in the same pull request (`CONSTITUTION.md`).
- Every link in the README is absolute, so it resolves on the package index.

### The demo project

- `demo/` is a Django project, never deployed, on django-mvp's application shell (`demo/settings.py`, `DEBUG = True`), with a user model of its own (`demo.User`, with django-mvp's `PreferencesMixin`). `DemoConfig.ready` (`demo/apps.py`) registers the demo's menus and connects `name_the_site` to `post_migrate`, which names the site django-mvp-sphinx so the shell's page titles carry it.
- `demo/mounted.py` creates two documentation apps: `docs`, the user guide, built from `demo/docs` into `demo/docs/_build/json`, with the `book` icon and an `edit_url` to the repository; and `staff_guide`, built from `demo/staff_guide`, named "Staff guide", under the namespace `staff_guide`, with `check=user_is_staff` (FS-006). `demo/urls.py` mounts them at `docs/` and `staff-guide/`, and routes django-mvp's sign-in page at `accounts/login/`, Django's `set_language` at `i18n/`, and the site's search at `search/` (FS-007).
- `demo/menus.py` adds to `AppMenu` the overview, both guides' entries, the "Info dialogs" group (FS-009), and "A section in a page" (`InPageView`, `demo/templates/demo/in_page.html`, which places a section of the guide with the `page_extract` tag, FS-009). It appends the staff guide's entry to the user guide's sidebar, after its contents and drawn for staff only (FS-002).
- `seed_demo` (`demo/management/commands/seed_demo.py`) refuses unless `DEBUG` is on, then gets or creates each of `ACCOUNTS` by the user model's `USERNAME_FIELD`, sets its flags and `PASSWORD`, and saves it.
- The user guide (`demo/docs/`) is written for the people using the demo site, not about the package: "Using the site" (your first visit, the staff guide), "Reference" (accounts, sharing links, link helpers documented from `demo/links.py`, a page with a very long title), "Page styles" (the kitchen sink), "Live examples" (FS-008), then "About this guide" and "Getting help" outside every caption. Its `conf.py` names the `daisyui` theme, the package's extension, MyST, sphinx-design, autodoc, autosummary, napoleon, todo and viewcode, and `locale_dirs = ["locales/"]`, with one German catalogue for each page under `demo/docs/locales/de/LC_MESSAGES/`.
- The kitchen sink (`demo/docs/kitchen-sink/`) is a copy of sphinx-daisyui's: an index and nine pages, for the person judging how the theme looks.
- The staff guide (`demo/staff_guide/`) is a front page and an accounts page; its `conf.py` names only the extension, and `build_docs` selects the theme (FS-010).
- `LANGUAGES` is English, German and Italian, with `LocaleMiddleware`, and `MVP_CONFIG` puts django-mvp's search, language switcher, theme controller and sign-in in the navbar. Italian has no catalogue, so `build_docs` makes no Italian build and an Italian reader is served the English one (FS-011).
- `demo/templates/mvp_sphinx/base.html` overrides the documentation base to give the staff guide the icon-only search button (FS-007). `X_FRAME_OPTIONS = "SAMEORIGIN"` lets the live examples frame the site's own pages (FS-008). `django_browser_reload` reloads an open page when a file changes.
- The demo's own strings are plain, never marked for translation, so they add nothing for the package's translators (issue 122).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The README is the package's documentation**; the package has no documentation site of its own.
- **The quickstart starts from an existing Sphinx source directory** and names Sphinx's own way to make one, without teaching Sphinx.
- **The quickstart builds with Sphinx's JSON builder** and then points to `build_docs`.
- **Public means listed**: what a host mounts, passes, subclasses, overrides, adds to `conf.py` or calls; the Sphinx and Django hooks are internal, and anything unlisted is internal.
- **Each feature that changes the public surface updates the list in the same pull request.**
- **The demo's guide is a user guide for the demo site**, written the way a host project would write one for its users, not documentation of the package.
- **The demo's builds are made by the README's instructions, never committed**, so the demo exercises the documented path.
- **The demo's staff guide shows the reader rule** (FS-006's decisions, "The demo"), and its sign-in page is django-mvp's.

## Out of scope

- How each step works: serving pages, `DocumentationApp` and the Tailwind source, FS-001; the contents and `SidebarRenderer`, FS-002; the theme, FS-004; building with `build_docs`, FS-010.
- The demo's screens that show one feature at work: the info dialogs and the section placed in a page, FS-009; the live example pages, FS-008; the search in the top bar and the staff guide's search button, FS-007; the reader rule behind the staff guide, FS-006; the German build and the choice of build for a reader's language, FS-011.
- Starting a Sphinx project, and setting up django-mvp itself: Sphinx's and django-mvp's own documentation.
- A sitemap and canonical and preview tags on every page: specified in `specs/014-search-and-previews` (issue 137).

## Code

- `README.md` ("Requirements", "Quickstart" and its five steps, "What you now have", "Changing the docs", "Public surface", "Contributing", "The demo")
- `demo/settings.py` (`INSTALLED_APPS`, `MIDDLEWARE`, `FLEX_MENUS`, `MVP_CONFIG`, `LANGUAGES`, `X_FRAME_OPTIONS`), `demo/apps.py` (`DemoConfig.ready`, `name_the_site`), `demo/models.py` (`User`)
- `demo/mounted.py` (`docs`, `staff_guide`), `demo/urls.py` (`overview`, `in_page`, `account_login`, `set_language` through `django.conf.urls.i18n`), `demo/menus.py`
- `demo/views.py` (`OverviewView`, `InPageView`), `demo/templates/base.html`, `demo/templates/demo/overview.html`, `demo/templates/demo/in_page.html`, `demo/templates/mvp_sphinx/base.html`
- `demo/management/commands/seed_demo.py` (`Command`, `ACCOUNTS`, `PASSWORD`)
- `demo/docs/` (`conf.py`, `index.rst`, `first-visit/`, `reference/`, `kitchen-sink/`, `examples/`, `help/`, `about.rst`, `staff-guide.rst`, `locales/de/LC_MESSAGES/`, `_ext/palette.py`), `demo/links.py`, `demo/staff_guide/` (`conf.py`, `index.rst`, `accounts.rst`)
- Tests: `tests/test_mounted.py` (`TestQuickstart`), `tests/urls_quickstart.py`, `tests/sphinx/quickstart/`, `tests/test_demo.py` (`TestOverviewPage`, `TestDocumentationEntry`, `TestStaffGuideEntry`, `TestDemoGuide`, `TestTranslatedGuide`, `TestDemoGuideStates`)
- Docs: `CONSTITUTION.md` (public changes update the README), `CHANGELOG.md` (v0.1.0 quickstart and public surface; v0.10.0 kitchen sink; v0.11.0 German guide)
