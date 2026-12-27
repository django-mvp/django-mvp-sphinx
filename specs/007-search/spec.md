# FS-007: Searching the documentation

**Serves**: G6 (Readers can search the docs)

Every page of a documentation app lets the reader search that documentation: a button at the end of the top bar, or Ctrl+K (⌘K on a Mac), opens a search box, and the words typed lead to a results page inside the application shell at the app's `search/` address, where Sphinx's own search page would be. A page is listed when it holds every word, in any order and any case and in any form of the word, as Sphinx's own search finds it; pages whose title holds the words come first, then pages with a section heading that holds them, linked to that section, then the rest, each with a passage of the page around the words. A search covers that one documentation app's pages and nothing else. It reads the search data Sphinx already writes into the docs build, on every search, so a rebuild is searchable straight away, nothing needs configuring, Sphinx is never needed where the site runs, and it works with JavaScript turned off. A developer chooses between two search buttons and where the button sits by overriding one template. Where the host project has django-mvp's search for the whole site, every documentation app is one kind of result in it, each result saying where its page sits in the contents, and the site's search takes the place of the app's own button.

## User stories

### US-1 — A reader opens the search from any page of the documentation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** any page of a documentation app on a site whose top bar has no search of its own that finds the app's pages, **When** it renders, **Then** it offers a button that opens a search of that documentation app, whose form submits with `GET` to that app's results page.
2. **Given** any page of a documentation app, **When** a reader presses Ctrl+K, or ⌘K on a Mac, **Then** the search opens.
3. **Given** a Mac, **When** a page with the default button renders, **Then** the button shows the shortcut as ⌘ K, and Ctrl K elsewhere.
4. **Given** the search box, **When** it opens, **Then** it opens a quarter of the way down the window, at any width.
5. **Given** a page of the host project outside every documentation app, **When** it renders, **Then** it offers no documentation search.
6. **Given** a results page, **When** it renders, **Then** it offers the search again, holding the reader's search.
7. **Given** the search box and the form on the results page, **When** they are read by assistive technology, **Then** each field has a label.
8. **Given** the browser has JavaScript turned off, **When** a reader opens the search with its button and searches, **Then** the results are the same as with it on.
9. **Given** a link in the docs to Sphinx's own search page, **When** a reader follows it, **Then** they reach this documentation app's results page.

### US-2 — A reader finds the pages that hold every word they search for — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a word that appears in exactly one page's text, **When** a reader searches for it, **Then** the results list that page, and only that page, inside the application shell.
2. **Given** a word that appears in several pages, **When** a reader searches for it, **Then** every one of those pages is listed, each once, and each result links to its page's address under the same documentation app.
3. **Given** two words that each appear in several pages, **When** a reader searches for both, **Then** only the pages containing both words are listed.
4. **Given** a word written in a different case, or in a different form of the same word, such as a plural, from the way it appears in a page, **When** a reader searches for it, **Then** that page is listed.
5. **Given** a fragment of a word, **When** a reader searches for it, **Then** the page holding the whole word is not listed for it.
6. **Given** a search that includes very common words Sphinx leaves out of its search data, such as "the product list", **When** a reader searches, **Then** the pages holding "product" and "list" are listed.
7. **Given** any whole word the build's search data holds, **When** a reader searches for it, **Then** every page the search data lists under it is listed, as Sphinx's own search lists them.
8. **Given** words that appear in no page, **When** a reader searches for them, **Then** the results page renders, lists no pages, tells the reader nothing matched, and still offers the search.
9. **Given** a search with no words, only spaces, only punctuation, or no query at all, **When** the results page renders, **Then** it lists no pages, reports no error, and offers the search.
10. **Given** a results page for a search, **When** its address is opened again later or by another reader, **Then** it shows the same search and the same results.
11. **Given** words that appear only in the host project's own pages or data, or only in a page's address or the markup around its text, **When** a reader searches for them, **Then** no results are listed.
12. **Given** a page Sphinx builds for itself, such as its general index or its search page, **When** a reader searches for any word, **Then** that page is never a result.
13. **Given** a search that contains characters with meaning in HTML or in a URL, **When** the results page renders, **Then** the reader's text is shown back as plain text and never interpreted as markup.
14. **Given** a search thousands of characters long, **When** the results page renders, **Then** it answers without a server error.
15. **Given** a documentation app whose reader rule refuses the reader, **When** they request its results page, **Then** they get the answer any page of the app gives them (FS-006).

### US-3 — A reader sees which result is the right one — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a word in one page's title and only in the body text of other pages, **When** a reader searches for it, **Then** the page with the word in its title is listed before the others, once, and leads to the page itself.
2. **Given** a word in a section heading of one page and only in the body text of another, **When** a reader searches for it, **Then** the page with the heading is listed before the other, after any page whose title holds the word, and its result leads to that section of the page rather than the top.
3. **Given** several pages that match the same way, **When** they are listed, **Then** they are in order of title.
4. **Given** a result, **When** the results page renders, **Then** the result names its page by the page's title, as plain text, with any markup characters of the title shown as characters.
5. **Given** a word that appears in a page's body text, **When** that page is listed, **Then** its result shows a passage of the page's text around the word, as plain text with none of the page's markup and none of its heading links, starting in the page's text rather than repeating its title.
6. **Given** a long page, **When** its passage is cut, **Then** it is about 240 characters, cut at word boundaries, with an ellipsis at each end that was cut.
7. **Given** a page that matches only in its title, or whose page file is missing or unreadable, **When** it is listed, **Then** it is listed without a passage.

### US-4 — A reader searches the docs build as it is now — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app serving a docs build, **When** the host project rebuilds the docs with a page containing a new word, **Then** the next search for that word lists the new page without the site being restarted.
2. **Given** two documentation apps pointed at different docs builds, **When** a reader searches from a page of one for a word both builds hold, **Then** only that documentation app's pages are listed, and every result leads to an address under that documentation app.
3. **Given** a docs build that contains pages but no search data, or search data that is not valid, **When** a reader searches, **Then** the results page tells the reader search is unavailable, distinguishably from a search that matched nothing, still offers the search, and the documentation's pages keep being served.
4. **Given** a documentation app whose docs build does not exist yet, **When** its search address is requested, **Then** the response is the not-found answer the app gives for its pages, and the rest of the site still answers.
5. **Given** an environment where Sphinx cannot be imported, **When** a reader searches, **Then** the results are the same as where Sphinx is installed.

### US-5 — A developer chooses the search button and where it sits — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app with no template overrides, **When** any of its pages renders, **Then** the top bar shows the button drawn like a search field, and it opens the app's search.
2. **Given** a project that overrides `mvp_sphinx/base.html`, extends the package's copy and fills its `mvp_sphinx.search_toggle` block with `<c-mvp_sphinx.search_icon :action="search_url" />`, **When** a page of the app renders, **Then** the icon button is shown in its place and opens the same search.
3. **Given** a project that empties the `mvp_sphinx.search_toggle` block and places a button in another block of the shell, **When** a page renders, **Then** the button is drawn there and opens the search.
4. **Given** two buttons on one page, each given its own `id`, **When** a reader presses either, **Then** it opens its own dialog, and each dialog's form submits to the `action` its button was given.

### US-6 — A reader finds the documentation from the site's search — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a site with django-mvp's search and a documentation app, **When** a reader searches the site for a word a page of the app holds, **Then** that page is listed in the app's group, leading to the page, or to the section whose heading holds the word, under that app's own prefix.
2. **Given** a page placed in a captioned part of the contents, below other pages, **When** it is listed in the site's search, **Then** its where line names the caption and the page above it, two titles at most, the outermost first, joined with " · ".
3. **Given** a page with nothing above it in the contents, **When** it is listed in the site's search, **Then** its where line names the documentation app.
4. **Given** a documentation app whose reader rule turns a reader away, **When** that reader searches the site, **Then** none of the app's pages is listed; a reader the rule admits finds them.
5. **Given** a documentation app whose docs build does not exist, or that is not mounted in the URLconf serving the request, **When** a reader searches the site, **Then** the app lists nothing and the search still answers.

### US-7 — A developer gives the documentation to the site's search — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a `DocumentationApp` created under a namespace, **When** it is created, **Then** django-mvp's site search has a kind named `mvp_sphinx-<namespace>`, labelled with the app's `name` and shown with its `icon`.
2. **Given** a second `DocumentationApp` created under a namespace already registered, **When** it is created, **Then** it is accepted and registers nothing more.
3. **Given** a site that names its kinds in `MVP_CONFIG["search"]["kinds"]`, **When** the list leaves out an app's kind, **Then** the site's search does not search that app, and the app keeps its own button.
4. **Given** a site whose top bar holds django-mvp's search (`mvp.actions.search` in `MVP_CONFIG["layout"]["navbar"]["end"]`) and whose search uses a documentation app's kind, **When** a page or the results page of that app renders, **Then** it shows the site's search and not the app's own button, whatever the project put in its `mvp_sphinx.search_toggle` block.
5. **Given** a site without the site's search in its top bar, **When** a page of the app renders, **Then** the app keeps its own button.
6. **Given** a project that placed a button in another block of the shell, **When** a page renders, **Then** `site_search` in its context says whether the site's search stands in, so the project can leave its button out.
7. **Given** the site's search standing in, **When** a reader requests the app's `search/` address, **Then** the results page still answers there.

## Behaviour

### Opening the search

- `mvp_sphinx/templates/mvp_sphinx/base.html` extends the shell's `base.html`, and every page a documentation app draws in the shell extends it: `page.html` (FS-003) and `search.html`. Its `app.navbar.end` block keeps the shell's own controls and, unless `site_search` is true, adds the `mvp_sphinx.search_toggle` block holding `<c-mvp_sphinx.search_toggle :action="search_url" />`. Its `extra_js` block loads `mvp_sphinx/search.js`.
- `<c-mvp_sphinx.search_toggle>` is a rounded button drawn like a search field, reading "Search the docs" with the Ctrl K keys from the `md` breakpoint and only its icon below it. `<c-mvp_sphinx.search_icon>` is a ghost icon button. Both take `action` and `id` (default `mvp-sphinx-search`), carry `data-mvp-sphinx-search`, `aria-keyshortcuts="Control+K Meta+K"` and the label "Search this documentation", and open their own `<c-mvp_sphinx.search_modal>` with the HTML `commandfor` and `command="show-modal"` attributes, with no script. The browser must support the `command` attribute (Chrome 135, Firefox 144, Safari 26.2 and later); in an older one the results page still works.
- `<c-mvp_sphinx.search_modal>` is django-mvp's `c-modal`, placed at the top with `padding-block-start: 25dvh`, holding a `role="search"` form that sends `q` with `GET` to `action`.
- `mvp_sphinx/static/mvp_sphinx/search.js` is the only script: Ctrl+K, or ⌘K on a Mac, clicks the first `[data-mvp-sphinx-search]` button on the page, and on a Mac each `[data-mvp-sphinx-modifier]` key reads ⌘. Nothing is fetched or shown while the reader types.
- `PageView` and `SearchView` (`mvp_sphinx/views.py`) put `search_url`, the app's `<namespace>:search` address, and `site_search`, from `DocumentationApp.in_site_search()`, into every page's context.

### The results page

- `DocumentationApp` routes `search/` under its prefix to `SearchView`, named `<namespace>:search`, before the page pattern, so it is where Sphinx's JSON build gives its own search page, a docs link to that page lands on it, and Sphinx's page is no longer served. The address is reserved under every app: a docs folder named `search` cannot have its index page there.
- `SearchView.get` raises `Http404` when the build directory does not exist, as every page address does (FS-001), then runs `DocsSearch(build).results(q)` and adds each result's `href` from `DocumentationApp.address(path, anchor)`. Results of `None` mean the search data is unusable.
- `mvp_sphinx/templates/mvp_sphinx/search.html` draws an `h1` "Search", `<c-mvp_sphinx.search_form>` holding the query, then "Search is unavailable for this documentation." for `None`, the count and an ordered list of results with their passages, or "Nothing matched your search.". Every value is escaped by the template. The page title is "Search: <words>", or "Search" with none; the breadcrumbs are the app's name, then "Search".
- `<c-mvp_sphinx.search_form>` takes `action` and `query`; its field and the form's name are fixed translatable strings.
- The reader rule of the app (FS-006) governs `search/` as it governs every address under the prefix; search adds no rule of its own.

### Matching

- `DocsSearch` (`mvp_sphinx/search.py`) reads, on every search and with no cache beyond the instance, `searchindex.json` (`SEARCH_DATA_FILE`), `_static/language_data.js` (`LANGUAGE_DATA_FILE`, the stopwords, as `new Set([...])` or the older array form) and `globalcontext.json` (the build's `language`, English when absent), each through `DocsBuild.contained_file`. Nothing is imported from Sphinx.
- `data()` returns `None` when the search data is absent, unreadable or not the shape Sphinx writes: `docnames` and `titles` lists of the same length, `terms` and `titleterms` mapping each key to document numbers inside the count.
- `words()` lower-cases the query, splits it on anything but letters, digits and underscore, drops the build's stopwords and words made only of digits, keeps each word once, and cuts the list to `WORD_LIMIT` (20). No stopwords are dropped when the language data is missing or unreadable.
- `keys()` gives a word itself and its stem from each `snowballstemmer` algorithm the build's language may have used (`ALGORITHMS`: `english` and `porter` for English, as Sphinx 9 and Sphinx 8 stem it; one snowball algorithm for each other language Sphinx stems), memoised for the search. A language with no stemmer matches the word as written.
- `results()` merges `terms` and `titleterms` with their keys case-folded and lists the documents holding a key of every word. Pages Sphinx builds for itself are not in `docnames`, so they are never results, and only text a reader sees is indexed.

### Ordering and passages

- A page whose title holds a key of every word is in the first tier, a page with a section heading in `alltitles` that holds them is in the second, with that heading's anchor, and the rest in the third. Within a tier, pages are ordered by title, ignoring case, then document name (`DocsSearch.holds`, `DocsSearch.sections`).
- `DocsSearch.passage()` reads the result's page file with `DocsBuild.page`, turns its body into text with `PageText`, a standard-library `HTMLParser` that leaves out the page's `h1`, Sphinx's `a.headerlink` permalinks, scripts and styles, and returns about `PASSAGE_LENGTH` (240) characters around the first word whose key matches, cut at word boundaries with "…" at each cut end. It is empty when no body word matches or the page file cannot be read.
- `DocsSearch.path()` turns a document name into the address below the prefix: `""` for `index`, `a/` for `a/index`, `a/b/` for `a/b`.

### In the site's search

- Creating a `DocumentationApp` registers `DocumentationPages(namespace)` with django-mvp's `mvp.search.register` as the kind `mvp_sphinx-<namespace>` (`DocumentationApp.search_kind`), with the app's `name` and `icon`, unless a kind of that name is already registered (ADR 0007). A project creates its apps in a module imported at start-up, such as its menu module, so the kind is registered before Django runs its checks.
- `DocumentationPages.__call__(query, request)` finds the app mounted under its namespace in the request's URLconf (`MountedApp.mounts`), returns nothing when there is none or when `has_permission` refuses the request, and otherwise returns a django-mvp `Result` for each of `DocsSearch.results()` on the request's build, in the same order: its title, `DocumentationApp.address(path, anchor)`, its passage, and as `where` the first two titles of its page's trail joined with " · ", or the app's name when the trail is empty.
- `DocsBuild.trails()` (`mvp_sphinx/docs_build.py`) gives each address the contents (FS-002) list its trail: the caption of the part of the contents it is in, when that part has one, then the title of each entry above it, outermost first. A page the contents list twice keeps the trail of the place nearest the top, and every trail is empty when the navigation file is unusable.
- `DocumentationApp.in_site_search()` is true when `mvp.actions.search` is in `MVP_CONFIG["layout"]["navbar"]["end"]` and the site's active kinds (`default_registry.active()`) include the app's kind; `base.html` then leaves out the whole `mvp_sphinx.search_toggle` block. A site that leaves `MVP_CONFIG["search"]["kinds"]` empty searches every documentation app.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **Search reads the search data the build already holds**, on every search, with no cache and no Sphinx import (ADR 0005, ADR 0001).
- **Each documentation app searches its own build** and nothing else; searching the host project's content is the site's search.
- **Every word must match, in any case and form, as Sphinx's own search matches**: words are stemmed with `snowballstemmer`, the stemmer Sphinx uses, under every algorithm the build's language may have used, with the build's own stopwords; fragments of words do not match.
- **A results page with its own address**, a `GET` form that works with JavaScript off; the only script is the keyboard shortcut, and nothing appears while typing.
- **The results page is at `search/`**, where Sphinx's own search page would be, so docs links to that page keep working.
- **Title matches, then section heading matches with a link to the section, then the rest**, each in title order, each with a plain-text passage.
- **No search data means "unavailable"**, never an error and never "no matches".
- **All results on one page**, for guides of tens to a few hundred pages.
- **Who may search is who may read**: no access rule of search's own (ADR 0004).
- **The search opens from a button in the top bar**; a project swaps or moves it through one template block, and the package ships two buttons.
- **Each documentation app is a kind of result in the site's search**, registered when the app is created, and the app's button gives way where the top bar holds that search (ADR 0007).
- **Placement and look are judged by eye** and follow the host's django-mvp theme (`CONSTITUTION.md` Article XIII); no test pins them.

## Out of scope

- Serving pages, the not-found answer for a missing build, and the per-request build a function of `build_dir` chooses: FS-001.
- The contents in the sidebar, whose titles the where line names: FS-002.
- The page template and the rest of the top bar's neighbours: FS-003.
- Who may read and search the documentation: FS-006.
- Searching a language build in the reader's language: FS-011.
- The assistant's search tool, which uses the same search: FS-012.
- Searching the host project's own content: django-mvp's site search.
- Suggestions while typing, highlighting the searched words on the page a result leads to, searching Sphinx's general index, searching across versions or languages, and paging through results: not part of this feature.

## Code

- `mvp_sphinx/search.py` (`DocsSearch`, `DocsSearch.data`, `stopwords`, `stemmers`, `words`, `keys`, `results`, `holds`, `sections`, `passage`, `path`, `ALGORITHMS`, `WORD_LIMIT`, `PASSAGE_LENGTH`; `PageText`)
- `mvp_sphinx/views.py` (`SearchView`, `SearchView.get`, `href`, `get_page_title`, `get_breadcrumbs`; `PageView.get_context_data` and `SearchView.get_context_data`, `search_url` and `site_search`)
- `mvp_sphinx/mounted.py` (`DocumentationApp.urls`, URL name `<namespace>:search`, `DocumentationApp.search_kind`, `DocumentationApp.in_site_search`, `DocumentationApp.address`; `DocumentationPages`)
- `mvp_sphinx/docs_build.py` (`DocsBuild.contained_file`, `DocsBuild.CONTEXT_FILE`, `DocsBuild.trails`)
- `mvp_sphinx/templates/mvp_sphinx/base.html` (blocks `app.navbar.end`, `mvp_sphinx.search_toggle`, `extra_js`), `mvp_sphinx/templates/mvp_sphinx/search.html`
- `mvp_sphinx/templates/cotton/mvp_sphinx/search_toggle.html`, `search_icon.html`, `search_modal.html`, `search_form.html`
- `mvp_sphinx/static/mvp_sphinx/search.js`
- `pyproject.toml` (`snowballstemmer` dependency)
- Docs: `README.md` ("Search", "In the site's search", "Choosing the search button and where it sits", "Templates a project may override", "Components"), `CONTEXT.md` (**Search data**, **Results page**), `CONSTITUTION.md` Articles XII and XIII, `docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md`, `docs/adr/0007-each-documentation-app-is-a-kind-of-the-site-search.md`
