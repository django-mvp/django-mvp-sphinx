# Decisions: Let a project's AI assistant search and read its guides

## D1 — Tools named after the namespace, not shared across guides

Each documentation app adds its own pair of tools, named from its namespace, rather than every guide
on a server sharing one search and one read tool. A pair per guide lets a developer give the
assistant some guides and not others without further configuration, keeps each guide's reader rule
and language with its own tools, and needs no registry of guides kept per server. The costs are that
renaming a namespace renames the tools, and that an assistant unsure which guide holds an answer may
search more than one. Neither is a problem at the number of guides a project mounts.

**ADR:** none — local to this feature's tool naming, nothing else in the package inherits it.

## D2 — Markdown converted from the stored page, not a second build

The read tool converts the page body the JSON build already holds. A Markdown builder would need a
second build shipped beside the first and knows nothing of the package's own directives. The doctree
is not kept in the build, and the page sources are raw MyST and reStructuredText. Converting the body
needs nothing beyond the standard library and keeps serving free of Sphinx (Article XII).

**ADR:** none — the read tool's own conversion. Article XII already settles that serving never needs Sphinx, and this follows it.

## D3 — No extra

django-mcpz is not declared as an extra. The integration lives in its own module, imported only by a
documentation app given a server, so a project without django-mcpz never imports it.

**ADR:** none — it follows the existing way the django-mvp packages carry optional integrations, so there is no new architectural choice to record.

## D4 — Design review changes

The design review asked for one class for the django-mcpz code, no module-level registry (other
guides are found from the mounts at call time), a shared `page_markup` method in place of the read
tool repeating `page_extract`, the converter as a foundational phase, and an output check over every
page that ignores code. All are adopted in `plan.md` and `tasks.md`.

It also asked to drop the new goal G10. It stays: Sam confirmed it with the rest of the feature on
2026-12-09. The approved spec is not edited for it.

**ADR:** none — changes to this feature's plan, recorded with the plan.

## D5 — The front page is read as `index`

Reading with no page returns the contents, so the front page needs a path of its own. Links to it
are written as `index`, and the read tool accepts `index` and `index/`.

**ADR:** none — local to the read tool's addressing.

## D6 — An anchor that is not a section reads the whole page

Links into a page often point at an API object or an equation rather than a section. The read tool
keeps the anchor in the path it gives, and reading it returns the whole page, so every link reads
back.

**ADR:** none — local to the read tool.

## D7 — Review corrections to this feature's own tests

The code review found three tests in `tests/integrations/test_mcpz.py` that did not hold the
behaviour the spec asks for:
- The link pattern in the every-page read-back test missed link text holding escaped brackets.
- One test asserted that a section anchor reads only the section, where the spec's edge case says
  the whole page.
- One test accepted a bare `#anchor` link.

All three were written in this feature and corrected to the spec. The read-back test and the
whole-page test fail on the code before the fix.

**ADR:** none — corrections to this feature's own tests.
