# FS-012 planning notes

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/013-assistant-guides/planning-notes.md (the whole file: its three notes, on the description, on optional integrations and on where the option lives)

The maintainer's words are kept exactly as he wrote them. Each section opens with the old specification it came from: 013, letting a project's AI assistant search and read its guides, written for issue #190. The research for the build answers each note under "Planning notes answered" in [research.md](research.md).

## Every mounted app has a description

From 013.

Every mounted app should have a description, not only documentation apps. That belongs to
`MountedApp` in django-mvp (django-mvp/django-mvp#842), and this feature uses it for the tools'
descriptions rather than adding one of its own.

## No installable extra

From 013.

Integrations follow the pattern used across the django-mvp packages: no installable extra. Anything
the package does not itself require lives in its own module, and the core never imports that module
unless the developer has asked for the integration. If a developer turns it on without django-mcpz
installed, the import error and the documentation are enough. No checks to hold their hand.

## The option belongs to the documentation app

From 013.

The option belongs in the documentation app's declaration, not in settings, so a developer chooses
it for each mounted guide.
