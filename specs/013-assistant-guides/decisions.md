# Decisions: Let a project's AI assistant search and read its guides

## Tools named after the namespace, not shared across guides

Each documentation app adds its own pair of tools, named from its namespace, rather than every guide
on a server sharing one search and one read tool. A pair per guide lets a developer give the
assistant some guides and not others without further configuration, keeps each guide's reader rule
and language with its own tools, and needs no registry of guides kept per server. The costs are that
renaming a namespace renames the tools, and that an assistant unsure which guide holds an answer may
search more than one. Neither is a problem at the number of guides a project mounts.

## Markdown converted from the stored page, not a second build

The read tool converts the page body the JSON build already holds. A Markdown builder would need a
second build shipped beside the first and knows nothing of the package's own directives. The doctree
is not kept in the build, and the page sources are raw MyST and reStructuredText. Converting the body
needs nothing beyond the standard library and keeps serving free of Sphinx (Article XII).

## No extra

django-mcpz is not declared as an extra. The integration lives in its own module, imported only by a
documentation app given a server, so a project without django-mcpz never imports it.

## Design review changes

The design review asked for one class for the django-mcpz code, no module-level registry (other
guides are found from the mounts at call time), a shared `page_markup` method in place of the read
tool repeating `page_extract`, the converter as a foundational phase, and an output check over every
page that ignores code. All are adopted in `plan.md` and `tasks.md`.

It also asked to drop the new goal G10. It stays: Sam confirmed it with the rest of the feature on
2026-12-09. The approved spec is not edited for it.
