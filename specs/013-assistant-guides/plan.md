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
- Line-number cells (`td.linenos`, `span.linenos`) are dropped from code.
- Markdown-significant characters in text (`*`, `_`, `[`, `]`, `` ` ``, `|` in tables, and a
  leading `#`) are escaped outside code.
- Block content nested inside a list item, an admonition or a definition is indented to its parent,
  so code blocks, lists and tables nest correctly.
- A cell spanning several columns repeats empty cells after it, so the row keeps the table's width.
- Whitespace is collapsed outside `pre`, and runs of blank lines are reduced to one.

`link` is supplied by the caller, so the converter never decides what an address becomes.

### `mvp_sphinx/integrations/__init__.py` and `integrations/mcpz.py` (new)

One class, `GuideTools(app, server)` (Article X). It holds the documentation app and registers both
tools on the server when it is created.

- `GuideTools.names(namespace) -> tuple[str, str]`, a static method: `("search_guides", "read_guide")`
  for `docs`, and otherwise `search_<ns>_guides` and `read_<ns>_guide`, with `-` and `.` turned into
  `_`.
- Registration passes `read_only=True, idempotent=True, open_world=False`. The descriptions are
  `gettext_lazy` strings built from `app.description or app.name` and never forced with `str()`,
  because django-mcpz's response encoder handles lazy strings. Error messages are translatable as
  well.
- `SearchArgs(query: str)` and `ReadArgs(page: str = "")` are `msgspec.Struct`s.
- `build(request) -> DocsBuild` is the first step of both tools, before any branch. It raises
  `ToolError` when `has_permission` refuses ("This guide is not available to you."), and when the
  build has no `globalcontext.json` ("This guide has not been built.").
- **search**: returns `{"results": [{"title", "path", "passage"}]}`, where `path` is the page path
  with `#anchor` when there is one. `None` from the search raises "not built", and no match returns
  an empty list.
- **read**:
  1. Normalise the argument: strip scheme and host, and take the path. The host is never fetched.
  2. A leading `/` means a site address. If it starts with this app's front-page address, the rest
     is the page path. Otherwise the tool walks `MountedApp.mounts(request)`, longest prefix first,
     for another `DocumentationApp` whose `mcp_server` is this server, and raises `ToolError`
     naming that guide's read tool. Anything else raises "no such page". There is no
     module-level registry.
  3. An empty page returns the contents from `DocsBuild.navigation()` as a nested Markdown list of
     `[title](path)`.
  4. Otherwise the page comes from `DocumentationApp.page_markup(page_path, request)`, a new method
     that `page_extract` and the read tool share. It takes the address, splits off the anchor, adds
     the trailing slash, reads the page, cuts out the title with `SectionFinder` and rewrites links
     with `LinkRewriter`. It returns the title, the page address and the markup. `page_extract`
     keeps its styles wrapper and live-example handling on top. A missing page raises "no such
     page".
  5. The text returned is `# <title>` followed by `to_markdown(markup, link)`. Live examples need no
     step of their own, because their wrapper holds highlighted code blocks, which the converter
     already turns into fenced code.
  6. `link(href)`, applied to the addresses `LinkRewriter` has already made absolute paths:
     - inside this app, if `DocsBuild.file()` serves it (images, downloads, the stylesheet), it
       becomes the full address from `request.build_absolute_uri`
     - inside this app otherwise, it becomes the page path, keeping the anchor
     - anything else becomes the full address

### `DocumentationApp` (changed)

`page_markup(address, request)` is added as described above, and `page_extract` is rebuilt on it.

`mcp_server: Any = None`, documented with the other attributes. At the end of `__init__`:
`if self.mcp_server is not None: from mvp_sphinx.integrations.mcpz import GuideTools;
GuideTools(self, self.mcp_server)`.

`pyproject.toml`: deptry ignores `django_mcpz` (DEP004, an optional integration, development group only) and
`msgspec` (DEP003/DEP004, arrives with django-mcpz), each with its reason, as it already does for Sphinx.

### Documentation

- README, "Using it": a new section, "Giving an AI assistant the guides". It covers `mcp_server`,
  the tool names it produces, that django-mcpz must be installed, `description`, the reader rule and
  language behaviour, and an example with two guides.
- `GOALS.md` gains G10, "A project's AI assistant can search and read its guides" (Aspirational),
  which Sam confirmed when the feature was agreed. The approved spec is left as it is.
- CHANGELOG entry.

## Testing

- `tests/test_markdown.py`: converter unit tests per element and per rule above.
- **The output check covers every page of both demo builds** (SC-002): with fenced code removed,
  no HTML tag, no `{%`/`{{`, no MyST fence or `{directive}`/`{role}`, and no reStructuredText role
  is left. In the same pass, every link that is a page path is read back and returns its page
  (SC-003).
- `tests/integrations/test_mcpz.py`: tools are called through a real `MCPServer` view with the
  `django.test` client posting JSON-RPC `tools/list` and `tools/call`, using `public` auth and a
  test auth that sets a user. **Every test creates a server of its own**, because a namespace can be
  registered only once on each server. It uses the existing `guide_build` and `handbook_build`
  fixtures.
- An import-isolation test runs a subprocess with `django_mcpz` made unimportable, creates a
  `DocumentationApp` without a server and asserts that `django_mcpz` is not in `sys.modules`.
- Calling both tools leaves `sphinx` out of `sys.modules` (FR-013), in a subprocess.
- A missing build, and a directory with no `globalcontext.json`, return the "not built" tool error
  from both tools (FR-012).
