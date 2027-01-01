# Roadmap — django-mvp-sphinx

**Date:** 2026-09-30

This document was designed against [GOALS.md](../GOALS.md). See also [CONTEXT.md](../CONTEXT.md) for domain terminology and [CONSTITUTION.md](../CONSTITUTION.md) for project standards.

## Versioning

Releases are gated on goal importance, not on a count of features.

| Version | Gate |
|---|---|
| `0.0.x` | Building toward the Essential goals. Pre-viable, expect churn, nothing published |
| `0.1.0` | All Essential goals delivered. The minimum usable release, and the first publish |
| `0.1.x` → `0.x` | Advancing the Expected goals, at whatever granularity the work takes |
| `1.0.0` | All Expected goals delivered. The complete, dependable release |
| `1.x` | Stable line: fixes and additive features only |
| `2.0` | The next major, where breaking changes go |

A goal is not one minor release: some take several, and one release can move
two. Once `1.0` ships, a breaking change never goes out as `1.x`. It waits for
the next major.

Aspirational goals may be developed against v2 or v1 as required.

## Essential goals: v0.1.0

Everything needed to reach a minimum usable release.

### R1 — Sphinx pages served in the application shell

*delivered in [#4](https://github.com/django-mvp/django-mvp-sphinx/issues/4) · advances G1, G3*

A host project mounts a `DocumentationApp` at a prefix of its choosing, points it
at its `sphinx-build -b json` output, and every page of that build is a page of the
site: inside the application shell, named in the browser tab, with breadcrumbs
back to the front page. The images and downloads pages link to are served, and
nothing else in the build is. Addresses without a trailing slash redirect,
unknown ones get the site's own 404, a missing build leaves the rest of the site
working, and serving never needs Sphinx installed. A project can name each app
and mount several side by side.

Advances G1 and G3.

### R2 — The contents in the app sidebar

*delivered in [#5](https://github.com/django-mvp/django-mvp-sphinx/issues/5), [#6](https://github.com/django-mvp/django-mvp-sphinx/issues/6) · advances G2, G1*

On every documentation page, every page is reachable from the app sidebar, so a
reader can reach any page and can always see where they are. It needs R1's
pages to navigate between.

**Deliverables:**

- Every page reachable from the sidebar, in contents groups named the way the
  docs name them
- A page with pages of its own has a toggle that opens them below it
- The current page marked, and its group open
- "On this page" beside the page on wide screens, and in a closed panel above the title on narrow ones, listing the page's headings
- Links to the previous and next page at the foot of each page
- A rebuilt docs build shows its new contents without restarting the site

Advances G2 and G1. Out of scope: search, and any navigation outside the
documentation app's own pages.

### R3 — User-guide content looks right in the host's theme

*delivered in [#7](https://github.com/django-mvp/django-mvp-sphinx/issues/7) · advances G1, G4*

Every page a documentation app serves takes its content's look from the host's
theme with nothing to configure: admonitions are told apart by meaning, code is
highlighted in theme colours, wide tables and code scroll inside the page while
images scale to fit, headings and glossary terms carry named links a reader can
copy, and glossaries, keys, labels and menu paths read as the site's own. Text
in admonitions and highlighted code meets WCAG AA in django-mvp's light and dark
themes.

Advances G1 and G4.

### R4 — Adopting it is a mount and one line of config

*delivered in [#8](https://github.com/django-mvp/django-mvp-sphinx/issues/8) · advances G3*

A project new to the package gets from install to a working documentation page
by following the README alone. It comes last in this release because it
describes what R1 to R3 deliver.

**Deliverables:**

- A README quickstart covering install, the one line of Sphinx configuration,
  building the docs, mounting the app and adding its menu entry
- The public surface listed in full in the README
- The demo project serving a user guide of its own, so every state above can be
  looked at in a browser

Advances G3. Out of scope: a command that builds the docs for the project,
which is R7.

## Expected goals: v1.0.0

Everything a complete, dependable release is expected to have.

### R5 — The project decides who can read the docs

*delivered in [#9](https://github.com/django-mvp/django-mvp-sphinx/issues/9) · advances G5*

Each `DocumentationApp` takes a `check`: open to everyone by default,
`user_is_authenticated` for signed-in people only, or a rule of the project's
own, such as a group or a permission. A reader it excludes sees no menu entry
and gets no page, image or download from any address under the app. An
anonymous visitor is sent to sign in and back, a signed-in one gets the site's
403 page, and the answer is the same whatever is behind the address. Two
audiences are two apps, each with its own rule.

### R6 — Search the docs

*delivered in [#10](https://github.com/django-mvp/django-mvp-sphinx/issues/10) · advances G6*

A reader can search the documentation's pages from within the documentation
app. Searching the host project's own content is out of scope.

## Aspirational goals: v2.0

Genuine wants that can land in any release once they are ready.

### R7 — Build the docs with a management command

*delivered in [#11](https://github.com/django-mvp/django-mvp-sphinx/issues/11) · advances G7*

A host project builds its docs with `python manage.py build_docs`. Each
`DocumentationApp` that names its Sphinx source as `source_dir` is built into
its `build_dir`, all of them or only the ones named by namespace, and a failed
build is an error. Building is a step the project runs: serving still never
imports Sphinx or starts a build.

### R8 — Live working examples next to their source

*delivered in [#12](https://github.com/django-mvp/django-mvp-sphinx/issues/12) · advances G8*

A page can show a working example from the site running live, next to the code
that defines it, so developer documentation can demonstrate rather than only
describe.

### R9 — API reference and maths look right

*delivered in [#13](https://github.com/django-mvp/django-mvp-sphinx/issues/13) · advances G9*

Pages generated from code, and pages with mathematical notation, render
properly in the host's theme.
