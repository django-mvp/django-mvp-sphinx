# FS-002: The contents in the sidebar

**Serves**: G2 (Readers can reach every page from the sidebar and always see where they are), G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar), G3 (Adopting it takes a mount and two lines in the Sphinx config, the extension and the theme, with no templates to write)

On every page of a documentation app, the app sidebar holds the contents: every page the root document's toctrees reach, grouped the way they group them, with the page being read marked and the entries around it open. A developer gets it by adding the package's Sphinx extension to `conf.py` and naming the package's sidebar renderer in `FLEX_MENUS`. The extension writes the whole tree into the docs build as `navigation.json` when a JSON build finishes, and the documentation app's menu reads that file on the request, so serving never needs Sphinx and a rebuild shows on the next page a reader opens. The sidebar draws the top of the contents and the way to the page being read, and fetches any other branch the first time a reader opens it, so its size does not grow with the docs. An author decides in a page's front matter whether its entry links to it and whether it reads as a heading. A developer adds something of their own to every entry through one template block, and adds entries of their own beside the contents. A build with no usable contents never stops a page from being served.

## User stories

### US-1 — A reader finds every page of the docs in the sidebar — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a docs build whose root document has two captioned toctrees, **When** a reader opens any page of the documentation app, **Then** the sidebar shows two contents groups, named by the two captions, each holding the pages its toctree lists, in the order the toctree lists them.
2. **Given** a root document with a toctree that has no caption, **When** a reader opens any page, **Then** the pages that toctree lists appear at the top level of the contents, in their place among the groups.
3. **Given** a page whose own toctree lists further pages, **When** a reader opens any page, **Then** that page's entry leads to it and has a toggle that opens the pages it lists.
4. **Given** pages nested three levels deep, **When** a reader opens the deepest page, **Then** every entry on its way is drawn open, and each entry leads to its page.
5. **Given** a toctree marked hidden, **When** a reader opens any page, **Then** the pages it lists appear in the contents like any other toctree's.
6. **Given** any page of the documentation app, **When** the reader looks at the sidebar, **Then** an entry leading to the front page comes first, under the front page's own title.
7. **Given** a toctree entry with an explicit title, **When** the contents is drawn, **Then** the entry carries that title rather than the page's own.
8. **Given** a host project with Sphinx not installed on the server, **When** a reader opens a page, **Then** the contents is drawn.
9. **Given** a page listed by two toctrees, **When** the contents is drawn, **Then** it appears in both places, and both entries lead to the same page.
10. **Given** a toctree that lists a page already above it in the tree, **When** the contents is drawn, **Then** it stops at the repeat rather than nesting forever.
11. **Given** a toctree entry that is an external link, or that refers back to the page listing it, **When** the contents is drawn, **Then** it is left out. A page no toctree lists is not in the contents, and is still served.
12. **Given** a page title holding characters that are markup in HTML, **When** the contents is drawn, **Then** the title shows as text, never as markup.
13. **Given** two documentation apps in one host project, **When** a reader opens a page of each, **Then** each draws its own contents, and a page of one never draws or marks an entry of the other.
14. **Given** a documentation app mounted at a different address, **When** the contents is drawn, **Then** every entry leads to its page under that address, and every branch is fetched from it.
15. **Given** a root document with no toctree at all, **When** a reader opens a page, **Then** the contents holds only the front page's entry.

### US-2 — A reader opens any entry in place, and a page carries only the links it shows — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** two different pages of the same documentation app, **When** a reader opens each in turn, **Then** the entries the root document's toctrees list are the same, in the same order, on both.
2. **Given** a reader on a top-level page, **When** the page renders, **Then** no page below the top entries is drawn, and each top entry with pages of its own has a closed toggle.
3. **Given** a closed entry, **When** the reader opens its toggle, **Then** its pages are fetched and drawn below it, each with its own pages closed, without the page reloading, and closing the toggle hides them again without a second fetch.
4. **Given** a page of the host project outside the documentation app that draws the contents, **When** it renders, **Then** only the top entries are drawn.
5. **Given** an entry the reader opens after the docs were rebuilt without it, **When** the sidebar asks for its pages, **Then** the documentation app answers not found and the entry stays closed.
6. **Given** a docs build with a page at `contents/`, **When** a reader asks for that address, **Then** the documentation app's branch fetching answers it, as `search/` belongs to its search, and the page is not served there.
7. **Given** a reader the documentation app's reader rule turns away, **When** the sidebar asks for an entry's pages, **Then** the answer is the one any page of the app gives that reader.

### US-3 — A reader sees where they are in the docs — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a reader on a page listed in the contents, **When** the page renders, **Then** that page's entry is marked as the current page and no other entry is.
2. **Given** a reader on a page nested inside two entries, **When** the page renders, **Then** both entries are open and shown as on the way to it.
3. **Given** a reader on a page that has pages of its own, **When** the page renders, **Then** its entry is marked as current and its pages are open.
4. **Given** a reader on the front page, **When** the page renders, **Then** the front page's entry is marked as current.
5. **Given** a page served by the documentation app that no toctree lists, **When** a reader opens it, **Then** the top entries are drawn and no entry is marked.
6. **Given** a page listed by two toctrees, **When** a reader opens it, **Then** both its entries are marked.
7. **Given** a page's address with a query string, **When** the page renders, **Then** the same entry is marked as without one.
8. **Given** a reader on a page whose entry is below the sidebar's fold, **When** the page loads, or the sidebar opens on a phone, **Then** the page's entry is scrolled into the middle of the sidebar.

### US-4 — A reader sees a rebuilt docs build in the sidebar without a restart — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a running site whose docs build is replaced by a build that adds a page to a toctree, **When** a reader next opens any documentation page, **Then** the new page's entry appears in the contents without the site restarting.
2. **Given** a running site whose docs build is replaced by one that removes a page, **When** a reader next opens any documentation page, **Then** that page's entry is gone.
3. **Given** a docs build made without the package's Sphinx extension, **When** a reader opens a documentation page, **Then** the page is served, and the contents holds only the entry for the front page.
4. **Given** a docs build whose contents cannot be read, or are not of the shape the extension writes, **When** a reader opens a documentation page, **Then** the page is served, and the contents holds only the entry for the front page, until a usable file replaces it.
5. **Given** a documentation app whose docs build is missing or unreadable, **When** a reader opens a page of the host project outside the documentation app, **Then** that page is served as usual, with its own menu.
6. **Given** a rebuild in progress when a request arrives, **When** the page is served, **Then** the contents is the old tree or the new one, never an error and never a mixture.
7. **Given** a documentation app that serves a build for each language or each site, **When** requests for different builds alternate, **Then** each page draws the contents of the build it is served from, and each build's file is read once until it changes.

### US-5 — A developer gets the contents from one Sphinx extension and one renderer setting — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a host project whose `conf.py` lists `mvp_sphinx.navigation` in its extensions and whose `FLEX_MENUS["renderers"]["sidebar"]` names `mvp_sphinx.renderers.SidebarRenderer`, **When** `sphinx-build -b json` runs and a reader opens a page, **Then** the contents is drawn, with no template written.
2. **Given** the same `conf.py`, **When** the docs are built with another builder, **Then** no navigation file is written.
3. **Given** a build that fails, **When** it ends, **Then** no navigation file is written.
4. **Given** a project whose sidebar renderer is missing, cannot be imported or is not the package's, **When** Django runs its system checks, **Then** it reports the error `mvp_sphinx.E001`, naming the renderer, with a hint naming the setting and the value that fixes it.
5. **Given** a project whose sidebar renderer is a subclass of the package's, **When** Django runs its system checks, **Then** it reports nothing.
6. **Given** the package's renderer, **When** the sidebar draws an item that is not a page of the contents, **Then** it is drawn exactly as django-mvp's renderer draws it.
7. **Given** any page that draws the sidebar, **When** it renders, **Then** the contents' script and styles come with the sidebar.
8. **Given** a server where Sphinx cannot be imported, **When** the project creates a documentation app and serves its pages, **Then** nothing fails for want of Sphinx.

### US-6 — An author chooses how a page appears in the sidebar — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page with `menu_hidden: true` and no pages of its own, **When** a reader opens any page, **Then** it has no entry in the contents, and it is still served at its address.
2. **Given** a page with `menu_hidden: true` and pages of its own, **When** a reader opens any page, **Then** its entry is present under its title, with its toggle and no link to the page.
3. **Given** a page with `menu_style: group` and pages of its own, **When** a reader opens any page, **Then** the page's entry is drawn as a heading, leading to the page, with its toggle.
4. **Given** a page with neither setting and pages of its own, **When** a reader opens any page, **Then** it appears as an entry with a toggle, as in US-1.
5. **Given** a page with both `menu_hidden: true` and `menu_style: group`, **When** a reader opens any page, **Then** the page's entry is drawn as a heading over its pages, with no link to the page.
6. **Given** a reader on a hidden page that has pages of its own, **When** the page renders, **Then** its pages are open and no entry is marked.
7. **Given** a page whose pages are all hidden, **When** a reader opens any page, **Then** it appears as a plain link with no toggle.
8. **Given** a hidden page whose pages are all hidden, **When** a reader opens any page, **Then** it is left out.
9. **Given** `menu_style: group` on a page with no pages of its own to show, **When** the contents is drawn, **Then** it has no effect.
10. **Given** a setting written in any mix of upper and lower case, **When** the docs are built, **Then** it is read as its lower-case value.
11. **Given** a setting with a value it doesn't take, **When** the docs are built, **Then** the build fails, naming the page.
12. **Given** a navigation file written before the extension recorded these settings, **When** the contents is drawn, **Then** every page is drawn as one with neither setting.

### US-7 — A developer adds something to each entry — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a host project whose `mvp_sphinx/contents/entry.html` extends the package's and fills the `mvp_sphinx.entry_end` block, **When** a reader opens any page, **Then** every drawn entry carries what the block adds, and nothing else about the entry changes.
2. **Given** the same project, **When** a reader opens a closed entry, **Then** the fetched entries carry it too.
3. **Given** the block, **When** it is drawn, **Then** it can read the entry's navigation data, its pages below it included, open or not, and the request the sidebar is drawn for.

### US-8 — A developer adds entries of their own to the sidebar — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a project that adds an entry to a documentation app's `menu` with `append` or `extend`, from a `menus.py`, **When** the contents is drawn, **Then** the entry follows the contents.
2. **Given** a project that `insert`s an entry ahead of the front page's entry, **When** the contents is drawn, **Then** the entry stays ahead of it.
3. **Given** entries added before the menu was first drawn, **When** the contents is drawn, **Then** they keep the places they were given.
4. **Given** a project's entries, **When** the docs are rebuilt, **Then** they keep their places, and only the entries that came from the navigation file are replaced.
5. **Given** a project that takes the front page's entry out of the menu, **When** the contents is drawn, **Then** the contents is still drawn.
6. **Given** a project's entry whose `check` refuses the request, **When** the sidebar is drawn, **Then** that entry is not drawn.
7. **Given** a documentation app serving a build for each language, **When** the language changes between requests, **Then** the project's entries stay where they were placed.
8. **Given** a documentation app mounted as the project's main app (`main=True`), **When** a reader opens a page of the host project that no other app serves, **Then** the documentation menu is drawn there with the project's entries.

## Behaviour

### The navigation file

- `mvp_sphinx.navigation` is a Sphinx extension. Its `setup()` connects `write_navigation()` to `build-finished` and registers the `live-example` directive and the `mvp_sphinx_live_example_layout` setting (FS-008). `write_navigation()` writes only when the build ended without an exception and the builder is `json`.
- `NavigationWriter` walks every toctree from the root document, hidden ones included (`toctrees()` finds every `addnodes.toctree` in a page's doctree). `groups()` gives one `{"caption", "entries"}` group per toctree of the root document, `""` for an uncaptioned one. `entries()` gives one `{"title", "url", "hidden", "style", "children"}` entry per page a toctree lists: the toctree's title for the entry or the page's own, the JSON builder's address (`get_target_uri`), the page's `menu_hidden` and `menu_style`, and the pages its own toctrees list, flattened, their captions dropped. A reference that is not a page of the build (an external link, `self`, a missing page) is left out, and so is a page already on the way down from the root, which ends a toctree that points back up the tree.
- `write()` writes `{"title": <the root document's title>, "groups": [...]}` to `navigation.json.tmp` and renames it over `navigation.json` (`DocsBuild.NAVIGATION_FILE`) with `os.replace`, so the file is replaced in one step.
- The serving side reads the file through `DocsBuild` (`mvp_sphinx/docs_build.py`), which imports neither Sphinx nor Django: `navigation_file()` returns the parsed file, or `None` on `OSError` or `ValueError`; `navigation()` returns its `groups` when every group has a string `caption` and valid `entries` (`valid_entries()`: a list of mappings with string `title` and `url` and valid `children`), else `None`; `front_page_title()` returns its `title`; `navigation_stamp()` returns the file's `(st_mtime_ns, st_size, st_ino)`, or `None`.

### The menu

- `DocumentationApp` (`mvp_sphinx/mounted.py`) makes its `menu` a `DocumentationMenu` named `mvp_sphinx-<namespace>` and labelled with the app's `name`. The menu's first child is `front_page`, a `MenuItem` leading to `front_page_url()`, the app's own address, labelled with the front page's title from the file, or "Overview" when the file has none.
- `DocumentationMenu.read()` turns each captioned group into a django-mvp `MenuGroup` named by its caption, holding its entries, and puts an uncaptioned group's entries at the top level, in the file's order. `entry_item()` makes each page a `ContentsEntry` whose `url` is the app's address plus the entry's, empty for a hidden page, whose `pages` are the entries below it, and whose `extra_context` carries `label`, `page_url`, `style`, `branch_url` (the app's `branch` URL, `contents/`, with `?entry=` and the entry's address) and `entry`, the file's mapping for the page.
- Labels are plain strings, drawn auto-escaped, so a title's markup characters show as text.

### Drawing along the reader's path

- `ContentsEntry.process()` keeps an entry's `pages` only when the request's address, without its trailing slash, is the entry's own or one below it (`addresses`); anywhere else the processed entry holds none. It adds `current` (the entry's own page), `branch` (it has pages) and `open` (they are drawn) to the entry's context. The top entries are drawn on every page that draws the menu, documentation or not.
- `mvp_sphinx/templates/mvp_sphinx/contents/entry.html` draws an entry as a list item: a link to the page, or a heading `<span>` for a hidden page, then, for an entry with pages, a toggle `<button>` carrying `data-mvp-sphinx-branch` with the `branch_url`, `aria-expanded` and a translated accessible name ("Show the pages in …"), and a list that is `hidden` unless it is open.
- `mvp_sphinx/static/mvp_sphinx/contents.js`, loaded once per document, opens and closes a list on its toggle; the first time a list is empty it fetches the `branch_url` and puts the answer in it, and on an answer that is not OK it leaves the entry closed. `BranchView` (`mvp_sphinx/views.py`) answers `contents/?entry=<address>` with `DocumentationMenu.branch()`: the entry's pages, processed for the request, each with its own pages closed, drawn by `mvp_sphinx/contents/branch.html` with the project's sidebar renderer; an address with no entry that has pages is a 404. `contents/` is routed before the app's page addresses, so a page at that address is not served. The app's reader rule covers it as it covers every address under the app (FS-006).

### Marking the page being read

- On the page being read, `entry.html` gives the link the `menu-active` class and `aria-current="page"`; every other entry on the way has the `mvp-sphinx-on-path` class, and a heading `<span>` on the way has it too, so a hidden page marks no entry. `SidebarRenderer.get_context_data()` keeps the entry's own `current` instead of the one django-mvp works out from menu children. A page listed twice is marked at both places.
- `contents.js` scrolls the marked link into the middle of the box the sidebar scrolls in when the page loads, after a boosted page settles (`htmx:afterSettle`), and when the shell's drawer toggle opens the sidebar on a phone.

### A page's settings

- `menu_hidden` takes `false` (the default) or `true`; `menu_style` takes `collapse` (the default) or `group`, read from the page's metadata (front matter in Markdown, a field list in reStructuredText) in any case (`NavigationWriter.menu_setting()`). Any other value raises a `SphinxError` naming the page, its setting and the values it takes.
- A hidden page has no link: its entry is a heading over its pages, and without pages of its own to show it has no entry (`DocumentationMenu.entry_item()`). Neither setting changes whether a page is built or served, or which pages are drawn. `group` draws the entry's title in bold (`mvp-sphinx-entry-group`, `mvp_sphinx/static/mvp_sphinx/contents.css`). The front page takes neither setting. An entry from a file without the settings is neither hidden nor a group.

### The renderer and its check

- `mvp_sphinx.renderers.SidebarRenderer` subclasses django-mvp's `SidebarRenderer`. `get_template()` returns `mvp_sphinx/contents/entry.html` for a `ContentsEntry` and django-mvp's template for every other item; `get_context_data()` adds `request`. Its `Media` brings `mvp_sphinx/contents.css` and `mvp_sphinx/contents.js`, so they arrive wherever the sidebar is drawn.
- `check_sidebar_renderer()` (`mvp_sphinx/checks.py`), registered in `MvpSphinxConfig.ready()` (`mvp_sphinx/apps.py`), returns an `Error` with id `mvp_sphinx.E001` and the hint `RENDERER_HINT` when `FLEX_MENUS["renderers"]["sidebar"]` is missing, cannot be imported, or is not `SidebarRenderer` or a subclass.

### Adding to each entry

- The `mvp_sphinx.entry_end` block of `entry.html` sits after the entry's title, inside its link or heading. It sees the processed item as `item`, and `label`, `url`, `page_url`, `style`, `current`, `selected`, `branch`, `open`, `request` and `entry`. It is drawn for every entry, on the page and in every fetched branch.

### When the contents can't be read, and rebuilds

- `DocumentationMenu.process()` and `branch()` take the menu's `lock`, set `build_dir` from `DocumentationApp.build_dir_for()` and call `refresh()`, which compares the stamp `(build_dir, prefix, navigation_stamp())` with the one kept for that build directory in `built`, and reads the file again only when it differs. A replaced file changes the stamp even within one second, because `os.replace` changes the inode. The lock is held across the refresh and the processing, because a menu's children are shared between requests and replacing them is not atomic.
- A docs build is replaced as a whole by running Sphinx again; editing the build by hand is not a supported way of changing the contents, and the file is trusted as the pages beside it are, so entry addresses are not filtered.
- With no usable file the contents is empty and the menu holds the front page's entry alone; nothing raises, on the app's pages or on any other page of the host that processes the menu.
- `refresh()` replaces only the entries it made (`contents`); every other child keeps its place: one placed ahead of `front_page` stays ahead, and the rest follow the contents. A project that removed `front_page` gets the contents first.

### The project's own entries

- A project adds entries with the menu's `append`, `extend` and `insert`, from a `menus.py`. They are ordinary django-flex-menus items, drawn by django-mvp's templates through the renderer, and an entry whose `check` refuses the request is not drawn. With the docs mounted as the main app (`mount("", docs, main=True)`), django-mvp draws the documentation menu on every page that belongs to no other app and leaves `AppMenu` out, so this menu is where the links to the project's other apps go.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The whole tree comes from a file the build writes**, `navigation.json`, because each page's own table of contents opens only its own branch; serving reads the file and never imports Sphinx (ADR 0002, `CONSTITUTION.md` Article XII).
- **The sidebar draws the top of the contents and the way to the page being read**, and fetches any other branch from `contents/` when a reader opens it, so no page carries the whole tree (ADR 0006).
- **A page with pages of its own is one entry**: a link to the page with a toggle beside it (ADR 0006).
- **Hidden toctrees count**; external links and `self` entries do not; a page listed twice appears, and is marked, at both places; a toctree pointing back up stops at the repeat; captions below the root document make no group.
- **No usable file means the front page alone, never an error**, on the docs and on every other page of the host.
- **A rebuild shows on the next request**: a `stat` per request, a re-read only when the file changed, and a lock across the refresh and the processing (ADR 0002).
- **The entries are drawn by the package's renderer**, named in `FLEX_MENUS`; any other sidebar renderer is refused at startup (ADR 0006).
- **The contents is drawn through the host's django-mvp sidebar menu**, not as a column inside the page (`CONSTITUTION.md` Article XIII).
- **Titles in the sidebar are text**, never markup.
- **A page's front matter decides only how its entry looks**, never whether the page is built, served or which pages are drawn.
- **A rebuild never drops a project's own entries.**

## Out of scope

- "On this page" and the links to the previous and next page: FS-003.
- Serving the pages, the mount, the app's own entry in the host's menu (`menu_item()`), several documentation apps and a build chosen for each site (`build_dir_for`): FS-001.
- Language builds, and choosing among them for each request: FS-011.
- Who may read the docs, and the reader rule that also covers `contents/` and the app's menu entry: FS-006.
- Search, and the place in the contents a site search result names (`DocsBuild.trails()`): FS-007. The assistant's read tool, which gives the contents when asked for no page: FS-012.
- Contents lists that Sphinx writes into a page's body (`toctree.js`): FS-004.
- The `live-example` directive the same extension registers: FS-008.
- Building the docs with `build_docs`: FS-010. The quickstart's steps that add the extension and the renderer setting: FS-013.
- Navigation to anything outside the documentation app's own pages, and external links in the contents: not part of the package.

## Code

- `mvp_sphinx/navigation.py` (`NavigationWriter`: `toctrees`, `menu_setting`, `entries`, `groups`, `write`; `write_navigation`, `setup`)
- `mvp_sphinx/docs_build.py` (`DocsBuild.NAVIGATION_FILE`, `navigation_file`, `navigation`, `front_page_title`, `navigation_stamp`, `valid_entries`)
- `mvp_sphinx/menus.py` (`DocumentationMenu`: `front_page`, `front_page_url`, `contents`, `built`, `lock`, `process`, `branch`, `refresh`, `read`, `entry_items`, `entry_item`; `ContentsEntry`: `pages`, `addresses`, `normalized`, `process`, `branch`)
- `mvp_sphinx/renderers.py` (`SidebarRenderer`: `Media`, `get_template`, `get_context_data`)
- `mvp_sphinx/checks.py` (`check_sidebar_renderer`, `RENDERER_HINT`, check `mvp_sphinx.E001`), `mvp_sphinx/apps.py` (`MvpSphinxConfig.ready`)
- `mvp_sphinx/views.py` (`BranchView`), `mvp_sphinx/mounted.py` (`DocumentationApp.__init__`: the `branch` URL at `contents/`, `menu`)
- `mvp_sphinx/templates/mvp_sphinx/contents/entry.html` (block `mvp_sphinx.entry_end`), `mvp_sphinx/templates/mvp_sphinx/contents/branch.html`
- `mvp_sphinx/static/mvp_sphinx/contents.js`, `mvp_sphinx/static/mvp_sphinx/contents.css`
- Setting: `FLEX_MENUS["renderers"]["sidebar"]`. Page metadata: `menu_hidden`, `menu_style`.
- Docs: `README.md` ("The contents in the sidebar", "Choosing how a page appears in the sidebar", "Adding something to each entry", "Adding your own entries to the sidebar", "Building blocks"), `CONTEXT.md` (**Contents**, **Contents group**, **Navigation file**), `CONSTITUTION.md` Articles XII and XIII, and `docs/adr/0002-draw-the-contents-from-a-navigation-file-the-build-writes.md`, `docs/adr/0006-draw-the-contents-along-the-readers-path.md`
