# FS-005 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/009-api-reference-and-maths/decisions.md (the opening, "The reading the specification was written from", D4, D5, D6, D7, D10, D11, D12, D13, D15, D16, D17, D18, D21 and D22: maths, its source, its colours, wide and numbered equations and the review records. The opening, the reading, D7, D10, D11, D18 and D22 are in FS-004's decisions too, and D1, D2, D3, D8, D9, D14, D19 and D20, about reference entries, are FS-004's alone)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/009-api-reference-and-maths/spec.md (its Clarifications, session 2026-10-01: the paragraph that opens them and the third and fourth questions and answers, on maths that cannot be typeset and on pages with no maths; the others are in FS-004's decisions)

Each section below keeps its own numbers, and every one of them belongs to old specification 009 (API reference pages and maths, written for issue #13), named in each section's "From 009." line: a D-number is one of its decisions, an R-number a section of its research, an FR- or SC-number one of its requirements or success criteria, and "User Story n" one of its stories, which are not this spec's US-numbers. A file named beside the text (`spec.md`, `plan.md`, `sketch.md`) belonged to 009's own folder. FS-004 and FS-007, where the old text names them, mean what they mean now: page content in the site's theme and search. Issue numbers are this repository's: #6 On this page (FS-003), #7 the styling of page content (FS-004), #12 live examples (FS-008) and #13 the issue 009 was written for. An "Article" is an article of `CONSTITUTION.md`, and a G-number a goal in `GOALS.md`. ADR 0003 is the decision, since replaced by ADR 0008 and then ADR 0009, that the package styled page content with its own stylesheet and rewrote the body for what CSS could not do. The text was written before and while the feature was built; what the code does now is in the last section of this file, "Where the code differs".

## How these decisions were taken

From 009.

Each entry is a point the issue left open, the reading the specification takes, and why. The
issue is two sentences long, so most of the specification's boundary rests on these. Any of them
can be reversed when the specification is reviewed.

### The reading the specification was written from

A documentation app already serves user-guide pages styled from the host project's theme (#7).
This feature gives the same treatment to the two kinds of content #7 left out. Reference entries
for classes, functions and other objects become entries a developer can scan: signature,
description, parameters, nested members. Mathematical notation is typeset, inside a sentence or on
its own line. Both take every colour from the host project's django-mvp theme, follow dark mode,
and add no styling step for the host project. It serves G9 and, through it, G1. It changes how
content looks, never what the docs build contains or which pages are served.

### Clarifications, session 2026-10-01

The coverage scan found five ambiguities. Each was answered from the issue, its siblings, the
constitution and the specification for #7. Longer rationale is in `decisions.md`.

### D10. Appearance is absent from the requirements on purpose

**Ambiguous:** How much the specification should say about how entries and maths look.

**Chosen:** Nothing. The requirements say what a reader can tell apart and reach. The section
"What a reader sees" lists the screens and states so a prototype can be built from it, and the
look is settled there.

**Why:** The maintainer asked for this feature to be prototyped and reviewed by eye before it is
built. A requirement that pinned spacing, type or colour would become a test that fails whenever
the design is adjusted.

**ADR:** none — about how this specification was written

### D11. The spec directory was created by hand

**Chosen:** `specs/009-api-reference-and-maths/` was written directly, with the number assigned in
advance.

**Why:** Several specifications were being written at the same time, each in its own working
tree, and a script that picks the next free number from one tree would have given two of them the
same one.

**ADR:** none — a one-off of how the directory was made

## When maths cannot be typeset

From 009.

### Clarification, session 2026-10-01

- Q: What does a reader see where maths cannot be typeset, for example with scripts turned off? →
  A: The notation as the author wrote it, set apart from the prose and readable in both themes.
  The rest of the page is unaffected. Integrated into FR-011 and User Story 2.

### D4. Without typesetting, the reader sees the notation as written

**Ambiguous:** What a reader sees when maths cannot be typeset, such as with scripts turned off.

**Chosen:** The notation as the author wrote it, set apart from the prose and readable in both
themes. The rest of the page is unaffected, and one bad formula does not stop the others (FR-011).

**Why:** The specification must not decide how maths is typeset, which is planning work. Whatever
is chosen, there is a state where it has not happened yet or cannot, and that state needs to be
readable. Requiring typeset maths with scripts off would force typesetting at build or request
time, which means a new dependency (Article VII) or a change to the host project's Sphinx
configuration, and the issue asks for neither.

**ADR:** none — a requirement of this feature, recorded in the spec

## What maths costs a page, and how a page knows it holds some

From 009.

### Clarification, session 2026-10-01

- Q: Does a page with no maths pay anything for this feature? → A: No. Whatever typesetting needs
  is loaded only by pages that hold maths. Integrated into FR-012.

### D5. Maths works with Sphinx's default settings, and costs other pages nothing

**Ambiguous:** Whether the host project has to configure anything for maths, and whether every
page pays for it.

**Chosen:** A docs build made with Sphinx's default settings for maths is typeset with no further
step by the host project (FR-019). A page with no maths loads nothing for it (FR-012, FR-020).

**Why:** G3 and #7 both hold that adopting the package adds no styling step. Most pages of most
documentation hold no maths, and FS-007 already set the expectation that a page does not load
script it has no use for.

**ADR:** none — a requirement of this feature, recorded in the spec

### D12. A page knows it holds maths from its own markup

**Decision:** `BodyRewriter` notes an element whose class list holds `math` while it parses the
body, and the view reads that. The `has_maths_elements` key Sphinx 9.1 writes into a page's file
is not used.

**Why:** The key is template context the HTML builder happens to pass to the JSON builder, not a
documented part of the build, and the host builds with its own Sphinx version. The body is parsed
on every request already, and the same parse is needed for the equation region (D13).

**Revisit if:** Sphinx documents the key as part of the JSON build.

**ADR:** none — local to how one class reads a body; ADR 0003 already covers rewriting a body.

## Where the typesetting comes from

From 009.

### D6. Maths typesetting is fetched from a CDN for now

**Ambiguous:** Whether whatever typesets the maths is shipped with the package, served by the
host project, or fetched by the reader's browser from another site.

**Chosen:** Fetched by the reader's browser from the jsDelivr CDN, the address Sphinx itself uses
by default. The maintainer decided this when reviewing the prototype on 2026-10-02: "CDN is fine
for now".

**Why:** It needs no new dependency and nothing from the host project, and it matches what a
Sphinx HTML build of the same docs would do. The cost is that a documentation app on a network
with no outside access shows the notation as written and not typeset, which the specification
already treats as a readable state (FR-011). The README should say so. Shipping the typesetting
with the package stays open as a later change.

**ADR:** none — provisional by the maintainer's own words; an ADR is due if the typesetting is ever shipped with the package

### D17. The typesetting address is written in the template, at Sphinx's own version tag

**Decision:** `mathjax@4` from jsDelivr, the exact address Sphinx's HTML build uses, written in
`page.html`. No setting, no pinned patch version, no integrity hash.

**Why:** D6 accepted the CDN and named that address. A hash needs a pinned patch version, which
then never receives a fix without a release of this package, and it would cover only the first
file: MathJax fetches its fonts and speech rules from the same CDN afterwards. A setting has no
second use yet (Article II); a host that needs another source overrides the template block. The
README states the exposure.

**Revisit if:** the typesetting is shipped with the package, which D6 leaves open.

**ADR:** none — a consequence of D6, which is itself provisional.

## Colour and contrast

From 009.

### D7. Contrast is this package's job for the combinations it creates

**Ambiguous:** Signatures have several parts that a design may want to tell apart by colour.

**Chosen:** Text in signatures and field lists meets WCAG 2.2 AA (4.5:1) against its own
background in django-mvp's default light and dark themes (FR-018). Typeset maths takes the colour
of the text around it (FR-016), so it inherits whatever contrast that text has.

**Why:** The same rule #7 set for admonitions and highlighted code, for the same reason: theme
colours combined by this package are only as readable as the combinations it makes.

**ADR:** none — the rule ADR 0003 already set, applied to new pairs

### D16. A wrong command is coloured from the theme, by MathJax's own setting

**Decision:** The typesetting settings give `tex.noundefined.color` the value
`var(--mvp-sphinx-code-error)`, and the stylesheet gives `mjx-merror` the same role. No new
colour role is made.

**Why:** An unknown command is not an `mjx-merror`: MathJax shows its name in a literal `red`,
which the prototype's rule never reached and which FR-016 forbids. The setting accepts a CSS
variable. The prototype's choice for a failed formula, the theme's error colour unmixed, measures
2.87:1 on the light page background; the existing code-error role measures 9.2:1 and 10.4:1.

**Revisit if:** the role is not readable on an admonition background, or maths needs a second
colour.

**ADR:** none — local to this feature, nothing downstream inherits it.

## Wide and numbered equations

From 009.

### D13. A wide equation scrolls in the same region a table does

**Decision:** `BodyRewriter` wraps the notation of each equation set out on its own line in the
focusable, named `mvp-sphinx-scroll` region it already gives tables. The prototype scrolled the
typeset container itself.

**Why:** MathJax 4 gives each typeset container keyboard focus for its expression explorer, where
arrow keys walk the expression and do not scroll it, and before typesetting the area took no
focus at all. FR-015 needs the area reachable and scrollable from the keyboard in both states.
The table region already does this and is already styled. The approved look does not change.

**Revisit if:** MathJax scrolls its own overflowing containers from the keyboard.

**ADR:** none — an application of ADR 0003 (rewrite only what CSS cannot) to one more element.

### D15. An equation's link keeps its number as its name

**Decision:** The link in an equation's number is named as heading links already are, which gives
"Link to this equation: (1)". No special case.

**Why:** `sketch.md` asked for a name that says which equation the link leads to. The number is
how a reader and the text refer to it, and it is unique on the page. The notation itself would be
raw markup read aloud.

**Revisit if:** equations gain captions.

**ADR:** none — no change to existing behaviour.

### D21. An equation numbered inside a paragraph is named without its number

**Decision:** When a build renders maths as images, the number sits inside a paragraph and not
directly in the equation. The whole paragraph is wrapped, and the region is named "Equation".

**Why:** The plan fixed where the region opens in that case and left the name open. The number
is then inside the region, where a screen reader meets it anyway, and that configuration is
outside what the feature promises (spec, Assumptions).

**Revisit if:** image-rendered maths becomes something the package supports on purpose.

**ADR:** none — local to this feature, and outside what it promises

## Records made while planning and building

From 009.

### D18. What the design review changed

**Decision:** Seven findings, none blocking, all applied to the plan and tasks before any code:

- The entry link's name (D14) takes the `id` only when it equals the documented name or ends
  with a dot and that name, and only when the signature has one name. A C++ entry's mangled `id`
  and an option's prefixed one pass the looser test and would have been read out. A C entry
  (`c.my_func`) and a JavaScript name with a `$` still take the `id`: accepted, watch item.
- The code sample that only looks like maths moves to the fixture's plain page, so the page that
  must not load the typesetting exists from the first task.
- The equation region opens after the number only when the number is a direct child of the
  equation, so a build that renders maths as images stays well nested.
- The README and CHANGELOG say that the typesetting script runs in the host project's pages with
  the reader's session, and that pages with maths load it after upgrading.
- The test for the removed `?typeset=off` switch is dropped: it could only fail if someone put
  the switch back.
- The browser check at the end of building also covers "On this page" for a heading with maths, the
  source listing's back links, and speech and the failed formula with the region in place.

**Why:** Each costs a sentence now and a rework cycle later.

**ADR:** none — corrections to this feature's own plan.

### D22. What the code review changed

**Decision:** The review approved the change with six findings, none blocking. Four were fixed,
two recorded:

- MathJax scanned everything outside the page content for notation, the host project's shell
  included, while the settings file and the README said it did not. The settings now give it the
  maths elements alone to look in (`startup.elements`). Fixed, with a test tied to the build.
- The README now says the script's address follows the newest 4.x release and carries no
  integrity check, and is exact about content security policies and image-rendered maths.
- A heading link in a non-`dt` element carrying `sig-object` took the name of the entry before
  it. Fixed, with a test.
- Two tests that could not fail by accident: one rewritten against the build, one removed.
- Malformed hand-written markup (an unclosed or self-closed `div.math`) can be wrapped wrongly.
  Not fixed: the class already says so for tables, and its docstring now says so for equations.
- A page with no maths of its own shows raw notation in its previous or next link when the
  neighbouring page's title holds maths. Not fixed: cosmetic, and no page in scope has it.

**Why:** The first was worth fixing at any severity: text a reader controls in a host project's
shell would have been read as TeX on maths pages.

**Revisit if:** a guide titles a page with maths.

**ADR:** none — corrections within this feature.

## Where the code differs

Checked against the code on the source commit. ADR 0009 moved the page-body stylesheet and the body rewrite into the sphinx-daisyui theme. The package keeps only `has_maths` and the typesetting settings.

### How a page knows it holds maths

D12 and R2 had `BodyRewriter` note a `math` element while it rewrote the body. `BodyRewriter` is gone, and the same check is now the function `has_maths(markup)` in `mvp_sphinx/page_body.py`, a standard-library `HTMLParser` that looks for a start tag whose class list holds `math`. `PageView.get` (`mvp_sphinx/views.py`) calls it on every page and passes `has_maths` to the template. `mvp_sphinx/templates/mvp_sphinx/page.html` then loads `mvp_sphinx/maths.js` as a plain script and the library from `https://cdn.jsdelivr.net/npm/mathjax@4/tex-mml-chtml.js` with `defer`, in that order, in the `extra_js` block, as D17 decided.

### The equation region

D13 and R5 had `BodyRewriter` wrap an equation's notation in the package's `mvp-sphinx-scroll` region. The theme now writes it: `div.daisy-sphinx-scroll` with `role="region"`, `tabindex="0"` and the name `Equation`, or `Equation (1)` for a numbered one, holding a second `div.math` with the notation, inside the equation's own `div.math`. Because one `math` element now holds another, `maths.js` names `.math:not(:has(.math))` in `startup.elements`, so the notation is typeset once. D21's naming of an equation numbered inside a paragraph, in a build that renders maths as images, is now whatever the theme writes. The package no longer decides it.

### What MathJax is told to ignore

R3 ignored the class `mvp-sphinx-content`. `maths.js` now ignores `daisy-sphinx-content`, the class on the element that holds the body, and processes `math`.

### The colour of a wrong command

`maths.js` sets `tex.noundefined.color` to the theme's error colour mixed 60% toward its text colour, `color-mix(in oklab, var(--color-error) 60%, var(--color-base-content))`. The error colour alone measures 2.71:1 on django-mvp's `base-200`, the page background, in the default light theme, below the 4.5:1 WCAG 2.2 AA asks of text. The mix measures 5.78:1 in the light theme and 8.99:1 in the dark one, and stays a colour the theme provides. A test measures the pair in both default themes. The theme's stylesheet draws `mjx-merror` on a 14% tint of the error colour, with the theme's text colour.

### Notation that is not typeset

When the library does not load, the notation is shown as written, in the code font, because the theme sets the monospace font on `.math`. The README says this, and says what a content security policy has to allow.
