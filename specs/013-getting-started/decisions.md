# FS-013 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/005-readme-quickstart/decisions.md (the whole file: its opening, "The feature's reading", the table of decisions 1 to 8, "Starting point for planning" and D9 to D18)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/005-readme-quickstart/spec.md (its Clarifications: the five questions and answers of the session of 2026-09-30)

Each section below keeps its own numbers, and every one of them belongs to old specification 005 (getting a project from install to a working docs page by following the README, written for issue #8), the one this spec was built from and named in each section's "From 005." line: a D-number is one of its decisions (the table's rows are its decisions 1 to 8), an R-number from R1 to R5 a section of its research, an FR- or SC-number one of its requirements or success criteria, "US1" to "US3" or "User Story n" one of its stories, which are not this spec's US-numbers, a DR-number a finding of the review of its plan, a CORR-number a finding of the review of its code, and a T-number a task in its task list. A file named beside the text (`plan.md`, `tasks.md`) belonged to that specification's own folder. Where the text names other old specifications by their "FS-0NN" numbers, FS-001 (serving pages), FS-002 (the contents in the sidebar), FS-006 (who can read the documentation) and FS-007 (search) mean the specs that carry those numbers now. Issue numbers are this repository's: #4 to #7 are serving pages, the contents, headings and links, and theme-styled content (FS-001 to FS-004), #8 this feature, #9 who can read (FS-006), #10 search (FS-007), #11 the build command (FS-010), and #12 and #13 later features of the roadmap. Roadmap items (R4, R7) are those of `docs/ROADMAP.md`, and an "Article" is an article of `CONSTITUTION.md`. The text was written before and while the feature was built; what the code does now is in the last section of this file, "Where the code differs".

## How these decisions were taken

From 005.

Assumptions made while specifying this feature, where issue #8 left a gap. Each was decided from
the repository's own documents (README, GOALS.md, CONSTITUTION.md, CONTEXT.md, docs/ROADMAP.md) and
the sibling issues #4 to #13.

### The feature's reading

A developer with a django-mvp project and a Sphinx source directory follows the README alone, from
install to a served front page with the contents in the app sidebar: install, one line of Sphinx
configuration, build, mount a documentation app, add its menu entry. The README lists every name a
host project can use. The demo project serves a user guide written for the demo site, covering every
state that #4 to #7 draw. Nothing new is added to serving, navigation or styling.

## Where issue #8 was silent

From 005.

### Decided

| # | Where #8 was silent | Decision | Why it holds |
|---|---|---|---|
| 1 | How the quickstart builds the docs | Sphinx's JSON builder, run directly | A build command is #11 (R7, aspirational) and has not shipped. Documenting it early would break Article VI |
| 2 | Whether the quickstart teaches Sphinx | No. It starts from an existing Sphinx source directory and names Sphinx's own way to create one | The README is for someone deciding whether to install this (Article VI). Sphinx has its own documentation |
| 3 | What the demo's user guide is | A user guide for the demo site, not documentation of this package | User guides for a site's users are the package's first audience (README, *Scope & philosophy*). The package's documentation stays the README |
| 4 | Where the demo's docs build comes from | Built by the README's demo instructions with the step the quickstart teaches, not committed to the repository | The demo then exercises the documented path. A committed build goes stale the moment its sources change |
| 5 | What the public surface list covers | What exists when this feature merges. #9, #10 and #11 each add their own entries | The constitution requires every public change to update the README in the same pull request |
| 6 | Which states the demo must show | Contents groups, a page with pages of its own, a long page with many headings, previous and next links, each admonition kind, code, a wide table, an image, a download, a glossary, cross-references, and a missing page | These are the states #4 to #7 name. The demo is where each one is looked at |
| 7 | Whether the demo covers access control or search | No | Both are later features (#9, #10), and their own specs decide what the demo shows |
| 8 | Order of this feature | Built after #4, #5, #6 and #7 | It describes what they deliver. The issue's footer already records the dependency |

## How the quickstart builds the docs, and what it teaches

From 005.

### Clarification, session 2026-09-30

- Q: How does the quickstart build the docs, with Sphinx directly or with a management command?
  → A: With Sphinx's own JSON builder, run however the project already runs commands. A build
  command is #11, not yet delivered, and the README does not mention it until it ships.

### Clarification, session 2026-09-30

- Q: Does the quickstart teach how to start a Sphinx project from nothing? → A: No. It starts from
  a project that has a Sphinx source directory, and for a project without one it names Sphinx's own
  way of creating it, without repeating Sphinx's documentation.

### D11. The quickstart's app module reads `settings.BASE_DIR` from `django.conf` (while planning)

**Ambiguous:** The README's example imported `BASE_DIR` from `yourproject.settings`, and the demo
does the same.

**Chosen:** The quickstart imports `from django.conf import settings` and uses
`settings.BASE_DIR`. The demo keeps its own import.

**Why:** FR-002 asks for code that runs with only names and paths changed. A project whose settings
are split into a package (`settings/base.py`) has no `yourproject.settings.BASE_DIR` to import, but
every project has `django.conf.settings`.

**ADR:** none — an example's wording.

## What the public surface list holds

From 005.

### Clarification, session 2026-09-30

- Q: Does the public surface list cover what later features will add? → A: No. It lists what exists
  when this feature merges. Each later feature that adds to the public surface adds its own entries,
  as the constitution requires of every public change.

### D9. No spec-against-spec re-read, and what "not shipped yet" now covers (while planning)

**Ambiguous:** No feature had been recorded as delivered since this spec was written, so it was not re-read against later specs. But
the spec was written before #9 (who can read the docs, FS-006) and #10 (search, FS-007) were built,
and US2's third scenario gives both as examples of features not yet shipped.

**Chosen:** Both have shipped and are on main, so the README describes them, and the public surface
lists what they added. The only feature in scope of FR-010 now is #11, the build command, which the
README does not mention.

**Why:** The spec's own clarification decides it: the list covers "what exists when this feature
merges", and each later feature documents itself. The examples in US2.3 were true when written. The
rule they illustrate is unchanged.

**ADR:** none — a reading of this feature's spec, nothing downstream inherits it.

### D10. Public means listed, and the Sphinx and Django hooks are internal (while planning)

**Ambiguous:** SC-003 needs an exact list, and several module-level names (`NavigationWriter`,
`write_navigation`, `setup`, `MvpSphinxConfig`) are importable without being anything a host calls.

**Chosen:** The public surface section lists what a host project mounts, passes, subclasses,
overrides, adds to `conf.py` or may call from a view or template of its own (plan, *Public
surface*). The extension's hooks and the app config are internal. The section ends by saying that
anything unlisted is internal.

**Why:** A host never calls those four names. Sphinx and Django do. Listing them would make internal
plumbing part of the compatibility promise of Article XI.

**ADR:** none — the list itself is the record, and it lives in the README.

### D12. The starter component is removed, with its test class (while planning)

**Ambiguous:** `mvp_sphinx/templates/cotton/mvp_sphinx/example.html` is the project template's
placeholder component. It is a public name that exists, so SC-003 either lists it or it goes.

**Chosen:** It goes, with `TestStarterComponent` and `EXAMPLE_TAG` in `tests/test_smoke.py` and the
demo overview's section that shows it. This is a declared edit of a pre-existing test, authorised for
T002 only. The CHANGELOG records the removal.

**Why:** The test class says "Delete this class along with the starter component it covers", and the
component says "Replace it with the first real component". Four real components now exist. Listing a
placeholder as supported surface would be the kind of accident the public surface list exists to
prevent. Version 0.0.1, nothing depends on it, no alias kept.

**ADR:** none — removing a template placeholder, no design content.

### D16. One word in a search test changes with the starter component's removal (during implementation, US2)

**Ambiguous:** `TestSearchResults.test_a_word_only_in_the_hosts_pages_lists_nothing` (FS-007) picks
the word "starter" because the demo overview carried it. D12 removes that section, so the test's
premise check fails. Editing it is outside the D12 authorisation, and the work stopped
there, as it should.

**Chosen:** The word changes to "demonstration". It is on the overview page and in no page
of the search fixture, so the test asserts exactly what it asserted before. Nothing else changes.

**Why:** The test's subject is "a word only on the host's pages", not that word. A one-word change
with no design content does not justify handing the story back. It is recorded here as a declared edit of a
pre-existing test.

**ADR:** none — a fixture word in one test.

### D18. The review's fixes, made directly (review of the code)

**Ambiguous:** The first review of the code approved with one medium finding and two lows. CORR-001: the
public surface named `DocsBuild`, `DocsSearch` and `PageText` without the members a host calls, so
the closing "anything not listed is internal" made those members internal. CORR-002: `PageView` is
the documented extension point but no overridable member was listed. CORR-003: the templates'
`title` block was missing. A note also flagged one demo-guide sentence ("clear of the top bar")
that nothing had checked.

**Chosen:** The README was edited directly. `DocsBuild(root)` with `page`, `file` and
`navigation`; `DocsSearch(build)` with `results(query)` and the keys of each result;
`PageText.text(markup)`; `PageView`'s overridable `template_name`, `get_context_data`,
`get_page_title`, `get_headings`, `get_neighbour` and `get_breadcrumbs`; and the `title` block of
both templates. Each was checked against its docstring. The guide sentence now says only what
following the link does.

**Why:** Each fix is a sentence of documentation with no design content, small enough to make
directly. Handing it back would have cost more than the edits.

**ADR:** none — documentation corrections.

## The demo's user guide

From 005.

### Clarification, session 2026-09-30

- Q: Is the demo's user guide the package's own documentation? → A: No. It is a user guide for the
  demo site, written the way a host project would write one for its users, which is the package's
  first audience. The package's own documentation stays the README.

### Clarification, session 2026-09-30

- Q: Where does the demo's docs build come from? → A: The README's demo instructions build it with
  the same step the quickstart teaches, so the demo exercises the path the README documents. Serving
  in the demo still never builds.

### Starting point for planning

A working prototype exists on the `wip/sphinx-docs-in-sidebar` branch of
[django-mvp/django-mvp](https://github.com/django-mvp/django-mvp/tree/wip/sphinx-docs-in-sidebar).
Its `demo/sphinx_docs/` directory is a small user guide for an invented inventory site, with
contents groups, a nested page and a long page title, and is a reasonable base for the demo's user
guide. It was built inside django-mvp on top of django-sphinx-view. This package owns its own view
instead, so its configuration line and mount will differ from the prototype's.

### D13. The demo guide is rewritten in the demo site's voice, and the prototype's text is not reused (while planning)

**Ambiguous:** The demo guide already shows every state US3 names, but its prose describes the
package (the extension, the build). The prototype's guide describes an invented inventory site.

**Chosen:** Rewrite the pages as a user guide for the demo site as it exists: signing in with the
demo accounts, finding your way around, the staff guide, and a reference part. Every state keeps its
place (plan, *The demo's user guide*). The prototype gives shape and tone only.

**Why:** Spec decision 3: the demo guide is what a host project would write for its users, the
package's first audience. A guide about an inventory site that isn't there would read like filler,
and a guide about the package duplicates the README.

**ADR:** none — demo content, not distributed.

## How the work was split, placed and reviewed

From 005.

### D14. Built in two parts: US1 and US2 together, then US3 (while planning)

**Ambiguous:** The work is normally built one story at a time.

**Chosen:** US1 and US2 are built together, because both restructure the README and would
conflict in parallel. US3 is built second, after both are accepted. Each story is still
accepted on its own.

**Why:** FS-007 precedent (US2 and US3 built together). It saves starting afresh on a file the two
stories share, and loses no separate acceptance.

**ADR:** none — how the work was organised.

### D15. Design review: approved, seven findings carried into the plan (review of the plan)

**Ambiguous:** The review of the plan approved it with two medium and five low findings (none
critical or high), so nothing forces a re-plan.

**Chosen:** DR-001 (step 5's file is an installed app's `menus.py`), DR-002 (groups and pages
asserted on the processed menu tree, not on markup), DR-003 (the `render` fixture goes with the
starter component), DR-004 (build through `build_main` with step 3's arguments, not a subprocess),
DR-005 (no CHANGELOG *Removed* line for a component that was never released) and DR-006 (the
templates' blocks, class and context are listed) are applied to `plan.md` and `tasks.md`. DR-007 is
declined: it asks to narrow the list to `PageView` and `BodyRewriter.rewrite`, but the README on
main already invites a host to call `PageHeadings.from_toc`, `BodyRewriter.rewrite` and to
subclass `PageView`, and FS-002 and FS-007 named `DocumentationMenu`, `DocsBuild`, `SearchView`,
`DocsSearch` and `PageText` as new public names under Article XI. Narrowing now would withdraw what
earlier features promised. The review's notes on one `BASE_DIR` idiom and the `-W` wording are
applied too.

**Why:** Each applied remedy is an edit to the plan, checked against the
finding's evidence. The declined one would change the promise of shipped features, which is not
this feature's call.

**ADR:** none — review disposition local to this feature.

### D17. `TestQuickstart` lives in `tests/test_mounted.py` (during implementation, US1)

**Ambiguous:** The quickstart test was first put in `tests/test_quickstart.py`. The
check of the repository's standards flags it: the file mirrors no source module, and the testing standard puts a
cross-cutting test in its subject's module.

**Chosen:** The class was moved, its fixtures and helpers into `tests/test_mounted.py`, as
`DocumentationApp` is what the quickstart sets up and mounts. The fixture and constant names gained
a `quickstart` prefix so they do not read as the module's own. The tests themselves are unchanged.

**Why:** It follows the repo's own standard, where declaring a non-mirror exception would bend it.
Moving a test written in this story is not an edit of a pre-existing test.

**ADR:** none — test placement.

## Where the code differs

Checked against the code and the README at the source commit. Each point names the text above it corrects and what the code does instead.

### The build command has shipped

- **The README describes `build_docs`** (the clarification on how the quickstart builds the docs, decision 1 of the table, D9: "The only feature in scope of FR-010 now is #11, the build command, which the README does not mention"). The command shipped in v0.1.0 (FS-010). The quickstart still builds with `sphinx-build -b json docs docs/_build/json` in step 3, and the same step now says that once the docs are mounted `python manage.py build_docs` can run the build, linking "Building with a management command".
- **The demo is built with `build_docs`** (the clarification on where the demo's build comes from, decision 4, FR-013: "with the same step the quickstart teaches"). README "The demo" runs `uv run python manage.py build_docs`, which builds both of the demo's guides from their `source_dir`, and the user guide once for each language it has catalogues for (FS-011). The command is the one the quickstart's step 3 points to.

### The quickstart's steps

- **Five steps still, with more in two of them** (SC-002: "install, one line of Sphinx configuration, build, mount, menu entry"). Step 1 also names `mvp_sphinx.renderers.SidebarRenderer` as the `sidebar` renderer in `FLEX_MENUS` (ADR 0006, FS-002), and says how the project's Tailwind build gets the package's classes from `mvp_sphinx/tailwind/index.css`, named by `MvpSphinxConfig.tailwind_css` (FS-001). Step 2 adds two lines to `conf.py`, the extension and `html_theme = "daisyui"` (ADR 0009, FS-004). Still no template is written.
- **The quickstart imports `settings.BASE_DIR` as D11 chose** (README step 4), and the demo keeps its own import (`demo/mounted.py`: `from demo.settings import BASE_DIR`).
- **A rebuild is noticed by the navigation file's modification time, size and inode** (R3: "re-reads `navigation.json` when its modification time changes"). `DocumentationMenu.refresh` (`mvp_sphinx/menus.py`) compares `DocsBuild.navigation_stamp()`, which returns the file's `st_mtime_ns`, `st_size` and `st_ino`.
- **The README's requirements name older django-mvp versions than the package requires.** README "Requirements" says django-mvp 0.35.0 or later and "Before you start" 0.30.1 or later, while `pyproject.toml` requires `django-mvp>=0.51.0,<0.53`.
- **Sphinx comes with the package** (FR-004: "Sphinx is needed only where the docs are built"). Serving still never imports Sphinx (FS-001), and the README says so, but the package depends on sphinx-daisyui, which depends on Sphinx, so it is installed wherever the package is. FS-001 records the question.

### The public surface

- **The list has grown with every feature since, and its first state is gone** (R1). `content.css`, `BodyRewriter` and `Equation` were removed when pages came to be drawn with the sphinx-daisyui theme (CHANGELOG v0.10.0, ADR 0009); `has_maths` stays. The components are now `on_this_page`, `on_this_page_panel`, `heading_list`, `edit_link`, `page_links`, `search_form`, `search_toggle`, `search_icon`, `search_modal` and `live_example`; the templates `mvp_sphinx/base.html`, `page.html`, `search.html` and `example.html` (the base for a live example's page, not the starter component D12 removed); and the static files `page.css`, `on_this_page.js`, `maths.js`, `search.js` and `example.css`.
- **The package reads settings now** (R1: "No setting is read"). README "Settings" says it reads two of django-mvp's, `MVP_CONFIG["layout"]["navbar"]["end"]` and `MVP_CONFIG["search"]["kinds"]` (FS-007), and has none of its own.
- **The list leaves out some names a project uses**, against SC-003. Among them: `mvp_sphinx.renderers.SidebarRenderer` and its check `mvp_sphinx.E001`, which the quickstart's step 1 asks for; `mvp_sphinx/tailwind/index.css` and `MvpSphinxConfig.tailwind_css`, which step 1 also names; the `<namespace>:branch` URL name; the `description` option the assistant's tools read; `DocumentationMenu.append`, `extend` and `insert` ("Adding your own entries to the sidebar"); the `mvp_sphinx/contents/entry.html` template and its `mvp_sphinx.entry_end` block ("Adding something to each entry"); and the static files `toctree.js`, `contents.css` and `contents.js`.
- **The members D18 added are still listed, with more** (README "Building blocks" and "Views"): `DocsBuild` also has `front_page_title()`, `navigation_file()` and `trails()`, and `PageView` also `get_meta_tags()` and `get_edit_url()`.
- **The search test D16 changed is in `tests/test_views.py`** (D16: `TestSearchResults.test_a_word_only_in_the_hosts_pages_lists_nothing`), as `tests/test_views.py::TestSearchResults::test_a_word_only_in_the_hosts_pages_lists_nothing`, with the word "demonstration" from the overview page.

### The demo

- **The demo's user guide was rearranged after D13, and its pages of every kind of content are now the kitchen sink** (R4: `content-tour.rst`, `getting-started.rst`, `tutorials/`). The front page, `demo/docs/index.rst`, has the captioned groups "Using the site" (`first-visit/`, `staff-guide`), "Reference" (`reference/`), "Page styles" (`kitchen-sink/index`) and "Live examples" (`examples/`), then the uncaptioned `about` and `help/index`. The kitchen sink is a copy of sphinx-daisyui's, an index and nine pages (`typography`, `admonitions`, `code`, `tables`, `lists`, `media`, `design`, `api`, `deeper/index`), and the demo's glossary page, its page of notices and its reading-time page were removed with it (issue 146; CHANGELOG v0.10.0).
- **The demo covers who can read and search after all** (decision 7: "Whether the demo covers access control or search | No"). The specs for those features decided what the demo shows: a second guide for staff only (FS-006, its decision D12) and the site's search in the top bar with each guide as a kind of result (FS-007).
- **The demo also has a German guide and a language switcher**, which no decision here foresaw: the user guide carries German catalogues under `demo/docs/locales/de/`, `LANGUAGES` holds English, German and Italian, and the navbar holds django-mvp's language switcher posting to Django's `set_language` (CHANGELOG v0.11.0; FS-011).
- **The test of the quickstart reads a source of its own** (D17): `tests/test_mounted.py::TestQuickstart` with the fixtures `quickstart_source`, `quickstart_build_dir` and `quickstart`, the source `tests/sphinx/quickstart/` and the urlconf `tests/urls_quickstart.py`, which mounts the app under `help/guide/` with the namespace `quickstart`.
