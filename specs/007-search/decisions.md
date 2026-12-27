# FS-007 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/007-docs-search/decisions.md (all of it: the opening, the starting point for the plan and D1 to D25)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/007-docs-search/spec.md (its Clarifications, sessions 2026-09-30, 2026-10-20 and 2026-11-13, every question and answer)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line: 007, searching the documentation, now FS-007. A T-number names a task in that specification's task list, and a file the text names beside it (`tasks.md`, `plan.md`) belonged to its own folder; "FS-002 T005" names a task of the specification of the contents in the sidebar. DR-, REV- and SEC- numbers name findings of its design review, code review and security review. Where the text names FS-001 (serving pages), FS-002 (the contents in the sidebar), FS-003 (a page's layout) or FS-006 (who can read the documentation), it means the specification of that number now. "#4", "#5", "#9", "#10" and "#127" are issues of this repository: #10 is the issue 007 was written for and #127 the site's search it later took in; #4 is serving pages, #5 the contents in the sidebar and #9 who may read; pull request #49 delivered #9. An "Article" is an article of `CONSTITUTION.md`. The text was written before the search moved into a dialog opened from the top bar; what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 007.

Each entry is a point the issue left open, the reading the specification takes, and why. Any of
them can be reversed when the specification is reviewed.

### Starting point for the plan

A working prototype of the documentation app exists on the `wip/sphinx-docs-in-sidebar` branch of
[django-mvp](https://github.com/django-mvp/django-mvp), under `mvp/integrations/sphinx_view/`,
`mvp/templates/mvp/sphinx_view/` and `demo/sphinx_docs/`. It has no search, but its demo docs
build already contains the search data Sphinx's JSON builder writes, which is what this feature
reads. The plan may start from the prototype's pages and demo build. It may not start from its
django-sphinx-view dependency, which this package drops (docs/brainstorm.md).

## What a search covers, and who may search

From 007.

### Clarification, session 2026-09-30

- Q: Who can see the results page, given that limiting access is a separate feature? → A: The
  results page is an address of the documentation app like any page, so whatever decides who may
  read the pages decides who may search them. This feature adds no access rule. Integrated into
  FR-012 and recorded under Assumptions.

### D1. Search covers one documentation app's pages and nothing else

**Ambiguous:** The issue says the search covers "the documentation only". It doesn't say what
happens with two documentation apps, or whether the search appears outside the docs.

**Chosen:** Each documentation app searches its own docs build. Its search appears only on its own
pages, and results never include the host project's content or another documentation app's pages
(FR-001, FR-004).

**Why:** A host project mounts two documentation apps because they are separate guides
(CONSTITUTION.md Article XII). A site-wide search box would be the host project's search, which
the maintainer ruled out of scope.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D7. No new access rule

**Ambiguous:** Access control is a sibling feature (#9), and #10 doesn't depend on it.

**Chosen:** The results page is an address of the documentation app, governed by whatever governs
its pages (FR-012). Nothing here adds a rule.

**Why:** A search that returns titles and passages reveals the pages' content, so it has to follow
the same rule as the pages. Putting it under the same rule, rather than a second one, is what keeps
them from drifting apart when #9 lands.

**ADR:** docs/adr/0004-a-documentation-apps-reader-rule-is-its-mounted-app-check.md

### D8. No paging through results

**Ambiguous:** Whether long result lists are split across pages.

**Chosen:** All results on one page.

**Why:** The package is for a project's own user guide, typically tens or a few hundred pages
(README, Scope & philosophy). A search that matches most of them is a search to narrow, not to page
through. Paging can be added if a real guide outgrows this.

**ADR:** none — a scope limit of this feature, reversible without touching anything downstream

### D10. Vocabulary

"Search data" is used for the record of words per page that Sphinx writes into the docs build, and
"results page" for the page listing a search's results. Neither is in CONTEXT.md yet. The
implementation adds both, and warns against "index" for the search data, because Sphinx's general
index is a different thing.

**ADR:** none — vocabulary, recorded in CONTEXT.md

## How words match

From 007.

### Clarification, session 2026-09-30

- Q: When a reader types several words, must a result contain all of them or any of them? → A: All
  of them, in any order and anywhere in the page. Adding a word narrows the results, which is what
  readers expect from a documentation search box and what Sphinx's own search does. Integrated into
  FR-005 and User Story 1.

### Clarification, session 2026-09-30

- Q: How loosely does a word match? → A: Case never matters, and different forms of the same word
  (a plural, an "-ing" or "-ed" form) find the same pages, in the way Sphinx's own search does for
  the language the docs were built in. A fragment of a word is not a match. Integrated into FR-006.

### D2. All words must match, in any form and any case

**Ambiguous:** How several words combine, and how loose a match is.

**Chosen:** A page matches when it contains every word, ignoring case and treating different forms
of a word as the same word, as Sphinx's own search does. Very common words Sphinx leaves out of its
search data never empty a search on their own. Fragments of words don't match (FR-005, FR-006).

**Why:** Readers of Sphinx documentation already know how its search behaves, and the search data
in the build is written for exactly that behaviour. Matching it means SC-002 can be checked
against Sphinx's own HTML search of the same docs.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D11. Stem with snowballstemmer, the stemmer Sphinx uses (while planning)

**Ambiguous:** FR-006 asks for matching "as Sphinx's own search does", and FR-015 forbids importing
Sphinx. The search data holds stems, so the searched words must be stemmed the same way.

**Chosen:** `snowballstemmer` becomes a runtime dependency. It is pure Python with no dependencies
of its own, and Sphinx itself depends on it, so every environment that builds the docs already has
it (research R2).

**Why:** The alternative is a copy of the Porter and snowball algorithms in this package, which
would drift from the stemmer the build used. Article VII asks for the justification to be recorded;
this is it.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D12. Stopwords come from the build (while planning)

**Ambiguous:** FR-005 says words Sphinx leaves out as too common must not empty a search. The list
lives in Sphinx, which serving may not import.

**Chosen:** Read the list the build already carries, in `_static/language_data.js`. When that file
is missing or unreadable no word is a stopword, and a search made only of stopwords then finds
nothing, which the results page reports as no match (research R3).

**Why:** The list matches the language the docs were built in with nothing configured, and it is
the exact list the build filtered with.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D13. A word is looked up under every stem its language may have used (while planning)

**Ambiguous:** Sphinx 8.1 stems English with the Porter algorithm, Sphinx 9 with snowball English.
The package supports builds from both.

**Chosen:** Look each word up under its lower-case form and under its stem from each algorithm the
build's language may have used. A key that exists is a match (research R2).

**Why:** No sniffing of Sphinx versions, and a host can upgrade Sphinx without its search changing
behaviour. The two algorithms agree on almost every word, so the looser lookup adds nothing a reader
would call a wrong match.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D15. SC-002 is checked on whole words (while planning)

**Ambiguous:** SC-002 says every page Sphinx's own search lists is listed here. Sphinx's search also
matches fragments of words, which the specification rules out (clarification 2, FR-006).

**Chosen:** SC-002 is read for searches of whole words, and checked over the real search data: for
each word key in the fixture build, searching it lists every page the data lists under it
(research R4).

**Why:** The clarification is the more specific ruling, and it came after the criterion was
written. Read literally, SC-002 would require fragment matching that FR-006 forbids.

**ADR:** none — how a success criterion is checked, local to this feature's tests

### D17. No cache of the search data (while planning)

**Ambiguous:** The search data could be parsed once and kept until the build changes.

**Chosen:** Parse it on every search.

**Why:** FR-014 wants the build as it is on disk, the guides in scope give files of tens to hundreds
of kilobytes, and a cache is a second copy to keep correct. It can be added if a real guide shows
the cost (Article II).

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

## The results page and its address

From 007.

### Clarification, session 2026-09-30

- Q: Does search need JavaScript in the reader's browser? → A: No. The search is a form that leads
  to a results page at its own address, so it works with scripts off and a search can be
  bookmarked or shared as a link. Search-as-you-type is not part of this feature. Integrated into
  FR-002, FR-003 and User Story 1.

### Clarification, session 2026-09-30

- Q: What does a search do when the docs build has no search data in it, such as a build made
  before the index was written or one that was only partly copied? → A: The documentation's pages
  keep working, and the search answers that it is unavailable, which a reader can tell apart from
  a search that found nothing. It never raises a server error. Integrated into FR-013 and User
  Story 3.

### D3. A results page with its own address, working without JavaScript

**Ambiguous:** Whether results appear as a page or as a live list while typing.

**Chosen:** Submitting the search opens a results page at an address that carries the words
(FR-002, FR-003). Suggestions while typing are left out.

**Why:** It is the smallest thing that meets the issue. It works whatever the reader's browser
does, and a results page can be bookmarked or shared like any other page of the site. Suggestions while typing can be added on top later without changing it.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D4. The results page sits where Sphinx's own search page would

**Ambiguous:** Sphinx builds a search page of its own, which the page-serving feature (#4) serves
as an ordinary page, and docs can link to it.

**Chosen:** Links the docs make to Sphinx's search page lead to this search (FR-009). Sphinx's own
search page and general index page never appear in results.

**Why:** A link to "search" that a docs author writes should keep working. Sphinx's search page
carries no content of its own in a JSON build.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D14. The results page replaces Sphinx's own search page at `search/` (while planning)

**Ambiguous:** D4 says links to Sphinx's search page lead here. The results page could live
anywhere, with a redirect from Sphinx's page.

**Chosen:** The results page is served at `search/` under the documentation app, the address Sphinx's
JSON build gives its own search page. That page, which has no content in a JSON build, is no longer
served.

**Why:** Every link a docs author writes to the search page works with no rewrite and no redirect,
and the results address is the one a reader of Sphinx docs would guess.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D6. No search data means "unavailable", never an error

**Ambiguous:** What happens when a docs build has pages but no search data.

**Chosen:** The pages keep working and the results page says search is unavailable, in a way a
reader can tell apart from "no matches" (FR-013). A missing docs build answers at the search
address as it does for pages, per #4.

**Why:** Optional documentation should never take down the site, the same reasoning #4 applies to
a missing build. Reporting "no matches" when the search data is missing would mislead the reader
into thinking the guide doesn't cover the subject.

**ADR:** none — a behaviour of the results page, pinned by tests; nothing architectural follows from it

## Order and passages

From 007.

### D5. Title matches first, a passage per result, section links

**Ambiguous:** The issue asks only for finding "the page that covers it". It doesn't say how results
are ordered or what each result shows.

**Chosen:** Pages whose title contains the words come first. Each result shows the page's title and
a plain-text passage containing the words, and links to the matching section when a heading
matches (FR-010, FR-011). This is User Story 2, at P2, so the P1 story stands without it.

**Why:** Sphinx's own search does the same, so readers of Sphinx documentation expect it. Without it, a word common to the
guide returns a list the reader has to open page by page.

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D16. Three tiers: page title, section heading, elsewhere (while planning)

**Ambiguous:** FR-010 puts title matches first. It says nothing about the order of the rest, or
about a match in a section heading.

**Chosen:** Pages whose title holds every word, then pages with a section heading holding every word
(linked to that section), then the rest. Within a tier, by title.

**Why:** A heading is the next best sign that a page is about the words, as in Sphinx's own
scoring, and a stable order by title makes the same search give the same list (US1.8).

**ADR:** docs/adr/0005-search-reads-the-search-data-the-build-already-holds.md

### D22. Passages, titles and the two US1 tests US2's task makes false (during implementation, US2)

**Decision:** (1) A result's title is the search data's title as it is: Sphinx writes `titles`
as plain text (`Fish & <chips>`), so it is not passed through `strip_tags`, which would cut
`<chips>` out. The template escapes it. (2) A page's body always holds its own title in an
`<h1>`, so a title match normally has a passage that repeats the title. "A title-only match has
an empty passage" is tested against a copy of the build whose page body lacks the word, which is
the case the passage code has to handle. (3) `PageText` adds no space between elements; the
whitespace Sphinx writes between blocks separates words, and its tests use markup written the same
way. (4) `sections()` validates each `alltitles` entry itself (a `[number, anchor]` pair, number
inside the document count, anchor a non-empty string), as D20 left to T003, and an entry that
fails is left out. (5) `test_a_result_has_the_page_title_and_path_and_no_section_or_passage` and
`test_results_are_ordered_by_title_then_document_name` (T001) state the behaviour T003 replaces
(an empty passage and plain title order). They were not edited, per the story's prohibition, and
now fail.

**Why:** (1) to keep markup characters of a real title. (2) The plan's "empty when no word of the
body matches" is the behaviour; the fixture cannot produce it without a page whose title the body
lacks. (3) Adding block tags to `PageText` would grow it for a case the build does not produce.
(5) Both tests assert the placeholder from before T003; neither can pass alongside US2.1 and US2.3.

**Revisit if:** a build's page body lacks whitespace between blocks, or Sphinx starts writing
markup into `titles`.

**ADR:** none — passage details local to this feature; the passage source is in ADR 0005

## Where the search sits, and the buttons

From 007.

### Clarification, session 2026-10-20

- Q: Where does a reader find the search? → A: A search button in the application shell's top
  bar opens a dialog holding the same form, which leads to the results page as before. The form
  is no longer drawn inside each page's content. Integrated into FR-001 and User Story 1.

### Clarification, session 2026-10-20

- Q: May the search use JavaScript? → A: Only for a keyboard shortcut, Ctrl+K (⌘K on a Mac), that
  opens the dialog. The button opens the dialog with plain HTML, and nothing fetches or shows
  results while the reader types. Integrated into FR-003 and User Story 1.

### Clarification, session 2026-10-20

- Q: How does a project choose the button and where it sits? → A: The package ships two buttons,
  one drawn like a search field and one that is only an icon. Every page of a documentation app is
  drawn from one base template that holds the button in a block of its own, and the project
  overrides that template to swap or move it. Integrated into FR-016, FR-017 and User Story 4.

### D9. Where the search sits is left to the browser review

**Ambiguous:** The issue says "from within its own pages" and nothing about placement.

**Chosen:** The specification requires only that every documentation page offers the search
(FR-001). Placement and look come from the host's theme and shell, and are settled when the feature
is looked at in a browser.

**Why:** Placement is a judgment only a human eye settles, and the specification's requirements each
become tests, which should not pin appearance.

**ADR:** none — placement is a design call settled in the review in a browser

### D18. The search form sits above the page's text, for now (while planning)

**Ambiguous:** D9 leaves placement to the browser review.

**Chosen:** One component, placed above the article in the page template. The results page shows it
too, holding the reader's search.

**Why:** It is the smallest change to a template that FS-003 is rewriting in parallel, and it can be
moved without touching anything else once the review in a browser settles where it belongs.

**ADR:** none — placement, settled in the review in a browser

### D21. The form has no `label` prop, and both views hand it the search address (during implementation, US1)

**Decision:** `search_form.html` takes `action` and `query` only. Its accessible name and its
field's label are fixed translatable strings inside the component. `PageView` and `SearchView`
each add `search_url` to their context, and the two templates pass it in.

**Why:** No caller varies the label, and a prop nobody sets is surface a host would have to keep
working. Two three-line `get_context_data` overrides stay smaller than a mixin for two callers
(Article III). The results page also gets an `h1`, because a Sphinx page's `h1` comes from its body
and this page has none.

**Revisit if:** a third view needs the form, or a host wants its own wording without overriding
the component.

**ADR:** none — template and view details local to this feature

## In the site's search

From 007.

### Clarification, session 2026-11-13

- Q: How does the documentation take part in django-mvp's search for the whole site? → A: Each
  documentation app is one kind of result in it, registered by this package when the app is
  created. A site that lists its kinds in django-mvp's settings searches the documentation only
  when it lists the app's kind. Integrated into FR-018 and User Story 5.

### Clarification, session 2026-11-13

- Q: What does a result in the site's search say about where its page is? → A: Where it sits in the
  contents: the caption of its part of the contents and the titles of the pages above it, two at
  most and the outermost first, joined with " · ", such as "Guides · Installation". A page with
  nothing above it names the documentation app. Integrated into FR-019.

### Clarification, session 2026-11-13

- Q: Does the app keep its own search button where the site has its search? → A: No. Where the top
  bar holds the site's search and that search finds the app's pages, the app's button gives way to
  it. A site without the site's search, or one whose search leaves the app out, keeps the app's
  button. The app's results page stays at its address either way. Integrated into FR-001, FR-020
  and User Story 5.

## Reviews and test choices

From 007.

### D19. Design review, one round: approve, seven findings applied to the plan (design review)

**Ambiguous:** None of the findings was critical or high, so none forced a re-plan.

**Chosen:** All seven applied as plan edits, verified against each finding's evidence. The short-word exemption from `searchtools.js` is dropped, because FR-005 asks for
every word and Sphinx 9 indexes short words (DR-001). Sphinx's own search page leaves the
`TestSphinxsOwnPages` parametrize, as a declared edit (DR-002). Keys are looked up case-folded,
which finds words Sphinx kept capitalised (DR-005). There is no `search_view_class` setting: a host
that needs another view subclasses `DocumentationApp` (DR-006). An unreadable page file gives an
empty passage (DR-007). JavaScript off gets no test of its own, and tests get no docstrings (DR-004).
For the reader rule, the design review suggested adding the search address to FS-006's parametrized
tests (DR-003). The plan adds a new class that reuses FS-006's setup instead, so FS-006's tests stay
unedited and the check that flags an edited test stays meaningful. `example.html`, the scaffold's starter component,
stays: retiring it is outside this feature.

**Why:** Each edit either removes work or is one line of design, and each was checkable from the
finding's own text.

**ADR:** none — the design review's record; each accepted edit is in the plan and, where architectural, in ADR 0005

### D20. Fixture and test choices where the plan's words did not fit the data (during implementation, US1)

**Decision:** Three departures from the wording in tasks.md T001, none from what it protects.
(1) The capitalised-key test uses "Others" in `metals.rst`, not "Doing": "doing" is itself in
the English stopword list, so a reader's "doing" is dropped from the query and can never reach
the key `Doing`. "Others" is stored as `Others` (its stem `other` is a stopword) and "others"
is not a stopword, so it exercises the case-fold merge. (2) The missing-`language_data.js` test
searches "and product list" (finds nothing without the file, finds `products/` with it) rather
than a lone stopword: with case-folding, "the" alone would find pages holding the capitalised
key `The`, so a lone stopword does not show whether the file was read. (3) `stopwords` and
`stemmers` are `cached_property` on `DocsSearch`, not methods: one instance serves one search,
so each is read once per search without a cache surviving into the next (D17).

**Why:** Each keeps the behaviour the task names testable against the real build.

**Revisit if:** a host keeps a `DocsSearch` instance across requests (it would then serve a
stale stopword list after a rebuild).

**ADR:** none — fixture and test choices local to this feature

### D23. US3's task adds tests only, and the shared word comes from a copied handbook source (during implementation, US3)

**Decision:** T004 passed on first run against the T002 code, so it changes no production file;
`views.py`, `search.html`, `conftest.py` and the message catalogue are unchanged. The word common to
both apps is made by copying `tests/sphinx/handbook/` into `tmp_path`, adding one sentence with
"lantern" to its page, and building that; the search fixture gets no page. Because the tests could
not be seen failing, each mechanism was mutated and a test had to fail: cached search data (7 fail),
the view reading another app's build (2), the unavailable state drawn as no match (6), the missing-build
404 removed (1), Sphinx imported inside `results()` (1), a long query rejected (3).

**Why:** The task's instructions bar new pages in `tests/sphinx/search/` when a copy will do. The FS-002 T005
precedent says a first-run pass is not a failed red step, and the probes replace it as evidence.

**Revisit if:** a top-level `import sphinx` in the package is a risk to watch: the blocking test
only affects imports made after it runs, so a module-level import is caught by
`TestServingWithoutSphinx` at collection time only if Sphinx is not already loaded.

**ADR:** none — test choices local to this feature

### D24. Two US1 tests that pinned placeholder behaviour are corrected directly (during implementation, US2)

**Ambiguous:** The US1 instructions had `results()` return an empty anchor and passage, in plain title
order, until T003 added them. Two US1 tests pinned that interim behaviour, and T003 correctly made
both false. The US2 implementation was barred from editing tests it did not write, and reported T003
blocked.

**Chosen:** They were edited directly. `test_a_result_has_the_page_title_and_path_and_no_section_or_passage`
becomes `test_a_body_match_has_the_page_title_and_path_and_no_section`: the passage key is no longer
pinned, and the passage is covered by `TestPassage`. `test_results_are_ordered_by_title_then_document_name`
is removed, because `TestResultOrder` states the ordering that replaced it.

**Why:** Both tests described a stage of the build, not a requirement of the spec. The fault was in
the US1 instructions, which should not have asked for a placeholder to be tested as behaviour.

**ADR:** none — a correction local to this feature's tests.

### D25. The review's fix cycle, done directly (code review)

**Ambiguous:** The review raised one verified high finding (REV-001: a passage stemmed every word of
each result's page afresh, so a common word over a large guide cost far more than the search
itself), one medium (REV-002: a passage opened with the page title the result already shows) and
two lows (REV-003: `search/` is reserved under the app and the README did not say so; REV-004:
CONTEXT.md said the search reads the search data "and nothing else"). The usual route for a fix is a separate, scoped round of implementation.

**Chosen:** The fixes were made directly, test-first where behaviour changed. `DocsSearch` memoises
each word's keys for the rest of the search. `PageText` leaves out the page's `h1`, so a passage
starts in the page's text. The title-only tests now run on the unmodified build, so they fail if
the title comes back. README and CONTEXT.md are corrected, and ADR 0005's "Revisit if" now names the
per-result page reads. The security review approved with one low (SEC-001, the same per-result cost at
sizes beyond the package's target). That is accepted as it stands, and recorded in the ADR.

**Why:** Each fix is a few lines with no design content. A separate round would have cost more than the
fixes, and the project's workflow allows direct work for trivial changes with the reason written down.

**ADR:** none — the fixes are recorded in ADR 0005's revisit condition where they bear on the design.

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### Where the search sits

- **A button at the end of the top bar opens the search in a dialog; the form is no longer above the page's text** (D18: "One component, placed above the article in the page template"; D9 and R8, placement left to the review in a browser; the clarification of 2026-09-30 on JavaScript: "The search is a form that leads to a results page"). `mvp_sphinx/templates/mvp_sphinx/base.html`, which `page.html` and `search.html` extend, adds the `mvp_sphinx.search_toggle` block to django-mvp's `app.navbar.end` block, holding `<c-mvp_sphinx.search_toggle>`; the button opens `<c-mvp_sphinx.search_modal>`, django-mvp's `c-modal`, with the HTML `commandfor` and `command="show-modal"` attributes, and `mvp_sphinx/static/mvp_sphinx/search.js` adds Ctrl+K and ⌘K. `page.html` draws no search form; `<c-mvp_sphinx.search_form>` is drawn only on the results page. The dialog opens a quarter of the way down the window (`padding-block-start: 25dvh`). Why: the clarifications of 2026-10-20 and CHANGELOG ("The search now opens from a button at the end of the top bar…", "The search box is no longer drawn at the top of each page's content", "The search box now opens a quarter of the way down the window"). The form still sends `GET` and the results page still works with scripts off, but opening the dialog from its button needs a browser that supports the `command` attribute (README "Search").
- **There are two buttons, both offered to projects** (R8: "the package ships its own small component"). `search_toggle.html` (drawn like a search field, the default) and `search_icon.html` (an icon only) each take `action` and `id` and draw their own dialog. The dialog's form is built from daisyUI's `join`, `input` and `btn` classes, as R8 says of the results page's form, with django-mvp's `c-icon`.
- **The views also hand the page `site_search`, and on a page the address goes to the button, not to a form** (D21: "`PageView` and `SearchView` each add `search_url` to their context, and the two templates pass it in"). Both views still add `search_url`; `base.html` passes it to the toggle, and `search.html` to `search_form.html`, which still takes `action` and `query` only. Both views also add `site_search` from `DocumentationApp.in_site_search()` (#127, ADR 0007).

### The site's search

- **Each documentation app is a kind of result in django-mvp's site search** (D1: "A site-wide search box would be the host project's search, which the maintainer ruled out of scope"). The app's own search still covers only its own build, and searching the host project's content is still django-mvp's. But since #127 every `DocumentationApp` registers `DocumentationPages` as a kind of the site's search when it is created, and where the top bar holds that search and it uses the app's kind, `base.html` leaves out the app's button (`mvp_sphinx/mounted.py`, `DocumentationApp.in_site_search`; ADR 0007). The clarifications of 2026-11-13 record it.

### Order and passages

- **Within a tier, titles are compared without case** (D16: "Within a tier, by title"). `DocsSearch.results` (`mvp_sphinx/search.py`) orders each tier by the title lower-cased, then by document name.
- **A passage leaves out the page's title, and each word is stemmed once per search** (R5: "skipping `a.headerlink` (the ¶ link), `script` and `style`"). `PageText.SKIPPED_TAGS` also holds `h1`, so a passage starts in the page's text, and `DocsSearch.keys` keeps each word's keys in `DocsSearch.stems` for the rest of the search. Why: D25, the code review's REV-002 and REV-001.
