# FS-011: Documentation in the reader's language

**Serves**: G1 (A project's Sphinx docs read as pages of its own site: its shell, its theme, its sidebar)

A host project whose site is offered in several languages already lets Django choose each reader's language, from the language cookie, a URL prefix or the browser's `Accept-Language`. When it translates its Sphinx documentation with Sphinx's own tools (`sphinx-build -b gettext`, `sphinx-intl`, catalogues under `conf.py`'s `locale_dirs`), the reader gets the documentation in that language too. The developer keeps the documentation app's one `build_dir` and runs `build_docs` (FS-010): it finds the translations, builds the language the documentation is written in and every translation whose language is in the project's `LANGUAGES`, each into a folder of `build_dir` named for the language, and clears whatever an earlier layout left once every build has succeeded. The documentation app then serves each request from the language build for Django's active language, or the nearest it has, and everything the reader sees follows it: the page, the contents in the sidebar, the search, page extracts, images and downloads. The package's own words around the page are translated too, starting with German, and a project can override them. The package adds no setting and no language switcher, and never extracts messages, keeps catalogues or translates anything. Documentation with no translations is built and served exactly as before.

## User stories

### US-1 — A developer builds translated documentation into one build for each language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** documentation with a German translation and `LANGUAGES` holding English and German, **When** the developer runs `build_docs`, **Then** `build_dir` holds a build of the source language in a folder named for it and a German build in a folder named for German, each made with Sphinx's `language` set to its language, and nothing is built straight into `build_dir`.
2. **Given** that documentation, **When** the developer builds it, **Then** they have set nothing in the package for it: no setting and no `DocumentationApp` argument beyond the `build_dir` and `source_dir` an untranslated app has.
3. **Given** documentation with a translation whose language is not in `LANGUAGES`, **When** the developer runs `build_docs`, **Then** that translation is not built, and the command says so in one line naming the documentation app and the language, or prints nothing with `--verbosity 0`.
4. **Given** a translation in Sphinx's form of a regional language (`pt_BR`) and `LANGUAGES` holding Django's form (`pt-br`), **When** the developer runs `build_docs`, **Then** that translation is built into a folder named `pt_BR`.
5. **Given** a `conf.py` that sets no `locale_dirs`, **When** the developer runs `build_docs`, **Then** the translations under `locales/` beside `conf.py` are found.
6. **Given** a `conf.py` that sets `locale_dirs` to several folders, **When** the developer runs `build_docs`, **Then** the translations under each of them are found, and `locales/` is no longer searched unless it is one of them.
7. **Given** documentation with no translations, **When** the developer runs `build_docs`, **Then** the build is written straight into `build_dir`, as before.
8. **Given** a `conf.py` that sets `language` to German and has an English translation, **When** the developer runs `build_docs`, **Then** German is built once, as the source language, and English as a translation.
9. **Given** catalogues for the language the documentation is written in, in its own form or a regional one, **When** the developer runs `build_docs`, **Then** that language is built once and the catalogues are not counted as a translation, so a source with only those is built straight into `build_dir`.
10. **Given** two documentation apps, one translated and one not, **When** the developer runs `build_docs`, **Then** the translated one gets a build for each language and the other one build, and each is served.

### US-2 — A developer's documentation app serves each request from the build for Django's active language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** documentation built in English and German, **When** a page is requested with German as Django's active language, **Then** it is served from the German build, and with English active from the English build.
2. **Given** documentation built with a `pt_BR` translation, **When** a page is requested with `pt-br` active, **Then** it is served from the `pt_BR` build.
3. **Given** a site that is running, **When** a language build is added to `build_dir`, **Then** the next request for that language is served from it, with no restart.
4. **Given** a `build_dir` that holds a build of its own, **When** a page is requested in any language, **Then** it is served from that build.
5. **Given** a `build_dir` that is a function of the request, **When** a page is requested in any language, **Then** it is served from the folder the function returns, and the package makes no language choice of its own.
6. **Given** language builds and an environment where Sphinx is not installed, **When** a reader requests a page, **Then** it is served.

### US-3 — A developer changes between one build and language builds and is left with no old pages — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a `build_dir` holding a build from before the documentation was translated, **When** the developer runs `build_docs` on the translated documentation, **Then** readers are served the new language builds and no part of the old build remains in `build_dir`, including a section of it named like a language.
2. **Given** a `build_dir` holding language builds, **When** the documentation loses its translations and the developer runs `build_docs`, **Then** the new single build is served and no language folder remains in `build_dir`.
3. **Given** a language build for a language the project has dropped from `LANGUAGES`, **When** the developer runs `build_docs`, **Then** that language's folder is removed and it is no longer served.
4. **Given** language builds from an earlier run, **When** the developer runs `build_docs` again, **Then** the folders it rebuilds are kept, so Sphinx's incremental build reuses them.
5. **Given** a run in which a build fails, **When** it stops, **Then** the layout that was being served, a single build or language builds, is left as it was.
6. **Given** a `build_dir` that holds no build, or holds a folder that is not a build, or a build of something else beside the language builds, **When** the developer runs `build_docs`, **Then** what is not the other layout is left where it is.
7. **Given** a language folder in `build_dir` that is a link to another folder, **When** the developer runs `build_docs`, **Then** the link is removed and the folder it pointed to is left alone.

### US-4 — A developer overrides the package's own words with the project's translation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** the package installed, **When** Django looks up the package's own strings in German, **Then** a German translation is found for every message the package shows.
2. **Given** a project that puts its own translation of one of the package's strings in a `locale` folder ahead of the package's in `LOCALE_PATHS`, **When** that string is shown in that language, **Then** the project's translation is shown.

### US-5 — A reader reads the documentation in the language they use for the site — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** documentation built in English and German, **When** a German reader opens a page, **Then** its title and body are the German build's, and so are the group captions and page titles of the contents in the sidebar.
2. **Given** a German reader, **When** they search the documentation, from its own search or the site's, **Then** the search reads the German build, so a German word finds the German pages holding its other forms, German stopwords are ignored, and an English reader searching the German word finds nothing.
3. **Given** a view whose page info dialog holds a page extract, **When** a German reader opens the view, **Then** the extract is taken from the German build.
4. **Given** a page showing an image or linking to a download, **When** a German reader opens it, **Then** the image and the download are the German build's.
5. **Given** a link to a section of a page by its anchor, **When** a German reader follows it, **Then** it reaches the same section in the German page, because a section's anchor is the same in every language.
6. **Given** a page whose German catalogue leaves a paragraph untranslated, or a page with no catalogue at all, **When** a German reader opens it, **Then** the untranslated text appears in the source language within the German build.
7. **Given** a reader who changes the site's language between two requests, **When** they open the next page, **Then** it is served from the build for the new language.

### US-6 — A reader whose language has no build reads the nearest one — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a reader whose active language is `de-at` and a German build, **When** they open a page, **Then** it is served from the German build.
2. **Given** a reader whose active language has no build, and a build for the project's `LANGUAGE_CODE` or its base language, **When** they open a page, **Then** it is served from that build.
3. **Given** a reader whose active language has no build, and no build for `LANGUAGE_CODE` either, **When** they open a page, **Then** it is served from the build of the language the documentation is written in.
4. **Given** language builds and no build of the source language, such as an app with no `source_dir` serving documentation written in German, **When** any reader opens a page, **Then** it is served from the first language build, never answered as missing.
5. **Given** Django's translation turned off, **When** a reader opens a page, **Then** it is served for the project's `LANGUAGE_CODE`, with the same fallback.

### US-7 — A reader sees the package's own words around the page in their language — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a German reader and documentation built in German, **When** they open a page, **Then** the package's own words on and around the page, such as the On this page heading, the previous and next links and the search's labels, are in German, and so is the link-to-this-heading label the German build carries.

## Behaviour

### What a translation is

- `SphinxSource` (`mvp_sphinx/languages.py`) reads `conf.py` as text with `ast`, top-level assignments only, so nothing imports Sphinx or runs the project's configuration. A setting that is not a literal, or a `conf.py` that cannot be read or parsed, reads as unset.
- The source language is `conf.py`'s `language`, or English (`DEFAULT_LANGUAGE`) when it sets none or the app has no `source_dir`.
- `SphinxSource.translations()` counts as a translation every `<locale_dir>/<code>/LC_MESSAGES` folder holding at least one `.po` file, at any depth below it, under each folder `conf.py`'s `locale_dirs` names relative to `source_dir`, or under `locales` (`DEFAULT_LOCALE_DIRS`) when it names none. A `locale_dirs` entry that does not exist is passed over. Catalogues for the source language, in its own or a regional form, are corrections of the source and not a translation (decisions D3).
- A language is matched between Sphinx's form and Django's with Django's `to_language`, so `pt_BR` is `pt-br`. `site_languages()` gives the project's `LANGUAGES` in Django's form; a project that leaves `LANGUAGES` unset has Django's default list, so every translation is built.

### What `build_docs` writes

- `Command.planned_builds` (`mvp_sphinx/management/commands/build_docs.py`) builds an untranslated source once, straight into `build_dir`. A translated one is built in the source language and in each translation whose language the project offers, each into `build_dir/<code>` named as Sphinx names the language, each with `-D language=<code>`, and each in a process of its own, because Sphinx keeps the first language's catalogues for the life of a process. Skipped translations are reported in one line for each app, unless `--verbosity 0`.
- Before building, `Command.remove_leftovers` removes what stands where a language build is about to be written: a link, which is unlinked and never followed, or, when `build_dir` holds a single build, a folder with no build in it, which is a section of the old build named like a language.
- Only once every build of the run has succeeded, `Command.clear_other_layout` removes from `build_dir` what belongs to the layout it is not writing: the single build's files and any language build it did not write, when writing language folders; every language build, when writing a single build. It never removes a folder it has just rebuilt, and a `build_dir` that holds neither layout loses nothing (decisions D5, D9, D11).
- A folder is a language build (`LanguageBuilds.is_language_build`) when it holds a build (`globalcontext.json`) and is named for a language Django knows, a region of one (`en_US`) or a language the project offers. A build of something else beside them is neither served nor removed.

### Which build serves a request

- `DocumentationApp.build_dir_for` (`mvp_sphinx/mounted.py`) is the one place every reader of a build goes through: `PageView` and `SearchView` (`mvp_sphinx/views.py`), the sidebar's `DocumentationMenu` (`mvp_sphinx/menus.py`), `DocumentationApp.page_markup` for page extracts (FS-009), `DocumentationPages` for the site's search (FS-007) and the assistant's tools (FS-012). A function `build_dir` is called as it is; otherwise `LanguageBuilds(build_dir).build_for(get_language(), source_dir)` chooses.
- `LanguageBuilds.builds()` lists the language folders from disk on every call, with no cache, so a language built while the site runs is served at once and a change of layout needs no restart (decisions D8). A `build_dir` that holds its own `globalcontext.json`, or does not exist yet, has no language builds and is served as it is; a missing build answers as it does without translations (FS-001).
- `LanguageBuilds.build_for` tries, in order: the active language, its base language, the same two for `LANGUAGE_CODE`, the source language, and then the first language build. An active language of `None`, as with translation turned off, falls to `LANGUAGE_CODE`. The language is only ever looked up among the builds, never joined to a path.
- The sidebar keeps what it read from each build folder and draws each request from the build it is served from (FS-002, US-4 scenario 7 and US-8 scenario 7). The search stems with the language the build itself names (FS-007).

### The package's own words

- The package's user-facing strings are marked for translation and ship with a German catalogue, `mvp_sphinx/locale/de/LC_MESSAGES/django.po` and its compiled `django.mo`, beside the English `mvp_sphinx/locale/en/LC_MESSAGES/django.po`. A project overrides any of them with its own `locale` folder ahead of the package's in `LOCALE_PATHS` (`CONSTITUTION.md` Article VIII; decisions D6).
- Words inside the page body, such as the link-to-this-heading label, come from the build, which Sphinx makes in the language's own words.

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md). The maintainer's notes for the build: [planning-notes.md](planning-notes.md).

- **No setting**: one `build_dir`, the languages are the project's `LANGUAGES`, and the layout on disk says whether it holds one build or one per language (`CONSTITUTION.md` Article XII).
- **The source language's catalogues are not a translation**, so it is built once.
- **The fallback order is Django's own for message catalogues**, the exact language then its base, for the active language and then `LANGUAGE_CODE`, with the source language and then the first build added at the end, so a reader always gets a page.
- **A function `build_dir` gets no language choice**: it already chooses the build for each request.
- **`build_docs` clears only the layout it is not writing, and only after every build has succeeded**, so switching layouts leaves nothing stale and a failed run leaves what was served.
- **The layout is read from disk on every call, in two small classes with no cache.**
- **German first for the package's own strings**, because the demo's guide is translated into German.

## Out of scope

- The `build_docs` command itself, its arguments, errors and default theme: FS-010.
- Serving a build, and a build chosen for each request by a function: FS-001.
- How the sidebar caches and draws its contents: FS-002. How search matches words: FS-007. Page extracts: FS-009. The assistant's tools, which read the request's language build: FS-012.
- The demo's German guide and the language switcher in its navbar: FS-013.
- A language switcher of the package's own: not offered; django-mvp's language switcher and Django's `set_language` view already exist.
- Running Sphinx's translation workflow (`gettext` builds, `sphinx-intl`, filling in catalogues): the host project's, with Sphinx's own tools.
- The navbar's fit at phone width in a language with long labels: settled by the page layout (FS-003; issue 154, closed).
- More languages for the package's own strings: catalogues added later, with no change to this feature.

## Code

- `mvp_sphinx/languages.py` (`DEFAULT_LANGUAGE`, `DEFAULT_LOCALE_DIRS`, `SphinxSource`: `assignments`, `value`, `language`, `translations`; `site_languages`; `LanguageBuilds`: `is_language_build`, `builds`, `build_for`)
- `mvp_sphinx/management/commands/build_docs.py` (`Command.planned_builds`, `Command.remove_leftovers`, `Command.clear_other_layout`)
- `mvp_sphinx/mounted.py` (`DocumentationApp.build_dir_for`, `DocumentationApp.source_dir`, `DocumentationApp.page_markup`, `DocumentationPages`)
- `mvp_sphinx/views.py` (`PageView.get`, `SearchView.get`), `mvp_sphinx/menus.py` (`DocumentationMenu.process`, `DocumentationMenu.branch`, `DocumentationMenu.refresh`, `DocumentationMenu.built`), `mvp_sphinx/integrations/mcpz.py`
- `mvp_sphinx/docs_build.py` (`DocsBuild.CONTEXT_FILE`)
- `mvp_sphinx/locale/de/LC_MESSAGES/django.po`, `mvp_sphinx/locale/de/LC_MESSAGES/django.mo`, `mvp_sphinx/locale/en/LC_MESSAGES/django.po`
- `tests/sphinx/translated/` (the translated test source, with `de`, `fr` and `pt_BR` catalogues), `tests/conftest.py` (language builds made one process each)
- Docs: `README.md` ("Documentation in the reader's language", "Building with a management command", "A build for each site"), `CONTEXT.md` (**Language build**), `CONSTITUTION.md` Articles VIII and XII
