"""Draw pages through templates a test writes, as a project's own would be."""

from pathlib import Path

from django.conf import settings
from django.test import override_settings


def project_templates(folder: Path, files: dict[str, str]) -> override_settings:
    """Return a settings override that searches ``folder`` before every other.

    Args:
        folder: An empty directory the files are written below.
        files: Each template's name, such as ``mvp_sphinx/base.html``, and its
            source.

    Returns:
        A context manager and decorator that puts the folder first in the
        template search order, the way a project's own ``templates`` directory
        is.
    """
    for name, source in files.items():
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(source)
    templates = [
        {**settings.TEMPLATES[0], "DIRS": [folder, *settings.TEMPLATES[0]["DIRS"]]}
    ]
    return override_settings(TEMPLATES=templates)
