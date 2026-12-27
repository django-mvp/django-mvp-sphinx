# FS-012: Giving an AI assistant the guides

**Serves**: G10 (A project's AI assistant can search and read its guides), G5 (The project decides who may read its docs, public or signed-in), G6 (Readers can search the docs)

A host project that serves its user guides through documentation apps may also run an MCP server with [django-mcpz](https://pypi.org/project/django-mcpz/), so that an AI assistant can work with the site for its users. A developer gives the assistant a guide by passing their server as `mcp_server` where they create the documentation app. The app then adds two tools to that server, one that searches the guide and one that reads a page of it, named from the app's namespace and described in the app's own words, so a project serving a user guide and a staff handbook can give the assistant one, both or neither. A page arrives as clean Markdown converted from the page the docs build already holds, at the moment it is asked for, so Sphinx is never needed and a rebuild shows without a restart. A link to another page of the same guide becomes that page's path, which the read tool accepts back, and the read tool also accepts the page's address on the site, so an assistant can follow a link a user pastes. The tools follow the documentation app's reader rule and the request's language exactly as its pages do. django-mcpz stays optional: a project that never passes a server never imports it, and nothing is installed for it.

## User stories

### US-1 — A developer gives their project's assistant a guide — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app created with an MCP server, **When** the server's tools are listed, **Then** they include a search tool and a read tool for that guide.
2. **Given** a documentation app with the default namespace, **When** it adds its tools, **Then** they are named `search_guides` and `read_guide`.
3. **Given** a documentation app with the namespace `handbook`, **When** it adds its tools, **Then** they are named `search_handbook_guides` and `read_handbook_guide`.
4. **Given** a namespace holding a hyphen or a full stop, such as `staff-guide` or `v1.2`, **When** its tools are named, **Then** each becomes an underscore.
5. **Given** a documentation app with a description, **When** its tools are listed, **Then** each tool's description holds the app's description, and holds its name when it has no description.
6. **Given** two documentation apps given the same server, **When** its tools are listed, **Then** each guide has its own pair and neither replaces the other.
7. **Given** a documentation app created without an MCP server, **When** the project's servers list their tools, **Then** none belongs to that guide.
8. **Given** two documentation apps with the same namespace given the same server, **When** the project starts, **Then** it fails with `ImproperlyConfigured`, django-mcpz's error that the tool name is taken.
9. **Given** a guide's tools, **When** they are listed, **Then** both are marked read-only, the search tool takes a `query` and the read tool a `page`.

### US-2 — A developer leaves django-mcpz out of a project that does not use it — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a project with django-mcpz not installed, **When** it creates documentation apps without a server, **Then** they serve their pages as before and nothing from django-mcpz is imported.
2. **Given** the package installed, **When** a developer looks at what it installed, **Then** django-mcpz is not among it, and the README says it must be installed to create a server.

### US-3 — A user's AI assistant searches the guide — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a guide holding a word, **When** the assistant searches it for that word, **Then** it gets each matching page's title, its path and a passage from the page.
2. **Given** a match inside a section of a page, **When** the assistant gets the result, **Then** its path carries the section's anchor, and reading that path returns the whole page.
3. **Given** a search that matches nothing, **When** the assistant runs it, **Then** it gets an empty list of results, not an error.

### US-4 — A user's AI assistant reads a page as plain Markdown — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page's path, **When** the assistant reads it, **Then** it gets the whole page as Markdown, headed by the page's title.
2. **Given** every page of the demo's two guides, **When** each is read, **Then** its headings, paragraphs, lists, tables, code blocks, admonitions, images and links appear as their Markdown equivalent, and outside code no HTML tag, MyST directive, reStructuredText role or template syntax remains.
3. **Given** a page with a live example, **When** it is read, **Then** the example's source code is there as a code block.
4. **Given** a page with maths, **When** it is read, **Then** the maths arrives as the source Sphinx wrote into the page.
5. **Given** a page that changes in a rebuild, **When** it is read after the rebuild, **Then** the new content is returned without the site restarting.
6. **Given** an environment where Sphinx cannot be imported, **When** the assistant searches the guide, reads a page and reads the contents, **Then** each answers and Sphinx is never imported.

### US-5 — A user's AI assistant follows links and addresses through the guide — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page linking to another page of the same guide, or to a section of one, **When** it is read, **Then** the link is that page's path, with the anchor for a section, and reading that path returns that page.
2. **Given** every page of the demo's two guides, **When** each is read, **Then** every link it holds to a page of the same guide can be passed back to the read tool and returns that page.
3. **Given** a page linking to the front page, **When** it is read, **Then** the link is `index`, and reading `index` returns the front page.
4. **Given** a page showing an image or linking to a download, another guide, another site or one of the pages Sphinx makes for itself (the general index, the module index, the search page and the source listings), **When** it is read, **Then** the link is the full address of what it leads to, and an image keeps its alternative text.
5. **Given** the address of a page on the site, with or without the host, the anchor or the trailing slash, **When** the assistant reads it, **Then** it gets that page.
6. **Given** a path or address that names no page of the guide, **When** the assistant reads it, **Then** it gets an error saying there is no such page.
7. **Given** the address of a page of another guide given the same server, **When** the assistant reads it with this guide's read tool, **Then** the error names that guide's read tool; the address of a guide on another server is no such page.
8. **Given** a read with no page, **When** the assistant makes it, **Then** it gets the guide's contents as a nested list of each page's title and path, the front page first as `index`.

### US-6 — A user's AI assistant reads only what its user may read, in their language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a guide whose reader rule excludes the user the request belongs to, **When** the assistant searches it, reads a page, reads the contents or reads another guide's address, **Then** it gets an error saying the guide is not available to them, and no page content.
2. **Given** a guide whose reader rule admits the user the request belongs to, such as a member of staff for a staff-only guide, **When** the assistant reads a page, **Then** it gets the page.
3. **Given** a guide built in several languages, **When** a request arrives in one of them, **Then** search and read answer from that language's build, with the same fallbacks as a page.

### US-7 — A user's AI assistant is told when the guide has not been built — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a missing docs build, or a build folder holding no `globalcontext.json`, **When** either tool is called, **Then** it returns an error saying the guide has not been built.
2. **Given** that error, **When** the assistant calls another tool on the same server, **Then** the server keeps answering it.

### US-8 — A developer converts a page body to Markdown themselves — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a page body as Sphinx wrote it to the docs build, **When** a developer calls `to_markdown(body, link)`, **Then** they get CommonMark with tables in the GitHub form, with highlighting, line numbers, permalinks, scripts, styles and template remnants dropped.
2. **Given** a `link` function, **When** the body is converted, **Then** every link and image address is passed to it and its return value is written in the address's place.
3. **Given** the conversion, **When** it runs, **Then** it needs nothing beyond the standard library.

## Behaviour

### Giving a guide to a server

- `DocumentationApp` (`mvp_sphinx/mounted.py`) takes `mcp_server`, a class attribute or a keyword like every other option, `None` by default. When it is set, `__init__` imports `mvp_sphinx.integrations.mcpz` inside that branch and creates `GuideTools(self, self.mcp_server)`, after registering the app's site-search kind. `mvp_sphinx/integrations/mcpz.py` is the only module that imports django-mcpz, and django-mcpz is in the development dependency group only.
- `GuideTools.names(namespace)` returns `("search_guides", "read_guide")` for `docs` and otherwise `search_<namespace>_guides` and `read_<namespace>_guide`, with each `-` and `.` turned into `_`. `GuideTools.__init__` registers both with `server.tool(...)`, `read_only=True`, `idempotent=True`, `open_world=False`, described as "Search the guide: {about}" and "Read a page of the guide, as Markdown: {about}", translatable, where `about` is the app's `description` (django-mvp's `MountedApp.description`) or its `name`. A name already taken raises django-mcpz's `ImproperlyConfigured`.
- `SearchArgs` (`query`) and `ReadArgs` (`page`, empty by default) are `msgspec.Struct`s and give the tools' input schemas; django-mcpz refuses unknown arguments.
- A developer who passes a server without django-mcpz installed meets the import error; the package adds no check of its own, and the README says the integration needs django-mcpz.

### Every call

- Each call starts with `GuideTools.build(request)`: it asks the app's `has_permission(request)`, the reader rule (FS-006), and raises `ToolError` "This guide is not available to you." when it refuses; then it opens `DocsBuild(self.app.build_dir_for(request))`, the build for the request's language with its fallbacks (FS-011), and raises "This guide has not been built." when the build holds no `globalcontext.json`. django-mcpz authenticates the request and sets its user, and the MCP view goes through the project's middleware, so the rule and the language are asked exactly as for a page.
- Every expected failure is a `ToolError`, which django-mcpz returns to the assistant as an in-band tool error with no structured content; the server goes on answering other calls.

### Search

- `GuideTools.search` runs `DocsSearch(build).results(query)` (FS-007) and returns `{"results": [...]}`, each with `title`, `path` (the page's path below the app's prefix, with `#anchor` when the match is in a section) and `passage`. `None` from the search, a build with no usable search data, is the not-built error.

### Reading a page

- `GuideTools.read` returns `GuideTools.contents(build)` when `page` is blank. Otherwise `GuideTools.page_address` turns the argument into a page address of this guide, the anchor is cut off, and `DocumentationApp.page_markup(address, request)` (FS-009) reads the page; `None` is "There is no such page in this guide." The result is `# <title>`, a blank line and `to_markdown(page.markup, link)`.
- `GuideTools.page_address` takes a page path as search gives it, or an address with a scheme, a host or a leading `/`. For an address, `GuideTools.locate` finds the guide whose prefix is the longest one the path starts with, among this guide and the other guides mounted with the same server (`MountedApp.mounts(request)`, at call time, with no registry): none is "There is no such page in this guide.", another guide is "That page is in another guide: read it with <tool>." `index` and `index/` are the front page.
- `GuideTools.link` writes the address of each link and image: a path of this guide, quoted, with its anchor, and `index` for the front page; the full address (`request.build_absolute_uri`) for a file the build serves (`DocsBuild.file`), a page under `GuideTools.GENERATED` (`_modules`, `genindex`, `py-modindex`, `search`), another guide's page or anything else on the site; and anything with a scheme or a host as written.
- `GuideTools.contents` writes `- [<front page title>](index)`, from `DocsBuild.front_page_title()` or the app's `name`, then every entry of `DocsBuild.navigation()` as `- [title](url)`, indented two spaces for each level.
- Maths arrives as the source Sphinx wrote, and a live example as its code, because the build writes each example's sources as highlighted code blocks (FS-008).

### The Markdown conversion

- `mvp_sphinx.markdown.to_markdown(body, link)` parses the body with the standard library's `HTMLParser` into a tree and writes CommonMark with GitHub tables. It imports neither Sphinx nor docutils. Headings become hash marks with the permalink dropped and the theme's eyebrow on its own line above the title; admonitions become block quotes led by their bold title; definition lists become a bold term with the definition indented below; code blocks get a fence longer than any run of backticks inside and the language from the wrapper's class; line numbers, scripts, styles, buttons, SVG and template remnants (`{% %}`, `{{ }}`, `{# #}`) outside code are dropped; characters Markdown reads are escaped outside code, and `|` inside a table cell.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). The maintainer's planning notes: [planning-notes.md](planning-notes.md).

- **The server is passed to the documentation app, not named in a setting**, because a project creates its own servers and may have several, and the choice is made for each guide.
- **Each guide adds its own pair of tools, named from its namespace**, so some guides can be given and others not, with no registry per server.
- **No installable extra and no check**: the integration lives in its own module, imported only for an app given a server; the import error and the README are enough.
- **A page is Markdown converted from the stored page**, not a second build, with the standard library only, so serving stays free of Sphinx.
- **The tools ask the reader rule and the language of the assistant's request**, as a page does, and take no language of their own.
- **Reading with no page gives the contents**, so the front page is read as `index`.
- **An anchor reads the whole page**, because links point at objects and equations as well as sections.
- **One reader of a page, `page_markup`, serves page extracts and the read tool.**

## Out of scope

- MCP resources and prompts: the guides reach an assistant through tools only.
- Running live examples or typesetting maths for an assistant: a live example arrives as its code (FS-008), maths as its source (FS-005).
- Reading a page as markup and finding its sections: FS-009 (`page_markup`). Search itself: FS-007. The reader rule: FS-006. The build for the request's language: FS-011. Addresses of pages: FS-001.
- The MCP server, its authentication and its tool registry: django-mcpz's.
- The demo project, which runs no MCP server: FS-013.

## Code

- `mvp_sphinx/mounted.py` (`DocumentationApp`: `mcp_server`, `__init__`, `page_markup`, `address`, `build_dir_for`)
- `mvp_sphinx/integrations/mcpz.py` (`SearchArgs`, `ReadArgs`, `GuideTools`: `GENERATED`, `names`, `build`, `search`, `read`, `locate`, `page_address`, `link`, `contents`)
- `mvp_sphinx/markdown.py` (`to_markdown`)
- `mvp_sphinx/docs_build.py` (`DocsBuild`: `CONTEXT_FILE`, `file`, `navigation`, `front_page_title`), `mvp_sphinx/search.py` (`DocsSearch.results`)
- `pyproject.toml` (`django-mcpz` in the `dev` dependency group)
- Tests: `tests/integrations/test_mcpz.py`, `tests/integrations/conftest.py` (`Assistant`, `server`, `assistant`), `tests/integrations/urls.py`, `tests/test_markdown.py`
- Docs: `README.md` ("Giving an AI assistant the guides", "Public surface": "The documentation app", "The assistant's tools" and "Markdown"), `GOALS.md` (G10)
