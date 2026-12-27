# FS-006 decisions

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/006-reader-access/decisions.md (all of it: the opening, the starting point for the plan and D1 to D15)
- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/006-reader-access/spec.md (its Clarifications, session 2026-09-30, every question and answer)

Each section below keeps its own numbers. An R-number or D-number, and an FR-, SC- or US-number, belongs to the old specification named in its section's "From" line: 006, letting the project decide who can read its documentation, now FS-006. "#4", "#5", "#9" and "#10" are issues of this repository: #9 is the issue 006 was written for, #4 serving pages, #5 the contents in the sidebar and #10 search; pull request #49 delivered 006. An "Article" is an article of `CONSTITUTION.md`. Line numbers belong to the package versions the research names (django-mvp 0.25.0, django-flex-menus 0.4.5 and 0.4.6, Django 6.1.1); what the code does now is in "Where the code differs", below.

## How these decisions were taken

From 006.

Each entry is a point the issue left open, the reading the specification takes, and why. Any of
them can be reversed when the specification is reviewed.

### Starting point for the plan

A working prototype of the documentation app exists on the `wip/sphinx-docs-in-sidebar` branch of
[django-mvp](https://github.com/django-mvp/django-mvp), under `mvp/integrations/sphinx_view/`,
`mvp/templates/mvp/sphinx_view/` and `demo/sphinx_docs/`. It was built inside django-mvp as a
mounted app on top of django-sphinx-view, and the maintainer reviewed it favourably. This package
drops the django-sphinx-view dependency and owns its view (docs/brainstorm.md), so the plan may
start from the prototype but not from its dependency. The prototype has no access rule of its own.

django-mvp's mounted apps, from 0.25.0, already carry a per-app rule for who may see the app, with
the refusal behaviour D2 describes. The entries below follow that behaviour so a documentation app
is refused the same way as any other mounted app in the host project. The plan may build on it. The
package currently allows django-mvp 0.24.0, so the plan has to settle the minimum version.

## Who may read, and how the project says so

From 006.

### Clarification, session 2026-09-30

- Q: Who can read a documentation app whose host project sets no rule? → A: Everyone, which is how
  pages are served before this feature. Integrated into FR-002 and User Story 1.

### Clarification, session 2026-09-30

- Q: Can different pages of one documentation app have different readers? → A: No. The rule covers
  the whole documentation app. A project whose docs have different audiences mounts one
  documentation app per audience, each with its own docs build and its own rule. Integrated into
  FR-001 and FR-011.

### D1. Three choices, and the default is everyone

**Ambiguous:** The issue says some projects publish their guide and others keep it "for signed-in
people or a particular group". It doesn't say what the choices are called, or what happens when the
project chooses nothing.

**Chosen:** Everyone (the default), signed-in people only, or a rule of the host project's own
that decides from the request (FR-002, FR-003). Signed-in only is a plain option. A group, a
permission or anything else is expressed as the host's own rule.

**Why:** These are the three cases R5 names. A group-specific option would cover one kind of rule
and still leave the others needing code, so the general rule covers groups. The default keeps a
documentation app mounted before this feature readable exactly as it was.

**ADR:** docs/adr/0004-a-documentation-apps-reader-rule-is-its-mounted-app-check.md

### D3. One rule per documentation app, not per page

**Ambiguous:** Whether individual pages can have their own readers.

**Chosen:** No. The rule covers the whole documentation app (FR-001, FR-011). Different audiences
mount different documentation apps.

**Why:** CONTEXT.md and CONSTITUTION.md Article XII already make the documentation app the unit
that serves one docs build, and a project with two audiences usually writes two guides. Per-page
rules would need a way to mark pages in the Sphinx source and would leave the contents showing
pages a reader can't open.

**ADR:** none — already a standing rule, CONSTITUTION.md Article XII (one build per documentation app)

### D7. No bypass for staff or superusers

**Chosen:** The rule alone decides. A host that wants staff to read limited docs writes that into
its rule (Assumptions).

**Why:** A hidden exception makes the rule say one thing and do another. It is one line in the
host's own rule when wanted.

**ADR:** none — local to this feature; stated in the README and pinned by a test

### D10. The reader rule is django-mvp's `check`, with no setting of our own

**Ambiguous:** FR-003 asks for signed-in only as an option chosen "without writing a rule of its
own". The package could add its own setting (`readers="signed-in"`), its own ready-made function,
or use what is already there.

**Chosen:** `DocumentationApp(check=...)`, the `check` every django-mvp mounted app already has
(research R1). Signed-in only is `check=user_is_authenticated` from `flex_menu.checks`, which also
supplies group and permission rules (R2). The package adds no setting, wrapper, alias or function.

**Why:** `check` already does everything the spec asks, in the same way as every other mounted app
in the host project. A second setting for the same rule would give the app two answers to one
question. A function of our own would duplicate one that django-flex-menus, already a dependency,
ships and documents.

**Revisit if:** a rule needs something `check` cannot express, such as the documentation app itself
(`has_permission` is the override point for that).

**ADR:** docs/adr/0004-a-documentation-apps-reader-rule-is-its-mounted-app-check.md

## What a reader the rule excludes gets

From 006.

### Clarification, session 2026-09-30

- Q: What does a reader the rule excludes get when they request a documentation address? → A: A
  visitor who isn't signed in is sent to the host project's sign-in page and, once signed in, back
  to the address they asked for. A signed-in person the rule excludes gets the host project's
  ordinary forbidden response. Neither gets a page, an image or a download. Integrated into FR-005
  and FR-006 and User Story 2.

### Clarification, session 2026-09-30

- Q: Do the images and downloads a page links to follow the rule? → A: Yes. Every address under the
  documentation app follows it, files included, so a reader excluded from a page can't fetch its
  screenshots or downloads by address either. Integrated into FR-004.

### D2. Sign-in for visitors, forbidden for signed-in people

**Ambiguous:** The issue says excluded people see neither the pages nor the menu entry. It doesn't
say what answers when they request a page by address.

**Chosen:** A visitor who isn't signed in is sent to the sign-in page and returned to the page
afterwards. A signed-in person the rule refuses gets the host's ordinary forbidden response (FR-005,
FR-006).

**Why:** This is Django's own access behaviour and django-mvp's mounted apps already refuse this
way. A shared link to the docs then works for anyone who can sign in, rather than dead-ending on
"not found". A not-found response was considered, to hide that the docs exist at all, but the menu
entry already hides them from people browsing, and "not found" would break every shared link for
readers who only need to sign in.

**ADR:** docs/adr/0004-a-documentation-apps-reader-rule-is-its-mounted-app-check.md

### D4. Files follow the rule too

**Ambiguous:** The issue speaks of pages and the menu entry.

**Chosen:** Images and downloads under the documentation app follow the same rule as its pages
(FR-004).

**Why:** Screenshots and downloads are part of the documentation. A limited guide whose files can
still be fetched by address isn't limited.

**ADR:** docs/adr/0004-a-documentation-apps-reader-rule-is-its-mounted-app-check.md

### D5. A refusal never reveals what exists

**Ambiguous:** Whether an excluded reader can tell a real page from a missing one, for example by
getting "not found" for one and a sign-in redirect for the other.

**Chosen:** A refused request is answered the same way whatever is behind the address, whether the
build exists and whether the address has its trailing slash (FR-007). The trailing-slash redirect
from #4 applies only to readers the rule admits.

**Why:** Different answers would let anyone list the pages of a limited guide by guessing
addresses.

**ADR:** none — follows from the rule being asked before the view (ADR 0004); a requirement, not a separate choice

### D11. `/docs` without its slash is the host's redirect, not the app's

**Ambiguous:** The edge cases say an address without its trailing slash is refused, not
redirected. The prefix itself without its slash (`/docs`) never reaches the documentation app.

**Chosen:** Leave it to the host's `CommonMiddleware`, which redirects it to `/docs/` for every
reader before any documentation app runs (research R5). The slashed address is then refused as
usual. Every address the app answers, slashless page addresses included, is refused before
anything else happens.

**Why:** The redirect is the same for every reader and whatever the build holds, so it says nothing
about which pages exist, which is what FR-007 protects. Catching it would mean the package adding
a URL pattern outside its own mount.

**ADR:** none — host middleware outside the package; nothing downstream inherits it

### D9. Search and contents stay with their own features

**Chosen:** This feature requires only that an excluded reader never reaches the contents (#5) or
anything served under the documentation app, which includes search (#10). How either works is
theirs.

**Why:** Each has its own feature request. Stating the boundary here keeps the rule complete
without taking on their scope.

**ADR:** none — a scope boundary between features, recorded in the spec

## When the rule is asked, and when it fails

From 006.

### Clarification, session 2026-09-30

- Q: When does a change in a person's standing, such as signing in or joining a group, change what
  they can read? → A: On their next request. The rule is asked on every request and nothing it
  answered is remembered, so no restart and no fresh session is needed. Integrated into FR-009.

### D6. Asked on every request

**Ambiguous:** When a change in who someone is takes effect.

**Chosen:** On their next request (FR-009).

**Why:** A person who signs in, or is added to a group, expects the docs straight away. Remembering
an earlier answer would also keep showing the docs to someone just removed from the group.

**ADR:** none — a property of django-mvp's check, covered by ADR 0004's revisit condition

### D8. A failing rule is a server error

**Chosen:** An error raised by the host's rule surfaces as a server error and never serves the page
(FR-012).

**Why:** Failing open would publish limited docs whenever the rule broke. Failing as "forbidden"
would hide a bug in the host project from its error reporting.

**ADR:** none — a requirement (FR-012), pinned by a test

### D13. A rule that raises breaks every page that draws its menu entry

**Ambiguous:** FR-011 keeps each rule's effect off the host project's other pages. FR-012 makes an
error in the rule a server error. The menu entry asks the same rule on every host page, so a rule
that raises cannot satisfy both.

**Chosen:** FR-012 wins. A raising rule is a server error wherever it is asked: on the
documentation app's pages and on every host page that draws its menu entry, the sign-in page
included. The tests pin both, and the README says so.

**Why:** Either way the failure is loud, which D8 asks for. Keeping host pages working would mean
catching the rule's error in the menu entry and hiding the entry, which hides a bug in the host
project and is new code no requirement asks for. The design review raised it (SPC-004).

**ADR:** none — a consequence of FR-012, documented in the README; revisit through the spec

## The demo

From 006.

### D12. The demo gets a staff-only guide

**Chosen:** A second documentation app in the demo, *Staff guide* at `/staff-guide/`, readable by
staff only (`check=user_is_staff`). The demo's `/docs/` stays open to everyone.

**Why:** Every refusal state then shows up with the standard sign-in accounts. Anonymous is asked to
sign in, the regular user gets the forbidden page and no menu entry, and staff and the superuser
read it. Keeping `/docs/` open leaves the existing tests and the README's quickstart meaning what
they meant. A staff rule shows more states than signed-in only, and the tests cover signed-in only
on their own.

**ADR:** none — the demo is never distributed; local to this feature

### D14. The demo's sign-in page is django-mvp's

**Chosen:** The demo routes `accounts/login/` to django-mvp's `SignInView`, named `account_login`
because its template posts there. It sits before `django.contrib.auth.urls`, which still serves
sign-out.

**Why:** Nothing in the demo provides the `registration/login.html` that
`django.contrib.auth.urls` renders, so a visitor sent to sign in would get an error page instead of
the sign-in form, and SC-005 could not be seen in the demo. The template carries `next` through,
so the visitor comes back to the page they asked for.

**ADR:** none — demo wiring only, never distributed

## Reviews

From 006.

### D15. The code review's test findings are fixed here, directly

**Chosen:** The review approved with no critical or high finding. Its four test findings, and one
README note, were fixed on this branch directly rather than carried as comments. The
403 no-trace test now reads the shell's `mounted_app` instead of searching for the name, since
the error template never draws the name. The sign-in test carries `next` from the sign-in page
itself. The `sidebar` helper moved to a `conftest.py` fixture. The user factory uses
`factory.django.Password`. The README's two-app example names both apps.

**Why:** Each is a few lines, test-only or wording, with no design content, so handing them to a separate
round of implementation would cost more than the change. The 403 test was shown able to fail by running it
against a copy of the shell lookup that keeps a refused app.

**ADR:** none — test and wording fixes local to this feature

## Where the code differs

Checked against the code at the source commit. Each item names the material above that no longer matches, what the code does instead, and why where history shows it.

### The django-mvp version

- **The minimum version is settled, and the line numbers have moved** (the starting point: "The package currently allows django-mvp 0.24.0, so the plan has to settle the minimum version"; R1's line numbers in `mvp/mounted.py` of django-mvp 0.25.0). `pyproject.toml` requires `django-mvp>=0.51.0,<0.53` and `django-flex-menus>=0.4.5,<0.5`. In django-mvp 0.52.1, the version the development environment resolves, `MountedApp.check`, `bind`, `menu_item`, `for_request`, `claiming_menu`, `has_permission` and `refusal` behave as R1 describes, at other lines: `refusal` still answers an anonymous reader with `redirect_to_login(request.get_full_path())` and a signed-in one with `PermissionDenied`, and `403.html` still extends `mvp/error_base.html`.

### Pages given outside the app's own addresses

- **Code that gives the app's pages away from its addresses asks the rule itself** (D9 and the Assumptions: search results "are served under the documentation app, so this rule already governs who can search"). That still holds for the results page at `search/`. Three later features give pages where no address of the app is requested, so `MountedApp.bind` never runs, and each calls `DocumentationApp.has_permission` instead: `DocumentationPages.__call__` (`mvp_sphinx/mounted.py`) for django-mvp's site search, which lists nothing for a refused reader (#127, ADR 0007); `DocumentationApp.page_markup` (`mvp_sphinx/mounted.py`), which gives `None`, for page extracts and the assistant's read tool; and the assistant's tools in `mvp_sphinx/integrations/mcpz.py`. ADR 0004's decision, one `check` for everything the app gives, covers them.
