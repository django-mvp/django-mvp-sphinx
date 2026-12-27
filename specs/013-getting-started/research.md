# FS-013 research

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/005-readme-quickstart/research.md (the whole file: its opening line and R1 to R5)

Each section below keeps its own numbers, and every one of them belongs to old specification 005 (getting a project from install to a working docs page by following the README, written for issue #8), the one this spec was built from and named in each section's "From 005." line: a D-number is one of its decisions (the table's rows are its decisions 1 to 8), an R-number from R1 to R5 a section of its research, an FR- or SC-number one of its requirements or success criteria, "US1" to "US3" or "User Story n" one of its stories, which are not this spec's US-numbers, a DR-number a finding of the review of its plan, a CORR-number a finding of the review of its code, and a T-number a task in its task list. A file named beside the text (`plan.md`, `tasks.md`) belonged to that specification's own folder. Where the text names other old specifications by their "FS-0NN" numbers, FS-001 (serving pages), FS-002 (the contents in the sidebar), FS-006 (who can read the documentation) and FS-007 (search) mean the specs that carry those numbers now. Issue numbers are this repository's: #4 to #7 are serving pages, the contents, headings and links, and theme-styled content (FS-001 to FS-004), #8 this feature, #9 who can read (FS-006), #10 search (FS-007), #11 the build command (FS-010), and #12 and #13 later features of the roadmap. Roadmap items (R4, R7) are those of `docs/ROADMAP.md`, and an "Article" is an article of `CONSTITUTION.md`. The findings were read when the plan was written; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Where the findings were read

From 005.

Premises read from origin/main at f8d30be (FS-001 to FS-004, FS-006, FS-007 merged), django-mvp
0.25.0 and django-flex-menus 0.4.6 as installed in the development environment.

## The package's public names

From 005.

### R1. The package's public names today

Module-level public names in `mvp_sphinx/`:

- `mounted.DocumentationApp` (attributes `name`, `icon`, `namespace`, `build_dir`, `view_class`,
  `urls`, plus `check` and `menu_item()` from django-mvp's `MountedApp`). URL names under its
  namespace: `front_page`, `search`, `page` (path converter `path`).
- `views.PageView`, `views.SearchView`.
- `docs_build.DocsBuild`, `menus.DocumentationMenu`, `headings.PageHeadings`,
  `page_body.BodyRewriter`, `search.DocsSearch`, `search.PageText`.
- `navigation`: `NavigationWriter`, `write_navigation`, `setup`. The module is the Sphinx
  extension, and these three are what Sphinx calls.
- `apps.MvpSphinxConfig`.
- Templates: `mvp_sphinx/page.html`, `mvp_sphinx/search.html`. Components under
  `cotton/mvp_sphinx/`: `heading_list`, `on_this_page`, `page_links`, `search_form`, and
  `example`, the cookiecutter's starter.
- Static: `mvp_sphinx/content.css`.
- No setting is read (`grep settings mvp_sphinx/*.py` finds none).

`example.html` is a placeholder. Its description says "Replace it with the first real component".
`tests/test_smoke.py::TestStarterComponent` says "Delete this class along with the starter component
it covers", and the demo overview's "The starter component" section is the only use.

## What the quickstart's steps rely on

From 005.

### R2. How a host's menu entry gets registered

`flex_menu.apps` calls `autodiscover_modules("menus")` in `ready()`, so every installed app's
`menus` module is imported at start-up. The demo imports its own `menus` explicitly in
`DemoConfig.ready` as well. A quickstart `menus.py` therefore works in any installed app with no
further wiring, and does not work in a package that is not an installed app. That is why the README
says "one of your installed apps".

### R3. A missing build, and a rebuild

`DocumentationApp.build_dir` is read per request (FS-001). With no build on disk, every address
under the prefix answers 404 and start-up is unaffected (README, *Several documentation apps*).
A rebuild into the same folder is served on the next request, contents included, because
`DocumentationMenu` re-reads `navigation.json` when its modification time changes (FS-002).

## The demo's user guide

From 005.

### R4. The demo guide today

`demo/docs/` holds the states US3 names, most of them on `content-tour.rst`: nine admonition
kinds, a generic and a nested one, `seealso`, version notes, four highlighted blocks, a plain block,
a wide table and a table in a list, a long code line, a scaled image and a figure, a glossary with
`:term:` references. `getting-started.rst` has an image and a `:download:` of `notes.txt`.
`tutorials/` is the nested branch. The front page has two captioned hidden toctrees and one
uncaptioned one. The prose, however, is about the package ("The extension writes the guide's
contents into the build"), which spec decision 3 rules out. The rewrite is of voice and page
arrangement. The states are already all present.

### R5. The prototype's guide

`demo/sphinx_docs/` on django-mvp `wip/sphinx-docs-in-sidebar` (246 lines): a guide for an invented
inventory site with *Getting started* (a nested *Signing in*), *Guides* (products, importing, a page
with a very long title) and *Reference* (settings, glossary). It is a model for shape and voice. Its
subject is not the demo site, so its text is not reused.
