"""App configuration for django-mvp-sphinx."""

from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _


class MvpSphinxConfig(AppConfig):
    """What a project gets when it adds this package to INSTALLED_APPS.

    The label is set explicitly rather than left to Django's default, which is
    the last segment of the module path. Two installed apps whose paths end in
    the same word collide on that default, and the error names neither of them
    clearly.
    """

    name = "mvp_sphinx"
    label = "mvp_sphinx"
    verbose_name = _("Sphinx")
    tailwind_css = "tailwind/index.css"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self) -> None:
        """Register the package's checks."""
        from django.core import checks

        from mvp_sphinx.checks import check_sidebar_renderer

        checks.register(check_sidebar_renderer)
