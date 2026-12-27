# FS-010: Building the docs with a management command

**Serves**: G7 (The project can build its docs from the site's own management commands)

A developer builds a project's documentation the way they run its other maintenance tasks: `python manage.py build_docs`, instead of remembering the Sphinx invocation. A documentation app that names its Sphinx source as `source_dir`, the directory holding `conf.py`, is built with Sphinx's JSON builder from there into its `build_dir`, so the build lands where the app already reads it. With no arguments the command builds every mounted documentation app that has a `source_dir`, in the order they are mounted, and leaves the others alone; given namespaces it builds only those apps. It builds with the `daisyui` theme from sphinx-daisyui unless `conf.py` assigns `html_theme` itself. A failed build, an unknown namespace, a named app with no source, no app to build and a missing Sphinx each stop the command with an error and a non-zero exit status, and a failed build stops the ones after it. Building stays a step the developer runs: Sphinx runs as a process of its own, needs to be installed only where the command runs, and the site never imports it or starts a build to answer a request. A source with translations is built once for each language, as FS-011 describes.

## User stories

### US-1 — A developer builds the docs of every documentation app with one command — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** two mounted documentation apps, each with a `source_dir`, **When** the developer runs `build_docs` with no arguments, **Then** each is built with Sphinx's JSON builder from its `source_dir` into its `build_dir`, in the order the apps are mounted, and each app serves its new build.
2. **Given** a source whose `conf.py` lists the `mvp_sphinx.navigation` extension, **When** it is built, **Then** the build holds the navigation file the sidebar is drawn from.
3. **Given** a third mounted documentation app with no `source_dir`, **When** the developer runs `build_docs` with no arguments, **Then** it is left alone, with no error, and its `build_dir` is untouched.
4. **Given** any build the command runs, **When** it runs, **Then** Sphinx runs in a process of its own, as it does from a shell, and the command's own process never imports it.

### US-2 — A developer builds only the documentation apps they name — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** two mounted documentation apps with a `source_dir`, **When** the developer runs `build_docs` with one app's namespace, **Then** that app is built and the other is not.
2. **Given** three mounted documentation apps with a `source_dir`, **When** the developer names two of them in either order, **Then** those two are built, in the order they are mounted, and the third is not.

### US-3 — A developer is stopped with an error when the docs cannot be built — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a namespace that belongs to no mounted documentation app, **When** the developer runs `build_docs` with it, alone or beside a namespace that does, **Then** the command stops with an error naming it and the namespaces that are mounted, and builds nothing.
2. **Given** a named documentation app with no `source_dir`, **When** the developer runs `build_docs` with its namespace, **Then** the command stops with an error that says to pass the Sphinx source directory as `source_dir`.
3. **Given** no mounted documentation app with a `source_dir`, **When** the developer runs `build_docs` with no arguments, **Then** the command stops with an error that says to pass one.
4. **Given** a source Sphinx cannot build, **When** the developer runs `build_docs`, **Then** the command stops with an error naming the app and its source directory, and exits with a non-zero status.
5. **Given** several apps to build and a first one Sphinx cannot build, **When** the developer runs `build_docs`, **Then** the command stops at it and the apps after it are not built.
6. **Given** an environment where Sphinx is not installed, **When** the developer runs `build_docs`, **Then** the command stops with an error that says to install Sphinx where the docs are built, because the site that serves them does not need it, and builds nothing.

### US-4 — A developer's docs are built with the daisyui theme unless their `conf.py` names its own — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a `conf.py` that assigns no `html_theme`, **When** the developer runs `build_docs`, **Then** the build is made with the `daisyui` theme and holds the stylesheet that styles its pages.
2. **Given** a `conf.py` that assigns `html_theme` itself, **When** the developer runs `build_docs`, **Then** the build is made with that theme, and holds no sphinx-daisyui stylesheet.

### US-5 — A developer sees what the command builds, or only warnings and errors when it runs quietly — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the default verbosity, **When** the developer runs `build_docs`, **Then** a line names each build as it starts, with the app's namespace and its source directory, and a last line says how many docs builds were made.
2. **Given** `--verbosity 0`, **When** the developer runs `build_docs`, **Then** the command prints nothing of its own, and Sphinx runs quietly, printing only its warnings and errors.

## Behaviour

### Which apps are built

- `Command.apps_to_build` (`mvp_sphinx/management/commands/build_docs.py`) reads the mounted documentation apps from django-mvp's `MountedApp.mounts()`, keyed by namespace, in the order they are mounted. With no namespaces it takes every app whose `source_dir` is set and whose `build_dir` is not a function. With namespaces it checks every namespace first, so a wrong one builds nothing, and then takes the named apps in the order they are mounted, not the order they were named.
- An app whose `build_dir` is a function of the request chooses its build for each request, so there is no one folder to build into. The command leaves it out when building every app, and naming it is an error that says to run `sphinx-build` into each folder the function chooses (FS-001, US-12 scenario 4).
- `source_dir` is a keyword option of `DocumentationApp` (`mvp_sphinx/mounted.py`), `None` by default. The command reads it to build. Serving reads only its `conf.py`'s `language`, to choose among language builds (FS-011), and an app without one is served as before.

### How a build is run

- `Command.handle` checks that Sphinx can be found (`importlib.util.find_spec("sphinx")`) only after it has chosen the apps, so a wrong namespace is reported first. Each build is `subprocess.run([sys.executable, "-m", "sphinx", "-b", "json", ..., source_dir, build_dir])`, the same Python as the command's, in a process of its own. A non-zero return code raises `CommandError`, which ends the run with exit status 1, and the builds after it never start.
- `Command.theme_arguments` adds `-D html_theme=daisyui` (`DEFAULT_THEME`) unless `conf.py` assigns `html_theme` at its top level. `conf.py` is read as text by `SphinxSource.assignments` (`mvp_sphinx/languages.py`), never run, so an `html_theme` assigned a value that is not a literal, such as one read from the environment, still counts as assigned and keeps the project's choice (ADR 0009).
- `--verbosity 0` adds `-q` to Sphinx's arguments and leaves out the command's own lines: "Building <namespace> from <source_dir>" before each build and "Built <n> docs build(s)." at the end.
- Sphinx's incremental build reuses what an earlier build left in `build_dir`, as it does from a shell.
- A source with translations is built once for each language the site offers, into a folder of `build_dir` named for the language, and the command clears the layout it no longer writes once every build of the run has succeeded: FS-011 (`Command.planned_builds`, `remove_leftovers`, `clear_other_layout`).

### What stays the developer's

- Building is a step the developer runs, by hand, in CI or on deploy. The site reads the build on the next request with no restart (FS-001, US-8) and never imports Sphinx (FS-001, US-9; `CONSTITUTION.md` Article XII, "A build command is allowed").
- A project may keep building with `sphinx-build -b json` itself; the command is a shortcut for the same build. The README's quickstart builds with `sphinx-build` and then points to the command (FS-013).

## Decisions

- **One command, `build_docs`, builds every documentation app that names its source**, or the ones named by namespace; an app without `source_dir` is served exactly as before.
- **Sphinx runs as a process of its own**, so the command's process never imports it and Sphinx stays a build-time tool (`CONSTITUTION.md` Article XII).
- **The default theme is `daisyui`**, and a `conf.py` that assigns `html_theme` keeps its choice (ADR 0009).
- **The first failed build stops the run**, and every failure is a `CommandError`, so a CI step fails on it.
- **An app whose build is chosen per request is not built**: there is no one folder to build into.

## Out of scope

- Serving the build, reading it on every request, and serving where Sphinx cannot be imported: FS-001. A build chosen for each request: FS-001 (US-12).
- The navigation file the `mvp_sphinx.navigation` extension writes, and the sidebar drawn from it: FS-002.
- The sphinx-daisyui theme's stylesheet and how pages look: FS-004.
- Building a language build for each language, and clearing the layout a rebuild no longer writes: FS-011.
- The README quickstart, which builds with `sphinx-build` before the command is introduced, and the demo, whose two guides each name a `source_dir`: FS-013.
- Running Sphinx's translation workflow (`sphinx-build -b gettext`, `sphinx-intl`): the host project's, with Sphinx's own tools (FS-011).
- Building when a page is requested, or on a schedule of the package's own: never; building is the developer's step (`CONSTITUTION.md` Article XII).

## Code

- `mvp_sphinx/management/commands/build_docs.py` (`Command`: `DEFAULT_THEME`, `help`, `add_arguments`, `handle`, `apps_to_build`, `theme_arguments`, `planned_builds`, `remove_leftovers`, `clear_other_layout`)
- `mvp_sphinx/mounted.py` (`DocumentationApp.source_dir`, `DocumentationApp.build_dir`)
- `mvp_sphinx/languages.py` (`SphinxSource.assignments`)
- `mvp_sphinx/docs_build.py` (`DocsBuild.THEME_STYLESHEET`, `DocsBuild.CONTEXT_FILE`)
- django-mvp `mvp/mounted.py` (`MountedApp.mounts`)
- `demo/mounted.py` (`docs` and `staff_guide`, each with a `source_dir`)
- Docs: `README.md` (Quickstart step 3, "Building with a management command", "A build for each site", "Public surface", "Management command"), `AGENTS.md` (building the demo's guides), `CONSTITUTION.md` Article XII, `docs/ROADMAP.md` R7, `docs/adr/0009-draw-page-content-with-the-sphinx-daisyui-theme.md`
