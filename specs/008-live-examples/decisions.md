# FS-008 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/008-live-examples/decisions.md (the whole file: its opening, the reading the specification starts from, and D1 to D19)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/008-live-examples/spec.md (its Clarifications: the five questions and answers of the session of 2026-10-01 and the one of 2026-10-02)

Each section below keeps its own numbers, and every one of them belongs to old specification 008 (live examples, written for issue #12), named in each section's "From 008." line: a D-number is one of its decisions, an R-number a section of its research, an FR- or SC-number one of its requirements or success criteria, and "User Story n", "US1" or "US1.4" one of its stories or acceptance scenarios, which are not this spec's US-numbers. A file named beside the text (`spec.md`, `plan.md`, `sketch.md`, `tasks.md`) belonged to 008's own folder. FS-001, FS-006 and FS-007, where the old text names them, mean what they mean now: serving documentation, who can read it, and search. The old specification for API reference pages and maths, which the text once called FS-009, is now FS-004 (reference entries) and FS-005 (maths), and the text says so where it named it. Issue numbers are this repository's: #4 serving pages (FS-001), #7 the styling of page content (FS-004), #9 who may read (FS-006), #12 the issue 008 was written for, and #13 API reference pages and maths (FS-004, FS-005). An "Article" is an article of `CONSTITUTION.md`, and a G-number a goal in `GOALS.md`. ADR 0003 is the decision, since replaced by ADR 0008 and then ADR 0009, that the package styled page content with its own stylesheet and rewrote the body for what CSS could not do. The text was written before and while the feature was built; what the code does now is in the last section of this file, "Where the code differs".

## How these decisions were taken

From 008.

Each entry is a point the issue left open, the reading the specification takes, and why. The
maintainer handed this specification over without a round of questions, so every reading below was
made without him. Any of them can be reversed when the specification is reviewed.

### The reading the specification starts from

A page of the documentation can hold a live example: a page the host project already serves, shown
running inside the documentation page with the code that defines it beside it. The author places
one with a single marker in the page's Sphinx source. The reader uses the example where it sits and
the documentation page stays put. The example is the host project's own code at its own address,
the source is copied into the docs build when the docs are built, and serving still never imports
Sphinx. It serves G8 and is roadmap item R8. How code and API reference pages look stays with #7
and #13.

## What an example is

From 008.

### Clarification, session 2026-10-01

- Q: What is a "live example from the site"? → A: A page the host project already serves at one of
  its own addresses, such as a form view. The author names it. The package runs none of the code
  it finds in the documentation and ships no examples. Integrated into FR-001 and FR-003.

### D1. An example is a page the host project already serves

**Ambiguous:** The issue says "a live example from the site". It doesn't say whether the example is
code written in the documentation and run by the package, or something the site already has.

**Chosen:** The author names a page of the host project by its address. The package shows that
page. It never runs code found in the documentation and ships no examples (FR-001, FR-003).

**Why:** "From the site" reads as the site's own page. Running code typed into documentation would
be a new way to execute untrusted text, which CONSTITUTION.md Article V rules out, and it would be
a far larger feature than the issue asks for.

**ADR:** none — a reading of the issue, recorded in the specification

### D2. Only examples on the same site

**Ambiguous:** Whether a marker may name any address.

**Chosen:** An address on another site is reported at build time and produces no example (FR-003).

**Why:** The issue says "from the site". Embedding other sites is a different feature with its own
security questions, and nothing in the goals asks for it.

**ADR:** none — a reading of the issue, recorded in the specification

### D7. At least one source file, and as many as the author names

**Ambiguous:** Whether an example may have no source, or several files.

**Chosen:** At least one, and any number, shown one at a time in the author's order (FR-004).

**Why:** The issue's title is "next to their source code", so an example with no source is outside
it. A form example usually involves a form, a view and a template, so one file is too few.

**ADR:** none — a reading of the issue, recorded in the specification

### D15. The address is checked when the docs are built and again when the page is served

**Decision:** The directive refuses an address that is not a path of this site. `LiveExamples`
checks it again with Django's own same-site test before it draws a frame.

**Why:** The docs build is trusted, but the cost of one mistake is another site framed inside a
page of this one, and the second check is one call. It also covers a build made by an older
version of the extension.

**ADR:** none — a guard inside one class

## Where the source comes from

From 008.

### Clarification, session 2026-10-01

- Q: Where does the source shown beside the example come from, given that serving never reads
  Sphinx? → A: The author names one or more files of the project, or a part of one. Their text is
  copied into the docs build when the docs are built, and that copy is what the page shows. A
  rebuild refreshes it. Integrated into FR-004, FR-005 and FR-014.

### D3. The source is copied into the docs build

**Ambiguous:** Where the code shown beside the example comes from, and when it is read.

**Chosen:** The author names files of the project, or part of one. Their text goes into the docs
build at build time and the page shows that copy (FR-004, FR-014). The example itself is live, so
the two can drift until the next build, and that is accepted.

**Why:** CONSTITUTION.md Article XII makes the docs build the only thing serving reads. Reading
project source at request time would break that and would let a page expose files the build never
named. Sphinx authors already expect included code to be as of the build.

**ADR:** none — follows Article XII; nothing new to record

### D13. Part of a file is a range of lines, and nothing more for now

**Decision:** A source line may end with `first-last` or one line number. `literalinclude`'s other
selectors are not offered.

The lines are shown with their common leading indentation removed, and SC-003's
"identical" is read as identical after that.

**Why:** The specification asks for "part of a file" and one selector meets it (Article II). Line
numbers drift when the file is edited, which the author sees at the next build. A selector by
name can be added when a host asks.

**ADR:** none — a small syntax choice, reversible by adding selectors

### D14. A source is called by its file name, with only as much path as tells two apart

**Decision:** Research R4.

**Why:** The approved tabs show bare file names, and a path in every tab would crowd them. Two
tabs that read the same are the only case that needs more.

**ADR:** none — local to the directive

### D19. Each source takes only the folders it needs, and lines are added only to a file named twice

**Decision:** The name of a source is worked out per file, not per example. A file takes parent
folders one at a time until its tail differs from the same-length tail of every other file of
the example, so `a/x/forms.py` and `b/x/forms.py` take three parts and a third `c/forms.py` takes
two. The lines are added (`views.py 12-25`) only to a source that has lines and whose file is
named more than once in the example. A whole-file source of a file named twice keeps the bare
name. Recorded while User Story 2 was built.

**Why:** Research R4 says each source takes as many folders as it needs to differ, which reads
per source; one depth for the whole example would lengthen `c/forms.py` for no reader's benefit.
A file named once keeps its bare name whether or not it has lines, as the approved tabs show.

**Revisit if:** a host names the same file twice with the same lines, which gives two tabs of the
same name.

**ADR:** none — local to the directive

## Using the example

From 008.

### Clarification, session 2026-10-01

- Q: What happens to the documentation page when the reader uses the example? → A: It stays put.
  Submitting a form or following a link inside the example changes the example only. The reader can
  put the example back to how it started, and can open it on its own as an ordinary page of the
  site. Integrated into FR-006, FR-007 and FR-008.

### D4. Using the example never moves the documentation page

**Ambiguous:** "Work right there on the page" doesn't say what happens after the reader submits
the form.

**Chosen:** The example changes in place and the documentation page keeps its address. The reader
can reset the example and can open it on its own (FR-006, FR-007, FR-008).

**Why:** A reader who is taken away from the page they were reading has lost the explanation the
example belongs to. Reset is needed because a form that has been submitted successfully often can't
be tried again otherwise.

**ADR:** none — a reading of the issue, recorded in the specification

## Who sees an example

From 008.

### Clarification, session 2026-10-01

- Q: Who may see an example? → A: The example is requested as the reader, so the host project's own
  rule for that address decides, exactly as if the reader had gone there directly. The
  documentation page neither grants access to an example nor hides its source from someone who may
  read the page. Integrated into FR-011.

### D5. The host project's own rule decides who sees an example

**Ambiguous:** Whether showing an example on a documentation page changes who may see it.

**Chosen:** The example is requested as the reader. Whatever the site would answer at that address
is what appears. The documentation's reader rule covers the page and its source, and nothing else
(FR-011).

**Why:** FS-006 gave the documentation app one reader rule and said it adds no others. An example
that became visible through the documentation to someone the site refuses would be an access hole.

**ADR:** none — follows FS-006 and its record; nothing new

## When an example can't be shown

From 008.

### Clarification, session 2026-10-01

- Q: What does a page show when its example cannot be shown, for instance because the address it
  names no longer exists? → A: The page renders as usual with the example's source, and tells the
  reader in the example's place that it is unavailable. It is never a server error. Integrated into
  FR-012 and User Story 3.

### D6. A broken example never breaks the page

**Ambiguous:** What a page does when its example can't be shown.

**Chosen:** An address the site doesn't have gives a page that says the example is unavailable and
still shows the source. An example the site refuses or that fails shows the site's own answer in
its place. A missing source file is reported by the build (FR-012, FR-013).

**Why:** It follows what FS-001 and FS-007 already do: a missing build and missing search data both
leave the pages working and say what is missing.

**ADR:** none — a reading of the issue, recorded in the specification

## The example's page, without the application shell

From 008.

### Clarification, session 2026-10-02

- Q: How does a page of the site show without the application shell around it when it is an
  example? → A: The host project writes the example's page that way. Its template leaves the
  shell out, and this package ships a base template that does so while keeping the host's theme.
  The page has no shell wherever it is opened, so opening it on its own shows the same thing as
  the example does. A page of the site that has the shell can still be named as an example, and
  it then shows with the shell. Integrated into FR-008, FR-009, User Story 1 scenario 5 and User
  Story 2 scenario 5.

### D8. The example shows without the application shell around it

**Ambiguous:** A page of the site normally comes with the sidebar and navbar. Shown inside a
documentation page, that would put a second shell inside the first.

**Chosen:** The example shows its own content only (FR-009). How the host project's page is
rendered that way is left to the plan.

**Why:** A reader looking at a form example wants the form. A nested copy of the site's navigation
would take most of the space and invite the reader to navigate away inside the example.

**ADR:** none — its means is D11

### D11. An example's page is written without the shell

**Ambiguous:** D8 left the means of showing an example without the application shell to the plan.
The prototype did it by having the host's `base.html` extend a template of this package, and the
maintainer ruled that out: a host's `base.html` extends `mvp/base.html`. Research then proposed a
change to django-mvp and stopped for his decision.

**Chosen:** The host project writes an example's page without the shell. Its template replaces
django-mvp's public `app` block, as django-mvp's own sign-in pages do. This package ships
`mvp_sphinx/example.html`, which extends the host's `base.html` and does that, so an example's
template extends it and fills `content`. The page has no shell wherever it is opened. The
specification's FR-008 and FR-009 were reworded to say so (2026-10-02).

**Why:** The maintainer's own answer on 2026-10-02: "if somebody is trying to show a demo page in
a sphinx view, can't they override content using template blocks in their demo page? Why does a
demo page have to show the whole thing?" It needs nothing from django-mvp and nothing private to
it, the host's `base.html` is untouched, and the page stays shell-less after a posted form, a
redirect and a followed link, which the prototype's address flag did not. What it gives up is
that an existing page of the site, shell and all, cannot be shown bare. The README says so.

**ADR:** none — a template convention local to this feature; nothing else in the package inherits it

## How it looks

From 008.

### D10. How it looks is not in the specification

**Ambiguous:** Side by side or stacked, tabs or a list for several files, what the unavailable
notice says.

**Chosen:** The specification lists the screens and states and what the reader can do in each. The
arrangement, the controls and the wording are settled on the prototype.

**Why:** Requirements become tests, and a test that pins wording or layout fails whenever the
design is adjusted. The maintainer asked for this feature to be prototyped before it is built.

**ADR:** none — about how the specification was written

### D16. No general scheme for stale stylesheets

**Decision:** `example.css` is its own file, linked only by pages that hold an example. Nothing is
added to bust a browser's cache of the package's stylesheets.

**Why:** The fault seen in review came from adding rules to a file the browser already had. A new
file answered it. Cache busting for static files is the host's static files storage, for this
package's files as for every other.

**ADR:** none — a decision not to build something

## The demo

From 008.

### D9. The demo guide carries an example of every state

**Ambiguous:** Nothing in the issue mentions the demo project.

**Chosen:** The demo project's guide includes examples covering every state listed in the
specification (FR-018).

**Why:** The arrangement and look are judged on a working prototype in a browser, and the earlier
features each added their states to the demo for the same reason.

**ADR:** none — about the demo project only

## How the build carries an example and the page reads it

From 008.

### D12. The build writes an example as elements, and the page reads them with a parser

**Decision:** The directive wraps an example and each of its sources in `div` elements carrying
`data-` attributes, with ordinary highlighted code blocks between them. `LiveExamples` reads the
served body with `html.parser` and splits it into markup and examples.

**Why:** The prototype's HTML comments needed a regular expression over markup and showed nothing
to a reader whose host replaces the page template. Elements degrade to plain code blocks, use the
standard attribute escaping, and are read with the parser the package already relies on.
`LiveExamples` stays apart from `BodyRewriter`: one records insertions, the other cuts the body
into parts, and a page without an example never reaches it.

The build's wrappers carry the same class names as the component's own hooks. A host whose page
template still draws the body whole gets the example's stylesheet rules on them, which is
harmless.

**Revisit if:** a third thing needs to read page bodies, which would be the time to share a parse.

**ADR:** none — how one feature carries its data through the build; ADR 0003 covers reading a body

### D17. `LiveExamples.parts` always alternates markup and example, markup parts possibly empty

**Decision:** `parts` returns markup, example, markup, example, ..., markup. A markup part is empty
where an example opens or ends the body. Recorded while User Story 1 was built.

**Why:** The caller and the tests read the list by position and never have to ask whether a
neighbour exists. An empty string in the template draws nothing.

**Revisit if:** a second consumer of `parts` appears that wants the empty parts left out.

**ADR:** none — local to one class

### D18. The reader of the body is a second class in `mvp_sphinx/examples.py`

**Decision:** `ExampleReader(HTMLParser)` finds the offsets of each example and each source.
`LiveExamples` holds the names, builds the dicts and decides `available`. A self-closed `div` is
counted as an opening, as a browser reads it, and a stray closing `div` does not take the depth
below zero. Recorded while User Story 1 was built.

**Why:** The plan says `LiveExamples` reads the body with an `HTMLParser` subclass. A parser is
a class of its own in the standard library's design, and the module keeps both in one file, so
nothing else imports it.

**Revisit if:** another module needs to read example wrappers.

**ADR:** none — local to one module

## Where the code differs

Checked against the code on the source commit.

### The example's page

R1 and D11 describe `mvp_sphinx/templates/mvp_sphinx/example.html` as it is: it extends the host's `base.html` and replaces the `app` block with a `main` element holding `{% block content %}` and the messages. The messages are drawn with django-mvp's `<c-mvp.messages :messages="messages" dismissible />`; R1 quoted the shell's `<c-messages>` as it was named then.

### What the build writes

R2 and R3 show the wrapper with `data-address` and `data-title`. It now also carries `data-layout`, `side-by-side` or `stacked`, written by `LiveExample.layout` (`mvp_sphinx/live_example.py`) from the directive's `:layout:` option, else the `mvp_sphinx_live_example_layout` setting that `mvp_sphinx/navigation.py` registers with Sphinx, else `side-by-side`. `LiveExamples.example` (`mvp_sphinx/examples.py`) reads any other value, or none, as `side-by-side`, so a build made before layouts existed shows side by side. An option that is not a layout is rejected by docutils on the page and the example is left out; a setting that is not one is a Sphinx warning.

FR-013 asked the build to report a source file that does not exist. `LiveExample.source` also warns about a file that is not UTF-8 text and a range that is not inside the file, and leaves that source out while the example keeps its others. An example left with no source at all writes nothing, after a warning, as an address that is not of this site does (`LiveExample.run`). Each warning is a Sphinx warning at the directive's line, so a build run with `-W` fails on it.

### Side by side, and the package's own page

FR-016 and the first two screens of "What a reader sees" leave the arrangement to the prototype. `mvp_sphinx/static/mvp_sphinx/example.css` makes each `.mvp-sphinx-example` a size container and puts the source beside the frame only when the example itself is at least 64rem wide (`@container (min-width: 64rem)`, for `[data-layout="side-by-side"]`). The page template the package ships keeps its text to the theme's reading width, which is narrower than that, so on `mvp_sphinx/page.html` as shipped every example is stacked; side by side appears in a page template that gives the article a wider column. The demo guide therefore shows no example side by side, though FR-018 and D9 asked it to show every state.

### The frame and its controls

The frame keeps `loading="lazy"` and no `sandbox` (R7), sits in a holder with daisyUI's `skeleton` class while it loads, and has a minimum height of 28rem; a source pane taller than 26rem scrolls (`example.css`). "Start again" is a link to the example's address aimed at the frame's name, and "Open on its own" the same address with no target (`mvp_sphinx/templates/cotton/mvp_sphinx/live_example.html`). An example whose address the site lacks shows a warning alert, "This example isn't available on this site. Its source is still shown.", in place of the frame and has neither link. One source is shown under its name with no tabs; several are daisyUI tabs made of radio inputs, the first checked, so they work with scripts off.

### The body and the page's styles

D12 compares `LiveExamples` with `BodyRewriter`, and the decisions on styling cite ADR 0003 and ADR 0008. `BodyRewriter` and the package's own content stylesheet are gone (ADR 0009). `PageView.get` (`mvp_sphinx/views.py`) passes every body through `LiveExamples.parts` and sets `has_examples`, which links `mvp_sphinx/example.css` from the `styles` block of `mvp_sphinx/page.html`. The body sits in `article.daisy-sphinx-content`, and the example's title bar and running pane carry `daisy-sphinx-escape`, so the theme's stylesheet stops short of them while the source is drawn as any code block. `LiveExamples.parts` is also what `DocumentationApp.page_extract` uses to leave examples out of a page extract (FS-009).
