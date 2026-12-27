# FS-004 research

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/004-theme-styled-content/research.md (all of it: R1 to R6)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/009-api-reference-and-maths/research.md (its opening paragraphs, R6, R7, R8 and R9: what reference entries are made of, the contrast of the pairs the prototype created and what the tests can see. The opening, R8 and R9 are in FS-005's research too, and R1 to R5, about maths, are FS-005's alone)

Each section below keeps its own numbers, and they belong to the old specification named in the section's "From 0NN." line: old 004 (the styling of user-guide content, written for issue #7) or old 009 (API reference pages and maths, written for issue #13), the two this spec was built from. A D-number is one of that spec's decisions, an R-number a section of its research, an FR- or SC-number one of its requirements or success criteria, and "User Story n" one of its stories, which are not this spec's US-numbers. The two old specs numbered separately, so 004's D3 and 009's D3 are different decisions. A T-number names a task in the old spec's task list, and ARCH-, SPEC-, CSS-, STD-, TST-, DOC- and SEC-numbers name findings of the reviews made while it was planned and built. A file named beside the text (`spec.md`, `plan.md`, `research.md`, `sketch.md`) belonged to that old spec's own folder. FS-001, FS-002, FS-004 and FS-007, where the old text names them, mean what they mean now: serving pages, the contents in the sidebar, page content in the site's theme and search. Issue numbers are this repository's: #4 serving pages (FS-001), #5 the contents in the sidebar (FS-002), #6 On this page and previous and next (FS-003), #7 the styling of page content (this spec), #10 search (FS-007), #12 live examples (FS-008) and #13 API reference pages and maths (this spec and FS-005). An "Article" is an article of `CONSTITUTION.md`, and a G-number a goal in `GOALS.md`. The text was written before and while each feature was built, and much of it describes the package's own stylesheet and body rewrite, which ADR 0009 later replaced with the sphinx-daisyui theme's; what the code does now is in [decisions.md](decisions.md), "Where the code differs".

## Where the findings were read

From 004.

Evidence behind the plan. Everything about Sphinx was read from a probe build made with the
Sphinx the dev group resolves (9.1.0); everything about django-mvp from the installed
`.venv/lib/python3.13/site-packages/mvp` (0.25.x).

From 009.

Premises read from Sphinx 9.1.0 and django-mvp 0.25.0 as installed in the development
environment, from a real `sphinx-build -b json` of the demo guide (`demo/docs/`), and from the
approved prototype running in a browser with MathJax 4.1.3. Each is something the plan relies on.

There is no `planning-notes.md` for this feature. The inputs are `sketch.md` (what the screens
need, what the prototype faked) and the decisions already recorded, D6 above all.

## What a page body holds

From 004.

### R1. What a page body looks like

`sphinx-build -b json` writes the page body as HTML in the `.fjson` file's `body` key. A probe
page carrying every construct in the spec produced:

| Construct | Markup |
|---|---|
| Heading | `<h2>Text<a class="headerlink" href="#id" title="Link to this heading">¶</a></h2>` inside `<section id="id">` |
| Admonition | `<div class="admonition note"><p class="admonition-title">Note</p>…</div>` |
| Generic admonition | `<div class="admonition-custom-title admonition">` (no kind class) |
| See also | `<div class="admonition seealso">` |
| Version notes | `<div class="versionadded">`, `<div class="versionchanged">`, `<div class="deprecated">`, each a `<p>` opening with `<span class="versionmodified added">` |
| Code | `<div class="highlight-python notranslate"><div class="highlight"><pre>` with Pygments short token classes (`k`, `nf`, `s2`, `c1`, `mi`, `o`, `p`, `w`, …) |
| Code caption | `<div class="literal-block-wrapper docutils container" id="id1"><div class="code-block-caption"><span class="caption-text">…</span><a class="headerlink" … title="Link to this code">¶</a></div>` |
| Line numbers | `<span class="linenos">1</span>` inline in the `pre` |
| Emphasised line | `<span class="hll">…</span>` wrapping the whole line |
| Table | `<table class="docutils align-default" id="id2">`, optional `<caption><span class="caption-text">…</span><a class="headerlink" … title="Link to this table">¶</a></caption>` |
| Figure | `<figure class="align-default"><img …><figcaption><p><span class="caption-text">…</span><a class="headerlink" … title="Link to this image">¶</a></p></figcaption></figure>` |
| Glossary | `<dl class="simple glossary"><dt id="term-Term">Term<a class="headerlink" href="#term-Term" title="Link to this term">¶</a></dt><dd>…</dd></dl>` |
| Cross-reference | `<a class="reference internal" href="…"><span class="xref std std-term">…</span></a>` |
| Key | `<kbd class="kbd docutils literal notranslate">Ctrl</kbd>+<kbd …>C</kbd>` |
| Label | `<span class="guilabel"><span class="accelerator">S</span>ave</span>` |
| Menu path | `<span class="menuselection">File ‣ Open</span>` |

Consequences for the plan:

- **Every headerlink's accessible name is "¶".** Its visible content is the pilcrow, and the
  `title` attribute is only a description. FR-010 needs a name, which CSS cannot give, so the
  body is rewritten before it is rendered (plan, *Body rewrite*).
- **Headerlinks are not only on headings.** Code captions, table captions, figure captions and
  glossary terms carry them too. One rule names them all from the text of the element that holds
  them.
- **The `title` attribute is already localised** by the docs build's own `language`, and it says
  what kind of thing the link points at ("heading", "term", "table"). The accessible name reuses it.
- **A table is not a scroll container.** Keyboard scrolling of an overflowing region needs an
  element that takes focus (`tabindex="0"`), and giving a `<table>` itself `display: block` and
  `role="region"` would override its table role. So each table is wrapped (FR-008).
- **Unknown admonition kinds still carry `admonition`.** A rule on `.admonition` alone gives every
  admonition the informational look, and meaning rules override it (FR-004's fallback).

## Ordinary text

From 004.

### R2. django-mvp already styles ordinary text in the theme

The page template (FS-001) wraps the body in `<article class="prose …">`. django-mvp's packaged
stylesheet ships Tailwind Typography's `.prose` and daisyUI's `:root .prose` override, which sets
every `--tw-prose-*` variable from the theme (`--tw-prose-body: var(--color-base-content)` and so on;
read from `mvp/static/css/django-mvp.css`). Headings, paragraphs, lists, block quotes, links and
inline code therefore already read as the site's own text and follow the theme.

FR-001 needs no new styling for those elements: daisyUI's override also drops Typography's
backticks around inline code and draws it on `--color-base-200` with a `--color-base-300` border. What `prose`
does not cover is Sphinx's own class names (admonitions, Pygments tokens, captions, glossary,
labels, menu paths). The stylesheet adds those and nothing that `prose` already does.

Keys come nearly free: Sphinx writes `:kbd:` as `<kbd class="kbd …">`, and django-mvp's stylesheet
ships daisyUI's `.kbd` component (bordered, `--color-base-200` background, `--radius-field`), so
keys already render as the site's own key caps.

## How the styling reached the page

From 004.

### R3. How a stylesheet can reach the page with no adoption step

`mvp/base.html` has a `{% block styles %}` holding django-mvp's own `<link>`. The package's page
template extends the host's `base.html`, so it can extend that block with `{{ block.super }}` and
one more `<link>` to a static file shipped inside `mvp_sphinx/static/`. Every host project on
django-mvp already has `django.contrib.staticfiles` and runs `collectstatic` for django-mvp's own
stylesheet, so the file is served with no step by the host (FR-017, SC-006), and only pages the
documentation app renders load it (FR-016).

The prototype put its rules in django-mvp's Tailwind source instead. That is not available to a
separate package, and a Tailwind build inside this package would be a build step for us and a
second copy of Tailwind's reset on the page. The stylesheet is plain CSS: its rules key off
Sphinx's class names and the theme's `--color-*` custom properties, and it needs nothing Tailwind
generates.

## The theme's colours and contrast

From 004.

### R4. The theme's colours, and the two default themes

django-mvp's stylesheet defines `[data-theme=light]` and `[data-theme=dark]` blocks with the
daisyUI 5 colour roles as `oklch()` values: `--color-base-100/200/300`, `--color-base-content`,
`--color-primary`, `--color-info`, `--color-success`, `--color-warning`, `--color-error`,
`--color-accent`, `--color-secondary`, `--color-neutral` and their `-content` pairs. The theme
switcher changes `data-theme` on `<html>` without a reload, so anything written as
`var(--color-*)` follows it (FR-014).

Measured from those values, the prototype's choices fail FR-015 in the light theme: status
colours are light (success L 76%, warning L 82%, info L 74%), so a token coloured
`var(--color-success)` on `--color-base-200` (L 98%) is well under 3:1. Mixing each token colour
toward `--color-base-content` (`color-mix(in oklab, var(--color-success) N%, var(--color-base-content))`)
darkens it in the light theme and lightens it in the dark theme, because base-content is the
theme's own text colour. The mix keeps FR-002 (every input is a theme colour) and SC-001 (no
literal).

### R5. Measuring contrast without a browser

The repository has no browser tests. Contrast is a computation,
so it is tested as one: parse the two default themes' `--color-*` values from django-mvp's
installed stylesheet, resolve the package stylesheet's colour custom properties against them
(`var()` and `color-mix(in oklab, …)` are the only forms it uses), convert OKLab to sRGB, and
compute WCAG relative luminance and contrast.

- OKLCH → OKLab: `a = C·cos h`, `b = C·sin h`. OKLab → linear sRGB: Björn Ottosson's published
  matrices. Linear sRGB → WCAG luminance: `0.2126 R + 0.7152 G + 0.0722 B` on the linear values,
  clamped to [0, 1].
- `color-mix(in oklab, A p%, B)` of opaque colours is a linear interpolation of L, a and b
  (CSS Color 5 §2). The package never mixes toward `transparent`, so premultiplication never arises.
- Clamping out-of-gamut channels differs slightly from a browser's gamut mapping. The mixes the
  plan uses are between in-gamut theme colours, and each pair carries headroom above 4.5:1, so the
  difference cannot flip a result.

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

## Anchors under the top bar

From 004.

### R6. Anchors under the fixed top bar

django-mvp's header is sticky at the top of the viewport when `layout.navbar.sticky` is on
(`cotton/app/header/index.html`: `sticky z-10 top-0`). An element reached by its anchor is
scrolled to the viewport's top edge and lands under it. `scroll-margin-top` on the anchored
elements themselves (headings, glossary terms, and anything else with an `id` in the body) moves
it clear. The prototype used `5rem`, which the maintainer saw working. It sits on the content's own elements,
not on `html`, so the shell is untouched (FR-016).

## Reference entries

From 009.

### R6. What Sphinx writes for reference entries

Every domain writes an entry as `<dl class="<domain> <kind>">` holding
`<dt class="sig sig-object <domain>" id="...">` and a `<dd>`. Inside the `dt`:
`span.sig-prename` (module or class path, absent on a nested member), `span.sig-name` (the
documented name), `span.sig-paren`, `em.sig-param`, `span.default_value`, `span.sig-return`,
leading `em.property` for keywords, then with `sphinx.ext.viewcode` an
`a.reference.internal > span.viewcode-link`, and last `a.headerlink` titled "Link to this
definition". Field groups are `dl.field-list` with `dt` labels ending in `span.colon`. A
deprecation inside an entry is the same `div.deprecated` FS-004 already styles. An autosummary
table is `table.autosummary`, which `BodyRewriter` already wraps like any table.

A hand-written entry (`.. py:function::`) and a generated one (`.. autofunction::`) come out
identical, and other domains (`js`, `c`) use the same `sig-object`, `sig-name` and `sig-param`
classes with a different domain class. The stylesheet keys on those shared classes only.

The `id` Sphinx gives a Python entry is its full dotted name (`demo.links.Guide.address`), and
a JavaScript entry's usually is (`$.getJSON` under a module becomes `jmod.-.getJSON`). Other
domains prefix or mangle it: C++ `_CPPv43Foo`, an option `cmdoption-v`, C `c.my_func`.

### R7. The entry link's accessible name

`BodyRewriter.name_heading_link` names a heading link from all the text before it in its holder.
For an entry that is the whole signature, parameters, return type and `[source]` included. The
entry's own name is in `sig-prename` + `sig-name`; a nested member has only `sig-name`, which two
classes on a page can share. The `id` is unique on the page and, where it ends with the
documented name, is the full dotted name a developer would say.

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
