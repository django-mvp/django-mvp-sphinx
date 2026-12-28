# Changelog

All notable changes to this project are documented here.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

<!--
  Everything not yet released goes under [Unreleased], grouped by change type:
  Added, Changed, Deprecated, Removed, Fixed, Security. Prepare Release promotes
  that section to a version heading and dates it.

  Do NOT write a version heading by hand. Tag Release fires on any push to main
  that touches pyproject.toml, and the only thing stopping it cutting a release
  from that push is the absence of a `## [X.Y.Z]` section matching the version
  in pyproject.toml. Writing one here defeats that guard, and the repository
  ends up with a tag and a GitHub Release for a version nobody prepared.

  Write for someone deciding whether to upgrade. Say what changed for them and
  what they have to do about it, not which files moved.
-->

## [Unreleased]

<!-- scriv-insert-here -->

## [v0.14.0] - 2026-12-28

### Added

- The app names a Tailwind source file, `mvp_sphinx/tailwind/index.css`, on
  `MvpSphinxConfig.tailwind_css`. A project built with django-mvp's `mvp_tailwind`
  now gets every class the package writes from its own build, with nothing to
  configure. A project with a Tailwind build of its own can import the file
  instead (see Install in the README).

### Changed

- The lock file, used for development and CI, moves to django-mvp 0.52.1 and django-cotton 2.10.0

- A draft pull request, and one that changes only documentation or a release, no longer runs the test suite. A change to the code or its configuration still does. A failure of the tests on `main` opens an issue, and a lock file conflict between `main` and an open pull request is resolved automatically.

## [v0.13.6] - 2026-12-17

### Changed

- sphinx-daisyui 0.6 is allowed, as well as 0.4 and 0.5.

## [v0.13.5] - 2026-12-15

### Changed

- sphinx-daisyui 0.5 is allowed, as well as 0.4.

### Fixed

- Under sphinx-daisyui 0.5, a whole page shown in an info dialog leaves out the page's eyebrow
  along with its title. The theme writes the two in one heading group, and the eyebrow was left
  standing alone at the top of the dialog.
- Under sphinx-daisyui 0.5, a page's Markdown copy puts its eyebrow on a line of its own above
  the title, where it was run into the title's text.

## [v0.13.4] - 2026-12-14

### Changed

- django-mvp 0.52 is allowed.

## [v0.13.3] - 2026-12-13

### Changed

- django-mvp 0.51 is now allowed, up from below 0.51, and the django-mvp and django-mvp-forms locks move to their latest releases (0.51.0 and 0.12.0). A view that set `page_info` to a page extract as it was must now set `{"text": extract.content}`, because django-mvp 0.51 takes `page_info` as a dictionary and draws no dialog for anything else. The README's example shows it.

## [v0.13.2] - 2026-12-12

## [v0.13.1] - 2026-12-11

## [v0.13.0] - 2026-12-09

### Added

- A project's AI assistant can search and read its guides. Pass a django-mcpz `MCPServer` as `mcp_server` when you create a `DocumentationApp`, and the server lists a search tool and a read tool for the guide, named from its namespace (`search_guides` and `read_guide` for `docs`). A guide created without a server stays out of the assistant's reach, and django-mcpz is imported only when you pass one. The read tool takes a page path or a site address, returns the contents when given no page, and writes links within the guide as page paths. See "Giving an AI assistant the guides" in the README.
- `DocumentationApp.page_markup(address, request)` returns a page, or one section of it, as its title, address and markup without the title heading, with links leading under the app's prefix. `page_extract` is built on it and returns the same extracts as before.
- `mvp_sphinx.markdown.to_markdown(body, link)` converts a page body from the docs build to Markdown, and you can call it yourself.

### Changed

- django-mvp 0.48 is now allowed, up from below 0.48, and the django-mvp and django-flex-menus locks move to their latest releases (0.48.0 and 0.4.7). Nothing else changes for a project.

### Fixed

- With django-mvp 0.48, a page of the contents with pages under it was marked as the page being read whenever one of those pages was read. Only the page itself is marked again.

## [v0.12.3] - 2026-12-09

### Changed

- django-mvp 0.47 is now allowed, up from below 0.47, and the django-mvp lock moves to its latest release (0.47.0). Nothing else changes for a project.

## [v0.12.2] - 2026-12-06

### Changed
- django-mvp 0.46 is now allowed, up from below 0.46, and the django-mvp, daisy-cotton and django-mvp-forms locks move to their latest releases (0.46.0, 0.3.1 and 0.11.3). Nothing else changes for a project.

## [v0.12.1] - 2026-12-04

### Changed
- sphinx-daisyui 0.3.0 or later is required, and the django-mvp and django-mvp-layout locks move to their latest releases (0.45.4 and 0.4.1).

## [v0.12.0] - 2026-12-02

### Added

- A page's row above its title is now the `mvp_sphinx.page_header` block of `mvp_sphinx/page.html`, so a project can add its own things to it by extending the template. See "Adding something above each page's title" in the README.

### Fixed

- A site with no edit address no longer has an empty band above every page's title. The row above the title is left out when it has nothing to show.

## [v0.11.6] - 2026-12-02

### Changed

- django-mvp 0.44 and 0.45 are now allowed, up from below 0.44. Nothing else changes for a project.

## [v0.11.5] - 2026-12-02

### Changed

- The breadcrumbs are back in django-mvp's app header, where django-mvp draws them on every page, and no longer sit in a row above the page's title. The documentation app's `icon` still marks the front page's step, and the front page still has no trail. The "Edit this page" link stays in the row above the title. If you override `mvp_sphinx/page.html`, the page no longer receives a `breadcrumbs` variable: the trail is `page.breadcrumbs`, which the header draws. Remove any `<c-mvp.breadcrumbs>` you drew from it, or the page shows two trails.
- django-mvp 0.43 is now allowed, up from below 0.43.

## [v0.11.4] - 2026-12-02

### Changed

- django-mvp 0.42 is now allowed, up from below 0.42. Nothing else changes for a project.

## [v0.11.3] - 2026-11-30

### Changed

- django-mvp 0.41 is now allowed, up from below 0.41. On django-mvp 0.41, add `"mvp_layout"`
  to `INSTALLED_APPS` below `daisy_cotton`, as django-mvp's own changelog asks.

## [v0.11.2] - 2026-11-29

## [v0.11.1] - 2026-11-27

### Fixed
- Below 1280 pixels wide, and on a page with no headings, a page kept room for the "On this page" column it no longer showed, so its text sat to one side of an empty strip and was narrower than the "On this page" panel above it. The page is now as wide as its text there, centred, with the panel the same width.

## [v0.11.0] - 2026-11-24

### Added
- A page can link to its source for editing. Give `DocumentationApp` an `edit_url` with `{path}` where the page's source file goes, such as `https://github.com/your-org/your-project/edit/main/docs/{path}`, and every page made from a source file shows an "Edit this page" pencil at the end of the row above its title, opening the source in a new tab. There is no link unless you set one.
- "On this page" marks the heading being read as the reader scrolls, with `aria-current="location"` on its link, in the column and in the panel alike.
- Documentation in the reader's language. A source with gettext catalogues for languages the site offers is built once for each of them by `build_docs`, each into its own folder of `build_dir`, and every request is served from the build for Django's active language. A reader whose language has no build gets the language without its region, then `LANGUAGE_CODE`, then the source language. `build_docs` removes the folders of the layout it no longer writes, so rebuilding a single-language build into several languages, or back, leaves no old pages. A source with no catalogues builds and is served as before. See "Documentation in the reader's language" in the README.
- A German catalogue for the package's own strings.
- The demo's guide is translated into German, with a language switcher in the navbar.

### Changed
- django-mvp 0.37.0 or later is required, for its breadcrumbs component. django-mvp 0.36.0 asks for a user model with `mvp.models.PreferencesMixin`, `object_preferences` in `INSTALLED_APPS` and `mvp.middleware.PreferencesMiddleware` below `AuthenticationMiddleware`, as django-mvp's changelog describes. The demo now has a user model of its own for this.
- Pages are laid out the way sphinx-daisyui lays out its own. The breadcrumbs sit in a row above the page's title instead of in the top bar, with the documentation app's `icon` on the front page's step, and the front page has no trail. The trail is django-mvp's `mvp.breadcrumbs` component, so a trail too long for its row folds its middle steps into a "…" menu instead of wrapping, and on a phone the front page's step shrinks to its icon. "On this page" is a column beside the page from 1280 pixels wide, with a small label and a rule down the left of its headings, and a closed panel under the breadcrumbs on a narrower screen. The "On this page" button in the top bar is gone, which also stops a long translation of its label widening the top bar past a phone's screen. If you override `mvp_sphinx/page.html`, the page now receives the trail as `breadcrumbs` and the edit address as `edit_url`, and `page.breadcrumbs` is empty.
- `mvp_sphinx.heading_list` draws its lists with the `mvp-sphinx-toc-list` class and its links with `mvp-sphinx-toc-link`, instead of daisyUI's `menu` classes.

## [v0.10.0] - 2026-11-23

### Changed
- Pages are styled by the `daisyui` theme from sphinx-daisyui, which this package now depends on (0.2.0 or later). Every build made with that theme writes `_static/styles/sphinx-daisyui-content.css`, the page template links it, and the package serves that one file from the build. `build_docs` and the demo build with the theme by default, and a `conf.py` that sets `html_theme` itself keeps its choice, though pages of a build made with another theme come without the styles. Add `html_theme = "daisyui"` to the `conf.py` of a project you build yourself. If you override `mvp_sphinx/page.html`, the element that holds the body now carries `daisy-sphinx-content` instead of `mvp-sphinx-content`, and your own markup inside it that the styles should leave alone takes `daisy-sphinx-escape`.
- Lists are more compact, with items a few pixels apart.
- The text of a page is the theme's width, 46rem (736 pixels), where it was 40rem and, beside "On this page", 632 pixels. To change it, set `--daisy-sphinx-max-width` in your own stylesheet. The page's container follows it.
- A contents list written into a page, such as a `toctree`, is drawn as a menu again, with a toggle that opens and closes the pages under each entry. The toggles did nothing.

### Removed
- The demo's "How long a page takes to read" page, its glossary and its page of notices. The package never calculated a reading time itself. The page only held the sums behind one, and the demo's kitchen sink now covers maths, glossaries and admonitions. MyST records a word count for each page it reads, which is where a reading time would come from.
- `mvp_sphinx/content.css`, and `BodyRewriter` and `Equation` in `mvp_sphinx.page_body`. The theme's markup carries the scrolling regions around tables and equations and the names of heading links that `BodyRewriter` added. `mvp_sphinx.page_body.has_maths(markup)` stays. The heading link of an entry is named by the entry's own name, so two methods with the same name on one page share a link name.

## [v0.9.1] - 2026-11-15

### Fixed
- The text of an outlined badge or button is easier to read. It was a light mix of its colour that could fall below WCAG's 4.5:1 contrast on the page, as a primary badge did in a light theme with an orange primary. It now mixes its colour with the text colour half and half, as a notice's title does.

## [v0.9.0] - 2026-11-14

### Changed

- Pages are drawn from daisyUI's own components and your theme's colours, radii and border width, instead of Tailwind's prose styles. Admonitions are soft alerts, code blocks sit on the theme's neutral colour, tables sit in a bordered box, and the space between headings, paragraphs and lists follows one rhythm, with more space above a heading than below it. What MyST and sphinx-design write into a page is styled too. See "How pages look and the page template" in the README.
- A page sits in django-mvp's `medium` container with its text held to about 75 characters a line, and "On this page" is a column beside it from 1024 pixels wide instead of 1280.
- Live examples on the package's own page are stacked, frame above source, because the text column never has the 64rem side by side needs. A project that overrides `mvp_sphinx/page.html` with a wider column still gets them side by side.
- The stylesheet uses CSS `@scope`, which needs Chrome 118, Firefox 146 or Safari 17.4 or later. In an older browser a page keeps the shell's own styles and none of the package's.
- The element holding the page body no longer needs the `prose` class. If you override `mvp_sphinx/page.html` and kept it, you can remove it.

## [v0.8.0] - 2026-11-13

### Added

- Each documentation app is a kind of result in django-mvp's site search, named `mvp_sphinx-` and the app's namespace. Each result says where its page sits in the contents, such as "Guides · Installation". A reader the app turns away finds none of its pages. See "In the site's search" in the README.

### Changed

- Where the top bar holds django-mvp's site search and that search finds an app's pages, the app's own search button gives way to it, including a button a project put in the `mvp_sphinx.search_toggle` block. A site without the site's search keeps the app's button as before.
- Needs django-mvp 0.35.0 or later.

## [v0.7.0] - 2026-11-13

### Added

- A project can add something to every entry of the contents, such as a count of the pages below it or a tick on a page the reader has finished. Override `mvp_sphinx/contents/entry.html`, extend the package's, and fill its `mvp_sphinx.entry_end` block, which can read the entry's navigation data and the request. See "Adding something to each entry" in the README.

### Changed

- **Name the package's sidebar renderer in your settings**: `FLEX_MENUS["renderers"]["sidebar"] = "mvp_sphinx.renderers.SidebarRenderer"`. It draws every menu as django-mvp's renderer does, and the project won't start with another sidebar renderer unless it is a subclass of this one.
- The sidebar no longer draws every page of the docs on every page of your site. It draws the entries your front page's toctrees list, and below them only the entries on the way to the page being read. Any other entry keeps a toggle, and its pages are fetched from the documentation app's `contents/` address the first time a reader opens it. The page being read is scrolled into the middle of the sidebar.
- A page with pages of its own is one entry that links to the page, with a toggle beside it, instead of a collapsible group whose first item is the page. `menu_style: group` draws that entry as a heading, and its pages open and close like any other entry's.
- `contents/` under the documentation app is the address the sidebar fetches branches from, so a page your docs build at `contents/` is no longer served there.

### Removed

- `HiddenPageGroup` and `HiddenPageCollapse` are gone. Every page of the contents is now a `ContentsEntry`, and one whose page is hidden has no address of its own.

## [v0.6.1] - 2026-11-04

### Fixed

- A `DocumentationMenu` subclass that overrides `refresh()` works again. 0.6.0
  gave `refresh()` a `request` argument, so an override without one failed on
  every page. `refresh()` takes no argument again, and reads the build
  directory of the request being processed from the menu's `build_dir`.

## [v0.6.0] - 2026-11-04

### Added

- A documentation app's `build_dir` may be a function of the request that
  returns the build folder, so one instance can serve a different build of the
  same documentation to each site. Pages, files, search, page extracts and the
  sidebar all follow the folder chosen for the request. `build_docs` leaves such
  an app out. A folder given as before works as it always has.

## [v0.5.0] - 2026-11-02

### Added

- A page can choose how it appears in the sidebar from its own front matter. `menu_hidden: true` leaves the page's entry out while the page stays served and its section stays in place, and `menu_style: group` draws a page with pages of its own as a heading over them rather than a collapsible group. Rebuild your docs to use them. Nothing changes for a page without them. See "Choosing how a page appears in the sidebar" in the README.

## [v0.4.1] - 2026-11-01

### Added

- `DocumentationApp.page_extract(address, request)` returns a page of the docs build for use elsewhere on your site, such as a view's `page_info`, so the info dialog can hold the documentation itself. The extract carries the page's content without its title, drawn in the documentation app's styles, with every link and image leading into the documentation app, and its title and address. A section is named by its anchor, as in `reference/accounts#sharing`, and the trailing slash may be left out. See "Showing a page somewhere else" in the README.
- The `page_extract` template tag places a page or section on any of your pages from its template: `{% load mvp_sphinx %}{% page_extract "docs" "reference/accounts#sharing" %}`. It places nothing for a reader the documentation is closed to, or a page that is missing, and `as extract` binds it so the template can read its title and address. The template needs the `request` context processor. See "Placing a page from a template" in the README.

### Changed

- The search box now opens a quarter of the way down the window, at any width, instead of in the middle.
- Contents lists that Sphinx writes into a page (`toctree`) are drawn as a menu: no bullets, a padded row per entry that highlights under the pointer, and each level indented under its parent. Their links are underlined only under the pointer.
- Admonitions carry an icon before their title, chosen by kind and drawn in the box's own edge colour.

### Fixed

- Lists in page content no longer have a large gap between items. A paragraph inside a list item carried the page's full paragraph margin, so MyST's loose lists spaced every item two lines apart. Items now sit close together in tight and loose lists and at every nesting depth.
- The gap between an admonition's title and its text is smaller.

### Removed

- `PageView.plain_text` is gone. A subclass that called it imports `plain_text` from `mvp_sphinx.extracts` instead, which does the same thing.

## [v0.4.0] - 2026-10-21

### Changed

- Requires django-mvp 0.30.1 or later. Add `"django_filters"` to `INSTALLED_APPS`, which django-mvp has required since 0.29. django-mvp's own changelog lists its other breaking changes, so read it before you upgrade.
- "On this page" is now django-mvp's side panel. On a wide screen it is still a column beside the page. On a screen narrower than `xl` an "On this page" button in the top bar opens it as a drawer, where before it was hidden. Following a heading from the drawer closes it and moves to that heading.

### Removed

- `mvp_sphinx/page.css` and the `--mvp-sphinx-header-clearance` property are gone. django-mvp now measures the header (`--mvp-header-height`), so a linked heading clears it at any height. If your project set the property, delete that rule.

## [v0.3.0] - 2026-10-20

### Added

- A page's own metadata now reaches its `<head>`. Tags written with MyST's `html_meta` front matter or the reStructuredText `meta` directive, such as a description, keywords or Open Graph properties, are added to the page, with nothing to configure. `PageView.get_meta_tags()` returns them for a subclass to change.
- A live example can put its source under the running page at every width with `:layout: stacked`. Setting `mvp_sphinx_live_example_layout = "stacked"` in `conf.py` makes that the default for the whole build, and `:layout: side-by-side` keeps one example side by side.

- The search now opens from a button at the end of the top bar, in a search box over the page, and from the keyboard with Ctrl+K (⌘K on a Mac). The box is the same `GET` form as before, and the button opens it without a script. `<c-mvp_sphinx.search_toggle>` and `<c-mvp_sphinx.search_icon>` are the two buttons a project can use.
- Every page of a documentation app now extends `mvp_sphinx/base.html`. Override it and fill its `mvp_sphinx.search_toggle` block to swap the search button or move it elsewhere in the shell.

### Changed

- The search box is no longer drawn at the top of each page's content. The results page keeps its own.
- A live example now sits side by side only when the example itself is at least 64rem wide, not when the window is. With the sidebar and the "On this page" list open, examples that used to get two narrow panes in a window about 1440 px wide are now stacked. Nothing needs changing in your docs.

## [v0.2.0] - 2026-10-13

### Fixed

- Pages no longer raise `TemplateDoesNotExist` on django-mvp 0.27 or later. That release moved django-mvp's components under the `mvp.` prefix, and this package's templates still used the old names. They now use `<c-mvp.page>`, `<c-mvp.container>` and `<c-mvp.messages>`.

### Changed

- django-mvp 0.27 or later is required. A project on an earlier django-mvp stays on django-mvp-sphinx 0.1.0 until it upgrades. If you override `mvp_sphinx/page.html`, `mvp_sphinx/search.html` or `mvp_sphinx/example.html`, rename the same tags in your copy.

## [v0.1.0] - 2026-10-04

### Added

- `DocumentationApp` serves a Sphinx JSON build (`sphinx-build -b json`) as pages of your site. Mount it in your URLs and point `build_dir` at the build, and each page renders inside your application shell with its title in the tab and breadcrumbs back to the front page. Pages are read on every request, so a rebuild shows without a restart, and serving never imports Sphinx.
- Images and downloads that a page links to are served from the build (`_images/` and `_downloads/`), and nothing else in the build can be fetched as a file.
- Addresses behave like the rest of your site: a page address without its trailing slash redirects permanently to the slashed one, keeping the query string, and an unknown address gets your ordinary 404 page. A build that doesn't exist yet leaves the rest of the site working, and its pages appear on the first request after it is built.
- A `DocumentationApp` can be named with `name`, which the tab title, first breadcrumb and menu entry use. Mount several, each with its own `namespace` and prefix, and each serves only its own build under its own name.
- A `DocumentationApp` is open to everyone unless you limit it. Pass `check=user_is_authenticated` (from `flex_menu.checks`) to keep it for signed-in people: one import and one keyword. An anonymous visitor is sent to sign in and back to the page they asked for, the menu entry is hidden from readers the rule excludes, and images and downloads are covered too. Other rules work the same way: `user_in_any_group("Support")`, `user_has_any_permission("support.view_ticket")` or a function of your own. A signed-in reader the rule excludes gets your 403 page, staff and superusers get no bypass, and a rule that raises is a server error on every page that draws the menu entry.
- The documentation app's sidebar lists the whole contents. Add `extensions = ["mvp_sphinx.navigation"]` to your Sphinx `conf.py` and `sphinx-build -b json` writes a `navigation.json` into the build. Each captioned toctree becomes a group, an uncaptioned one lists its pages at the top level, hidden toctrees are included, and a page with pages of its own opens as a group. The front page's entry comes first, under the front page's own title. Sphinx is still not needed where the site runs, and without the line the sidebar holds the front page entry alone.
- Pages carry your site's look with nothing to set up. The page template links a stylesheet shipped inside the package (`mvp_sphinx/content.css`) that takes every colour from your django-mvp theme, so pages follow the light and dark themes and any theme of your own, and only pages the documentation app renders load it. Sphinx's own stylesheets are never used. A second stylesheet, `mvp_sphinx/page.css`, places the "On this page" list. If you override `mvp_sphinx/page.html`, keep `{{ block.super }}` in its `styles` block and render `{{ body }}` in place of `{{ page_data.body }}`.
- Notes, tips, important notices, warnings and dangers are told apart by what they mean, and see-also boxes and version notes are drawn the same way, with a deprecation as a warning. An admonition kind the package does not know reads as a note. Code is highlighted in your theme's colours, with captions, line numbers and emphasised lines. Text in admonitions and highlighted code stays readable (WCAG AA) in django-mvp's light and dark themes.
- Wide tables and long code lines scroll inside their own area instead of widening the page, and images and figures scale down to fit. Each table's scrolling area takes keyboard focus and is named by its caption, so a keyboard user can reach the hidden columns.
- Every heading and glossary term carries a link to itself, shown when the pointer is over it or keyboard focus reaches it, and a followed link lands clear of the top bar. If your top bar is taller than django-mvp's, set `--mvp-sphinx-header-clearance` (5rem by default) in your own stylesheet and headings and the "On this page" list both clear it. Screen readers hear each link by name, such as "Link to this heading: Installing". `BodyRewriter` adds the names and the table areas before a page is rendered, so a `PageView` subclass gets them too.
- Documented functions, classes and other objects read as part of your site. Each signature sits in a bar in your code colours with its parameters, defaults and return type told apart, and the description, parameters and return values hang from a rule beneath it. Entries inside a class are drawn inside it. Each entry has a link to itself, shown when the pointer is over it or keyboard focus reaches it, and a screen reader hears it by the entry's name, such as "Link to this definition: demo.links.page_address", and not by the whole signature. `BodyRewriter` adds the names before a page is rendered, so a `PageView` subclass gets them too. This works for any language Sphinx documents, generated by `autodoc` or written by hand, and there is nothing to set up. Signature text stays readable (WCAG AA) in django-mvp's light and dark themes.
- Maths is typeset in your site's theme. A page with `math` notation, inside a sentence or on its own line, shows typeset notation in the colours of your django-mvp theme in both light and dark, and notation MathJax cannot read keeps the theme's colours too. Only pages with maths load anything: they now load a script from cdn.jsdelivr.net (MathJax 4, the same library Sphinx's own HTML build uses) and the package's `mvp_sphinx/maths.js`. The script runs in your site's own pages with the reader's session, so a project that does not accept a third-party script, or needs another source, overrides the `extra_js` block of `mvp_sphinx/page.html`. An equation on its own line that is wider than the page scrolls sideways inside a region that keyboard focus reaches, named "Equation" or, when numbered, "Equation (1)"; `BodyRewriter` adds the region, so a `PageView` subclass gets it too. Where the script cannot load, the reader sees the notation as written. There is nothing to set up.
- Glossaries read as defined terms, and keys, interface labels and menu paths are marked out from the text around them.
- Every page of a documentation app has a search box that lists the pages containing all the words typed. Case is ignored, other forms of a word match ("lanterns" finds "lantern"), and common words such as "the" don't stop a search matching. It searches only that app's docs build, works with scripts turned off, and each search has an address you can bookmark (`<prefix>search/?q=...`). Pages whose title holds the words come first, each result shows a passage of the page, and a result found by a section heading links to that section. Links in your docs to Sphinx's search page now land on it. It reads the search data Sphinx already writes into the build, so nothing needs configuring and Sphinx is still not needed where the site runs. This adds `snowballstemmer` as a dependency.
- Pages list their own headings beside them, under "On this page", on wide screens, where the page's text also widens into the room beside the list. The list stays in view below the top bar as the page scrolls. It is nested the way the page nests its sections, each entry links to its heading, and it leaves out the page's title and the headings of other pages. A page with no headings below its title shows no list. It comes from the build with nothing to set up, and it follows a rebuild on the next request.
- Every page ends with links to the previous and next page in reading order, each showing the title of the page it leads to. The front page has no previous link, the last page has no next link, and a page outside every toctree has neither. The links stay within the documentation app, so several apps each link under their own address. They come from the build with nothing to set up, and they follow a rebuild on the next request.
- `python manage.py build_docs` builds your docs, so you no longer have to remember the Sphinx invocation. Give a `DocumentationApp` its Sphinx source directory as `source_dir` and the command runs the JSON build from there into the app's `build_dir`. With no arguments it builds every mounted app that has a `source_dir`, and `build_docs <namespace>` builds the ones you name. It exits with an error when Sphinx reports a failed build. Building stays a step you run: the site still never imports Sphinx or starts a build to answer a request, and an app without a `source_dir` is served as before.
- The README now has a five-step quickstart that takes a project from install to a documentation page in its own shell, and a public surface section that lists every name a project can use. Anything not listed is internal.
- A documentation page can show a page of your own site running beside the code that makes it. Write `.. live-example:: /examples/contact/`, an optional `:title:` and a source file on the line below, rebuild the docs, and the page shows your site's page in a frame with the file beside it. List several files and each gets a tab, named by its file and, where two share a name, by the folders that tell them apart; follow a file with `12-25` or one line number to show only those lines. A marker the build cannot use (an address that is not a path of your site, a missing file, a range outside the file) is a Sphinx warning that names the page and the file, so `-W` fails the build; a page whose example the site does not have when it is served shows a notice in place of the frame and keeps the source. The demo guide has an Examples part with a working form and an example of each of those states. The reader uses the example with their own session, so your rules for who can open that page still apply. Write the example's page on the new `mvp_sphinx/example.html` to draw it without the application shell, and set `X_FRAME_OPTIONS = "SAMEORIGIN"` so your site can frame itself; the README says why and what else to check. Only pages with an example load the new `mvp_sphinx/example.css`, and serving still never imports Sphinx.
- A project can add its own entries to a documentation app's sidebar: `docs.menu.append(...)`, `extend(...)` or `insert(...)`, from a `menus.py`. Entries follow the contents, or stay ahead of the front page's entry when inserted there, and they keep their places when the docs are rebuilt. Before, a rebuild dropped them. This is how a project with its docs as the main app (`mount("", docs, main=True)`) links to its other apps from the sidebar.
