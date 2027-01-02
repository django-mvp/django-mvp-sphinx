### Added

- `DocumentationApp.sitemap` lists the documentation's front page and every page of its contents in your site's sitemap, at the addresses the app serves them at, with each page's file time as its last modification. It lists nothing to a reader the app turns away and nothing while the docs build is missing, and a rebuild is listed without a restart. Add it with `sitemaps = {"docs": docs.sitemap}`.
- The demo serves `sitemap.xml` with the user guide's pages and none of the staff guide's.
