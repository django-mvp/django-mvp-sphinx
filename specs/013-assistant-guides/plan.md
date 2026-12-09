# Implementation Plan: Let a project's AI assistant search and read its guides

**Branch**: `013-assistant-guides` · **Spec**: [spec.md](spec.md) · **Research**: [research.md](research.md)

## Summary

A documentation app given `mcp_server` imports `mvp_sphinx.integrations.mcpz` and adds two
read-only tools to that server. The search tool wraps the existing search. The read tool converts
the stored page body to Markdown with a new standard-library converter, `mvp_sphinx.markdown`. Both
tools ask the app's reader rule and use the build for the request's language, as pages do.

## Technical context

Python 3.12+, Django 5.2+. django-mvp 0.48 for `MountedApp.description`. django-mcpz 1.2 is in the
development group only. No new runtime dependency. Sphinx is never imported when serving (Article
XII).

## Constitution check

- **II Simplicity, VII Dependencies:** one converter in the standard library and no new runtime
  dependency. Pass.
- **X Cohesion:** the django-mcpz code is in one module. The converter knows nothing of MCP and
  stands alone. Pass.
- **XII Scope:** pages come from the build on disk, and the build follows Django's language. Pass.
- **VI Documentation:** the README gains a section in "Using it". Pass.

## Design

### `mvp_sphinx/markdown.py` (new)

`to_markdown(body: str, link: Callable[[str], str]) -> str`. It is an `HTMLParser` walker over a
page body that Sphinx and sphinx-daisyui wrote, and it emits CommonMark with GitHub tables.

- Headings `h1`–`h6` become `#` lines. Permalink anchors (`a.headerlink`) are dropped.
- Paragraphs, `em`/`strong`/`code` and line breaks map to their Markdown forms.
- Lists can be nested and ordered or unordered.
- `pre` becomes a fenced block. Its language comes from the `highlight-<lang>` class on the wrapper,
  and its highlighting spans are flattened to their text.
- An admonition (`div.admonition`) becomes a blockquote whose first line is the admonition's title
  in bold.
- A table becomes a pipe table from its first row or `thead`. Pipes in cells are escaped.
- `img` becomes `![alt](link(src))`, and `a[href]` becomes `[text](link(href))`.
- Definition lists become a bold term with the definition indented below it.
- `script`, `style` and template remnants are dropped, and any unknown tag yields its text.
- Whitespace is collapsed outside `pre`, and runs of blank lines are reduced to one.

`link` is supplied by the caller, so the converter never decides what an address becomes.

### `mvp_sphinx/integrations/__init__.py` and `integrations/mcpz.py` (new)

- `tool_names(namespace) -> tuple[str, str]`: `("search_guides", "read_guide")` for `docs`, and
  otherwise `search_<ns>_guides` and `read_<ns>_guide`, with `-` and `.` turned into `_`.
- `add_guide_tools(app, server)`: registers both tools with
  `read_only=True, idempotent=True, open_world=False`. The descriptions are built from
  `str(app.description or app.name)` and say what each tool takes. It records
  `server → {front-page address prefix: read tool name}` in a module-level
  `WeakKeyDictionary`, so the read tool can name another guide's tool. The prefix is resolved
  lazily, at call time, because `reverse` is unavailable while the URLconf is still being
  imported.
- `SearchArgs(query: str)` and `ReadArgs(page: str = "")` are `msgspec.Struct`s.
- `guide(app, request) -> DocsBuild`: raises `ToolError` when `has_permission` refuses ("This guide
  is not available to you.") or the build directory is missing or can't be read ("This guide has
  not been built.").
- **search**: returns `{"results": [{"title", "path", "passage"}]}`, where `path` is the page path
  with `#anchor` when there is one. `None` from the search (no usable search data) raises "not
  built", and no match returns an empty list.
- **read**:
  1. Normalise the argument: strip scheme and host, and take the path.
  2. A leading `/` means a site address. If it starts with this app's front-page address, the rest
     is the page path. If it starts with another guide's prefix on the same server, raise
     `ToolError` naming that guide's read tool. Otherwise raise "no such page".
  3. Drop the anchor and add the trailing slash.
  4. With an empty page, return the contents from `DocsBuild.navigation()` as a nested Markdown list
     of `[title](path)`.
  5. Otherwise read the page. A missing page raises "no such page". The returned text is `# <title>`
     followed by the converted body, without the title heading (`SectionFinder`).
  6. Replace live examples (`LiveExamples.parts`) with their source as fenced blocks.
  7. `link(href)`: resolve against the page's address. Inside this app, it becomes the page path,
     keeping the anchor. Anywhere else, including images served by the app, it becomes
     `request.build_absolute_uri(...)`.

### `DocumentationApp` (changed)

`mcp_server: Any = None`, documented with the other attributes. At the end of `__init__`:
`if self.mcp_server is not None: from mvp_sphinx.integrations.mcpz import add_guide_tools;
add_guide_tools(self, self.mcp_server)`.

### Documentation

- README, "Using it": a new section, "Giving an AI assistant the guides". It covers `mcp_server`,
  the tool names it produces, that django-mcpz must be installed, `description`, the reader rule and
  language behaviour, and an example with two guides.
- `GOALS.md` gains G10, "A project's AI assistant can search and read its guides" (Aspirational).
  The spec's `Serves` line gains G10.
- CHANGELOG entry.

## Testing

- `tests/test_markdown.py`: converter unit tests per element, plus the kitchen-sink page from the
  demo build with no `<`, no `{%`, no `:::`/`{directive}` and no ``` `role` ``` syntax left.
- `tests/integrations/test_mcpz.py`: tools called through a real `MCPServer` view with the
  `django.test` client posting JSON-RPC `tools/list` and `tools/call`, using `public` auth and a
  test auth that sets a user. Uses the existing `guide_build` and `handbook_build` fixtures.
- An import-isolation test runs a subprocess with `django_mcpz` made unimportable, creates a
  `DocumentationApp` without a server and asserts that `django_mcpz` is not in `sys.modules`.
