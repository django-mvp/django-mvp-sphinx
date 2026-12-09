# Tasks: Let a project's AI assistant search and read its guides

**Input**: [plan.md](plan.md) · [spec.md](spec.md)

Tests come first in every task. Each group leaves the tree green.

## Phase 1: Foundational, the Markdown converter

Both stories return the converter's output, so it is built before either.

### Group 1

- [ ] T001 Tests for `to_markdown` per element and rule in plan.md: headings and permalink removal, paragraphs and inline markup, escaping of Markdown-significant characters, nested lists, code blocks with language and line numbers dropped, admonitions, block content nested in list items, admonitions and definitions, tables with a cell spanning columns, images, links through the `link` callback, definition lists, and dropped `script`/`style`, in `tests/test_markdown.py`
- [ ] T002 Implement `mvp_sphinx/markdown.py` `to_markdown(body, link)` to pass T001
- [ ] T003 Test over every page of both demo builds that the converted page, with fenced code removed, holds no HTML tag, template syntax, MyST directive or role, or reStructuredText role, in `tests/test_markdown.py`, and fix the converter for whatever it finds

## Phase 2: User Story 1 - A developer gives their project's assistant its guides (Priority: P1)

### Group 1

- [ ] T004 [US1] Tests for `DocumentationApp.page_markup`: whole page without title, a section by anchor, trailing slash added, links rewritten, missing page returns `None`; and `page_extract`'s existing tests stay green on it, in `tests/test_mounted.py`
- [ ] T005 [US1] Implement `DocumentationApp.page_markup` and rebuild `page_extract` on it
- [ ] T006 [US1] Tests for `GuideTools.names` and, through a real `MCPServer` `tools/list` with a new server per test: an app given a server lists both tools; two guides on one server each list their pair; an app without a server lists none; the description holds the app's description and falls back to its name; tools are annotated read-only; a duplicate namespace on one server raises `ImproperlyConfigured`, in `tests/integrations/test_mcpz.py`
- [ ] T007 [US1] Implement `mvp_sphinx/integrations/__init__.py`, `integrations/mcpz.py` `GuideTools` (names, registration, argument structs, `build`, search, and read by page path through `page_markup` and `to_markdown`), `DocumentationApp.mcp_server` with the import inside `__init__`, and the deptry ignores, to pass T006
- [ ] T008 [US1] Import-isolation test in a subprocess: with `django_mcpz` unimportable, creating documentation apps without a server works and leaves `django_mcpz` out of `sys.modules`, in `tests/integrations/test_mcpz.py`
- [ ] T009 [US1] Documentation: the README section "Giving an AI assistant the guides", the `mcp_server` attribute and `page_markup` in `DocumentationApp`'s docstrings, G10 in `GOALS.md`, and the CHANGELOG entry

## Phase 3: User Story 2 - A user's assistant answers from the guide (Priority: P1)

### Group 1

- [ ] T010 [US2] Tests for search through `tools/call`: matches return title, path with anchor, and passage; no match returns an empty list; a missing build and a directory without `globalcontext.json` return the "not built" tool error, in `tests/integrations/test_mcpz.py`
- [ ] T011 [US2] Tests for read through `tools/call`: site address with and without host and anchor; an unknown page; another guide's address naming its read tool; no page returns the contents; links within the guide become page paths; images and downloads become full addresses; links elsewhere become full addresses; a live example arrives as its code; a rebuild is read without restart; a missing build returns the "not built" error; and over every page of both demo builds, every page-path link reads back to its page, in `tests/integrations/test_mcpz.py`
- [ ] T012 [US2] Tests that a reader rule refusing the request's user gets the tool error and no content from search, read, read with no page, and read of another guide's address; that a guide with one build per language answers from the request's language; and that calling both tools leaves `sphinx` out of `sys.modules`, in `tests/integrations/test_mcpz.py`
- [ ] T013 [US2] Implement the remaining read and search behaviour in `mvp_sphinx/integrations/mcpz.py` to pass T010–T012

## Phase 4: Review fixes

- [ ] T014 [US2] Links in a returned page to anything the read tool cannot read (Sphinx's generated pages: `_modules/`, `genindex`, `py-modindex`, `search`) become full addresses; the every-page read-back test's link pattern handles escaped brackets in link text and fails on the code before the fix
- [ ] T015 [US1] The README example defines everything it uses (`settings.BASE_DIR`, as the README's other examples do) and drops the unused import, and is run against the branch
- [ ] T016 [US2] Reading a path with a section anchor returns the whole page, as the spec's edge case says; the test asserting the section-only result is corrected
- [ ] T017 [US1] The converter's methods carry Args/Returns docstrings per the documentation standard, and `_is_dropped`, `_is_block` and `_raw_text` move onto the node class
- [ ] T018 [US2] The test accepting `(#details)` as a same-page link asserts the rewritten page path instead
