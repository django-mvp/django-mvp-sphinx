# Planning notes

Every mounted app should have a description, not only documentation apps. That belongs to
`MountedApp` in django-mvp (django-mvp/django-mvp#842), and this feature uses it for the tools'
descriptions rather than adding one of its own.

Integrations follow the pattern used across the django-mvp packages: no installable extra. Anything
the package does not itself require lives in its own module, and the core never imports that module
unless the developer has asked for the integration. If a developer turns it on without django-mcpz
installed, the import error and the documentation are enough. No checks to hold their hand.

The option belongs in the documentation app's declaration, not in settings, so a developer chooses
it for each mounted guide.
