# FS-012 research

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/013-assistant-guides/research.md (the whole file: "Assumptions checked", "Planning notes answered", "How the pieces fit" and "What already exists")

Each section below keeps its own numbers, and every one of them belongs to old specification 013 (letting a project's AI assistant search and read its guides, written for issue #190), the one this spec was built from and named in each section's "From 013." line: an FR-number is one of its requirements, and "User Story n" one of its stories, which are not this spec's US-numbers. An "Article" is an article of `CONSTITUTION.md`. Issue numbers are this repository's; django-mvp/django-mvp#842 is the django-mvp issue that gave every mounted app a description. The planning notes the second section answers are in [planning-notes.md](planning-notes.md). The findings were checked against the code when the spec was written; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Assumptions checked

From 013.

Checked on 2026-12-09 against `main` and django-mcpz 1.2.0.

- **The existing search runs without Sphinx.** `DocsSearch(DocsBuild(<demo build>)).results("example")`
  returned 9 results, each with `title`, `path`, `anchor` and `passage`, with no Sphinx module
  imported. FR-005 can reuse it unchanged.
- **The docs build holds each page's body.** `DocsBuild.page()` returns the JSON build's page with
  `body`, `title` and `toc`. FR-006 converts `body`.
- **django-mcpz sets the request's user.** Both `bearer_tokens.auth.token_auth` and the OAuth
  authentication set `request.user` to the token's user, so a documentation app's `check` can be
  asked of the tool's request (FR-010).
- **django-mcpz accepts the tool names.** Tool names match `[A-Za-z0-9_.-]{1,128}`, and a duplicate
  name raises `ImproperlyConfigured` when it is registered (User Story 1, scenario 9).
- **Mounted apps have no description yet.** `MountedApp` on django-mvp's `main` has no
  `description`. Tracked in django-mvp/django-mvp#842, which this feature depends on.

## Planning notes answered

From 013.

- **Every mounted app should have a description.** Adopted. `MountedApp.description` shipped in
  django-mvp 0.48.0, and this branch requires that release (`django-mvp>=0.48.0,<0.49`). The tools'
  descriptions read it, and fall back to the app's `name`.
- **No installable extra. The integration lives in its own module, and the core never imports it
  unless asked.** Adopted. `mvp_sphinx/integrations/mcpz.py` is the only module that imports
  django-mcpz. `DocumentationApp.__init__` imports it inside the branch taken when `mcp_server` is
  set. django-mcpz is added to the development group only, for the tests.
- **The option belongs in the documentation app's declaration, not in settings.** Adopted:
  `mcp_server`, a class attribute or a keyword like every other option of the app.

## How the pieces fit

From 013.

- **Registration.** `DocumentationApp.__init__` already registers the app's site-search kind when it
  is created, so adding the tools in the same place follows the precedent. django-mcpz's
  `MCPServer.tool(description=..., input_schema=..., name=..., read_only=True, idempotent=True,
  open_world=False)` decorates a function `func(request, args)`. A `msgspec.Struct` input type gives
  the schema, and unknown arguments are refused by django-mcpz.
- **Errors.** Raising `django_mcpz.server.ToolError(message)` returns the message to the assistant
  as an in-band tool error. Any other exception is logged and reported as a generic failure, so
  every expected failure (refused reader, missing build, missing page) raises `ToolError`.
- **Return values.** A `str` becomes one text block. A dict becomes JSON text plus structured
  content. The read tool returns Markdown text. The search tool returns a dict holding the result
  list.
- **Who may read.** `MountedApp.has_permission(request)` is the one place the reader rule lives, and
  `page_extract` already calls it first.
- **Which build.** `DocumentationApp.build_dir_for(request)` already picks the build for Django's
  active language with its fallbacks. The MCP view goes through the project's middleware, so the
  request's language is set the same way as for a page.
- **Search.** `DocsSearch(build).results(query)` returns `title`, `path`, `anchor` and `passage`, or
  `None` when the build has no usable search data.
- **Pages, links and the table of contents.** `DocsBuild.page(path)` returns the body.
  `SectionFinder` already separates the title from the body. `LinkRewriter` already resolves links
  against a page's address. `DocsBuild.navigation()` holds the contents tree that the sidebar
  draws. `LiveExamples.parts(body)` already splits live examples out of a body.

## What already exists

From 013.

- HTML to Markdown conversion: **new code**, `mvp_sphinx/markdown.py`. No installed package
  converts HTML to Markdown, and Article VII asks a runtime dependency to justify itself. The
  standard library's `HTMLParser` is what `search.PageText`, `extracts.SectionFinder` and
  `extracts.LinkRewriter` already use.
- Search: **this repo**, `search.DocsSearch.results`.
- The reader rule: **an installed package**, `mvp.mounted.MountedApp.has_permission`.
- The build for the request's language: **this repo**, `DocumentationApp.build_dir_for`.
- A page's address and an address back to a page path: **this repo** and **Django**,
  `DocumentationApp.address` and `django.urls.reverse`.
- Title separated from the body: **this repo**, `extracts.SectionFinder`.
- The contents tree: **this repo**, `DocsBuild.navigation`.
- Live examples found in a body: **this repo**, `examples.LiveExamples.parts`.
- Tool registration, argument validation and in-band errors: **an installed package**, django-mcpz.
- The tool names from a namespace: **new code**, one function.
