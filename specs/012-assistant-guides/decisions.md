# FS-012 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/013-assistant-guides/decisions.md (the whole file: D1 to D7; D4, the design review's changes, is in FS-009's decisions too, for its shared `page_markup` method)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/013-assistant-guides/spec.md (its Clarifications: the five questions and answers of the session of 2026-12-09)

Each section below keeps its own numbers, and every one of them belongs to old specification 013 (letting a project's AI assistant search and read its guides, written for issue #190), the one this spec was built from and named in each section's "From 013." line: a D-number is one of its decisions, an FR-number one of its requirements, and "User Story n" one of its stories, which are not this spec's US-numbers. A file named beside the text (`plan.md`, `tasks.md`, `spec.md`) belonged to that specification's own folder. An "Article" is an article of `CONSTITUTION.md`, and G10 the goal in `GOALS.md` this spec serves. `page_markup` is the reader of a page that page extracts and the read tool share, specified in FS-009. The text was written before and while the feature was built; what the code does now is in the last section of this file, "Where the code differs".

## Where a guide's tools go, and what they are called

From 013.

### Clarification, session 2026-12-09

- Q: Where does a developer say which MCP server gets a guide's tools? → A: On the documentation app,
  by passing the server when the app is created. django-mcpz has no server of its own: each project
  creates its server and may create several, so a setting that only switches the tools on could not
  say where they go. Integrated into FR-001 and User Story 1.

### D1 — Tools named after the namespace, not shared across guides

Each documentation app adds its own pair of tools, named from its namespace, rather than every guide
on a server sharing one search and one read tool. A pair per guide lets a developer give the
assistant some guides and not others without further configuration, keeps each guide's reader rule
and language with its own tools, and needs no registry of guides kept per server. The costs are that
renaming a namespace renames the tools, and that an assistant unsure which guide holds an answer may
search more than one. Neither is a problem at the number of guides a project mounts.

**ADR:** none — local to this feature's tool naming, nothing else in the package inherits it.

## django-mcpz stays optional

From 013.

### Clarification, session 2026-12-09

- Q: What does a developer who passes a server without django-mcpz installed get? → A: Nothing the
  package adds. They cannot have created a server without django-mcpz, and the documentation says
  the integration needs it. The package adds no check of its own. Integrated into FR-002 and
  recorded under Assumptions.

### D3 — No extra

django-mcpz is not declared as an extra. The integration lives in its own module, imported only by a
documentation app given a server, so a project without django-mcpz never imports it.

**ADR:** none — it follows the existing way the django-mvp packages carry optional integrations, so there is no new architectural choice to record.

## Who may use the tools, and in which language

From 013.

### Clarification, session 2026-12-09

- Q: Which language is a page read in? → A: The one Django has chosen for the assistant's request,
  with the same fallbacks as a page, because Article XII settles the language a documentation app
  serves. The tools take no language of their own. Integrated into FR-011.

### Clarification, session 2026-12-09

- Q: Who may use the tools? → A: Whoever the documentation app's reader rule admits for the
  assistant's request. django-mcpz authenticates the request and sets its user, so the rule is asked
  exactly as it is for a page. A reader it excludes gets an error that says the guide is not
  available to them, never the page. Integrated into FR-010 and User Story 2.

## What the read tool returns

From 013.

### Clarification, session 2026-12-09

- Q: What does reading a guide with no page given return? → A: The guide's table of contents, as a
  Markdown list of page titles and paths, so an assistant can see the guide's shape before choosing a
  page. Integrated into FR-007.

### D2 — Markdown converted from the stored page, not a second build

The read tool converts the page body the JSON build already holds. A Markdown builder would need a
second build shipped beside the first and knows nothing of the package's own directives. The doctree
is not kept in the build, and the page sources are raw MyST and reStructuredText. Converting the body
needs nothing beyond the standard library and keeps serving free of Sphinx (Article XII).

**ADR:** none — the read tool's own conversion. Article XII already settles that serving never needs Sphinx, and this follows it.

### D5 — The front page is read as `index`

Reading with no page returns the contents, so the front page needs a path of its own. Links to it
are written as `index`, and the read tool accepts `index` and `index/`.

**ADR:** none — local to the read tool's addressing.

### D6 — An anchor that is not a section reads the whole page

Links into a page often point at an API object or an equation rather than a section. The read tool
keeps the anchor in the path it gives, and reading it returns the whole page, so every link reads
back.

**ADR:** none — local to the read tool.

## Changes made while planning and reviewing

From 013.

### D4 — Design review changes

The design review asked for one class for the django-mcpz code, no module-level registry (other
guides are found from the mounts at call time), a shared `page_markup` method in place of the read
tool repeating `page_extract`, the converter as a foundational phase, and an output check over every
page that ignores code. All are adopted in `plan.md` and `tasks.md`.

It also asked to drop the new goal G10. It stays: the maintainer confirmed it with the rest of the feature on
2026-12-09. The approved spec is not edited for it.

**ADR:** none — changes to this feature's plan, recorded with the plan.

### D7 — Review corrections to this feature's own tests

The code review found three tests in `tests/integrations/test_mcpz.py` that did not hold the
behaviour the spec asks for:
- The link pattern in the every-page read-back test missed link text holding escaped brackets.
- One test asserted that a section anchor reads only the section, where the spec's edge case says
  the whole page.
- One test accepted a bare `#anchor` link.

All three were written in this feature and corrected to the spec. The read-back test and the
whole-page test fail on the code before the fix.

**ADR:** none — corrections to this feature's own tests.

## Where the code differs

Checked against the code at the source commit. Each point names the text above it corrects and what the code does instead.

### The django-mvp and django-mcpz versions

- **django-mvp is required at a later range** (research, "Planning notes answered": "this branch requires that release (`django-mvp>=0.48.0,<0.49`)"). `pyproject.toml` requires `django-mvp>=0.51.0,<0.53`. `MountedApp.description` is still what the tools' descriptions read.
- **django-mcpz is still in the development group only** (same section), as `django-mcpz>=1.2.0,<2` under `[dependency-groups]` `dev` in `pyproject.toml`, and the lock still resolves 1.2.0, the version the research was checked against.

### How the tools are registered

- **No input schema is passed by hand** (research, "How the pieces fit": `MCPServer.tool(description=..., input_schema=..., name=..., ...)`). `GuideTools.__init__` (`mvp_sphinx/integrations/mcpz.py`) calls `server.tool(name=..., description=..., read_only=True, idempotent=True, open_world=False)` and the schema comes from the argument types, `SearchArgs` (`query`) and `ReadArgs` (`page`, empty by default), as the same section says a `msgspec.Struct` does.
- **The descriptions are sentences round the app's description** (FR-004: "MUST hold the documentation app's description, or its name"). The search tool's reads "Search the guide: {about}" and the read tool's "Read a page of the guide, as Markdown: {about}", both translatable, with `about` the app's `description` or, without one, its `name`.

### How the read tool reads a page

- **The read tool reads through `page_markup`, and nothing of `page_extract`** (D4; research, "How the pieces fit": "`SectionFinder` already separates the title from the body. `LinkRewriter` already resolves links against a page's address"). `GuideTools.read` calls `DocumentationApp.page_markup(path, request)` (FS-009) with the anchor cut off, and converts its `markup` with `mvp_sphinx.markdown.to_markdown`, giving every address to `GuideTools.link`.
- **Live examples are not split out with `LiveExamples.parts`** (research, "How the pieces fit": "`LiveExamples.parts(body)` already splits live examples out of a body"). The build writes each live example as a `div.mvp-sphinx-example` holding one highlighted code block for each source (`mvp_sphinx/live_example.py`), and `to_markdown` converts those blocks with the rest of the page, so the example arrives as its code and no frame is written.
- **The reader rule is asked before anything is read** (research, "How the pieces fit": "`page_extract` already calls it first"). `GuideTools.build` asks `has_permission(request)` first and then checks that the build holds `globalcontext.json` (`DocsBuild.CONTEXT_FILE`), raising `ToolError` with "This guide is not available to you." or "This guide has not been built."; `page_markup` asks the rule again for a page.
- **Search with no usable search data is the not-built error** (research, "How the pieces fit": `results(query)` returns `None` "when the build has no usable search data"). `GuideTools.search` raises "This guide has not been built." when it gets `None`.

### Addresses and links

- **Links to the pages Sphinx makes for itself become full addresses** (FR-009 says only "page paths when they lead within the same guide, and full addresses otherwise"). `GuideTools.link` writes the full address for a page whose first path segment is one of `GuideTools.GENERATED` (`_modules`, `genindex`, `py-modindex`, `search`), which hold no section of the guide's own, as well as for a file the build serves, a page of another guide and anything outside the site.
- **Any host is read as the site's own** (FR-008: "with or without host"). `GuideTools.page_address` takes the path of an address with a scheme or a host and looks it up among the guides on the same server by prefix (`GuideTools.locate`, the longest prefix first), whatever host it names.
- **An address of a guide on another server is "no such page"** (User Story 2, scenario 8, names only a guide on the same server). `GuideTools.locate` finds only this guide and the guides whose `mcp_server` is the same server, so another server's guide is not named.
- **The contents are a nested list** (the clarification on reading with no page: "a Markdown list of page titles and paths"). `GuideTools.contents` writes the front page first as `[title](index)`, with `DocsBuild.front_page_title()` or the app's `name`, then every entry of `DocsBuild.navigation()`, each page indented under the one above it.

### Tests

- **The every-page check reads both demo guides, not one page of every element** (User Story 2's independent test: "Build the demo's guide, including its page of every element"). `tests/integrations/test_mcpz.py::TestEveryPageOfTheDemoGuides::test_every_page_is_plain_markdown_and_every_page_path_reads_back` reads every page of the demo's user guide and staff guide, leaving out the pages Sphinx makes for itself, and the demo's kitchen sink is now a group of pages, one for each kind of content (FS-013).
- **The check that a project without django-mcpz never imports it runs one script, not the whole suite** (SC-004). `TestWithoutDjangoMcpz::test_apps_without_a_server_work_and_never_import_it` blocks `django_mcpz` in a fresh interpreter, creates two documentation apps without a server and asserts no module of it was loaded.
