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
