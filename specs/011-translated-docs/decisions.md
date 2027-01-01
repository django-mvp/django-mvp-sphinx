# FS-011 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/012-translated-docs/decisions.md (all of it: the opening and D1 to D13)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/012-translated-docs/spec.md (its Clarifications, session 2026-11-24, all five questions and answers)

Each section below keeps its own numbers. A D-number, and an FR-, SC- or US-number ("User Story 1" and "User Story 2" too), belongs to the old specification named in its section's "From" line: 012, serving documentation translated with Sphinx in the reader's Django language, now FS-011. T002 and T008 are tasks of 012's [task list](https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/012-translated-docs/tasks.md). An "Article" is an article of `CONSTITUTION.md`, and an ADR is a record in `docs/adr/`. 012 was written for issue #153, from the prototype of issue #152, and pull request #155 delivered it. Where the code now does something other than what is written here, "Where the code differs", below, says what.

## How these decisions were taken

From 012.

Rationale too long to sit in the spec, and the choices made while specifying it. The feature was
specified from an approved prototype, so its behaviour and the maintainer's decisions recorded on
the prototype were taken as agreed. Each decision below fills a place the issue and the prototype
left open.

## What a translation is, and the source language

From 012.

### Clarification, session 2026-11-24

- Q: What counts as a translation of the documentation? → A: A `<locale_dir>/<code>/LC_MESSAGES`
  folder holding at least one `.po` catalogue, under any of `conf.py`'s `locale_dirs`, or under
  Sphinx's default `locales` when `conf.py` sets none. Catalogues for the language the documentation
  is written in are not a translation: that language is always built once, as the source.
  Integrated into FR-002 and FR-003.

### Clarification, session 2026-11-24

- Q: Which language is the documentation written in? → A: The one `conf.py` sets as `language`, or
  English when it sets none, as Sphinx does. Integrated into FR-003 and FR-008.

### D3. The source language's catalogues are not a translation

Sphinx lets an author keep catalogues for the source language, for corrections. Counting them as a
translation would build the source language twice. It is built once, as the source, as on the
prototype.

**ADR:** none. Local to this feature: it settles what a catalogue means for one command.

## One build directory, read from disk

From 012.

### D1. One setting-free layout, chosen on disk

The maintainer decided on the prototype that a `build_dir` per language was too much configuration:
one `build_dir`, the languages are Django's `LANGUAGES`, and `build_docs` builds whichever of them
the documentation is translated into. The spec follows that. Serving tells the two layouts apart by
what is on disk: a `build_dir` holding a build of its own is served as it is, otherwise its
language folders are the builds. That needs no flag, and documentation that is never translated is
untouched.

**ADR:** none. Constitution Article XII, amended on 2026-11-23, already records the decision to
allow one build per language.

### D8. The layout listing reads the disk on every call, in two small classes

The prototype listed a build directory's language folders through a class with a lock and a cache
keyed on the directory's modification time. A build that writes into a language folder does not
change the directory's modification time, so the cache could miss a language that is being built
for the first time. The documentation app already reads the build from disk on every request
(ADR 0001), and listing a handful of folders costs less than any of those reads. `languages.py`
holds two classes with no cache and no lock: `SphinxSource` (what `conf.py` says, and the
translations) and `LanguageBuilds` (a build directory's language folders and the choice among them).
Article X puts functions sharing a subject on a class, which the design review pointed out.

**ADR:** none. Local to this feature.

## Which build a reader gets

From 012.

### Clarification, session 2026-11-24

- Q: What does a reader get when no build matches their language? → A: The first match of, in
  order: the exact language (`de-at`), its base language (`de`), the same two for `LANGUAGE_CODE`,
  then the build of the language the documentation is written in. A reader always gets a build, and
  never a missing page, because no build of the documentation is ever offered half-built. Integrated
  into FR-008 and User Story 2.

### D4. The fallback order

The exact language, its base language, the same two for `LANGUAGE_CODE`, then the source language.
This is Django's own order for message catalogues with the source language added at the end, so a
reader is never left without a build. A missing translation of one page is not a case, because a
language build always holds every page (untranslated paragraphs stay in the source language).

**ADR:** none. Local to this feature: the order is written in the specification (FR-008) and the README, and nothing else depends on it.

## A build directory that is a function of the request

From 012.

### Clarification, session 2026-11-24

- Q: Does the language choice apply to a `build_dir` that is a function of the request? → A: No.
  That function already chooses the build for each request, and `build_docs` does not build for it.
  A project that serves a build per site and per language returns the right folder from its own
  function. Integrated into FR-011 and recorded under Assumptions.

### D2. The function form of `build_dir` gets no language choice

A function of the request already chooses the build for each request, and `build_docs` refuses to
build for it. Adding a language choice on top would mean the package second-guessing the project's
own choice. A project that needs a build per site and per language returns the right folder from
its function. Kept as the prototype has it.

**ADR:** none. Local to this feature.

## Changing between one build and language builds

From 012.

### Clarification, session 2026-11-24

- Q: What happens to the build already in `build_dir` when the documentation gains or loses its
  translations? → A: `build_docs` clears the layout it no longer writes, so an old build never
  shadows the new one. Integrated into FR-005.

### D5. `build_docs` clears the layout it no longer writes

On the prototype an old single build in `build_dir` won over new language folders, and the
developer had to delete `build_dir` by hand. The issue asks that switching layouts leaves nothing
stale. The command removes only what belongs to the other layout: the single build's files when it
writes language folders, the language folders when it writes a single build. It never removes the
language folders it is about to rebuild, because Sphinx's incremental build reuses them.

**ADR:** none. Local to this feature: it is the behaviour of one command, kept in the README.

### D9. `build_docs` clears only what belongs to the layout it is not writing

When it writes language folders it removes the single build (every child of `build_dir`, when
`globalcontext.json` is in `build_dir`) and any language build folder that is not in the new set,
so a language dropped from `LANGUAGES` stops being served. When it writes a single build it
removes every language build folder. A `build_dir` holding neither is left as it is, so a
`build_dir` pointed at an unrelated folder loses nothing.

**ADR:** none. Local to this feature.

### D11. `build_docs` clears the other layout once every build has succeeded

The design review noted that clearing before building leaves the app with nothing to serve when a
build then fails. FR-005 and SC-005 were changed with the maintainer's approval of the specification: the other
layout is removed only after every build of the run has succeeded, and a failed run leaves the
layout that was being served. While the new builds run, a single build in `build_dir` keeps being
served, and language folders keep being served until a single build is written. One thing is
removed earlier: a folder standing where a language build is about to be written, with no build in
it, when `build_dir` holds a single build. That is a section of the old build named like a
language, and its pages would otherwise be read as pages of the new language build.

**ADR:** none. Local to this feature: it is the behaviour of one command, kept in the README.

## The package's own words

From 012.

### D6. German first for the package's own strings

Article VIII asks for a `locale/` a host project can extend. The package ships English already. A
German catalogue is added because the demo's documentation is translated into German, so the demo
shows the whole page in one language. Other languages are catalogues added later.

**ADR:** none. Local to this feature: the catalogue is a file a project can override, so the choice binds no one.

## How the work was done

From 012.

### D7. The issue is accepted without a round of questions

The maintainer handed the work over on 2026-11-24, with the prototype approved and its decisions
recorded. The interpretation in the spec's overview was written from the issue and `PROTOTYPE.md`
and treated as confirmed. Every place it fills a gap is one of the decisions above or a line under
the spec's Assumptions.

**ADR:** none. A process choice for this feature only, with no consequence for the code.

### D10. The build is made directly, not handed to a separate implementation run

Nine tasks in two stories, each small, each building on the one before it in the same few files.
Handing them to a separate implementation run, with its own instructions and reports, would cost
more than the tasks do. This session already ran on the model an implementation run is given, so
the cost the usual rule protects was the one spent. The design review and the code review were
run separately, as usual.

**ADR:** none. A process choice for this feature only, with no consequence for the code.

## Reviews

From 012.

### D12. Design review findings, how each was answered

- Verified high: Sphinx keeps the first language's catalogues for the life of a process, so the
  fixture's builds run in one process each, as `build_docs` runs them. Done in T002 and `conftest.py`.
- Verified high: Article X, two classes. Done, see D8.
- Medium: source-language catalogues alone leave the documentation untranslated, so it builds
  straight into `build_dir`. `SphinxSource.translations` leaves the source language out. Tested.
- Medium: one rule for a language folder on both sides, `LanguageBuilds.is_language_build`: it holds
  a build and is named for a language Django knows or the project offers. A build of something else
  beside the languages is neither served nor removed. Tested.
- Medium: the fallback steps are each tested with their own `LANGUAGE_CODE`. Done.
- Likely: the fixture's section title is translated and the section has no explicit label, so the
  anchor test proves the anchor does not follow the translation. The page with an untranslated
  paragraph holds a translated one too. Done.
- Low: a symlinked language folder is unlinked, not followed. Done. A `source_dir` inside `build_dir`
  is not guarded: a project that does that has pointed the build over its source and `build_docs`
  already fails on it.
- Low: a `None` language falls to `LANGUAGE_CODE`. Tested.
- Low: the German catalogue test also checks the message ids match the English catalogue, and
  `babel` joins the dev dependencies with it (Article VII). `tests/test_locale.py` joins the
  project's list of tests that do not mirror a module.
- Low: the without-Sphinx test runs in a subprocess with Sphinx blocked, as the menu's does.
- Low: T008 adds the contents branch address and the site search kind.
- `build_for` ends at the first build when the source language has none, so a reader is served where
  `source_dir` is absent (SC-003). The command's builder is named `planned_builds`.

**ADR:** none. The findings are each local to this feature, and the one lasting rule, two classes without a cache, is D8.

### D13. Review findings, how each was answered

- A source written in a regional language (`en_US`) is a language build: a folder is one when it
  holds a build and is named for a language Django knows, the base of one, or one the project
  offers. The source language's folder is therefore served and cleared like any other.
- `SphinxSource` reads only the top-level assignments of `conf.py`, so a local variable in a
  function never overrides a setting.
- A section of an old single build named like a language does not survive the switch (D11).
- The README says serving reads the source language from `source_dir`.
- `DocsSearch.CONTEXT_FILE` is removed, and the search reads `DocsBuild.CONTEXT_FILE`.

**ADR:** none. Each is local to this feature.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where the history shows it.

### The last step of the fallback

- **A reader is served the first language build when the source language has none** (the clarification "What does a reader get when no build matches their language?", D4 and FR-008, which end the order at "the build of the language the documentation is written in"). `LanguageBuilds.build_for` (`mvp_sphinx/languages.py`) tries the active language, its base language, the same two for `LANGUAGE_CODE` and then the source language, and when no folder holds the source language it returns the first language build in the build directory. That covers a documentation app with no `source_dir`, whose source language is taken to be English, serving a source written in another language. D12's last bullet records the change; the README says "and then the first build there is".

### Where the code that reads `conf.py` and chooses a build lives

- **Two classes, not module functions** (research, "Planning notes, answered" and "What already exists"; planning notes, "The shared pieces": `conf_assignments`, `conf_value` and `languages.build_for`, and "plain functions"). As D8 decided, `mvp_sphinx/languages.py` holds `SphinxSource`, whose `assignments()` and `value()` read `conf.py`, whose `language` property gives the source language and whose `translations()` lists the translations, and `LanguageBuilds`, whose `builds()`, `build_for()` and `is_language_build()` list the language builds and choose among them. `site_languages()` is the one module function. `DocumentationApp.build_dir_for` (`mvp_sphinx/mounted.py`) calls `LanguageBuilds(self.build_dir).build_for(get_language(), self.source_dir)`, and `build_docs`'s `Command.theme_arguments` calls `SphinxSource(source_dir).assignments()`.

### What reads the build chosen for a request

- **Every reader of a build still goes through `DocumentationApp.build_dir_for`, and there is one more** (research, "Planning notes, answered": "`views.py` (two places), `mounted.py` (`DocumentationPages` search and `page_extract`), `menus.py`"). The two places in `mvp_sphinx/views.py` are `PageView.get` and `SearchView.get`. In `mvp_sphinx/mounted.py` it is `DocumentationApp.page_markup`, which `page_extract` now calls (FS-009), and `DocumentationPages.__call__`. In `mvp_sphinx/menus.py` it is `DocumentationMenu.process` and `DocumentationMenu.branch`, which serves the sidebar's `contents/` address. The assistant's tools, added later in `mvp_sphinx/integrations/mcpz.py` (FS-012), read the request's build the same way.
- **The menu no longer has a special case for a function** (planning notes, "Duplication to remove": "`menus.py` sets `build_dir` to `None` for a callable `build_dir` and refreshes per request"). The note was carried out: `DocumentationMenu.built` keeps what was read from each build directory, with the stamp it was read at, for every form `build_dir` takes, and `refresh()` draws a build read before and unchanged since from what was kept (FS-002).

### The package's own strings

- **They are translated into German** (research, "Assumptions checked": "With German active, the front page still carries the English "Link to this heading" label, and `mvp_sphinx/locale/` holds only `en`"). That was the state before the build. `mvp_sphinx/locale/de/LC_MESSAGES/django.po` and its compiled `django.mo` now ship beside `mvp_sphinx/locale/en/LC_MESSAGES/django.po`, as FR-013 asked.

### The navbar at phone width

- **It no longer overflows** (planning notes, "The prototype", and 012's scope: the navbar overflow at 390 px, issue #154). Issue #154 is closed. In v0.11.0, the release that delivered 012, the "On this page" button left the top bar, which stopped a long translation of its label widening the top bar past a phone's screen (`CHANGELOG.md`, v0.11.0, "Changed"). The "On this page" layout is FS-003's.
