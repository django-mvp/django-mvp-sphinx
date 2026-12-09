# Research: Let a project's AI assistant search and read its guides

## Assumptions checked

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
