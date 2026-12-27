# FS-006: Who can read the documentation

**Serves**: G5 (The project decides who may read its docs, public or signed-in)

A host project decides, for each documentation app it mounts, who may read it: everyone, which is the default, only signed-in people, or people who pass a rule of its own, such as belonging to a group or holding a permission. The rule is the `check` every django-mvp mounted app already has, so limiting the docs to signed-in people is one import and one keyword, and the package adds no setting of its own. A reader the rule admits sees the documentation exactly as if there were no rule. A reader it excludes finds no trace of it: no menu entry, no contents, no name in the application shell, and no page, image or download at any address under the documentation app, answered the same way whatever is behind the address. A visitor who isn't signed in is sent to sign in and brought back to the page they asked for; a signed-in person the rule excludes gets the site's ordinary forbidden page. The rule is asked on every request, so a change in someone's standing counts on their next request, and a rule that raises is a server error, never a page served on a guess. Two audiences are two documentation apps, each with its own rule.

## User stories

### US-1 — A developer chooses who may read a documentation app — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app created without a `check`, **When** a visitor who isn't signed in requests its front page, a page, an image or a download, **Then** each is served, and the host project's pages show the app's menu entry.
2. **Given** a documentation app created with `check=user_is_authenticated` from `flex_menu.checks`, **When** a signed-in person and a visitor who isn't signed in request its pages, **Then** the signed-in person is served and the visitor is not.
3. **Given** a documentation app created with `check=user_in_any_group("<group>")`, **When** a member of the group and a signed-in person outside it request its pages, images and downloads, **Then** the member is served and the other is refused.
4. **Given** a documentation app created with `check=user_has_any_permission("<permission>")`, **When** a person granted the permission and one without it request a page, **Then** the first is served and the second is refused.
5. **Given** a documentation app created with `check=user_is_staff`, or any function of the request of the host project's own, **When** readers request its pages, **Then** each is admitted or refused as the function answers for their request.
6. **Given** a documentation app created with `check=False`, **When** a superuser requests a page, **Then** they are refused, and no host page offers them the app's menu entry.
7. **Given** any rule, **When** a member of staff or a superuser the rule does not admit requests a page, **Then** they are refused like anyone else.

### US-2 — A developer serves different documentation to different readers — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** two documentation apps mounted at their own prefixes, one open to everyone and one limited to staff, **When** a visitor who isn't signed in, a signed-in person and a member of staff each view a host page, **Then** the visitor and the signed-in person see only the open app's menu entry and the member of staff sees both.
2. **Given** the same two apps, **When** each of those readers requests a page of each app, **Then** the open app serves all three, and the staff app serves the member of staff, sends the visitor to sign in and gives the signed-in person the forbidden page.
3. **Given** two documentation apps with different rules, **When** either rule admits or refuses a reader, **Then** the other app and the host project's own pages answer that reader as they would without it.

### US-3 — A reader the rule admits reads the documentation as if there were no rule — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app limited to signed-in people, **When** a signed-in person requests its front page, a page, an image or a download, **Then** each is the same response the app gives with no rule.
2. **Given** a documentation app whose rule admits members of a group, **When** a member requests its front page, a page, an image or a download, **Then** each is served.
3. **Given** a reader the rule admits, **When** they view any page of the host project, **Then** the app's menu entry is present and leads to the app's front page.
4. **Given** a reader the rule admits, **When** they search the documentation app, **Then** the results page is served.

### US-4 — A visitor who isn't signed in is asked to sign in and brought back — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app whose rule refuses visitors who aren't signed in, **When** such a visitor requests its front page, a page, a nested page, an address with a query string, an image or a download, **Then** they are sent to the host project's sign-in page with the address they asked for, and the response carries none of the requested content.
2. **Given** that visitor on the sign-in page, **When** they sign in, **Then** they arrive at the address they first asked for, its query string included.
3. **Given** the same app, **When** the visitor requests an address with no page behind it, a page address without its trailing slash, or any address while the docs build does not exist yet, **Then** the answer is the same sign-in redirect, so it reveals nothing about which pages exist.
4. **Given** a documentation app whose rule is a group or a rule of the host project's own, **When** a visitor who isn't signed in requests any of its pages, **Then** they are sent to sign in in the same way.
5. **Given** the same app, **When** the visitor requests its results page, with or without a search, **Then** they are sent to sign in, as from any page.

### US-5 — A signed-in reader the rule excludes gets the site's forbidden page — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app with a rule that refuses a signed-in person, **When** that person requests its front page, a page, a nested page, an image or a download, **Then** the response is the host project's ordinary forbidden page, with the forbidden status, and carries none of the requested content.
2. **Given** the same app, **When** that person requests an address with no page behind it, a page address without its trailing slash, or any address while the docs build does not exist yet, **Then** the answer is the same forbidden page.
3. **Given** the same app, **When** that person requests its results page, **Then** the answer is the forbidden page, with no result's title or passage in it.

### US-6 — A reader the rule excludes finds no trace of the documentation — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app limited to signed-in people, **When** a visitor who isn't signed in views any page of the host project, **Then** the app's menu entry is absent.
2. **Given** a documentation app whose rule a signed-in person fails, **When** that person views any page of the host project, **Then** the app's menu entry is absent.
3. **Given** a signed-in person the rule excludes, **When** they are given the forbidden page, **Then** the application shell draws neither the documentation app's name nor its menu as the current app.
4. **Given** a reader the rule excludes, **When** the sidebar, a page extract, the site's search or an AI assistant's tool asks for the app's pages on their behalf, **Then** nothing of the documentation is given.

### US-7 — A reader whose standing changes is admitted on their next request — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a visitor refused by a rule that admits signed-in people, **When** they sign in and make their next request, **Then** the documentation is served and the menu entry appears, with no restart of the site.
2. **Given** a signed-in person refused by a rule that admits members of a group, **When** they are added to the group and make their next request, **Then** the documentation is served and the menu entry appears.

### US-8 — A developer sees a rule that fails as a server error — **delivered**

Delivered before this spec was written; described from the code in https://github.com/django-mvp/django-mvp-sphinx/pull/215

**Acceptance scenarios**

1. **Given** a documentation app whose rule raises an error, **When** a reader requests any of its pages, **Then** the request fails as a server error and no page is served.
2. **Given** the same app, **When** a reader views a host page that draws the app's menu entry, **Then** that page fails as a server error too.

## Behaviour

### The rule

- `DocumentationApp` (`mvp_sphinx/mounted.py`) is a django-mvp `MountedApp`, and its reader rule is the inherited `check`, passed by keyword: `DocumentationApp(build_dir=..., check=...)`. It takes `True` (everyone, the default), `False` (no one), or a function of the request. The ready-made functions are those in `flex_menu.checks` from django-flex-menus, already a dependency: `user_is_authenticated`, `user_is_staff`, and the factories `user_in_any_group(*groups)` and `user_has_any_permission(*perms)`. The package adds no setting, wrapper, alias or rule function of its own (ADR 0004).
- A `check` that is not a function is read as yes or no, so a non-empty string such as `"staff"` admits everyone (README "Choosing who can read it").
- django-mvp calls the rule through `MountedApp.has_permission` on every request, and often more than once in one, since the menu entry asks it as well as the page. Nothing it answers is kept beyond the request, so a change in standing counts on the next request. There is no staff or superuser bypass.
- A rule that needs the documentation app itself overrides `has_permission` on a `DocumentationApp` subclass (ADR 0004, "Revisit if").

### What a refused reader gets

- django-mvp's `MountedApp.bind` wraps every view the mount resolves and asks `MountedApp.refusal` before the view runs, so every address under the prefix is covered: the front page, every page, `_images/` and `_downloads/` files, the results page at `search/` (FS-007), the sidebar's `contents/` address (FS-002) and any address a later feature adds. The view never runs for a refused reader, so the answer cannot depend on what the build holds or whether it exists, and a page address without its slash is refused before `PageView.get` could redirect it.
- A refused visitor who isn't signed in gets `redirect_to_login(request.get_full_path())`, Django's redirect to `LOGIN_URL` with `next` set; Django's `LoginView` sends them back to it once signed in. A refused signed-in person gets `PermissionDenied`, which the host project's 403 handler answers.
- The host project's `CommonMiddleware` redirects the prefix without its slash (`/docs`) to `/docs/` for every reader before any documentation app runs, and `/docs/` is then refused as usual.
- An error the rule raises propagates as a server error. The menu entry asks the same rule, so the error also shows on every host page that draws the entry, the sign-in page included.

### Where the reader never sees the documentation

- `DocumentationApp.menu_item()`, django-mvp's, shows the entry only when the rule admits the request. `MountedApp.for_request` drops a refused app, so a refused request, the forbidden page included, draws no app name, title segment or app menu, and `claiming_menu` skips it, so the app's menu, which holds the contents (FS-002), never claims a host page for a refused reader.
- Code that gives the app's pages outside its own addresses asks the rule itself: `DocumentationPages` for the site's search (FS-007), `DocumentationApp.page_markup` for page extracts (FS-009), and the assistant's tools (FS-012).

## Decisions

Full reasoning, rejected alternatives and history: [decisions.md](decisions.md). Research: [research.md](research.md).

- **The reader rule is django-mvp's `check`**, with no setting of the package's own, so a documentation app is refused exactly as every other mounted app in the host project (ADR 0004).
- **Three choices: everyone (the default), signed-in people, or a rule of the host's own**; a group or a permission is a rule of the host's own, using `flex_menu.checks`.
- **One rule per documentation app**, never per page; two audiences are two apps, each with its own build (`CONSTITUTION.md` Article XII).
- **Sign-in for visitors, the forbidden page for signed-in people**, rather than "not found", so a shared link works for anyone who can sign in.
- **Files follow the rule**, and a refusal never reveals what exists.
- **Asked on every request**; **no staff or superuser bypass**; **a failing rule is a server error**, on the app's pages and on every host page that draws its menu entry.
- **The prefix without its slash is the host's redirect**, the same for every reader.

## Out of scope

- Serving the pages, images and downloads the rule admits: FS-001.
- The contents in the sidebar, and its `contents/` address: FS-002.
- How searching works, and the site's search leaving out an app a reader may not read: FS-007.
- Page extracts shown elsewhere: FS-009. The assistant's tools: FS-012. Live examples, whose own pages keep the host's own rules: FS-008.
- The demo's staff guide and its sign-in page: FS-013.
- Different readers for different pages of one documentation app: not offered; mount one app per audience.
- The host project's sign-in page, and its own pages that link into the documentation: the host project's concern.

## Code

- `mvp_sphinx/mounted.py` (`DocumentationApp`, its `check` option as documented in the class docstring; `DocumentationApp.page_markup` and `DocumentationPages.__call__`, which call `has_permission`)
- django-mvp `mvp/mounted.py` (`MountedApp.check`, `MountedApp.bind`, `MountedApp.has_permission`, `MountedApp.refusal`, `MountedApp.menu_item`, `MountedApp.for_request`, `MountedApp.claiming_menu`); django-flex-menus `flex_menu/checks.py` (`user_is_authenticated`, `user_is_staff`, `user_in_any_group`, `user_has_any_permission`)
- Docs: `README.md` ("Choosing who can read it", "Several documentation apps"), `CONTEXT.md` (**Reader rule**), `CONSTITUTION.md` Article XII, `docs/adr/0004-a-documentation-apps-reader-rule-is-its-mounted-app-check.md`
