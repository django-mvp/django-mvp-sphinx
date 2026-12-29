### Fixed

- The README gives the django-mvp versions the package requires, 0.51.0 or later and below 0.55, in "Requirements" and "Before you start", where it gave 0.35.0 and 0.30.1.
- The README's "Public surface" lists the names the rest of the README tells a project to use: the sidebar renderer and its `mvp_sphinx.E001` check, the Tailwind source file, the `description` option, the menu's `append`, `extend` and `insert`, the contents entry template and its `mvp_sphinx.entry_end` block, the `branch` URL name, the contents and table-of-contents scripts and stylesheet, and the page template's `mvp_sphinx.page_header` and `extra_js` blocks and its `has_maths` and `theme_stylesheet` values.
- The roadmap describes the app sidebar as it works now: every page is reachable from it, and a page with pages of its own has a toggle that opens them below it.
- The README's example page view no longer fails on a page that has no front matter.
