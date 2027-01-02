# django-mvp-sphinx

[![Tests](https://github.com/django-mvp/django-mvp-sphinx/actions/workflows/tests.yml/badge.svg)](https://github.com/django-mvp/django-mvp-sphinx/actions/workflows/tests.yml)
[![Build](https://github.com/django-mvp/django-mvp-sphinx/actions/workflows/build.yml/badge.svg)](https://github.com/django-mvp/django-mvp-sphinx/actions/workflows/build.yml)
[![Publish](https://github.com/django-mvp/django-mvp-sphinx/actions/workflows/publish.yml/badge.svg)](https://github.com/django-mvp/django-mvp-sphinx/actions/workflows/publish.yml)
[![Coverage](https://codecov.io/gh/django-mvp/django-mvp-sphinx/branch/main/graph/badge.svg)](https://codecov.io/gh/django-mvp/django-mvp-sphinx)
[![PyPI](https://img.shields.io/pypi/v/django-mvp-sphinx)](https://pypi.org/project/django-mvp-sphinx/)
[![Development status](https://img.shields.io/pypi/status/django-mvp-sphinx)](https://pypi.org/project/django-mvp-sphinx/)
[![Python](https://img.shields.io/pypi/pyversions/django-mvp-sphinx)](https://pypi.org/project/django-mvp-sphinx/)
[![Django](https://img.shields.io/pypi/djversions/django-mvp-sphinx)](https://pypi.org/project/django-mvp-sphinx/)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Licence](https://img.shields.io/github/license/django-mvp/django-mvp-sphinx)](https://github.com/django-mvp/django-mvp-sphinx/blob/main/LICENSE)

Serve a project's Sphinx documentation inside its django-mvp application shell.

## Scope & philosophy

django-mvp-sphinx serves a project's Sphinx documentation as pages of the
project itself. The docs render through the project's own templates and theme,
inside its application shell, and their table of contents becomes the app
sidebar. Reading the user guide doesn't mean leaving the application.

It is written first for the people using the application: user guides, how-tos
and reference for the site itself. Developer documentation should work too, but
where the two pull in different directions, the user guide wins.

It serves a Sphinx JSON build (`sphinx-build -b json`). Serving never needs
Sphinx installed and never starts a build: the build is a file the project
produces before a request arrives, however it already does that. The package
adds a management command that runs the build when you ask for it. It does not
host documentation for several projects, keep old versions, or run the
translation workflow.

When two designs conflict, the one that makes the docs look like the rest of
the site beats the one that copies a Sphinx theme.

## Requirements

- Python 3.12 or later.
- Django 5.2, 6.0 or 6.1.
- [django-mvp](https://github.com/django-mvp/django-mvp) 0.51.0 or later, below 0.56,
  and [django-flex-menus](https://github.com/django-mvp/django-flex-menus) 0.4.5 or
  later, below 0.5.

## Quickstart

Five steps take a project from install to a documentation page in its own
application shell, with the contents in the sidebar and a menu entry that leads
to it. You write no template.

### Before you start

You need a Django project on [django-mvp](https://github.com/django-mvp/django-mvp)
whose application shell already works. This package renders inside django-mvp's
layout and reads its colours from the theme django-mvp supplies, so it does
nothing useful on its own.

django-mvp has to be at the version under "Requirements". This
package's templates use its `mvp.` component names and its page side panel.

You also need a Sphinx source directory for your user guide. The examples call
it `docs/`. If you don't have one yet, Sphinx's own
[`sphinx-quickstart`](https://www.sphinx-doc.org/en/master/usage/quickstart.html)
creates it.

The examples use `yourproject` and `yourapp` for your project's package and one
of its apps. Change those names and the paths to match your own.

### 1. Install

```bash
pip install django-mvp-sphinx
```

Then add it to `INSTALLED_APPS`, after `mvp`:

```python
INSTALLED_APPS = [
    # ...
    "mvp",
    "mvp_sphinx",
]
```

and name its renderer as the sidebar's, in place of django-mvp's:

```python
FLEX_MENUS = {
    "renderers": {
        # ...
        "sidebar": "mvp_sphinx.renderers.SidebarRenderer",
    },
}
```

It draws every menu exactly as django-mvp's does, and draws the contents' entries
with the toggles that open them. The project won't start with another sidebar
renderer, unless it is a subclass of this one.

The package's templates use Tailwind and daisyUI classes, so your project's
Tailwind build has to produce them. The package ships
`mvp_sphinx/tailwind/index.css`, a Tailwind source file that scans the installed
package for every class it writes, and `MvpSphinxConfig.tailwind_css` names it.
A project built with django-mvp's `mvp_tailwind` command picks it up from
`INSTALLED_APPS` on its next build, with nothing to configure:

```bash
python manage.py mvp_tailwind build
```

A project with a Tailwind build of its own imports the file from its entry
stylesheet instead, with the path from that stylesheet to the installed package:

```css
@import "../.venv/lib/python3.13/site-packages/mvp_sphinx/tailwind/index.css";
```

The file lists classes and defines no rules of its own, and it carries no daisyUI
or theme: your build supplies both. The package's own stylesheets, such as
`mvp_sphinx/page.css`, are linked by its templates and are not part of it.

### 2. Set up Sphinx

Add the package's extension and the theme to your Sphinx project's `docs/conf.py`:

```python
extensions = ["mvp_sphinx.navigation"]
html_theme = "daisyui"
```

If `conf.py` already lists extensions, add this one to the list.

The extension writes the contents the sidebar shows. Without it the sidebar holds
only the front page's entry, and every page is still served.

The `daisyui` theme comes from [sphinx-daisyui](https://pypi.org/project/sphinx-daisyui/),
which this package installs. It draws the page body, and its stylesheet is what
styles the pages (see "How pages look and the page template"). A project whose
`conf.py` names another theme still builds and is served, but its pages come
without that styling.

### 3. Build the docs

```bash
sphinx-build -b json docs docs/_build/json
```

The site that serves the pages reads the files the build left behind, never
imports Sphinx and never starts a build.

The output folder is yours to choose. A build made by a CI step, or one kept
outside your project, works the same way once step 4 points at it. Until a build
exists, every address under the prefix answers 404 and the rest of your site is
unaffected.

Once the docs are mounted, `python manage.py build_docs` can run this build for
you. See
[Building with a management command](https://github.com/django-mvp/django-mvp-sphinx#building-with-a-management-command).

### 4. Mount the docs

Create the app once, in a module of its own, and give it the build's folder as
`build_dir`:

```python
# yourproject/mounted.py
from django.conf import settings
from mvp_sphinx.mounted import DocumentationApp

docs = DocumentationApp(build_dir=settings.BASE_DIR / "docs" / "_build" / "json")
```

Then mount it in your URLs under whatever prefix you like:

```python
# yourproject/urls.py
from mvp.mounted import mount

from yourproject.mounted import docs

urlpatterns = [
    mount("docs/", docs),
]
```

### 5. Add the menu entry

Add the app's entry to your menu, in the `menus.py` of one of your installed
apps:

```python
# yourapp/menus.py
from mvp.menus import AppMenu

from yourproject.mounted import docs

AppMenu.append(docs.menu_item())
```

django-flex-menus imports each installed app's `menus` module when Django
starts, which is why the file has to live in an installed app.

### What you now have

Each page of the build answers under `docs/`, drawn by your own `base.html`
inside the application shell. The front page is at `/docs/`, the contents are in
the app sidebar, and your menu has an entry that leads to the front page. The tab
title carries the page's title and the app's `name` (Documentation unless you
change it), and the breadcrumbs in the app's header lead back through its
parents to the front page.

### Changing the docs

Edit your Sphinx source, run the command from step 3 again, and reload the page.
The pages, the contents and the search follow on the next request, with no
restart.

## Using it

Everything below is optional. The quickstart is all a project needs to serve its
documentation.

### Building with a management command

To build the docs the way you run your other maintenance tasks, tell the app
where its Sphinx source is with `source_dir`, the directory that holds `conf.py`:

```python
from django.conf import settings
from mvp_sphinx.mounted import DocumentationApp

docs = DocumentationApp(
    build_dir=settings.BASE_DIR / "docs" / "_build" / "json",
    source_dir=settings.BASE_DIR / "docs",
)
```

Then build it:

```bash
python manage.py build_docs
```

That runs Sphinx's JSON build from `source_dir` into `build_dir`, as
`sphinx-build -b json` would, so the build lands where the app already reads it.
It builds with the `daisyui` theme unless the source's `conf.py` assigns
`html_theme` itself. With no arguments the command builds every
mounted documentation app that has a `source_dir`, in the order they are mounted,
and leaves the others alone. Name one or more apps by `namespace` to build only
those:

```bash
python manage.py build_docs handbook
```

The command stops with an error, and a non-zero exit status, when Sphinx reports
a failed build, when a namespace belongs to no mounted documentation app, when a
named app has no `source_dir`, and when no mounted app has one. A failed build
stops the ones after it. `--verbosity 0` prints warnings and errors only.

Sphinx has to be installed where you run the command, exactly as for
`sphinx-build`. Nothing else changes: the site still never imports Sphinx and
never starts a build to answer a request, so a page is only ever as new as the
last build you ran. `source_dir` is read by this command and, when the app serves
language builds, for the language `conf.py` says the documentation is written in. An app
without one is served as before, and takes the source language to be English.

### The contents in the sidebar

When `sphinx-build -b json` finishes, the extension you added in step 2 of the
quickstart writes a `navigation.json`
into the build with every page your toctrees list, hidden toctrees included.
The documentation app's `menu`, a `DocumentationMenu`, draws it as the sidebar
menu on every page of the docs.

- Each captioned toctree on your front page becomes a group named by its
  caption. An uncaptioned toctree puts its pages at the top level.
- Every page is an entry that leads to it. A page with pages of its own has a
  toggle beside its entry that opens them below it.
- The front page has its own entry at the top, under its own title. A
  `navigation.json` written before the extension recorded that title labels it
  "Overview".
- A page no toctree lists stays out of the sidebar.
- A page's front matter can change how it appears. See "Choosing how a page
  appears in the sidebar" below.

The sidebar always draws the entries your front page's toctrees list. Below
those, it draws only the entries on the way to the page being read, open, with
the page marked. Any other entry keeps its toggle, and the first time a reader
opens it the sidebar fetches its pages from the documentation app's
`contents/` address, which its `BranchView` answers, and opens them in place. So the sidebar stays the same size
however many pages the docs have, on the pages of the docs and on every other
page that draws their contents. The page being read is scrolled into the middle
of the sidebar when the page loads, and when the sidebar opens on a phone.

Only the JSON builder gets a file, and a build that failed writes nothing.

Rebuild the docs and the sidebar shows the change on the next request, with no
restart.

The extension runs inside your Sphinx build and nowhere else, so the site that
serves the pages still doesn't need Sphinx. Without the line, or with a
`navigation.json` that can't be read, the sidebar holds only the front page
entry and every page is still served.

The `contents/` address belongs to the documentation app, like `search/`, so a
page your docs build at `contents/` is not served there.

### Choosing how a page appears in the sidebar

Two settings in a page's front matter change its place in the sidebar. Each is
read per page, and a page without them gets the defaults.

```yaml
---
menu_hidden: true
menu_style: group
---
```

In reStructuredText they are a field list at the top of the file:

```rst
:menu_hidden: true
:menu_style: group

Pronouns
========
```

| Setting | Values | What it does |
|---|---|---|
| `menu_hidden` | `false` (default), `true` | Leaves the link to the page out of the sidebar |
| `menu_style` | `collapse` (default), `group` | Draws a page with pages of its own in bold, as a heading over them |

- A hidden page is still built and served, and links to it and search results
  still lead to it.
- A hidden page with pages of its own keeps its entry and its toggle, under its
  title, and only the link to the page goes. A reader on that page finds its
  pages open with nothing marked. Use it where a section only groups pages by
  theme.
- A group's pages open and close like any other entry's, and are drawn on the
  way to the page being read.
- `menu_style` does nothing on a page with no pages of its own to show, and a
  page whose pages are all hidden is a plain link.
- The front page takes neither setting.
- Any other value fails the build, naming the page.

### Adding something to each entry

A project can add something of its own to every entry of the contents, such as
a count of the pages below it or a tick on a page the reader has finished.
Override the entry's template, `mvp_sphinx/contents/entry.html`, in your own
templates folder, extend the package's, and fill the `mvp_sphinx.entry_end`
block:

```django
{# yourproject/templates/mvp_sphinx/contents/entry.html #}
{% extends "mvp_sphinx/contents/entry.html" %}
{% block mvp_sphinx.entry_end %}
  {% if entry.children %}
    <span class="badge badge-sm">{{ entry.children|length }}</span>
  {% endif %}
{% endblock mvp_sphinx.entry_end %}
```

The block sits after the entry's title, inside its link. It is drawn for every
entry, on every page and in every branch the sidebar fetches, and it can read:

| Name | What it holds |
|---|---|
| `entry` | The page's mapping from `navigation.json`: its `title`, its `url` below the app's address, `hidden`, `style`, and its `children`, the pages below it in the same form, all of them, open or not |
| `page_url` | The page's full address |
| `url` | The address the entry links to, empty for a hidden page |
| `label` | The entry's title |
| `current` | True on the page itself |
| `selected` | True on the way to the page being read, the page included |
| `open` | True when the entry's pages are drawn open |
| `request` | The request the sidebar is drawn for, so `request.user` tells you who is reading |

Keep it cheap: it runs once for every entry drawn.

### Adding your own entries to the sidebar

The contents come from the build, and you can add entries of your own beside
them. This matters most when the docs are your project's main app, mounted with
`main=True`: django-mvp then draws the documentation menu on every page that
belongs to no other app and leaves `AppMenu` out, so this menu is where links to
your other apps and pages go.

Add them to the documentation app's `menu`, in the `menus.py` of one of your
installed apps:

```python
# yourapp/menus.py
from flex_menu import MenuItem

from yourproject.mounted import docs, studio

docs.menu.append(studio.menu_item())
docs.menu.insert(
    MenuItem(name="home", view_name="home", extra_context={"label": "Home"}),
    position=0,
)
```

- An entry you `append` or `extend` follows the contents.
- An entry you `insert` ahead of the front page's entry stays ahead of it.
  Inserted anywhere else, it follows the contents after the next rebuild.
- Your entries keep their places when the docs are rebuilt. A rebuild replaces
  only the entries that came from `navigation.json`.
- They behave like menu entries everywhere else: an entry whose `check` refuses
  the request isn't drawn.

### The page's own headings

Each page lists its own headings under "On this page": beside the page on a wide
screen, where it stays in view below the top bar as the page scrolls, and in a
closed panel above the title on a narrower one. The list is nested the way the
page nests its sections, each entry links to its heading, and the heading being
read is marked as the reader scrolls. Sphinx already records
that tree in the build, so there is nothing to configure and the site that
serves the pages still doesn't need Sphinx.

- The page's title is not listed, and neither are the headings of other pages,
  so a front page that only holds a toctree lists nothing from the pages it
  links to. The sidebar keeps the contents.
- A page with no headings below its title shows no list at all.
- Sphinx's `:tocdepth:` setting decides how deep the list goes.

`PageView` reads the tree with `PageHeadings.from_toc(toc)`, which turns a
page's `toc` value from the build into nested dicts of `title`, `anchor` and
`children`. Call it yourself if you draw the headings in a template of your own.

Rebuild the docs and the list follows on the next request.

Every page also ends with links to the page before it and the page after it, in
the order Sphinx puts the pages in, each showing the title of the page it leads
to. The front page has no previous link, the last page has no next link, and a
page that no toctree lists has neither. The links stay inside the documentation
app, so a second app mounted elsewhere links under its own address. An
incremental Sphinx build only rewrites the pages that changed and the pages
whose toctrees changed, so a page's links follow a newly inserted neighbour once
that page is rebuilt. Run a full rebuild (`-E`) if in doubt.

### Search

Every page of a documentation app has a search button at the end of the top bar.
It opens a search box, which you can also open from the keyboard with Ctrl+K, or
⌘K on a Mac. The search lists the pages of that
docs build that contain all the words typed, in any order and any case, and finds
other forms of a word too, so `lanterns` finds a page that says "lantern". It
searches that one app's pages and never the rest of your site or another
documentation app. Adding a word narrows the list. Common words such as "the" are
ignored, as Sphinx ignores them.

The page whose title holds all the words comes first, then a page with a section
heading that holds them, then the rest, each group in order of title. Every result
shows the page's title and, when the page's text holds one of the words, a short
passage around it. A result found by a section heading links to that section.

Nothing needs configuring. The search reads the search data Sphinx already writes
into every JSON build (`searchindex.json`), so there is no extra Sphinx setting and
no Sphinx where the site runs. The only extra dependency is `snowballstemmer`, the
stemmer Sphinx itself uses to build that data.

The box is an ordinary form that sends `GET` to the app's `search/` address, for
example `/docs/search/?q=lantern`, so a search can be bookmarked or shared. Nothing
is fetched while you type. The button opens the box with plain HTML, so the search
works with scripts turned off. The one script, `mvp_sphinx/search.js`, adds the
keyboard shortcut. Opening the box from its button needs a browser that supports
the HTML `command` attribute: Chrome 135, Firefox 144 or Safari 26.2 and later.
In an older browser the results page at `search/` still works. That address is where Sphinx's own search page would
be, so a `:ref:` link to `search` in your docs lands on it. Whoever may read the
pages may search them, under the same `check`.

The `search/` address is reserved under every documentation app, so a folder of your
docs named `search` can't have its own index page there. Name that folder something
else.

The search data is read on each search, so a rebuild is searchable straight away.
A build without it still serves its pages, and the results page says search is
unavailable.

#### In the site's search

django-mvp has a search for the whole site, which lists what it finds grouped by
kind. Every documentation app is one of those kinds. Creating the app registers
it under the name `mvp_sphinx-` followed by the app's namespace, so the default
app is `mvp_sphinx-docs`, with the app's `name` as its label and its `icon`.
Mount the site's search and put it in the top bar, as django-mvp's
[search guide](https://github.com/django-mvp/django-mvp/blob/main/docs/developer/search.md)
describes:

```python
# urls.py
urlpatterns = [
    mount("docs/", docs),
    path("search/", include("mvp.search.urls")),
]

# settings.py
MVP_CONFIG = {
    "layout": {"navbar": {"end": ["mvp.actions.search", "mvp.actions.login"]}},
}
```

The site's search then finds the documentation's pages as the app's own search
does, in the same order and with the same passages. Each result names where its
page sits in the contents: the caption of its part of the contents and the pages
above it, two at most and the outermost first, such as "Guides · Installation".
A page with nothing above it names the app instead. A reader the app's `check`
turns away finds none of its pages.

A site that names its kinds in `MVP_CONFIG["search"]["kinds"]` searches the
documentation only when that list names the app's kind. A site that leaves the
list empty searches every documentation app.

Where the top bar holds the site's search and the site's search uses the app's
kind, the app's own search button gives way to it: the `mvp_sphinx.search_toggle`
block is left out, whatever a project has put in it. A site without the site's
search, or one whose search leaves the app out, keeps the app's own button. The
app's `search/` address keeps working either way, so a docs link to Sphinx's
search page still lands on a search. A project that moved its button into another
block of the shell can test `site_search`, which is true when the site's search
stands in:

```django
{% block app.navbar.center %}
  {% if not site_search %}<c-mvp_sphinx.search_icon :action="search_url" />{% endif %}
{% endblock app.navbar.center %}
```

The app is created when your project loads it. Create it in a module your
project imports at start-up, such as the one that builds its menu entry, so the
kind is registered before Django runs its checks.

#### Choosing the search button and where it sits

The package has two search buttons, both Cotton components. Each draws its
button and the search box it opens:

- `<c-mvp_sphinx.search_toggle>` is drawn like a search field and shows the
  shortcut. It is the default. Below the `md` breakpoint it shrinks to its icon.
- `<c-mvp_sphinx.search_icon>` is only a magnifying-glass icon, for a bar with
  little room.

Both take `action`, the address of the results page, which every page of a
documentation app has as `search_url`. Both also take `id`, the id of the search
box they open. Give each button on one page its own `id`.

Every page of a documentation app extends `mvp_sphinx/base.html`, which puts the
button in its own `mvp_sphinx.search_toggle` block inside the top bar. To swap or
move the button, override that template in your project, extend the package's
own copy and fill the block:

```django
{# yourproject/templates/mvp_sphinx/base.html #}
{% extends "mvp_sphinx/base.html" %}
{% block mvp_sphinx.search_toggle %}
  <c-mvp_sphinx.search_icon :action="search_url" />
{% endblock mvp_sphinx.search_toggle %}
```

To move it, leave the block empty and place the button in another block of
django-mvp's shell, such as `app.navbar.center`. A template can extend one with
the same name because Django skips the template doing the extending when it
looks for the parent. Your project's `templates` directory, or your app, has to
come before `mvp_sphinx` in the template search order for the override to be
found.

### Naming the documentation

The app's `name` is what the tab title, the first breadcrumb and the menu entry
call the documentation. Give it your own when "Documentation" isn't right:

```python
from django.conf import settings
from django.utils.translation import gettext_lazy as _

docs = DocumentationApp(
    build_dir=settings.BASE_DIR / "docs" / "_build" / "json",
    name=_("Administrator's handbook"),
)
```

### Linking each page to its source

Give the app an `edit_url` and every page shows an "Edit this page" pencil at the
end of the row above its title, which opens the page's source in a new tab. The
address is a pattern: `{path}` is replaced with the page's source file below your
Sphinx source directory, such as `guide/install.rst`. Any host works:

```python
docs = DocumentationApp(
    build_dir=settings.BASE_DIR / "docs" / "_build" / "json",
    edit_url="https://github.com/your-org/your-project/edit/main/docs/{path}",
)
```

There is no link unless you set one, and none on a page Sphinx makes without a
source file, such as the general index.

### Adding something above each page's title

The edit link sits in the row above the page's title, which is the
`mvp_sphinx.page_header` block of `mvp_sphinx/page.html`. To add something of
your own to that row, such as a button that starts something from the page,
override the page template in your own templates folder, extend the package's,
and fill the block. Keep `{{ block.super }}` where you want the edit link:

```django
{# yourproject/templates/mvp_sphinx/page.html #}
{% extends "mvp_sphinx/page.html" %}
{% block mvp_sphinx.page_header %}
  <div class="flex items-center justify-between gap-2">
    <a class="btn btn-primary btn-sm" href="/practise/">Practise</a>
    {{ block.super }}
  </div>
{% endblock mvp_sphinx.page_header %}
```

The block can read everything the page gets, such as `page`, `edit_url` and
`request`. When it draws nothing the page has no row above its title at all, so
a site with no edit address and nothing of its own there loses no space to it.

### Page metadata

A page can carry its own metadata for search engines and link previews: a
description, keywords, an author, Open Graph properties. Write it in the page's
source and it is added to the page's `<head>`, with nothing to configure.

In a Markdown page read by [MyST](https://myst-parser.readthedocs.io/), put it in
the front matter:

```yaml
---
myst:
  html_meta:
    description: "The German definite article in the nominative and accusative."
    keywords: "german, a1, grammar, definite article"
    "property=og:title": "Definite articles"
    "property=og:type": "article"
    author: "Open Language"
---
```

In reStructuredText, use the `meta` directive at the top of the page:

```rst
.. meta::
   :description: The German definite article in the nominative and accusative.
   :keywords: german, a1, grammar, definite article
   :property=og:title: Definite articles
```

Each entry becomes one `<meta>` tag. A plain key is the tag's `name`, and a key
such as `property=og:title` names the attribute itself. Sphinx also writes a
viewport tag into every page, which is left out because your site's base template
already sets one.

Every page also carries the tags a link preview is drawn from, written before
yours: a canonical link and Open Graph `og:url` holding the page's absolute
address without its query string, `og:site_name`, `og:type` set to `article`,
`og:title` holding the page's title as plain text (left out when the page has
none, such as Sphinx's general index), the page's description as `description`
and `og:description` (left out when the page has none), the app's preview image
as `og:image` (left out when the app has none), and a `twitter:card` asking for
`summary_large_image` when there is an image and `summary` when there is not.
The site's name is `MVP_CONFIG["site_name"]` when you set it, otherwise the
current site's name, otherwise the request's host. The search results page
carries none of these. See "Giving previews an image" and "Describing a page"
for the last three.

`PageView` works them out with `PreviewTags` from `mvp_sphinx.preview_tags`, given
the request, the page's title, the tags your page's metadata wrote, the site's
name, the page's front matter and the app's preview image. Its `canonical_url`
and the list its `tags()` returns reach the page's template as `canonical_url`
and `preview_tags`, so a template that extends `mvp_sphinx/page.html` and
replaces its `head` block can draw them itself.

Your tags always win. When a page's metadata sets a tag the package would also
write, whether by `name` or by `property`, the page carries yours exactly as
written and the package's tag of that name is left out.

### Getting found and shared

#### Listing the pages in your sitemap

Search engines find a page more reliably when your site's sitemap lists it. Give
your sitemaps the app's `sitemap` method:

```python
# yourproject/urls.py
from django.contrib.sitemaps.views import sitemap
from django.urls import path

from yourproject.docs import docs

urlpatterns = [
    path(
        "sitemap.xml",
        sitemap,
        {"sitemaps": {"docs": docs.sitemap}},
        name="django.contrib.sitemaps.views.sitemap",
    ),
]
```

Add `django.contrib.sitemaps` and `django.contrib.sites` to `INSTALLED_APPS`, and
pass the method itself: Django asks it for a new sitemap on every request. A
project that serves Django's sitemap index lists the app as one section of it.

The sitemap lists the front page and every page in the contents, each once, at
the address the app serves it at, including the prefix you mounted it under. A
page the contents hide from the sidebar is listed too. Each page's last
modification is the time its file was last written. It does not list a page
outside the contents, the search page, the general index, or an image or
download. Two apps list only their own pages.

It is read each time it is asked for, so a rebuilt guide is listed without a
restart, and it lists nothing while the app's `check` turns an anonymous reader
away or the build does not exist yet. Your site's sitemap still renders then.

The sitemap asks the app's `check`, and a `build_dir` that is a function, about a
request it makes for the site it is listing. That request carries the host, which
is the site's domain; the scheme, which is the protocol the sitemap was asked
for; an anonymous user; and the active language. It has no session, cookies or
`request.site`, so a rule or a choice of build that reads more than these fails
the sitemap. Because the app chooses its build from that request, a project
that serves a build of its own to each site lists each site's own pages.

Every address in the sitemap is built from the domain of the `Site` row, the one
Django's sitemap framework gives it, so that row must hold your site's real
domain: `django.contrib.sites` creates it as `example.com`, and the sitemap then
lists `example.com` addresses. A rule or a choice of build that calls
`request.get_host()` gets Django's host check for that domain, and one that does
not is never asked about the host.

#### Giving previews an image

Give the app the address of the image a link to any of its pages is previewed
with:

```python
docs = DocumentationApp(
    build_dir=BASE_DIR / "docs" / "_build" / "json",
    preview_image="/static/yourproject/docs-preview.png",
)
```

Every page of the app then carries it as `og:image`, and its card asks for a large
image. An address starting with a slash is made absolute against the scheme and
host of the request, because a preview is read away from your site; an absolute
address is used as it is. An image set in a page's own metadata
(`property=og:image`) is kept in its place, and the page's card still asks for a
large image. The app's image is the same for every page, and two apps can have
different ones. With no `preview_image`, the page writes no `og:image` and asks
for a summary card.

#### Describing a page

A page's description is written once, in its front matter, and appears as its
`description` tag and its Open Graph description. In a Markdown page read by
MyST it is the top-level `description` key, beside `myst:`. In reStructuredText it
is a `description` field in the field list at the very top of the file:

```yaml
---
description: "The German definite article in the nominative and accusative."
---
```

```rst
:description: The German definite article in the nominative and accusative.

Definite articles
=================
```

Your own tags win. When a page's metadata (`html_meta` in MyST, the `meta`
directive in reStructuredText) has a `description`, the page carries that tag
exactly as written, its Open Graph description is the same text, and the front
matter's is not used. A page whose metadata sets its own `og:description` keeps
it, and a `description` from the front matter still fills the `description` tag.
A description that is blank, or that is not text, such as a list, a number or an
empty value, is ignored, and the page has no description. A description's markup characters and quotes reach
the head as text, escaped once.

### Reading a page's front matter

The other keys of a page's front matter reach the page too, so a `PageView`
subclass or an override of `mvp_sphinx/page.html` can act on them. In a Markdown
page they are the top-level keys beside `myst:`. In reStructuredText they are a
field list at the very top of the file:

```yaml
---
level: A1
hide_on_this_page: true
---
```

```rst
:level: A1
:hide_on_this_page:
```

Sphinx writes them into the page's data under `meta`, which a template reads as
`{{ page_data.meta.level }}` and a view as `self.page_data["meta"]`. Some things
to know about it:

- Every value is a string. `true` arrives as `"True"`, `3` as `"3"`, and a list
  or a mapping as JSON, such as `'["grammar", "articles"]'`. A field with no
  value is `""`, so test for the key rather than its value.
- Sphinx keeps keys of its own there too, such as `wordcount`.
- Settings under `myst:` are not in it. MyST applies them while it builds the
  page, so their effect is already in the body.
- Sphinx's general index and search pages have no `meta`.

For example, to leave "On this page" off any page that asks for it:

```python
from mvp_sphinx.views import PageView


class GuidePageView(PageView):
    def get_headings(self):
        if "hide_on_this_page" in (self.page_data.get("meta") or {}):
            return []
        return super().get_headings()
```

Pass it to your app as `view_class=GuidePageView`. A page with no headings
draws no "On this page" list.

### Choosing who can read it

The documentation is open to everyone unless you say otherwise. To keep it for
signed-in people, import `user_is_authenticated` from `flex_menu.checks` and pass
it as `check`:

```python
from django.conf import settings
from flex_menu.checks import user_is_authenticated

docs = DocumentationApp(
    build_dir=settings.BASE_DIR / "docs" / "_build" / "json",
    check=user_is_authenticated,
)
```

That is one import and one keyword. A reader the rule excludes gets no menu
entry and no page. An anonymous visitor is sent to your sign-in page and comes
back to the address they asked for once signed in. The rule covers every address
under the prefix, including the images and downloads your pages link to, and it
answers the same way whatever is behind the address, so a reader cannot tell
which pages exist.

To keep it for a group or for holders of a permission, use the other two
checks from `flex_menu.checks`. Both are factories, so call them with their
arguments:

```python
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from flex_menu.checks import user_has_any_permission, user_in_any_group

docs = DocumentationApp(
    build_dir=settings.BASE_DIR / "docs" / "_build" / "json",
    check=user_in_any_group("Support"),
)
tickets = DocumentationApp(
    build_dir=settings.BASE_DIR / "tickets" / "_build" / "json",
    name=_("Ticket handling"),
    namespace="tickets",
    check=user_has_any_permission("support.view_ticket"),
)
```

Any function of the request works too:

```python
def staff_only(request):
    return request.user.is_staff


handbook = DocumentationApp(
    build_dir=settings.BASE_DIR / "handbook" / "_build" / "json",
    namespace="handbook",
    check=staff_only,
)
```

A signed-in reader the rule excludes gets your project's 403 page, which says
nothing about the documentation, and no menu entry. The rule alone decides.
Staff and superusers have no way in unless it admits them, and `check=False`
admits no one.

The rule is asked on every request, and often more than once in one, since the
menu entry asks it as well as the page. Keep it quick and free of side effects.
If it raises, the request is a server
error: a page is never served on a guess. The menu entry asks the rule too, so
the error also shows on every page that draws the entry, the sign-in page
included. Write a rule that returns an answer.

A `check` that is not a function is read as yes or no. `check="staff"` is a
non-empty string, which is true, and admits everyone. To keep the docs for
staff, pass `user_is_staff` from `flex_menu.checks`, or a function of your own.

Two audiences are two apps. Each `DocumentationApp` has its own build, `name`,
`namespace` and rule, and each is mounted at its own prefix:

```python
from django.conf import settings
from django.utils.translation import gettext_lazy as _
from flex_menu.checks import user_is_staff

guide = DocumentationApp(
    build_dir=settings.BASE_DIR / "guide" / "_build" / "json",
)
staff_guide = DocumentationApp(
    build_dir=settings.BASE_DIR / "staff_guide" / "_build" / "json",
    name=_("Staff guide"),
    namespace="staff_guide",
    check=user_is_staff,
)
```

```python
from mvp.mounted import mount

urlpatterns = [
    mount("guide/", guide),
    mount("staff-guide/", staff_guide),
]
```

Each reader sees the entries their rules admit and is served or refused by each
app's own rule. The rule is asked again on every request, so a reader who signs
in or joins a group is admitted by their next request, with nothing to reset.

The rule is django-mvp's `check`, described in its
[mounted apps guide](https://github.com/django-mvp/django-mvp/blob/main/docs/mounted-apps.md#limiting-who-can-reach-an-app).

### Several documentation apps

Each build is one `DocumentationApp` with its own `namespace` (`docs` unless you
say otherwise), mounted at its own prefix, which may have several segments. Each
app serves only its own build and names only itself in its tabs and breadcrumbs.

```python
handbook = DocumentationApp(
    build_dir=settings.BASE_DIR / "handbook" / "_build" / "json",
    name=_("Administrator's handbook"),
    namespace="handbook",
)

urlpatterns = [
    mount("docs/", docs),
    mount("manuals/admin/", handbook),
]
```

Add `handbook.menu_item()` to your menu beside `docs.menu_item()` to give each
its own entry.

### A build for each site

A project that serves several sites from one instance, each with its own build
of the same documentation at the same prefix, gives `build_dir` a function of the
request instead of a folder. It returns the folder that request is served from:

```python
BUILDS = {
    "en.example.com": settings.BASE_DIR / "builds" / "en" / "json",
    "de.example.com": settings.BASE_DIR / "builds" / "de" / "json",
}


def build_for(request):
    return BUILDS.get(request.get_host(), BUILDS["en.example.com"])


docs = DocumentationApp(build_dir=build_for)
```

Choose from folders you know, as here, rather than building a path out of the
host name: a host header is the reader's to send, and `..` is a valid one when
`ALLOWED_HOSTS` lets every host in.

Each request is served wholly from the folder its function returns: its page,
the images and downloads, search, page extracts and the sidebar. A folder that
doesn't exist answers 404 like a missing build. The sidebar is rebuilt whenever
a request's folder differs from the previous request's, so it always shows the
contents of the build being read. `build_docs` leaves such an app out, because
it has no one folder to build into: run `sphinx-build` into each folder the
function returns. Two builds on one site are still two documentation apps.

### Documentation in the reader's language

Sphinx translates a project with gettext catalogues: `.po` files, one for each page and
language, under the folders `locale_dirs` names in `conf.py` (`locales` by default). Set
`gettext_compact = False` there to get one catalogue for each page. When the source has
catalogues for languages the site offers, `build_docs` builds the documentation once for
each of them and once in the source language, and the site serves each reader the build in
their language.

```python
# docs/conf.py
language = "en"
locale_dirs = ["locales/"]
gettext_compact = False
```

```text
docs/locales/de/LC_MESSAGES/index.po
docs/locales/de/LC_MESSAGES/guide/install.po
```

`python manage.py build_docs` then writes one folder for each language below `build_dir`:
`build_dir/en/`, `build_dir/de/`. A language is built when it has a catalogue and its
code is one of the project's `LANGUAGES` (`pt_BR` in Sphinx is `pt-br` in Django). The
command prints one line for a catalogue it skips because the site doesn't offer its
language, and none with `--verbosity 0`. A catalogue for the source language alone isn't a
translation, so a source with only that builds into `build_dir` itself, as before. Each
language is built in a process of its own, because Sphinx keeps the first language's
catalogues for the life of a process.

Every request is served from the build for Django's active language, so install
`django.middleware.locale.LocaleMiddleware` and let readers choose a language, as the
demo's language switcher does. A reader whose language has no build is served the first of
the language without its region (`de-at` reads `de`), the project's `LANGUAGE_CODE`, the
source language, and then the first build there is. Pages, images and downloads, search,
page extracts, the sidebar and a page's own anchors all follow the build, so a search for
"Katze" in German reads German pages with German stemming. A paragraph the catalogue
doesn't translate stays in the source language. Anchors come from the source, so an
address with an `#anchor` reaches the same section in every language.

A folder of builds is read from disk on every request, so adding a language needs a
rebuild and no restart. A `build_dir` that holds its own `globalcontext.json` is a single
build and is served as it is, whatever the active language. A function for `build_dir`
chooses the build itself and gets no language choice from the package. Once
every build of a run has succeeded, the command removes the folders of a layout it no
longer writes, so changing from one build to several, or back, leaves no old pages. A
build that fails leaves what was being served as it was.

The package's own strings, have a German
catalogue, and a project overrides it with its own `locale` folder ahead of the package's
in `LOCALE_PATHS`.

### Addresses and files served

The images and downloads your pages link to (`_images/` and `_downloads/` in
the build) are served at the addresses the pages already use, with the file's
content type. Nothing else in the build is: not the search index, the page data,
the sources, the static files or Sphinx's pickles. An address that tries to climb
out of those two folders answers 404.

`build_dir` is read on every request. Rebuild the docs and reload the page to see
the change, with no restart. It doesn't have to exist when the site starts, so a
project that hasn't built its docs yet still boots. Until the build exists every
address under the prefix answers 404, the rest of the site is unaffected, and the
first request after the build appears is served.

Addresses behave like the rest of your site. A page address without its trailing
slash redirects permanently to the slashed address, query string kept, and an
address with no page answers your own 404 page. The bare prefix (`/docs`) is
redirected by Django's `CommonMiddleware` (`APPEND_SLASH`), as for any other
mount. A page file that is not valid JSON is a broken build and raises, so it is
a server error rather than a 404.

### How pages look and the page template

A `PageView` renders each page, and it finds the page's data through a
`DocsBuild`, which only ever looks inside `build_dir`. To change how a page is
drawn, subclass `PageView` and pass it to your app as `view_class`.

Pages take your site's theme with nothing to configure: the colours are
django-mvp's own, so a page follows the light and dark themes and any theme your
project defines. The styles come from sphinx-daisyui. Every build made with its
`daisyui` theme writes the page-body stylesheet,
`_static/styles/sphinx-daisyui-content.css`, and the page template links that one
file. It is served from the build, the way images and downloads are, and no other
file of `_static/` is. The package's own `mvp_sphinx/page.css` follows it and sets
the surfaces to django-mvp's `base-200` page.
Sphinx's own stylesheets are never used, and a build made with another theme has
no such file, so its pages link none. The stylesheet uses CSS `@scope`, which
needs Chrome 118, Firefox 146 or Safari 17.4 or later. An older browser shows the
page's text with the shell's own styles and none of the theme's.

sphinx-design's and sphinx-copybutton's own stylesheets are still yours to load if
you use them. The stylesheet draws footnote labels with daisyUI's `label`
component, which django-mvp's stylesheet already holds.

A page is laid out as sphinx-daisyui lays out its own, so the docs read the same
whether they are built with the theme or served by this package. The breadcrumbs are
in django-mvp's app header, where django-mvp draws them on every page: from the
documentation's front page, marked with its icon, through each parent to the page
itself. The header folds the steps in the middle of a trail too long for it into a
"…" menu. The front page has no trail. A row above the page's title holds the
page's "Edit this page" link at its end when the app has one (see below). A page is centred, with "On this page" beside it from 1280 pixels wide. On a
narrower screen, or on a page with no headings, the page is as wide as its text, so the "On this page" panel
and the text line up. The text is as wide as the theme's: 46rem, which is 736 pixels. To change it, set the
theme's `--daisy-sphinx-max-width` in your own stylesheet, on `:root` or on any
element around the page, not on the element that holds the body. The page's
container grows and shrinks with it, so the "On this page" column keeps its place:

```css
:root {
  --daisy-sphinx-max-width: 60rem;
}
```

Each kind of element is drawn the way daisyUI draws its nearest component, from
your theme's colours, corner radii and border width:

- **Admonitions** are soft alerts: a tinted box with an icon and a title in the
  colour of what it means. A note is information, a tip or a hint is helpful, a
  warning, caution or attention is cautionary, a danger or an error is dangerous.
  `seealso` and `todo` have colours of their own, and a box with a title of its
  own reads as information. A box inside another keeps its own colour.
- **Version notes** (`versionadded`, `versionchanged`, `deprecated` and
  `versionremoved`) are a thin line in the colour of the change.
- **Code blocks** sit on the theme's neutral colour, in every theme, like daisyUI's
  mockup-code. A caption becomes the block's title bar. Line numbers, picked-out
  lines, console prompts and diffs are drawn, and a long line scrolls inside its
  block.
- **Tables** sit in a bordered box that scrolls on its own when the table is too
  wide for the page. Text in a cell wraps at a readable width, so a table with
  many columns scrolls rather than squeezing each one.
- **Keys** written with `:kbd:` look like daisyUI's `kbd`, and `:guilabel:` and
  `:menuselection:` stand out as what the reader looks for on screen.
- **Lists** keep items of one line close together and space items of several
  paragraphs further apart. The lists Sphinx writes for a `toctree` are drawn as
  a menu, a row per entry with each level indented under its parent.
- **Sidebars** float beside the text that refers to them, and sit above it once
  the column is too narrow for both. Topics, rubrics, quotes, epigraphs, pull
  quotes, line blocks, figures, footnotes, citations and maths are styled too.

Reference entries, the documented functions, classes and other objects that
`autodoc` writes and that you write by hand with directives such as
`.. py:function::`, are styled from the same theme with nothing to configure.
Each signature sits on a raised strip with an edge in the primary colour, its
description hangs from a rule beneath it, and entries inside other entries read
as inside them. This holds for any language Sphinx documents, and it makes no
difference whether an entry was generated or typed.

Pages written in Markdown with [MyST](https://myst-parser.readthedocs.io/) are
styled the same way, with what MyST adds on top: task lists, definition and field
lists, strikethrough and text given a class with inline attributes, such as
`[highlighted words]{.mark}`. So is what
[sphinx-design](https://sphinx-design.readthedocs.io/) writes: grids and cards,
tabs, dropdowns, badges and buttons, drawn as daisyUI's card, tabs, collapse,
badge and btn. A grid's columns follow the width of the text, not the window.

The demo project's user guide has a page showing every one of these, written in
MyST: "Kitchen sink", at `/docs/kitchen-sink/`.

"On this page" is a column beside the page from 1280 pixels wide: a small label,
then the page's headings with a thin rule down their left edge, sub-headings
indented. It is django-mvp's side panel, so it sticks under the header as the page
scrolls. On a narrower screen it is a bordered panel above the page's title, closed
until the reader opens it. Following a heading from the panel closes it and moves
to that heading. A page with no headings has neither.

As the reader scrolls, both mark the heading being read: the last one whose top
has passed a line 120 pixels from the top of the window, or the last heading of
all once the foot of the page is reached. Its link carries
`aria-current="location"`, and each list item around it the
`mvp-sphinx-toc-on-path` class, so a nested heading's sections stand out too.
`mvp_sphinx/on_this_page.js` does this, and keeps doing it on a page reached
through a boosted link.

A heading you follow a link to lands below the header at whatever height it is,
because django-mvp measures the header and leaves that much room above the
linked heading.

A page body reaches the page exactly as Sphinx wrote it. With the `daisyui` theme
that already holds what a stylesheet cannot add: each table and each equation set
out on its own line sits in a scrolling region that takes keyboard focus and has a
name, and each heading link (the ¶ Sphinx puts beside a section heading, a
glossary term or a caption) is named for a screen reader by its title and the text
it belongs to. `PageView` hands the body to the template as `body`.

If you override `mvp_sphinx/page.html`, keep `{{ block.super }}` in its `styles`
block so the theme's stylesheet and the package's settings still reach the page,
and in its `head` block if you override that, so the page's metadata does. Render
`{{ body }}`, and keep the `daisy-sphinx-content` class on the element that holds
it, because every rule in the theme's stylesheet is scoped to that class. Markup
of your own inside it, which the stylesheet should leave alone, takes the
`daisy-sphinx-escape` class. An override of the `content` block also takes over
drawing the edit link, "On this page" and the previous and next links, which the
page gets as `edit_url`, `headings`, `previous_page` and `next_page`. To add
to the row above the title alone, fill the `mvp_sphinx.page_header` block
instead. The breadcrumbs are `page.breadcrumbs`, which django-mvp's header
draws:

```django
{% extends "mvp_sphinx/page.html" %}
{% load static %}
{% block styles %}
  {{ block.super }}
  <link rel="stylesheet" href="{% static 'yourproject/docs.css' %}">
{% endblock styles %}
```

### Sphinx extensions with their own CSS or JavaScript

Some Sphinx extensions only work with a stylesheet or a script of their own: a
diagram extension that draws in the browser, a copy button for code blocks, an
interactive plot. In an ordinary HTML build Sphinx adds those files to every page.
A JSON build leaves them out, and the package serves only its own stylesheet, so
the extension's markup reaches the page with nothing to style or run it.

The package styles what Sphinx and the extensions most MyST guides use write
(see above), and loads nothing for any other extension. A project that uses one
adds its files itself, by overriding `mvp_sphinx/page.html` and extending its
`styles` or `extra_js` block. To load a script only on the pages that need it, test
`body`, which holds the page's markup:

```django
{% extends "mvp_sphinx/page.html" %}
{% load static %}
{% block extra_js %}
  {{ block.super }}
  {% if 'class="mermaid"' in body %}
    <script src="{% static 'yourproject/diagrams.js' %}" defer></script>
  {% endif %}
{% endblock extra_js %}
```

Serve the extension's files from your own static files rather than a CDN, so the
page doesn't depend on another site being reachable.

### Maths

Notation written with the `math` role or directive is typeset by
[MathJax](https://www.mathjax.org/) 4, in the reader's browser. Sphinx's own HTML
build uses the same library from the same place, and so does this package: the
page loads it from the jsDelivr CDN, at `https://cdn.jsdelivr.net/npm/mathjax@4/tex-mml-chtml.js`.
Typeset maths takes its colours from your theme and follows light and dark. Notation
MathJax cannot read, such as an unknown command, is shown in the theme's
error colour and not in MathJax's red.

Only a page that holds maths loads the library, together with the small settings
file `mvp_sphinx/maths.js` that tells it to look only inside what Sphinx marked
as maths, so nothing else on the page, your own shell included, is read as
notation. Every other page loads neither. It works for a docs build made with
Sphinx's default settings (`html_math_renderer` left alone, so notation reaches
the page as `\(...\)` and `\[...\]`). A build that renders maths as images shows
the images. The library is still loaded on those pages and finds nothing to
typeset.

If the reader's network has no outside access, or your site sends a content
security policy that does not allow `cdn.jsdelivr.net`, the library does not load.
(A policy has to allow that origin for scripts and fonts, and allow inline
styles, for typeset maths to show.)
The reader then sees the notation as written, in the code font, and the rest of
the page is unaffected.

The script runs in your own pages, with the reader's session, signed-in readers
included. The address follows MathJax's newest 4.x release and is loaded without
an integrity check, so what runs can change without a release of this package. If your project does not accept a third-party script, or needs the
library from another source, override `mvp_sphinx/page.html` and write your own
`extra_js` block, which is where the two script tags are.

### Live examples

A live example puts a page of your own site into a documentation page. The page
runs in a frame, so a reader can use it, and the code that makes it sits beside
the frame. A reader can fill in a form and see what your site answers without
leaving the documentation.

Write one with the `live-example` directive. The extension you already named in
`conf.py` provides it, so Sphinx needs no further setting. The argument is the
address of the page on your site, a path that starts with a single `/`. The
option `:title:` names the example, and the line below it names the file whose
code to show, relative to the documentation page's own file:

```rst
.. live-example:: /examples/contact/
   :title: A contact form

   ../../examples/forms.py
```

Rebuild the docs and the page shows the frame with the file beside it. A page
with an example loads one more stylesheet, `mvp_sphinx/example.css`; other pages
load nothing new.

#### Side by side or stacked

An example puts its source beside the frame when it has room for both, and under
the frame when it doesn't. The room is the width the example has on the page,
and side by side needs 64rem. The package's own page keeps its text to a
reading width well under that, so there every example is stacked. A project
whose `mvp_sphinx/page.html` gives the page a wider column, such as django-mvp's
`wide` container, gets examples side by side where they have the room.

To have the source under the frame at every width, add `:layout: stacked`:

```rst
.. live-example:: /examples/contact/
   :title: A contact form
   :layout: stacked

   ../../examples/forms.py
```

The other value is `side-by-side`, which is what an example gets without the
option. Documentation that is mostly examples can make stacked the default for
the whole build in `conf.py`, and an example that should sit side by side then
says `:layout: side-by-side`:

```python
mvp_sphinx_live_example_layout = "stacked"
```

A layout that is neither value is reported when the docs are built. In the
directive the example is left out of the page. In `conf.py` the build warns and
every example without the option sits side by side. Docs built before this
release have no layout written into them and are shown side by side.

Each example has two links above the frame. "Start again" loads the example's
address in the frame again, which puts the page back as it was when the reader
arrived, and "Open on its own" opens the address as a page of its own. Both are
plain links, and the tabs for several files are radio inputs, so all of them work
with scripts off.

#### Several files, and parts of files

List more than one file, one to a line, and the reader gets a tab for each, in the
order you wrote them. Follow a file with `first-last`, or with one line number, to
show only those lines, counted from 1. The lines are shown with the indentation
they all share removed, so a method reads flush left:

```rst
.. live-example:: /examples/contact/
   :title: A contact form

   ../../examples/forms.py
   ../../examples/views.py 12-25
   /templates/contact.html
```

A path is relative to the documentation page's own file, or starts with `/` to
count from the documentation's source directory. A path may hold spaces. The last
word is read as lines only when it is a number or two numbers joined by a hyphen.
Line numbers do not follow edits to the file, so check them when you change it.

Each tab is named by its file. When two files of one example have the same name,
each tab adds the parent folders it needs to tell them apart, as `a/forms.py` and
`b/forms.py`. When one file is named twice with different lines, the lines are
added to the name, as `views.py 12-25`. A file named once keeps its plain name,
and an example with one file shows no tabs.

#### What the build reports

A marker the build cannot use is a Sphinx warning, at the line of the directive,
so the message names the documentation page. The build then goes on without that
part of the marker:

- An address that is not a path of your site. It must start with one `/` and hold
  no scheme, host, backslash or space, so `https://host/x`, `//host/x`,
  `/\host/x` and `host/x` are all refused. The page gets no example and none of
  its sources.
- A source file that does not exist, or that is not UTF-8 text. The message names
  the file, and the example keeps its other sources.
- A range that is reversed, zero, or past the end of the file. The message names
  the file, and that source is left out. A last word that is not a number is part
  of the path, so it is reported as a file that does not exist.
- An example left with no source at all. The page gets no example.

Run Sphinx with `-W` and each of these fails the build, so a typo in an address
or a file that was renamed does not reach the published documentation.

#### Writing the example's page

The page in the frame is an ordinary page of your site, with an ordinary view.
It would show your application shell inside the frame, so give it a template
that extends `mvp_sphinx/example.html` and fills the `content` block:

```django
{% extends "mvp_sphinx/example.html" %}
{% block content %}
  <c-form method="post" :form-obj="form">
    <c-button text="Send message" type="submit" variant="primary" />
  </c-form>
{% endblock content %}
```

`mvp_sphinx/example.html` extends your own `base.html`, so the page keeps your
theme, stylesheets and scripts. It replaces only the `app` block, the one that
holds the shell, with a `main` element that holds `content` and the messages.
A page that extends a template with the shell still shows with the shell, inside
the frame.

A form in an example posts to the example's own address, so the answer appears
in the frame and the documentation page's address does not change. Have the view
redirect to `request.path` after a valid post, and a message added with
`django.contrib.messages` shows in the frame.

#### Letting your site frame itself

Django sends `X-Frame-Options: DENY` by default, and a browser then shows nothing
in the frame. Set this in your settings:

```python
X_FRAME_OPTIONS = "SAMEORIGIN"
```

It lets pages of your site be framed by pages of your site and by nobody else.
It applies to every page, so it covers the sign-in page and the error pages
too, which is what lets an example show them. If your site sends a
`Content-Security-Policy` header with `frame-ancestors`, include `'self'` in it.
The package cannot check either setting for you, and a frame that is empty or
shows the browser's own refusal usually means one of them is missing.

#### What the reader sees

The example is your site's own page at its own address, so your own rule for that
address decides who sees what. A reader your site sends to sign in, or refuses,
sees that answer in the frame. The documentation app's reader rule decides who
reads the documentation page, and with it the source shown beside the frame.

The source is a copy made when the docs are built. Change the file and rebuild to
refresh it. The page in the frame is always your site's current page.

If the site has no page at the address when a documentation page is served, the
page says so in place of the frame, and the source is still shown.

### Showing a page somewhere else

A page of the documentation can be shown elsewhere on your site, most usefully in
a view's page info dialog: the info icon beside the page title opens the
documentation itself instead of a link to it. Ask the documentation app for the
page by its address below the prefix, the address the page is served at.

```python
# yourapp/views.py
from django.utils.functional import cached_property
from django.utils.translation import gettext_lazy as _
from mvp.views import MVPTemplateView

from yourproject.mounted import docs


class AccountsView(MVPTemplateView):
    template_name = "accounts.html"
    page_title = _("Accounts")

    @cached_property
    def extract(self):
        return docs.page_extract("reference/accounts/", self.request)

    def get_page_info(self):
        return {"text": self.extract.content} if self.extract else {}

    def get_page_info_actions(self):
        if not self.extract:
            return []
        return [
            {
                "text": _("Open the full page"),
                "href": self.extract.url,
                "icon": "document",
                "variant": "primary",
            }
        ]
```

`page_extract(address, request)` returns a page extract, or `None`. The extract
holds the page's body without its title, so the dialog is not headed twice, and
it is drawn in the same styles as the documentation app's own pages. Every link,
image and embedded diagram in it leads into the documentation app, including
links to other sections of the same page, so they work wherever the extract is
shown. Its
`title` is the page's title as plain text and its `url` is the page's address,
with the app's prefix, which is what the button above links to. The empty address
is the front page. With several documentation apps mounted, ask the one the
page belongs to: each gives addresses under its own prefix, and none gives an
extract of another's pages.

The extract's `content` is markup, so it goes in `page_info` as its `text`, and
an empty dictionary gives a page with nothing to show an empty `page_info`, which
draws no info icon. An extract is read from the docs build each time it is asked
for, so a rebuild shows without a restart, and it works where Sphinx is not
installed. Maths is left as Sphinx wrote it and a live example is left out. The
rest of the page is shown.

`mvp_sphinx.extracts.PageExtract` is the value that comes back, with `content`,
`title` and `url`. `SectionFinder` and `LinkRewriter`, in the same module, are the
parsers `page_extract` reads with, and `plain_text(markup)` turns a title Sphinx
wrote as HTML into text. A project needs to build none of them.

#### Showing one section

A guide often covers several screens on one page. To show only one of them, add
the section's anchor to the address, as in `reference/accounts#sharing`. The
trailing slash may be left out of any address, with or without an anchor, so
`reference/accounts/#sharing`, the address a reader follows to reach that
section, names the same one. The extract then holds that
section and its subsections, and nothing before or after them. The section's own
heading is left out, as the page's is, and becomes the extract's `title`, with
its text as a reader sees it. The extract's `url` is the page's address with the
anchor, so a button linking to it opens the page at that section. A link in the
section to another section of the page leads to that section in the documentation
app.

An anchor names a section only when it is the `id` Sphinx gave the section's
heading, the one in the address a reader follows. An anchor that names anything
else, such as a label's own target on the line before a heading, names no
section, and the extract is `None`.

#### When nothing can be shown

`page_extract` returns `None`, and never raises, when the extract can't be had:

- The documentation app's reader rule does not admit the request, so a page of
  restricted documentation never reaches a reader through a dialog.
- The docs build has not been made on this machine yet.
- The address names no page, or the anchor names no section. An address that
  leaves the build, such as one holding `..`, names no page.
- The page's file can't be read.

An address that names no page, an anchor that names no section, and a page file
that can't be read, also log a warning that names the documentation app and the
address, so a mistyped address does not fail without a trace. The warning comes
from the `logger` of `mvp_sphinx.mounted`, so a project's `LOGGING` setting
can route it by that name. A page with nothing to show, such as one holding only
a table of contents, gives an extract that is false, so an `if extract` check handles
it the same way. In every case the view renders as if it had set no `page_info`.

#### Placing a page from a template

A template can place a page or a section itself, with no view code. Load the
package's template tags and name the documentation app by its URL namespace,
`docs` unless you set another, then the address as `page_extract` takes it:

```django
{% load mvp_sphinx %}

{% page_extract "docs" "reference/accounts#sharing" %}
```

The tag places the extract's content, or nothing at all in every case where
`page_extract` returns `None` or an extract with nothing to show. The address can
be a variable from the context as well as a string.

To use the title or the address too, bind the extract to a name with `as`. The
name holds the extract, or an empty string when there is none, so `{% if %}`
tells the two apart:

```django
{% page_extract "docs" "reference/accounts#sharing" as sharing %}
{% if sharing %}
  <h2>{{ sharing.title }}</h2>
  {{ sharing }}
  <a href="{{ sharing.url }}">Open the full page</a>
{% endif %}
```

The tag asks the documentation app's reader rule about the template's `request`,
so the template's settings need the `django.template.context_processors.request`
context processor. A template rendered without
`request`, and a namespace under which no documentation app is mounted, raise
`ImproperlyConfigured`: both are mistakes in the code rather than the
documentation, so they fail where you will see them.

### Giving an AI assistant the guides

If your project runs an MCP server with [django-mcpz](https://pypi.org/project/django-mcpz/),
a documentation app can give its guide to the assistant that connects to it.
Pass your server as `mcp_server` where you create the app:

```python
# yourproject/mounted.py
from django.conf import settings
from django_mcpz.server import MCPServer, public

from mvp_sphinx.mounted import DocumentationApp

server = MCPServer(name="yourproject", version="1.0", auth=public)

guide = DocumentationApp(
    build_dir=settings.BASE_DIR / "docs" / "_build" / "json",
    description="How to use the site, for the people who use it.",
    mcp_server=server,
)
handbook = DocumentationApp(
    build_dir=settings.BASE_DIR / "handbook" / "_build" / "json",
    name="Staff handbook",
    description="How the team runs the site day to day.",
    namespace="handbook",
    mcp_server=server,
)
```

The server now lists two tools for each guide, a search and a read, named from
the app's `namespace`:

| Namespace | Search tool | Read tool |
|-----------|-------------|-----------|
| `docs` (the default) | `search_guides` | `read_guide` |
| `handbook` | `search_handbook_guides` | `read_handbook_guide` |

A hyphen or a full stop in the namespace becomes an underscore, so `staff-guide`
gives `search_staff_guide_guides`. Each tool's description holds the app's
`description`, or its `name` when it has none, so the assistant can tell the
guides apart. Both tools are read-only. A guide created without `mcp_server`, the
default, stays out of the assistant's reach, and a project that never passes one
never imports django-mcpz.

django-mcpz must be installed to create a server, and the package adds nothing
to your requirements for it. Two apps with the same namespace on one server
raise `ImproperlyConfigured`, because the second tool name is taken.

The tools follow the rules a page does. The app's `check` is asked about the
assistant's request, which django-mcpz authenticates and gives a user, and a
reader it excludes gets an error saying the guide is not available to them. The
language is the one Django has chosen for that request, with the same fallbacks as
a page.

Search returns `{"results": [{"title", "path", "passage"}]}`, where `path` is the
page's path below the app's prefix, with `#anchor` when the match is in a
section. Read takes that path, or the page's address on the site with or without
host, anchor or trailing slash, and returns the whole page as Markdown, headed by
its title, whatever the anchor names. Given no page it returns the guide's contents as a nested list of
`[title](path)`, the front page first as `index`. A link to a page of the same
guide becomes that page's path, so the assistant can pass it straight back to
read. Images, downloads, pages of another guide and links elsewhere become full
addresses. Reading an address that belongs to another guide on the same server
gives an error naming that guide's read tool.

Pages are converted from the docs build by `mvp_sphinx.markdown.to_markdown(body,
link)`, which you can call yourself. `body` is a page's body as Sphinx wrote it,
and `link` is called with every link and image address in it and returns the
address to write in its place. It uses only the standard library.

## Public surface

These are the names a project can use, grouped the way a project meets them.

### Installed app and Sphinx extension

- `mvp_sphinx` is the Django app. Add it to `INSTALLED_APPS` after `mvp`.
- `mvp_sphinx.navigation` is the Sphinx extension. It writes `navigation.json`
  into a JSON build and adds the `live-example` directive.
- `mvp_sphinx/tailwind/index.css` is the Tailwind source file a project's
  Tailwind build imports so the classes the package writes are produced.
  `MvpSphinxConfig.tailwind_css` names it for django-mvp's `mvp_tailwind` command.

### The sidebar renderer

- `mvp_sphinx.renderers.SidebarRenderer` is django-mvp's sidebar renderer, drawing
  each page of the contents with the toggle that opens it. Name it as the
  `sidebar` renderer in `FLEX_MENUS`, as the quickstart does.
- `mvp_sphinx.checks.check_sidebar_renderer` is the system check that refuses
  another renderer, with the error `mvp_sphinx.E001`. A subclass of
  `SidebarRenderer` passes it.

### The documentation app

- `mvp_sphinx.mounted.DocumentationApp` serves one docs build under the prefix
  you mount it at. Its keyword options are `build_dir` (required: a folder, or a
  function of the request that returns one), `source_dir`, `name`, `icon` (which
  also marks the front page in the breadcrumbs), `namespace`, `view_class`,
  `check`, `edit_url`, `preview_image`, `mcp_server` and `description`.
  `description` comes from
  django-mvp's `MountedApp`, and the assistant's tools carry it so it can tell
  the apps apart.
- `edit_address(source)` returns where a page's source file is edited, from
  `edit_url`, or `""` when the app has no `edit_url` or the page no source.
- `preview_image` is the address of the image every page's link preview shows,
  absolute or starting with a slash, or `""` for none. See "Giving previews an
  image".
- `build_dir_for(request)` returns the folder that serves `request`.
- `menu_item()`, inherited from django-mvp's `MountedApp`, returns the entry to
  add to your own menus.
- `menu` is the app's `DocumentationMenu`, which draws the contents as the app
  sidebar.
- `page_extract(address, request)` returns a page of the build as a
  `PageExtract`, or `None`. See "Showing a page somewhere else".
- `page_markup(address, request)` returns the same page as a `PageMarkup`, with
  `title`, `url` and `markup`: the body without its title and with its links
  leading under the app's prefix, before any styles are put round it. It returns
  `None` where `page_extract` does. `page_extract` and the assistant's read tool
  are built on it.
- `mcp_server` is the django-mcpz server the app adds its search and read tools
  to, or `None`. See "Giving an AI assistant the guides".
- Its URL names are `<namespace>:front_page`, `<namespace>:page` (which takes
  `path`), `<namespace>:search` and `<namespace>:branch`, which the toggles
  fetch an entry's pages from.
- `address(path, anchor="")` returns the address of a page of the app, at a
  section when `anchor` is given. `path` is the page's address below the app's
  prefix, `""` for the front page.
- `sitemap()` returns a new `mvp_sphinx.sitemaps.DocumentationSitemap` listing
  the app's pages, for a project's sitemaps: `{"docs": docs.sitemap}`. See
  "Listing the pages in your sitemap".
- `search_kind` is the name of the app's kind in django-mvp's site search, and
  `in_site_search()` says whether the site's search stands in for the app's own.
  See "In the site's search".

### The assistant's tools

- `mvp_sphinx.integrations.mcpz.GuideTools(app, server)` registers a documentation
  app's search and read tools on a django-mcpz server. `DocumentationApp` creates
  one when it is given `mcp_server`, so a project does not. `GuideTools.names(namespace)`
  returns the two tool names.
- `SearchArgs` (`query`) and `ReadArgs` (`page`) are the arguments the two tools
  take, and the shape of their input schemas.

### Markdown

- `mvp_sphinx.markdown.to_markdown(body, link)` returns a page body as Markdown.
  `link` is called with every link and image address and returns the address to
  write in its place.

### Template tags

- `{% load mvp_sphinx %}` loads them.
- `{% page_extract namespace address %}` places a page or a section of the
  documentation app mounted under `namespace`, and `{% page_extract namespace
  address as name %}` binds it instead. See "Placing a page from a template".

### Management command

- `build_docs` runs the Sphinx JSON build from each documentation app's
  `source_dir` into its `build_dir`. It takes the namespaces of the apps to
  build, and builds every app that has a `source_dir` when given none. An app
  whose `build_dir` is a function is left out, and naming one is an error.

### Views

- `mvp_sphinx.views.PageView` renders a page. Subclass it and pass the subclass as
  `view_class` to change how a page is drawn. A subclass may override
  `template_name`, `get_context_data()`, `get_page_title()`, `get_meta_tags()`,
  `get_headings()`,
  `get_neighbour(key)` (`key` is `"prev"` or `"next"`), `get_breadcrumbs()` and
  `get_edit_url()`. The breadcrumbs are left in
  `page.breadcrumbs` for django-mvp's header to draw, the front page's step
  carrying the app's `icon`. The front page's `page.breadcrumbs` is empty, so its
  header draws no trail.
- `mvp_sphinx.views.SearchView` renders the results of a search.

### Building blocks

For a custom view or template:

- `mvp_sphinx.docs_build.DocsBuild(root)` reads a docs build and never looks
  outside it. `page(path)` returns a page's data or `None`, `file(path)` returns
  an image or download under `_images/` or `_downloads/` or `None`, and
  `navigation()` returns the entries of `navigation.json` or `None`,
  `front_page_title()` returns the root document's title it records or `None`,
  `navigation_file()` returns the whole file or `None`, and `trails()` returns
  the titles above each page in the contents, by the page's address.
- `mvp_sphinx.preview_tags.PreviewTags` works out a page's preview tags from the
  request, its title, the tags its author wrote, the site's name, its front matter
  and the app's preview image. `canonical_url` is the page's absolute address
  without its query string, and `tags()` returns the attributes of each tag to
  write, leaving out any the author wrote.
- `mvp_sphinx.menus.DocumentationMenu` turns a build's navigation file into the
  sidebar menu. `front_page` is the front page's entry, `front_page_url(request)`
  is the address it links to, and `contents` lists the entries the last rebuild
  read from the file. It is a django-flex-menus `Menu`, so `append(item)`,
  `extend(items)` and `insert(item, position)` add your own entries to it, as
  "Adding your own entries to the sidebar" does.
- `mvp_sphinx.meta_tags.MetaTags`, through `MetaTags.from_markup(markup)`, turns
  a page's `metatags` value into the attributes of each `<meta>` tag, one dict per
  tag.
- `mvp_sphinx.headings.PageHeadings`, through `PageHeadings.from_toc(toc)`, turns a
  page's `toc` value into nested headings.
- `mvp_sphinx.page_body.has_maths(markup)` says whether a page body holds maths.
- `mvp_sphinx.search.DocsSearch(build)`, given a `DocsBuild`, searches it.
  `results(query)` lists the pages that hold every word of `query`, best match
  first, each with its `title`, `path`, `anchor` and `passage`, or returns `None`
  when the build has no usable search data.
- `mvp_sphinx.mounted.DocumentationPages(namespace)` is the function the site's
  search calls for the documentation app mounted under `namespace`. Called with
  the query and the request, it returns django-mvp `Result`s. Each app registers
  its own, so a project never builds one.
- `mvp_sphinx.search.PageText`, through `PageText.text(markup)`, gives the text a
  reader sees in a page body, with its whitespace collapsed.
- `mvp_sphinx.examples.LiveExamples`, through `LiveExamples.parts(body)`, splits a
  rewritten page body into the markup and the live examples in it, in order.
  Each part is `{"html": ...}` or `{"example": ...}`, and an example holds its
  `id`, `title`, `address`, `available` and `sources`. `PageView` passes the
  result to the template as `body_parts`. `mvp_sphinx.examples.ExampleReader` is
  the parser `parts` reads with, and nothing a project needs to build.

### Templates a project may override

- `mvp_sphinx/base.html` is the base of `page.html` and `search.html`. It extends
  your `base.html`, puts the search button
  in the top bar in the `mvp_sphinx.search_toggle` block, and loads the shortcut
  script in `extra_js`. It leaves that block out when `site_search` is true.
- `mvp_sphinx/contents/entry.html` draws one page of the contents in the sidebar.
  Extend it and fill the `mvp_sphinx.entry_end` block to put something of your own
  in each entry, as "Adding something to each entry" does.
- `mvp_sphinx/page.html` draws a page. It receives `body`, `body_parts`,
  `has_examples`, `has_maths`, `theme_stylesheet`, `meta_tags`, `edit_url`,
  `headings`, `previous_page`, `next_page`, `canonical_url`, `preview_tags`,
  `search_url`, `site_search` and `page_data`. It has the `title`, `head`, `styles`,
  `content` and `extra_js` blocks, and inside `content` the `mvp_sphinx.page_header`
  block, the row above the page's title. It writes the canonical link and
  `preview_tags` in `head`, then `meta_tags` at its end, and holds the page's body in an element with the `daisy-sphinx-content`
  class.
- `mvp_sphinx/example.html` is the base for a page of your site that a documentation
  page shows as a live example. It extends your `base.html`, draws no shell, and has
  the `content` block.
- `mvp_sphinx/search.html` draws the results. It receives `query`, `results`,
  `search_url` and `site_search`, and has the `title` and `content` blocks. `results` is `None` when
  the build has no search data, and otherwise a list of the pages found, each with
  its `title`, `passage` and `href`.

### Components

Use these in your own templates as `<c-mvp_sphinx.on_this_page />` and so on:

- `mvp_sphinx.on_this_page` draws a page's headings as a column beside the page
  from 1280 pixels wide, as django-mvp's side panel. It takes `headings`.
- `mvp_sphinx.on_this_page_panel` draws them as a closed panel for a narrower
  screen, hidden from 1280 pixels wide. It takes `headings`.
- `mvp_sphinx.heading_list` draws nested headings as a list. It takes `headings`.
  Each list has the `mvp-sphinx-toc-list` class and each link `mvp-sphinx-toc-link`.
- `mvp_sphinx.edit_link` draws the "Edit this page" pencil. It takes `href` and
  draws nothing without one.
- `mvp_sphinx.page_links` draws the links to the previous and next page. It takes
  `previous` and `next`.
- `mvp_sphinx.search_form` draws the search box on the results page. It takes
  `action` and `query`.
- `mvp_sphinx.search_toggle` draws the search button drawn like a field and the
  search box it opens. It takes `action` and `id`.
- `mvp_sphinx.search_icon` draws the icon-only search button and the search box it
  opens. It takes `action` and `id`.
- `mvp_sphinx.search_modal` draws the search box as a dialog, closed until a button
  names its `id`. It opens a quarter of the way down the window. It takes `action`
  and `id`.
- `mvp_sphinx.live_example` draws one live example, the frame and its source. It
  takes `example`, one `{"example": ...}` part from `LiveExamples.parts`.

### Static files

- `mvp_sphinx/page.css` sets the reading width and surfaces that sphinx-daisyui's
  page-body stylesheet takes from its host, and lays out the edit-link row and
  "On this page". Every page of a documentation app loads it, after the theme's
  stylesheet.
- `mvp_sphinx/toctree.js` opens and closes the contents lists inside a page's body.
  Every page of a documentation app loads it.
- `mvp_sphinx/contents.css` and `mvp_sphinx/contents.js` style the sidebar's
  contents and open an entry's toggle. `SidebarRenderer` loads them, so a project
  that overrides a template keeps them by keeping the renderer.
- `mvp_sphinx/on_this_page.js` marks the heading being read in "On this page" and
  closes the panel when a heading is followed from it. A page with headings loads
  it.
- `mvp_sphinx/maths.js` holds the settings for the maths typesetting. A page
  with maths loads it before the library.
- `mvp_sphinx/search.js` opens the search box with Ctrl+K, or ⌘K on a Mac. Every
  page of a documentation app loads it.
- `mvp_sphinx/example.css` sizes the live example's frame and its source. A page
  with an example loads it.

### Settings

The package has no setting of its own, and everything is configured on the
`DocumentationApp`. It reads two of django-mvp's: `MVP_CONFIG["layout"]["navbar"]["end"]`
and `MVP_CONFIG["search"]["kinds"]`, to decide whether the site's search stands in
for an app's own. See "In the site's search".

Anything not listed here is internal and may change without notice.

## Contributing

Standards for this repository live in
[CONSTITUTION.md](https://github.com/django-mvp/django-mvp-sphinx/blob/main/CONSTITUTION.md),
and the vocabulary to use in issues and commits lives in
[CONTEXT.md](https://github.com/django-mvp/django-mvp-sphinx/blob/main/CONTEXT.md).

```bash
uv sync
uv run pytest
uv run pre-commit install
```

The test of the Tailwind source file installs Tailwind and daisyUI from npm and
builds the file, so it needs Node and the network. It is skipped where `npm` is
not installed.

### The demo

`demo/` is a Django project on django-mvp's application shell, for looking at this
package in a browser while you work on it. It serves a user guide of its own and a
second guide for staff, each through a documentation app, and the guides between
them hold every state this package draws.

The guides' builds are not committed, so build them before you start the server.
`build_docs` is the package's own
[management command](https://github.com/django-mvp/django-mvp-sphinx#building-with-a-management-command),
and it builds both of the demo's guides:

```bash
uv sync
uv run python manage.py migrate
uv run python manage.py seed_demo
uv run python manage.py build_docs
uv run python manage.py runserver
```

Then open <http://127.0.0.1:8000/docs/> for the user guide. Its sidebar reaches every
page, and ends with an entry the demo adds itself: a link to the staff guide, drawn
for staff only. After you edit a page under `demo/docs/`, run `build_docs docs` and
reload, with no restart. Until a build exists, every address under `/docs/` answers 404.

`seed_demo` made three accounts, all with the password `password`:

- `regular.user@example.com` is signed in but not staff.
- `staff.user@example.com` is staff.
- `super.user@example.com` is a superuser, and staff too.

The search in the top bar is django-mvp's search for the whole site, with each
guide as a kind of result in it, at <http://127.0.0.1:8000/search/>.

Only the staff and superuser accounts can open the staff guide at
<http://127.0.0.1:8000/staff-guide/>. Everyone else is asked to sign in or is shown
the forbidden page, and the sidebar has no entry for them. The command refuses to run
unless `DEBUG` is on.

## Changelog

See [CHANGELOG.md](https://github.com/django-mvp/django-mvp-sphinx/blob/main/CHANGELOG.md).

## License

MIT. See [LICENSE](https://github.com/django-mvp/django-mvp-sphinx/blob/main/LICENSE).
