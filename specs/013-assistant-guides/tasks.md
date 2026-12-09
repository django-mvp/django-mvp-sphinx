# Tasks: Let a project's AI assistant search and read its guides

**Input**: [plan.md](plan.md) · [spec.md](spec.md)

Tests come first in every task. Each group leaves the tree green.

## Phase 1: User Story 2 - A user's assistant answers from the guide (Priority: P1), the converter

The converter is built first, because the read tool that User Story 1 registers returns its output.

### Group 1

- [ ] T001 [US2] Tests for `to_markdown` covering headings and permalink removal, paragraphs and inline markup, nested lists, code blocks with language, admonitions, tables, images, links through the `link` callback, definition lists, and dropped `script`/`style` in `tests/test_markdown.py`
- [ ] T002 [US2] Implement `mvp_sphinx/markdown.py` `to_markdown(body, link)` to pass T001
- [ ] T003 [US2] Test that the demo's kitchen-sink page, converted, holds no HTML tag, MyST directive, reStructuredText role or template syntax, in `tests/test_markdown.py`, and fix the converter for whatever it finds

## Phase 2: User Story 1 - A developer gives their project's assistant its guides (Priority: P1)

### Group 1

- [ ] T004 [US1] Tests for `tool_names`: default namespace, a named namespace, hyphen and full stop, in `tests/integrations/test_mcpz.py`
- [ ] T005 [US1] Tests through a real `MCPServer` `tools/list`: a documentation app given a server lists both tools; two guides on one server each list their pair; a guide without a server lists none; the description holds the app's description and falls back to its name; tools are annotated read-only; a duplicate namespace on one server raises `ImproperlyConfigured`, in `tests/integrations/test_mcpz.py`
- [ ] T006 [US1] Implement `mvp_sphinx/integrations/__init__.py`, `integrations/mcpz.py` (`tool_names`, `add_guide_tools`, the argument structs, the search tool and a read tool that reads a page path through `to_markdown`), and `DocumentationApp.mcp_server` with the import inside `__init__`, to pass T004–T005
- [ ] T007 [US1] Import-isolation test: with `django_mcpz` unimportable, creating documentation apps without a server works and leaves `django_mcpz` out of `sys.modules`, in `tests/integrations/test_mcpz.py`
- [ ] T008 [US1] Documentation: the README section "Giving an AI assistant the guides", the `mcp_server` attribute in `DocumentationApp`'s docstring, G10 in `GOALS.md` and the spec's `Serves` line, and the CHANGELOG entry

## Phase 3: User Story 2 - A user's assistant answers from the guide (Priority: P1), the tools

### Group 2

- [ ] T009 [US2] Tests for search through `tools/call`: matches return title, path with anchor, and passage; no match returns an empty list; a missing build returns a tool error, in `tests/integrations/test_mcpz.py`
- [ ] T010 [US2] Tests for read through `tools/call`: page path with and without trailing slash; site address with and without host and anchor; an unknown page; another guide's address naming its read tool; no page returns the contents; links within the guide become page paths that read back to their page; links elsewhere and images become full addresses; a live example arrives as its source code; a rebuild is read without restart, in `tests/integrations/test_mcpz.py`
- [ ] T011 [US2] Tests that a reader rule refusing the request's user gets a tool error and no content from both tools, and that a guide with one build per language answers from the request's language, in `tests/integrations/test_mcpz.py`
- [ ] T012 [US2] Implement the remaining read and search behaviour in `mvp_sphinx/integrations/mcpz.py` to pass T009–T011
