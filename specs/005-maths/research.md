# FS-005 research

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/009-api-reference-and-maths/research.md (its opening paragraphs, R1 to R5, R8 and R9: what Sphinx writes for maths, how a page knows it holds maths, what MathJax is told to read, a formula with a mistake, keyboard access to a wide equation, contrast and what the tests can see. The opening, R8 and R9 are in FS-004's research too, and R6 and R7, about reference entries, are FS-004's alone)

Each section below keeps its own numbers, and every one of them belongs to old specification 009 (API reference pages and maths, written for issue #13), named in each section's "From 009." line: a D-number is one of its decisions, an R-number a section of its research, an FR- or SC-number one of its requirements or success criteria, and "User Story n" one of its stories, which are not this spec's US-numbers. A file named beside the text (`spec.md`, `plan.md`, `sketch.md`) belonged to 009's own folder. FS-004 and FS-007, where the old text names them, mean what they mean now: page content in the site's theme and search. Issue numbers are this repository's: #6 On this page (FS-003), #7 the styling of page content (FS-004), #12 live examples (FS-008) and #13 the issue 009 was written for. An "Article" is an article of `CONSTITUTION.md`, and a G-number a goal in `GOALS.md`. ADR 0003 is the decision, since replaced by ADR 0008 and then ADR 0009, that the package styled page content with its own stylesheet and rewrote the body for what CSS could not do. The text was written before and while the feature was built; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Where the findings were read

From 009.

Premises read from Sphinx 9.1.0 and django-mvp 0.25.0 as installed in the development
environment, from a real `sphinx-build -b json` of the demo guide (`demo/docs/`), and from the
approved prototype running in a browser with MathJax 4.1.3. Each is something the plan relies on.

There is no `planning-notes.md` for this feature. The inputs are `sketch.md` (what the screens
need, what the prototype faked) and the decisions already recorded, D6 above all.

## What Sphinx writes for maths

From 009.

### R1. What Sphinx writes for maths

With its default settings (`sphinx/ext/mathjax.py:152-155`, delimiters `\(` `\)` and `\[` `\]`),
the JSON build leaves the author's notation in the page body for the browser:

- inside a sentence: `<span class="math notranslate nohighlight">\(t = w / r\)</span>`
- on its own line: `<div class="math notranslate nohighlight">\n\[ ... \]</div>`
- numbered: the `div` carries `id="equation-<label>"` and starts with
  `<span class="eqno">(1)<a class="headerlink" href="#equation-<label>" title="Link to this
  equation">¶</a></span>`, followed by the notation as a bare text node
- a reference to a numbered equation: `<a class="reference internal" href="#equation-<label>">(1)</a>`

Nothing in the JSON build typesets it and no script reference is carried in the page's file. In
an HTML build Sphinx adds `https://cdn.jsdelivr.net/npm/mathjax@4/tex-mml-chtml.js` with `defer`
(`sphinx/ext/mathjax.py:31,137-139`). That is the address D6 accepts.

## How a page knows it holds maths

From 009.

### R2. How a page knows it holds maths

The prototype searches the body for the characters `class="math`, which would also match a code
sample showing that markup. Two honest ways to know:

- **`has_maths_elements` in the page's file.** Sphinx 9.1 writes it (`True` on the maths page,
  `False` on the others, absent on Sphinx's own pages). It is template context the HTML builder
  happens to hand the JSON builder (`sphinx/builders/html/__init__.py:664`), alongside keys such
  as `alabaster_version`. It is not a documented part of the build, and the host builds with a
  Sphinx version of its own choosing. **Not adopted.**
- **`BodyRewriter` sees the element.** It already parses every body the view renders. An element
  whose class list holds `math` is maths; text inside a code sample is escaped and never an
  element. **Adopted.** One parse, no dependence on the Sphinx version, and the same parse is
  needed for R5.

A host project that tells Sphinx to render maths as images still gets `div.math` and
`span.math` around the images, so such a page loads the typesetting and finds nothing to typeset.
The spec's Assumptions leave that configuration to whatever it produces. Not worth a second rule.

## Typesetting only what Sphinx marked

From 009.

### R3. Limiting typesetting to what Sphinx marked

MathJax reads `window.MathJax` when its script runs. `options.ignoreHtmlClass` and
`options.processHtmlClass` are matched against whole class names, so ignoring
`mvp-sphinx-content` and processing `math` means that inside the page content only `.math`
elements are typeset. Text outside the content, such as "On this page", is still scanned. Checked in the
browser: 21 containers on the demo maths page, all inside `.math`, and a dollar sign or backslash
elsewhere on the page is untouched. A wrapper with class `mvp-sphinx-scroll` inside `div.math`
(R5) is still processed, because that class name is not the ignored one.

The settings file is loaded with a plain `<script src>` and the library with `defer`, both in the
shell's `extra_js` block (`mvp/templates/mvp/base.html:134`). A plain script always runs before a
deferred one, so the order holds whatever else the host puts on the page, provided the two tags
keep those attributes. That is what a test pins.

## A formula with a mistake

From 009.

### R4. What a reader sees when a formula is wrong

MathJax 4's default TeX packages include `noundefined`: an unknown command is shown as its own
name inside the typeset formula, coloured `red`, and the rest of the formula and of the page is
typeset. Checked in the browser with the demo's deliberate mistake: no `mjx-merror` element is
produced for an unknown command, so the prototype's `mjx-merror` rule did not apply to it and the
red is MathJax's own literal colour. That breaks FR-016.

`tex.noundefined.color` accepts any string and writes it into the element's `style`. Set to
`var(--mvp-sphinx-code-error)` it resolves on the page (checked: computed colour is the theme's).
A formula MathJax cannot parse at all (unbalanced braces) does produce `mjx-merror`, which the
stylesheet rule covers.

The prototype coloured a failed formula with `--mvp-sphinx-admonition-dangerous`, which is the
theme's error colour unmixed: 2.87:1 on the page background in the light theme. The existing role
`--mvp-sphinx-code-error` measures 9.2:1 (light) and 10.4:1 (dark) on the page background.

## A wide equation from the keyboard

From 009.

### R5. Keyboard access to a wide equation

MathJax 4 gives every typeset container `tabindex="0"`, speech text and Braille
(`data-semantic-speech`, an `mjx-speech` child with `role="tree"`). That meets FR-013 with nothing
from this package. It also means arrow keys inside a focused container explore the expression and
do not scroll it. The prototype made the container the scrolling area, so a keyboard reader could
not scroll a wide equation, and before typesetting the area had no focus at all.

The package already solves this for tables: `BodyRewriter` wraps each one in
`<div class="mvp-sphinx-scroll" role="region" tabindex="0" aria-label="...">`, which
`content.css` scrolls sideways and outlines on focus (ADR 0003: rewrite only what CSS cannot).
The same wrapper around an equation's notation works before and after typesetting and does not
depend on MathJax's internals. The number stays outside it, so it does not scroll away.

## Contrast

From 009.

### R8. Contrast of the pairs the prototype created

Measured with the suite's own `ColourMath`, light / dark:

| Text on background | Ratio |
|---|---|
| muted on the code background (module path, return arrow) | 7.12 / 7.84 |
| keyword role on the code background | 12.93 / 9.3 |
| string role on the code background (default values) | 7.38 / 12.44 |
| muted on the page background (field labels, equation numbers) | covered by an existing test |
| theme error colour on the page background (prototype's failed formula) | **2.87** / 5.52 |
| code-error role on the page background | 9.2 / 10.4 |

Every signature colour is an existing `--mvp-sphinx-code-*` role or the muted role, which
`TestCodeStylesheet` already measures on the code background. What no test does yet is tie the
signature and maths rules to those roles, so a later edit could introduce an unmeasured pair.

## What the tests can and cannot see

From 009.

### R9. What the suite can and cannot see

Typesetting happens in the reader's browser, so no server-side test sees typeset maths. Tests
cover what the server decides: which pages carry the two script tags and in what order, that the
notation reaches the page as written inside `.math`, the scroll region and its name, link names
and targets. What only a browser shows is checked in a browser before the pull request is marked ready, and
recorded in the pull request:

- typeset output on the maths page, with the equation region in place (SC-003), including that
  each container still carries speech (FR-013) and that the formula with a mistake does not stop
  the others (FR-011)
- no sideways scrolling of the page at 320 pixels, on the reference page and the maths page
  (SC-004)
- the switch between the light and dark themes (FR-017)
- what a reader sees in "On this page" for a heading that holds maths
- the source listing page and its links back to the documentation, in both themes
