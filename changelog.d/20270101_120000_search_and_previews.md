### Added

- `DocumentationApp.sitemap` lists the documentation's front page and every page of its contents in your site's sitemap, at the addresses the app serves them at, with each page's file time as its last modification. It lists nothing to a reader the app turns away and nothing while the docs build is missing, and a rebuild is listed without a restart. Add it with `sitemaps = {"docs": docs.sitemap}`.
- The demo serves `sitemap.xml` with the user guide's pages and none of the staff guide's.
- Every page of a documentation app carries a canonical link and the Open Graph and card tags a link preview is drawn from: the page's absolute address without its query string, the site's name, an article type, and the page's title when it has one. A tag the page's metadata sets itself is kept exactly as written and the package's tag of that name is left out. The search results page carries none.
- `DocumentationApp.preview_image` gives every page of the app the same image in its link preview: the address, made absolute against the request when it starts with a slash, is written as the page's `og:image`, and the page's card asks for a large image. An app with none writes no image and asks for a summary card, and an image a page's metadata sets itself is kept.
- A page's front matter `description` is written as its `description` and Open Graph description. The description in a page's metadata is used instead when there is one, a tag the page's metadata sets itself is kept, and a description that is blank or not text is ignored.

### Changed

- `django-mvp`, `django-flex-menus` and `sphinx-daisyui` no longer have an upper version limit in the package's requirements, so a new minor release of any of them installs without a release of this package.
