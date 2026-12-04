"""App configuration for the component documentation pages."""

from django.apps import AppConfig


class ComponentsConfig(AppConfig):
    """Component documentation pages."""

    name = "mvp_sphinx.components"
    label = "mvp_sphinx_components"
    verbose_name = "Component documentation"
