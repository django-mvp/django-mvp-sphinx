"""The Tailwind file a project imports lists every class the package writes."""

import re
import shutil
import subprocess
from os.path import relpath
from pathlib import Path

import pytest
from bs4 import BeautifulSoup
from django.apps import apps
from django_cotton.utils import render_component
from mvp.management.commands.mvp_tailwind import app_stylesheets, write_apps_file

import mvp_sphinx

# The versions django-mvp builds its own stylesheet with.
TAILWIND_VERSION = "4.3.2"
DAISYUI_VERSION = "5.7.0"
TEMPLATES = Path(mvp_sphinx.__file__).parent / "templates"
TEMPLATE_CLASS = re.compile(r"""\bclass=(["'])(.*?)\1""", re.DOTALL)
TEMPLATE_CODE = re.compile(r"\{%.*?%\}|\{\{.*?\}\}|\{#.*?#\}", re.DOTALL)
CLASS_SELECTOR = re.compile(r"\.((?:\\.|[^\s\\.,:{}>+~\[\]()])+)")
ESCAPE = re.compile(r"\\([0-9a-fA-F]{1,6}) ?|\\(.)", re.DOTALL)
# Styled by a stylesheet of their own, not by Tailwind: the package's under
# static/, sphinx-daisyui's page-body stylesheet, django-mvp's own, and the
# Bootstrap Icons font that django-mvp's icon component draws with.
OWN_STYLESHEETS = re.compile(r"(mvp-sphinx|daisy-sphinx|mvpl?)-.*|bi|bi-.*")
# Written on markup so a variant of another element can refer to it. Tailwind
# makes no rule for them.
MARKERS = re.compile(r"(peer|group)(/\S+)?")


def template_classes():
    """Return every class a template writes outside a tag or a variable."""
    return {
        name
        for path in TEMPLATES.rglob("*.html")
        for match in TEMPLATE_CLASS.finditer(
            TEMPLATE_CODE.sub(" ", path.read_text(encoding="utf-8"))
        )
        for name in match.group(2).split()
    }


def selector_names(stylesheet):
    """Return the class names a stylesheet has a rule for."""
    return {
        ESCAPE.sub(unescaped, escaped) for escaped in CLASS_SELECTOR.findall(stylesheet)
    }


def unescaped(match):
    """Return the character a CSS escape stands for."""
    hexadecimal = match.group(1)
    return chr(int(hexadecimal, 16)) if hexadecimal else match.group(2)


def drawn_classes(markup):
    """Return the classes on the parts of a page the package draws.

    The page body is Sphinx's markup, styled by sphinx-daisyui's stylesheet, so
    only the live examples inside it count, and not the highlighted source they
    show. The shell around the page is django-mvp's.
    """
    soup = BeautifulSoup(markup, "html.parser")
    for article in soup.select("article.daisy-sphinx-content"):
        for child in article.find_all(recursive=False):
            if "mvp-sphinx-example" not in (child.get("class") or []):
                child.decompose()
    for code in soup.select(".mvp-sphinx-example-code"):
        code.clear()
    # A page title keeps Sphinx's markup, such as inline code, wherever the
    # package shows it: in the menu and the links to the pages either side.
    for markup in soup.select(".docutils"):
        for tag in [markup, *markup.find_all(class_=True)]:
            del tag["class"]
    regions = [
        *soup.select(".mvp-sphinx-page"),
        *soup.select("li.mvp-sphinx-entry"),
        *soup.select("[data-mvp-sphinx-search]"),
        *soup.select("dialog#mvp-sphinx-search"),
        *(form.parent for form in soup.select("form:has(#mvp-sphinx-search-query)")),
    ]
    return {
        name
        for region in regions
        for tag in [region, *region.find_all(class_=True)]
        for name in tag.get("class") or []
    }


@pytest.fixture(scope="session")
def tailwind(tmp_path_factory):
    """Install Tailwind and daisyUI into a directory, and return a build there."""
    npm = shutil.which("npm")
    if npm is None:
        pytest.skip("Node is not installed, and the Tailwind build runs on it")
    root = tmp_path_factory.mktemp("tailwind")
    install = [
        npm,
        "install",
        "--silent",
        "--no-audit",
        "--no-fund",
        f"tailwindcss@{TAILWIND_VERSION}",
        f"@tailwindcss/cli@{TAILWIND_VERSION}",
        f"daisyui@{DAISYUI_VERSION}",
    ]
    subprocess.run(install, cwd=root, check=True, capture_output=True)  # noqa: S603

    def build(name, imports):
        """Build an entry stylesheet that imports these files, and return its classes."""
        entry = root / name / "entry.css"
        entry.parent.mkdir()
        lines = ['@import "tailwindcss" source(none);', '@plugin "daisyui";']
        lines += [
            f'@import "./{relpath(path, entry.parent)}";' for path in imports(entry)
        ]
        entry.write_text("\n".join(lines) + "\n", encoding="utf-8")
        cli = root / "node_modules" / ".bin" / "tailwindcss"
        built = subprocess.run(  # noqa: S603
            [cli, "-i", entry, "-o", entry.parent / "out.css"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        assert built.returncode == 0, built.stderr
        return selector_names((entry.parent / "out.css").read_text(encoding="utf-8"))

    return build


@pytest.fixture(scope="session")
def produced(tailwind):
    """Return the classes the file the app names produces on its own."""
    config = apps.get_app_config("mvp_sphinx")
    return tailwind("package", lambda entry: [Path(config.path) / config.tailwind_css])


@pytest.fixture(scope="session")
def produced_by_project(tailwind):
    """Return the classes a project's build produces.

    django-mvp's mvp_tailwind writes it: every installed app's file, this one
    and django-mvp's among them, which draws the shell and the components this
    package's templates call.
    """
    return tailwind(
        "project", lambda entry: [write_apps_file(entry, app_stylesheets())]
    )


def unbuilt(written, produced):
    """Return the classes written that the build makes no rule for."""
    return {
        name
        for name in written
        if name not in produced
        and not OWN_STYLESHEETS.fullmatch(name)
        and not MARKERS.fullmatch(name)
    }


class TestTailwindSource:
    def test_the_app_names_the_file(self) -> None:
        config = apps.get_app_config("mvp_sphinx")

        assert (Path(config.path) / config.tailwind_css).is_file()

    def test_every_class_in_the_templates_gets_a_rule(self, produced) -> None:
        written = template_classes()

        assert "btn-ghost" in written
        missing = unbuilt(written, produced)
        assert not missing, (
            f"The templates write classes with no rule: {sorted(missing)}"
        )

    @pytest.mark.parametrize(
        ("app", "addresses"),
        [
            ("docs_app", ["/docs/", "/docs/page/", "/docs/section/nested/page/"]),
            ("contents_app", ["/docs/", "/docs/markup/", "/docs/chain/two/"]),
            ("menu_settings_app", ["/docs/", "/docs/heading/one/", "/docs/quiet/two/"]),
            ("examples_app", ["/docs/single/", "/docs/several/", "/docs/missing/"]),
            ("search_app", ["/docs/search/?q=lantern", "/docs/search/?q=zzzz"]),
        ],
    )
    def test_every_class_on_a_drawn_page_gets_a_rule(
        self, client, db, request, produced_by_project, app, addresses
    ) -> None:
        request.getfixturevalue(app)
        written = set()
        for address in addresses:
            response = client.get(address)
            assert response.status_code == 200, address
            written |= drawn_classes(response.content.decode())

        assert written
        missing = unbuilt(written, produced_by_project)
        assert not missing, f"A drawn page has classes with no rule: {sorted(missing)}"

    @pytest.mark.parametrize("component", ["search-toggle", "search-icon"])
    def test_every_class_on_a_search_toggle_gets_a_rule(
        self, rf, produced_by_project, component
    ) -> None:
        markup = render_component(
            rf.get("/"), f"mvp_sphinx.{component}", action="/docs/search/"
        )

        missing = unbuilt(drawn_classes(f"<div>{markup}</div>"), produced_by_project)
        assert not missing, (
            f"The {component} has classes with no rule: {sorted(missing)}"
        )
