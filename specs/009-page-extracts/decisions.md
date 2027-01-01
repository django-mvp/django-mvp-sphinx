# FS-009 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/010-page-extracts/decisions.md (the whole file: its opening and D1 to D5)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/010-page-extracts/spec.md (its Clarifications: the five questions and answers of the session of 2026-10-23)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/013-assistant-guides/decisions.md (D4, the design review's changes, for its shared `page_markup` method; the whole of D4 is in FS-012's decisions too, and the rest of the file is FS-012's alone)

Each section below keeps its own numbers. In a section whose line reads "From 010." they belong to old specification 010 (showing a documentation page in the page info dialog, written for issue #100), and in the one whose line reads "From 013." to old specification 013 (giving an AI assistant the guides, now FS-012): a D-number is one of that specification's decisions, an FR- or SC-number one of its requirements or success criteria, and "User Story n" one of its stories, which are not this spec's US-numbers. A file named beside the text (`spec.md`, `plan.md`, `sketch.md`, `tasks.md`) belonged to that specification's own folder. Issue numbers are this repository's: #4 serving pages (FS-001), #9 the reader rule (FS-006) and #100 the issue 010 was written for. ADR 0003 is the decision, since replaced by ADR 0008 and then ADR 0009, that the package styled page content with its own stylesheet (`content.css`, scoped to `.mvp-sphinx-content`) and rewrote the body (`BodyRewriter`) for what CSS could not do. The text was written before and while the feature was built; what the code does now is in the last section of this file, "Where the code differs".

## How these decisions were taken

From 010.

Rationale too long to sit in the spec, and the choices made while specifying it.

## What the feature covers

From 010.

### D1. Sections and the full-page link are in, a template tag is out

The idea arrived with three possible additions: extracts of one section, a button in the dialog
leading to the full page, and a template tag. The first two are in.

- Sections are in because authors write a guide for readers, not for dialogs. A guide that covers several
  screens on one page could not feed their dialogs without them, short of splitting the page.
- The full-page link needs nothing beyond the extract's address, which the extract carries
  anyway. Django-mvp's `page_info_actions` already draws the button.
- The template tag is out. The use that prompted the feature is a view setting `page_info`,
  which a tag does not help with. A view can already pass an extract to any template, so a tag would
  be a second way of doing the same thing. It can be added later if a project needs extracts in
  templates that have no view of their own.

**ADR:** none — a scope choice for this feature

## Naming a page and a section

From 010.

### Clarifications, session 2026-10-23

- Q: How does a developer say which page they want? → A: By the documentation app they mounted and
  the page's address below that app's prefix. That is the address the page is served at, such as
  `reference/accounts/`, or the empty address for the front page. A section is named by adding its
  anchor, as in `reference/accounts/#sharing`, the address a reader would follow to reach it.
  Integrated into FR-001 and FR-006.

- Q: What does a section hold? → A: Everything from its heading to the next heading at the same
  level or above, so its subsections come with it. The section's own heading is left out, as the
  page's title is, and becomes the extract's title. Integrated into FR-006 and FR-007.

## When there is nothing to show

From 010.

### Clarification, session 2026-10-23

- Q: What does a developer get when the address names no page, or the anchor names no section? → A:
  No extract, exactly as for a missing build, so the host page still renders. A mistyped address
  would otherwise fail without a trace, so the package logs a warning naming the documentation app
  and the address. Integrated into FR-010 and User Story 3.

### D2. A bad address logs a warning instead of raising

The host page must render whatever happens to the documentation, so a missing page gives no
extract. That also hides a mistyped address. Raising for a mistyped address and staying quiet for a
missing build is not possible, because the two look the same on disk: a page that is absent may
never have existed or may not have been built yet. A warning is the one signal that works for both.

**ADR:** none — local to this feature, nothing else inherits it

## Links inside an extract

From 010.

### Clarification, session 2026-10-23

- Q: Where does a link to another part of the same page lead, once the content is shown elsewhere?
  → A: To that part of the page in the documentation app. Inside a dialog on another page there is
  nothing for the link to scroll to, so it leads to where that content lives. Integrated into FR-004.

## Maths and live examples

From 010.

### Clarification, session 2026-10-23

- Q: What does an extract show for maths and live examples, which this feature leaves out? → A: The
  rest of the page is unaffected. Maths appears as the source Sphinx wrote into the page, and a live
  example is left out. Integrated into FR-012 and recorded under Assumptions.

## The styles an extract carries

From 010.

### D5. The content carries its own stylesheet link

An extract can appear on any page of the host project, and those pages do not load the
documentation app's stylesheet. The content starts with a `<link rel="stylesheet">` to it, which
HTML allows in the body. The alternative, a block the host fills in its own base template, would
make the developer write a template, which the spec rules out. Every rule in the stylesheet is
scoped to `.mvp-sphinx-content`, so loading it on another page changes nothing outside the extract,
which is what ADR 0003 already establishes.

**ADR:** none — follows from ADR 0003's scoped stylesheet; it adds no new principle

## Vocabulary

From 010.

### D3. A new glossary term

"Page extract" joins `CONTEXT.md` when the feature is built: the content of a page, or of one of
its sections, shown outside the documentation app. It is the word the issue and the spec use.

**ADR:** none — vocabulary, recorded in CONTEXT.md

## Records made while planning

From 010.

### D4. The design review's findings were all applied

Six findings, none blocking. Each was a small edit to the plan: links are checked by fetching them,
since the catch-all route resolves anything; an extract with no text and no image is false; a
section title keeps its entity references; a test runs with Sphinx blocked; the extract logic lives
in the app's method, with no second public function; and a section's link to a sibling section is
tested.

**ADR:** none — corrections to this feature's plan

## One reader for the extract and the assistant's read tool

From 013.

### D4 — Design review changes

The design review asked for one class for the django-mcpz code, no module-level registry (other
guides are found from the mounts at call time), a shared `page_markup` method in place of the read
tool repeating `page_extract`, the converter as a foundational phase, and an output check over every
page that ignores code. All are adopted in `plan.md` and `tasks.md`.

It also asked to drop the new goal G10. It stays: The maintainer confirmed it with the rest of the feature on
2026-12-09. The approved spec is not edited for it.

**ADR:** none — changes to this feature's plan, recorded with the plan.

## Where the code differs

Checked against the code on the source commit.

### What a view sets as its page info

The research has a view return `docs.page_extract(...) or ""` as its page info. django-mvp 0.51 takes `page_info` as a dictionary and draws no dialog for anything else, so a view now sets `{"text": extract.content}`, and an empty dictionary when there is no extract (README "Showing a page somewhere else", `demo/views.py` `InfoDialogView.get_page_info`). `PageExtract` (`mvp_sphinx/extracts.py`) is the frozen dataclass the research describes, with `content`, `title` and `url`; `__str__` and `__html__` return the content, and it is false when its content holds no text and no image.

### The styles an extract carries

The research and D5 name `mvp_sphinx/static/mvp_sphinx/content.css`, scoped to `.mvp-sphinx-content`. Both went with ADR 0009. `DocumentationApp.page_extract` (`mvp_sphinx/mounted.py`) now starts the content with `theme_stylesheet_link(build)`, a link to the build's own `_static/styles/sphinx-daisyui-content.css` when the build has one, then a link to `mvp_sphinx/page.css`, then a `div.daisy-sphinx-content` holding the page. A build made with another theme gets `page.css` alone. Every rule of `page.css` is scoped to the package's own classes or to `@scope (.daisy-sphinx-content)`, so the reasoning of D5 holds for it.

### Table regions and heading link names

The research's settled question kept `BodyRewriter` running inside an extract for the table scroll regions and the names of heading links. `BodyRewriter` is gone: the sphinx-daisyui theme writes both into the page body when the docs are built, so an extract carries them as written.

### Where the reading happens

The research put the reading, the section finding and the link rewriting in `DocumentationApp.page_extract`. Since 013's D4 they are `DocumentationApp.page_markup`, which returns a `PageMarkup` (`title`, `url`, `markup` and the `build`) or `None`; `page_extract` keeps the markup parts of `LiveExamples.parts`, so live examples are left out, and wraps the rest in the styles. `SectionFinder` also cuts out the eyebrow that sphinx-daisyui 0.5 writes with a page's title (`hgroup.daisy-sphinx-title-group`), and for a whole page it keeps everything but the title, so a second top-level section stays. `LinkRewriter` rewrites `data` as well as `href` and `src`, so an embedded diagram leads into the documentation app too. `plain_text` is a function in `mvp_sphinx/extracts.py`, as the research's plan said.

### The template tag

D1 left a template tag out. The specification was amended the same day to add it (User Story 5 and FR-014, in the commit "Add the page_extract template tag, to place a page or section from a template"), and the tag shipped: `page_extract` in `mvp_sphinx/templatetags/mvp_sphinx.py`. D1's third bullet is the earlier decision.
