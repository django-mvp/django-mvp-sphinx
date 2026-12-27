# FS-004 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/004-theme-styled-content/decisions.md (all of it: the opening, "How the reading of the issue was settled", "A prototype the plan may start from", the self-resolved decisions, "Open risks" and D1 to D11 under "Planning decisions")
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/004-theme-styled-content/spec.md (its Clarifications, session 2026-09-30, all five questions and answers, with the paragraph that opens them)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/009-api-reference-and-maths/decisions.md (the opening, "The reading the specification was written from", D1, D2, D3, D7, D8, D9, D10, D11, D14, D18, D19, D20 and D22: reference entries, their links, contrast, the scope boundaries and the review records. The opening, the reading, D7, D10, D11, D18 and D22 are in FS-005's decisions too, and the rest, about maths, are FS-005's alone)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/009-api-reference-and-maths/spec.md (its Clarifications, session 2026-10-01: the paragraph that opens them and the first, second and fifth questions and answers, on hand-written entries, the indices and entry links; the third and fourth are in FS-005's decisions)

Each section below keeps its own numbers, and they belong to the old specification named in the section's "From 0NN." line: old 004 (the styling of user-guide content, written for issue #7) or old 009 (API reference pages and maths, written for issue #13), the two this spec was built from. A D-number is one of that spec's decisions, an R-number a section of its research, an FR- or SC-number one of its requirements or success criteria, and "User Story n" one of its stories, which are not this spec's US-numbers. The two old specs numbered separately, so 004's D3 and 009's D3 are different decisions. A T-number names a task in the old spec's task list, and ARCH-, SPEC-, CSS-, STD-, TST-, DOC- and SEC-numbers name findings of the reviews made while it was planned and built. A file named beside the text (`spec.md`, `plan.md`, `research.md`, `sketch.md`) belonged to that old spec's own folder. FS-001, FS-002, FS-004 and FS-007, where the old text names them, mean what they mean now: serving pages, the contents in the sidebar, page content in the site's theme and search. Issue numbers are this repository's: #4 serving pages (FS-001), #5 the contents in the sidebar (FS-002), #6 On this page and previous and next (FS-003), #7 the styling of page content (this spec), #10 search (FS-007), #12 live examples (FS-008) and #13 API reference pages and maths (this spec and FS-005). An "Article" is an article of `CONSTITUTION.md`, and a G-number a goal in `GOALS.md`. The text was written before and while each feature was built, and much of it describes the package's own stylesheet and body rewrite, which ADR 0009 later replaced with the sphinx-daisyui theme's; what the code does now is in the last section of this file, "Where the code differs".

## How these decisions were taken

From 004.

Rationale too long to sit inside `spec.md`, plus every ambiguity resolved without asking the
maintainer. The specification stands alone. This file records why it says what it says.

### How the reading of the issue was settled

The maintainer delegated this specification and asked for no questions. The reading of #7 was
written from the issue, its siblings (#4 to #13), the README, `GOALS.md`, `CONSTITUTION.md`
Articles XII and XIII, `CONTEXT.md`, the roadmap, and the prototype described below. It was
treated as agreed. Every place the issue is silent and a reading was chosen is listed here.

### A prototype the plan may start from

A working prototype was built inside django-mvp before this repository existed, on the branch
`wip/sphinx-docs-in-sidebar` of github.com/django-mvp/django-mvp. It already styles admonitions,
highlighted code, wide tables and heading links from the theme's colours, and the maintainer
reviewed it and liked it. Its decisions are the default reading wherever #7 is silent, and the plan
may start from its styling. It was built on django-sphinx-view, a dependency this package drops, so
only its styling carries over, not its view.

### Self-resolved decisions

The decisions taken without asking the maintainer, each under its topic below, were the "Self-resolved decisions" of 004's file.

### Planning decisions (made while planning, 2026-09-30)

Numbered from here on, so later stages can cite them.

### Clarifications, session 2026-09-30

The coverage scan found five ambiguities. Each was answered from the issue, its siblings, the
constitution and the prototype this package grew from. Longer rationale is in `decisions.md`.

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

## Ordinary text

From 004.

### Clarification, session 2026-09-30

- **Q: The issue names notes, warnings, code, tables and glossaries. Does "look like the rest of
  the site" also cover the ordinary text of a page (headings, paragraphs, lists, links, inline
  code)?**
  A: Yes. A page's body arrives as plain HTML, and without styling its headings, lists and links
  lose the look the rest of the site gives them, which is the problem the issue describes. #4 puts
  the page in the shell and this feature styles what is inside it. Recorded as FR-001.

### The ordinary text of a page is in scope

The issue lists notes, warnings, code, tables and glossaries. It does not mention headings,
paragraphs, lists and links. They are included because a page's body arrives as plain HTML, and
the shell's base styles reset headings, lists and links to unstyled text. Without them a page looks
like a different site, which is the problem the issue states. #4 puts the page in the shell and
says it appears "in the site's theme", but its deliverables are about serving, not about what the
body looks like. If #4's specification ends up claiming the ordinary text, FR-001 moves to it and
this feature keeps the rest.

### Open risk

- **Overlap with #4 on ordinary text.** Both specifications are being written at the same time.
  If #4 claims the styling of headings, paragraphs, lists and links, FR-001 moves there.

### D6. The body's ordinary text is left to django-mvp's `prose`

**Decision:** No rules for headings, paragraphs, lists, block quotes, links or inline code.

**Why:** The page template already wraps the body in `prose`, and daisyUI's override of it sets
every prose colour from the theme (research R2). FR-001 holds today; restyling it would only
diverge from the rest of the site.

**Revisit if:** the maintainer's review of the pull request finds an ordinary element that reads differently from the site.

**ADR:** none — a statement of what django-mvp already provides, nothing later work must abide by

## Where the page sits

From 004.

### Where the page sits on the screen belongs to #4

The prototype also decided the reading area's width and restyled the page's own first heading as
the page title. Both are about the page's layout rather than its content, and #4 owns the page.
This feature leaves them alone.

## Admonitions

From 004.

### Clarification, session 2026-09-30

- **Q: Sphinx and its extensions can produce admonition kinds this package does not know about,
  such as a generic admonition with a custom title or one from a third-party extension. How do
  those look?**
  A: Like a note. Every admonition is shown as an admonition, and a kind with no meaning of its own
  falls back to the informational one rather than rendering as unstyled text. Recorded as FR-004.

### Admonition meanings

Five meanings, following the prototype's mapping onto the theme's status colours:

| Meaning | Admonition kinds | Prototype colour role |
|---|---|---|
| Informational | note, seealso, and any kind with no known meaning | info |
| Helpful | tip, hint | success |
| Important | important | primary |
| Cautionary | warning, caution, attention, deprecated | warning |
| Dangerous | danger, error | error |

Which colour role stands for which meaning is a taste call the maintainer approved in the
prototype. The specification names meanings, not colours, so the mapping can change without a
requirement changing. Deprecation notes join the cautionary group because they tell the reader to
stop relying on something. Version-added and version-changed notes are informational.

### Unknown admonition kinds fall back to informational

Sphinx's generic admonition with a custom title, and admonitions from third-party extensions, carry
kinds this package cannot know in advance. Falling back to the informational meaning keeps them
looking like admonitions rather than dropping to plain text, and never raises alarm the author did
not intend.

## Sphinx's own stylesheets, and how the styling reaches the page

From 004.

### Clarification, session 2026-09-30

- **Q: A docs build ships Sphinx's own stylesheets, including the one that colours highlighted
  code. Are they used?**
  A: No, with one exception. A Sphinx stylesheet carries fixed colours and a Sphinx theme's look,
  which Article XIII rules out, so the pages never load them. The exception is the page-body
  stylesheet of the sphinx-daisyui theme, which reads only daisyUI's tokens and is written into
  every build made with that theme. Highlighted code takes its colours from the theme like
  everything else. Recorded as FR-003 and FR-006.

### Sphinx's own stylesheets are never loaded

A docs build copies Sphinx's static files, including a stylesheet for the page layout and one that
colours highlighted code with a fixed palette. Loading either would bring in fixed colours and a
Sphinx theme's look, which Article XIII rules out. Code highlighting instead maps the highlighter's
token kinds onto the theme's colours, as the prototype does.

### Styling needs no adoption step

G3 promises adoption with a mount and one line of Sphinx configuration. A styling feature that
needed the host to include a stylesheet or run an asset build would break that promise, so the
styling reaches the page with the documentation app itself.

### D1. One plain-CSS stylesheet, shipped as a static file and linked by the page template

**Decision:** The styling is `mvp_sphinx/static/mvp_sphinx/content.css`, plain CSS keyed off
Sphinx's class names and the theme's `--color-*` custom properties, linked from the page
template's `styles` block after django-mvp's own stylesheet.

**Why:** The prototype put its rules in django-mvp's Tailwind source, which a separate package
cannot touch. A Tailwind build inside this package would be a build step for us and a second copy
of Tailwind's reset on the page. Every rule reads a class Sphinx wrote, so nothing needs
generating. A static file inside an installed app reaches the page through the staticfiles setup
every django-mvp host already has, which is what FR-017 asks for, and only pages the documentation
app renders link it (FR-016). (research R3)

**Revisit if:** django-mvp grows a way for an installed app to contribute rules to its own
stylesheet.

**ADR:** docs/adr/0003-style-page-content-with-a-scoped-theme-stylesheet-and-rewrite-only-what-css-cannot.md

### D2. Accessible names and focusable table areas come from rewriting the body in Python

**Decision:** `BodyRewriter`, on the standard library's `HTMLParser`, rewrites each page body
before it is rendered: every heading link gets an `aria-label`, every outermost table is wrapped
in a focusable, named scrolling region. Everything else is re-emitted as written.

**Why:** FR-008 and FR-010 need attributes CSS cannot add. A script would add JavaScript to every
page, which the spec turns down for the copy button on the same grounds, and a build-time Sphinx
extension would only help hosts who add it, while FR-017 promises the styling with no step. The
standard library's parser avoids a new dependency.

**Revisit if:** the package gains a Sphinx extension every host is required to load anyway
(#5's navigation extension is optional for pages); the rewrite could then move into the build.

**ADR:** docs/adr/0003-style-page-content-with-a-scoped-theme-stylesheet-and-rewrite-only-what-css-cannot.md

## Colours and contrast

From 004.

### Clarification, session 2026-09-30

- **Q: Colours taken from the theme are only as readable as the combinations this package makes
  from them, for example tinted admonition backgrounds or coloured code tokens. Who is responsible
  for their contrast?**
  A: This package, for the combinations it creates. Text inside admonitions and highlighted code
  meets WCAG 2.2 AA contrast against its own background in django-mvp's default light and dark
  themes. The contrast of the theme's own colours stays the theme's concern. Recorded as FR-015.

### Contrast of what this package creates is this package's concern

The contrast of the theme's own colours is the theme's concern, as django-mvp decides for itself.
This package creates new combinations from them: tinted admonition backgrounds behind body text,
and theme colours used as text on the code background. Those combinations are measured against
WCAG 2.2 AA in django-mvp's default light and dark themes. A host project on another theme gets the
same styling drawn from its own colours, and contrast then rests with that theme.

### Open risk

- **Contrast in the dark theme.** Theme colours used as code-token text on a dark code background
  may fall short of 4.5:1 for some roles (warning yellow on a light background is the usual
  offender in the light theme). The plan may need to mix a token colour toward the text colour to
  meet FR-015, which changes how the highlighting looks but not where its colours come from.

### D5. Every colour the stylesheet creates is a named custom property, mixed from theme colours

**Decision:** One rule at the top of the stylesheet declares each colour the package makes
(`--mvp-sphinx-…`) as a theme colour or a `color-mix(in oklab, …)` of two; every other rule only
reads them. Code token colours are theme roles mixed toward `--color-base-content`.

**Why:** It makes SC-001 and SC-005 checkable from the file: the test resolves each property
against django-mvp's default light and dark themes and measures the pairs. Mixing toward the
theme's own text colour darkens a token in the light theme and lightens it in the dark one, so one
mix serves both (research R4). The prototype's unmixed status colours fall under 3:1 on the light
code background.

**Revisit if:** django-mvp ships code-token colour roles of its own.

**ADR:** docs/adr/0003-style-page-content-with-a-scoped-theme-stylesheet-and-rewrite-only-what-css-cannot.md

From 009.

### D7. Contrast is this package's job for the combinations it creates

**Ambiguous:** Signatures have several parts that a design may want to tell apart by colour.

**Chosen:** Text in signatures and field lists meets WCAG 2.2 AA (4.5:1) against its own
background in django-mvp's default light and dark themes (FR-018). Typeset maths takes the colour
of the text around it (FR-016), so it inherits whatever contrast that text has.

**Why:** The same rule #7 set for admonitions and highlighted code, for the same reason: theme
colours combined by this package are only as readable as the combinations it makes.

**ADR:** none — the rule ADR 0003 already set, applied to new pairs

## Wide tables

From 004.

### Clarification, session 2026-09-30

- **Q: A table can be scrolled sideways, but only someone with a pointer can scroll a region that
  never receives focus. Does a wide table need to be scrollable from the keyboard?**
  A: Yes. A region that scrolls and cannot be reached by keyboard fails WCAG 2.1.1, and the reader
  it excludes has no other way to see the hidden columns. Recorded as FR-008.

### Wide tables are scrollable from the keyboard

The issue asks that wide tables not widen the page. The obvious way to do that makes the table
scroll inside its own area, and a scrolling area that cannot take keyboard focus locks a keyboard
reader out of the hidden columns (WCAG 2.1.1). The requirement was added so the plan cannot miss it.

### D4. Every table gets the scrolling region, wide or not

**Decision:** The rewrite wraps every outermost table, because the server cannot know which will
overflow on the reader's screen.

**Why:** Width depends on the reader's viewport. The cost is one extra tab stop per table, which
is the usual pattern for WCAG 2.1.1 on scrollable tables.

**Revisit if:** readers report the extra tab stops as a nuisance on table-heavy pages; a script
that removes `tabindex` from regions that do not overflow is the known refinement.

**ADR:** none — a local choice in this feature's rewrite, easy to refine without touching anything else

### D9. A table's label is its caption's markup up to the heading link

**Decision:** `BodyRewriter` reads the caption as the markup between `<caption>` and the first
`a.headerlink` (or `</caption>` when there is none), strips tags, decodes entities and collapses
whitespace. A table whose end tag never arrives is left unwrapped.

**Why:** Sphinx puts the caption text in `span.caption-text` and the pilcrow link after it, so
cutting at the link needs no span tracking and still works for inline markup inside the caption.
Wrapping a table with no end tag would need a guessed end offset; leaving it as written keeps the
"nothing is invented" rule of the splice.

**Revisit if:** a Sphinx theme or extension puts other text after the caption text that is not the
heading link.

**ADR:** none — an implementation detail of BodyRewriter

## Links to headings, terms and entries

From 004.

### Heading links have an accessible name and land clear of the top bar

Sphinx gives each heading a link whose visible text is a pilcrow, which a screen reader reads out
as a punctuation mark. The requirement asks for a name that says which section the link goes to.
The shell's top bar is fixed, so a heading reached by its anchor would otherwise land underneath
it. The prototype fixed both, and both are kept.

### Glossary terms carry links like headings do

Sphinx gives glossary terms anchors, and cross-references to a term land on them. Treating a term
like a heading, with a link a reader can copy and landing clear of the top bar, makes linking to a
definition work the same way as linking to a section.

### D3. A heading link's name is Sphinx's own title plus the heading's text

**Decision:** `aria-label="<title>: <text of the element holding the link>"`, the title being the
link's `title` attribute ("Link to this heading", "Link to this term", …).

**Why:** Sphinx writes that title in the docs build's own language and already says what kind of
thing the link points at, so the package adds no translatable string and a term's link is not
called a section's. The text makes each name unique on the page (FR-010).

**Revisit if:** a Sphinx release drops the `title` attribute; the label then falls back to the
text alone, which still meets FR-010.

**ADR:** none — a naming detail inside BodyRewriter, stated in its docstring

### D10. The holder of a heading link is the innermost open element

**Decision:** `BodyRewriter` keeps a stack of open elements (offset where each one's content
starts). A heading link is named from the text between the start of the innermost open element's
content and the link. Void elements are never pushed, and an end tag closes the innermost element
of its name and everything opened inside it.

**Why:** Sphinx puts the link as the last child of the heading, term or caption, so "the element
that directly holds the link" is exactly the top of the stack, and no per-tag list of headings is
needed. Closing by name keeps the stack right for the unclosed `<li>` and `<p>` a raw directive can
leave.

**Revisit if:** Sphinx wraps the link in an element of its own.

**ADR:** none — an implementation detail of BodyRewriter

From 009.

### Clarification, session 2026-10-01

- Q: #7 gave headings a link a reader can copy. Do reference entries get one? → A: Yes. Pointing a
  colleague at one function is the commonest reason to link into reference documentation, and
  Sphinx already gives each entry an anchor. Entries behave as headings do: the link stays out of
  the way until it is pointed at or focused, and following it brings the entry into view.
  Integrated into FR-005, FR-006 and User Story 3.

### D3. Entries get a copyable link, as headings do

**Ambiguous:** #7 gave headings and glossary terms a link a reader can copy. The issue doesn't
mention one for reference entries.

**Chosen:** Every entry Sphinx gives an anchor carries one, with the same behaviour as a heading's
link: out of the way until pointed at or focused, named for assistive technology, and its target
brought into view below the top bar (FR-005, FR-006, FR-021).

**Why:** The issue asks for these pages to look as much a part of the site as the user guide
does, and in the user guide every anchored heading has this link. Linking to one function is also
the commonest way reference documentation is shared. Sphinx already writes the anchor and the
link, so leaving them unstyled would show a stray symbol beside every signature.

**ADR:** none — extends an existing behaviour to one more element

### D14. An entry's link is named by the entry's own name

**Decision:** The link on a signature is named with the entry's name: the `id` Sphinx gave it
when that ends with the documented name, otherwise the module path and name as written. Not the
whole signature.

**Why:** `sketch.md` asked for it. Named from all the text before it, a link read out every
parameter, the return type and "[source]". The `id` is the full dotted name for Python and
JavaScript entries and is unique on the page, so two classes' same-named methods stay distinct.

**Revisit if:** a domain's `id` turns out to end with the name and still be unreadable.

**ADR:** none — local to this feature, nothing downstream inherits it.

### D20. An entry's name is its elements' text, joined as written

**Decision:** When the `id` does not name the entry, the name is the text of its `sig-prename` and `sig-name` elements in document order, joined with nothing between them, then whitespace collapsed and trimmed. Only elements inside a `dt.sig-object` count.

**Why:** Sphinx puts the pieces of one name in separate elements and the joining text inside them: `ns::` and `Foo`, `--out` and `=FILE`, and for `-v, --verbose` the comma sits in an empty-looking `sig-prename`. Joining with nothing gives `ns::Foo`, `--out=FILE` and `-v, --verbose`, as the author wrote them; joining with a space would not.

**Revisit if:** a domain writes a name's pieces so that they need a separator.

**ADR:** none — local to this feature, nothing downstream inherits it

## Keys, labels and menu paths

From 004.

### Keys, labels and menu paths are included

The issue does not mention them. They are included because a user guide for an application is
largely instructions of the form "press this, click that, open this menu", and Sphinx marks each of
those up specifically. Without styling they read as plain words in the sentence. They sit in the
lowest-priority story.

## Reference entries

From 009.

### Clarification, session 2026-10-01

- Q: The issue says "pages generated from code". Does a reference entry an author wrote by hand,
  without generating it from code, get the same treatment? → A: Yes. Sphinx writes both the same
  way into the docs build, and a reader cannot tell them apart. The feature covers every reference
  entry on any page, whichever language it documents and however it was written. Integrated into
  FR-001 and User Story 1.

### D1. Every reference entry is covered, however it was written

**Ambiguous:** The issue says "pages generated from code, such as class and function reference".
It doesn't say whether an entry an author wrote by hand counts, or whether only Python does.

**Chosen:** Every reference entry on any page, for any language Sphinx documents, generated or
written by hand (FR-001).

**Why:** Sphinx writes all of them into the docs build in the same shape, so a reader cannot tell
a generated entry from a hand-written one, and neither can the package. Treating them differently
would need information the docs build does not hold. Python is what the tests and the demo will
exercise.

**ADR:** none — a reading of this feature's scope

### D19. The hooks test ties the parameter rule to its tag

**Decision:** `sig-param` is in the hand-kept hooks tuple, and a hand-written build must hold it, but the stylesheet has no `.sig-param` selector: the approved rule is `dt.sig-object em`. The test checks that selector is present and that every `em` inside a `dt.sig-object` in both builds carries `sig-param`. The stylesheet is unchanged.

**Why:** Checking the class name in a selector would have failed on the approved look, and changing the selector is not this task's to do. Tying the tag to the class catches the same drift: if Sphinx stopped writing `em.sig-param`, the rule would style the wrong thing and the test would fail.

**Revisit if:** the stylesheet's parameter rule moves to `.sig-param`; then `sig-param` leaves `NAMED_BY_TAG`.

**ADR:** none — local to one test

## What was left out

From 004.

### What was left out

- A copy-to-clipboard button on code blocks. The issue does not ask for it and it would add a
  script to every page. It can be raised as its own feature.
- Print styling. Pages print as the host project's shell prints.
- API reference and maths, which are #13.

From 009.

### Clarification, session 2026-10-01

- Q: Sphinx can also build a general index and a module index. Are those "pages generated from
  code" for this feature? → A: No. They are lists of where things are, not reference content, and
  serving them is a matter of which pages a documentation app serves. This feature styles what is
  on the pages already served. Recorded under Assumptions.

### D2. The general index and the module index are out of scope

**Ambiguous:** Sphinx can also produce a general index and a module index, which are generated
from code in a loose sense.

**Chosen:** Out of scope. Recorded under Assumptions.

**Why:** They are lists of where things are, not reference content. Sphinx's JSON builder writes
them as data with no page body, so showing them means the documentation app serving a new kind of
page, which is a larger question than how content looks and is nothing the issue asks for. If it
is wanted it deserves its own feature request.

**ADR:** none — a scope boundary of this feature; Article XII already bounds what is served

### D8. "On this page" is left alone

**Ambiguous:** Whether reference entries should be listed under "On this page".

**Chosen:** This feature neither adds nor removes anything there (Assumptions).

**Why:** #6 owns that list and builds it from what the docs build records. Changing it here would
widen this feature into a delivered sibling's scope.

**ADR:** none — a scope boundary with a delivered feature

### D9. Source listings are #7's, the link to them is this feature's

**Ambiguous:** A docs build can include pages listing each module's source code, with a link to
them from each entry.

**Chosen:** The link is presented with its entry (FR-007). The listing pages are ordinary pages of
highlighted code, already styled by #7, and get nothing new here.

**Why:** The link sits inside the entry, so an unstyled one would be a visible gap in exactly the
content this feature covers. The listing is highlighted code, which is delivered.

**ADR:** none — a scope boundary with a delivered feature

## Records made while planning and building

From 004.

### D7. The test fixture page is an orphan

**Decision:** `tests/sphinx/guide/content.rst` carries `:orphan:` rather than joining a toctree.

**Why:** FS-002 is being built at the same time and asserts the contents of the same fixture
guide. An orphan page adds no entry to the contents, and it keeps the build free of the "not in
any toctree" warning the fixture forbids.

**Revisit if:** a later feature wants the page in the contents.

**ADR:** none — a test-fixture detail

### D8. Design review outcome, while planning

**Decision:** One review, three lenses: approve, no critical or high findings. All four
findings were applied as plan edits because each was cheaper to fix than to carry. ARCH-001
(medium): the rewrite splices insertions into the original string instead of re-emitting parsed
tokens, which altered bare ampersands and semicolon-less references; T004's byte-for-byte test
gains those inputs. SPEC-001 (medium): the muted text colour joins the contrast pairs, on base-100
and on every admonition background. SPEC-002 (low): the glossary-term label test moves from T008
to T006, where it can be red. ARCH-002 (medium): the contrast helpers sit on one class in the test
module. Notes applied: caption label without the glyph, `gettext_lazy`, `{% load static %}`,
`django.utils.html.escape`, no unknown lexer in the demo.

**Why:** Each remedy is a paragraph in the plan; none adds a task.

**Revisit if:** the code review finds a defect one of these remedies introduced.

**ADR:** none — a record of this feature's design review

### D11. Code review outcome

**Decision:** One review, with correctness, spec, documentation and security lenses: approve, risk
low, no critical or high findings. Every finding was fixed in one cycle
directly, since each was a line or two: CSS-001 (medium), the deprecation rules now select
`div.deprecated` so the label span inside the note no longer draws a second box; STD-001, the
throwaway `_` and `_text` names in the new tests are named (the `gettext_lazy as _` import stays,
as Article VIII prescribes); STD-002, two lines over 88 wrapped; TST-001, the code-roles test
asserts the expected roles are present instead of pinning the exact set; DOC-001, ADR 0003 (numbered 0002 at review) says
precisely which colours are roles; DOC-002, the README says to keep the `mvp-sphinx-content`
class in an override and that `BodyRewriter.rewrite` returns a plain string; SEC-001
(speculative), the class docstring states the well-formed-HTML assumption.

**Why:** Each remedy was smaller than describing it as a separate piece of work.

**ADR:** none — a record of this feature's review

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

Checked against the code on the source commit. Most of the sections above describe a stylesheet and a body rewrite of the package's own. ADR 0008 replaced Tailwind's `prose` with one `@scope` block, and ADR 0009 then moved the stylesheet and the rewrite into the sphinx-daisyui theme. The package now draws page content with the theme's own stylesheet and markup.

### The stylesheet

004's D1, ADR 0003 and ADR 0008 put the styling in `mvp_sphinx/static/mvp_sphinx/content.css`. That file is gone. Every build made with the `daisyui` theme writes `_static/styles/sphinx-daisyui-content.css`. `DocsBuild.file` (`mvp_sphinx/docs_build.py`, `THEME_STYLESHEET`) serves that one path from the build, `DocumentationApp.theme_stylesheet` (`mvp_sphinx/mounted.py`) gives its address, or an empty string when the build has no such file, and `mvp_sphinx/templates/mvp_sphinx/page.html` links it in the `styles` block when there is one, followed by the package's `mvp_sphinx/page.css`. The body sits in `article.daisy-sphinx-content`. The `prose` class (004's R2, D6) and the `mvp-sphinx-content` class (ADR 0003) are no longer on it. `build_docs` adds `-D html_theme=daisyui` unless `conf.py` assigns `html_theme` (`Command` in `mvp_sphinx/management/commands/build_docs.py`), and the demo's `conf.py` names the theme. A project that runs `sphinx-build` itself adds `html_theme = "daisyui"` to its `conf.py` (README, Quickstart step 2), so the styling no longer comes with nothing beyond what serving the pages needs, as 004's "Styling needs no adoption step" and FR-017 had it. ADR 0009 settles this.

### The body rewrite

004's D2, D3, D4, D9 and D10 and 009's D13, D14 and D20 describe `BodyRewriter`. It is gone, and `mvp_sphinx/page_body.py` holds only `has_maths` (FS-005). The theme's markup carries what the rewrite added. Each heading link has an `aria-label` made of Sphinx's title and the text it belongs to (`Link to this heading: Tables`, `Link to this term: widget`). Each table sits in `div.daisy-sphinx-scroll` with `role="region"`, `tabindex="0"` and its caption as its name, or `Table` when it has none. The page body reaches the page exactly as Sphinx and the theme wrote it.

### Entry links

009's D14, the first bullet of D18 and D20 named an entry's link by its `id` when that ended with the documented name. The theme names a top-level entry's link by its `id` (`Link to this definition: demo.links.page_address`) and a member nested in a class by its bare name (`Link to this definition: render`). So two members with the same name on one page share a link name. The test fixture's API page has two links named `render`. The changelog for 0.10.0 records this as a known consequence. 009's D19 hook test (`NAMED_BY_TAG`) went with the stylesheet.

### Colours and contrast

004's D5, R4 and R5 and 009's D7 and R8 describe `--mvp-sphinx-*` colour roles, declared once and measured in `tests/test_static/`. Those roles and those tests are gone. `tests/test_static/` now holds only `test_maths_js.py`. Page content takes every colour from the theme's stylesheet, which reads only daisyUI's tokens. The package now makes two colours that page content uses, in `mvp_sphinx/static/mvp_sphinx/page.css`: the page surface `--daisy-sphinx-page-bg` (django-mvp's `base-200`) and the sunken surface `--daisy-sphinx-surface` (6% of `base-content` mixed into `base-200`). No test measures text against them. Code blocks sit on the theme's neutral colour in every theme (README), so the code-token roles mixed toward `--color-base-content` described above no longer exist.

### Admonitions and version notes

004's meanings table put `seealso` with the informational kinds. The theme gives `seealso` and `todo` colours of their own (README, "How pages look and the page template"). Version notes are a thin line in the colour of the change, and `versionremoved` is drawn too. The icons before admonition and version-note titles are inline SVG the theme writes into the body.

### Anchors under the top bar

004's R6 put `scroll-margin-top: 5rem` on the content's anchored elements. The theme's stylesheet still sets `scroll-margin-top: 5rem` on headings, and django-mvp measures its header (`--mvp-header-height`) and sets `scroll-padding-top` from it (changelog 0.4.1), so a linked heading clears a header of any height.

### Contents lists in a page

No old spec covers this. The theme writes a `toctree` in a page as a `daisy-nav-list` with a `daisy-nav-toggle` button on each entry that has pages under it. That list sits outside the theme's scope, so `page.css` draws it (`.toctree-wrapper .daisy-nav-*`), and `mvp_sphinx/static/mvp_sphinx/toctree.js`, which `page.html` loads on every page, switches each toggle's `aria-expanded`.

### What was left out

004 left out a copy button for code blocks. It is still not part of the package, and the README now says that sphinx-copybutton's and sphinx-design's own stylesheets are the project's to load. The reading width that 004's "Where the page sits" left to #4 is the theme's `--daisy-sphinx-max-width`, which the page's container follows (FS-003).

### Browser support

ADR 0008's `@scope` remains in the theme's stylesheet: Chrome 118, Firefox 146 or Safari 17.4 and later. An older browser shows the page's text with the shell's own styles (README).
