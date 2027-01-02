# Decisions: 011-search-and-previews

Choices made while specifying, where the reason is longer than the spec can carry.

## Suggestions taken from the interpretation

The interpretation Sam confirmed offered three suggestions. They were taken as follows.

- **Last modification in the sitemap**: taken. A search engine uses it to decide what to read again,
  and the docs build already records when each page was written.
- **`og:type` and a card tag**: taken. Without `og:type` some services treat the page as a bare
  website, and some services read card tags rather than Open Graph ones. The card asks for a large
  image only when there is one to show, since a large card with no image draws an empty box.
- **The results page**: no preview tags at all, rather than a canonical address with the search
  words removed. A results page is not something to index or share as a page of the documentation,
  and a canonical address pointing at the empty search would tell a search engine every search is
  that one page.

## The author's tag wins, for every tag

The issue states this only for the description. It is applied to every tag the package writes,
because a page that sets its own `og:title` or `og:image` in its metadata means it, and two tags of
the same property make the result depend on which one a service reads first.

## Which description a page uses

The issue says the front matter description fills the description "when the page sets no
`html_meta` description". Taken literally, a page with a metadata description and a different front
matter one would get its `og:description` from the front matter while its `description` came from
the metadata. The metadata's description is used for both instead, so a page's two descriptions
never disagree.

## No image per page from front matter

The scratch build showed that any front matter field, `image` included, reaches the page's `meta`.
Reading a per-page image from it was left out: it was not part of what was asked, and a page can
already set `og:image` in its metadata, which FR-009 keeps.

## The sitemap registry

django-mvp#682 adds the registry a mounted app contributes its sitemap to. This spec does not wait
on it. The sitemap is a plain Django sitemap the project adds by hand, and contributing it to the
registry is one more story here once that issue ships, delivered as a resolve run.

## Spec 001 edited in this pull request

Spec 001 User Story 6, scenario 3, said a page with no metadata carries the host project's tags
"and no others". The preview tags make that untrue, so it is restated in this pull request to allow
them, and its Metadata section points here.

## Glossary

`CONTEXT.md` gains **Preview tags** (as in Key Entities) when the feature is built, alongside the
code that writes them.

## D1: What the sitemap lists

The sitemap lists the front page and every distinct page address in the navigation file, each
once, including entries the contents hide from the sidebar. A hidden entry is a real page that
search engines can read, and it stays out of the sidebar only to keep the sidebar short.

**ADR:** none — the build's own list of pages, read the way the sidebar reads it.

## D2: The sitemap is a method that returns a new sitemap

`DocumentationApp.sitemap` is a method returning a `DocumentationSitemap` for the app. Django's
sitemap views call a callable section once for each request, so each request gets its own object,
which holds the request made for its site (D3) while `items()` reads it. The project writes
`sitemaps = {"docs": docs.sitemap}`.

**ADR:** none — follows how Django's sitemap views already treat a callable.

## D3: The build for a site is chosen from the site

`get_urls` builds a request for the site it is given: its domain as the host, the protocol's scheme,
an anonymous user, and the active language. The app's reader rule and `build_dir_for` are asked
about that request, so one rule and one choice of build serve pages and sitemap alike. The sitemap does not check
the domain against the allowed hosts: a rule or a choice of build that calls `request.get_host()` gets Django's check, and the addresses listed are those of the `Site`
row, which has to hold the site's real domain.

**ADR:** none — reuses the app's own rule and build choice with a request made for the site.

## D4: An author's tag is found by its name or its property

A tag of the page's metadata holds the same tag as the package's when its `name` or its `property`
attribute, compared without regard to case, equals the package's. So an author's `name="og:title"`
and `property="og:title"` each keep the package's `og:title` out. Anything the package writes is
written once, so a head never holds two tags of a name.

**ADR:** none — the rule is in the spec (FR-009) and the matching is a detail of one function.

## D5: A front matter description that is not text is ignored

A list or a mapping reaches the build as a JSON string, so a description string that is valid JSON
for a list or mapping is ignored, as the spec's edge case asks. A blank description is ignored too.

**ADR:** none — a detail of reading one field.

## D6: The card asks for a large image when the page's preview has one

A preview has an image when the app was given one or the page's metadata sets its own
`og:image`. The card tag is the package's only when the author has not set one.

**ADR:** none — the spec's FR-008 applied to the author's image.

## D7: The preview image address is a plain string

`DocumentationApp.preview_image` is an address, absolute or starting with a slash, made absolute
against the request. A project that needs the static files' address calls `static()` when it
creates the app, as it would for any other address.

**ADR:** none — an attribute of the app, as `edit_url` is.

## D8: The site's name

`og:site_name` is `MVP_CONFIG["site_name"]` when set, otherwise `mvp.utils.site_name(request)`, as
django-mvp's own context processor gives it. `site_name` alone never reads the configured name.

**ADR:** none — the spec's clarification applied to what the installed django-mvp provides.

## D9: The sitemap's own lookup of a page's file

`DocsBuild.page()` picks the file that serves an address from a list of candidates. That choice
moves into `DocsBuild.page_file(path)`, which `page()` and the sitemap's last modification both use.

**ADR:** none — one lookup where there were to be two.

## D10: What the sitemap's request carries

The request made for a site carries its domain as host, the protocol's scheme, an anonymous user
and the active language, and nothing else. A reader rule or build choice that reads more (a
session, `request.site`) fails the sitemap: the request raises, so the whole site's sitemap answers an error and lists nothing, which is closed. The README says so.

**ADR:** none — documentation of D3.

## D11: A contents entry with no page file is not listed

The sitemap lists an address only when `DocsBuild.page_file` finds the file that serves it, so each
listed address has a last modification and is answered with a page. A navigation file that names a
page the build does not hold (a build half-written, a file removed) loses that entry from the sitemap
and keeps the rest.

**ADR:** none — follows from D1 and D9.

## D12: A front matter description that reads as JSON is ignored

The build writes every front matter value that is not text as JSON, so `null`, `42` and a list all
arrive as strings. Any description that parses as JSON is therefore ignored, and a description that
is text but also valid JSON (a bare number) is lost with them. That is the price of telling the two
apart, and a description such as that is not a sentence.

**ADR:** none — a detail of reading one field, refining D5.

## D13: Two specifications share the number 011

`specs/011-translated-docs` (FS-011, merged) and this feature's `specs/011-search-and-previews`
carry the same number, because this specification was numbered before the translated documentation
was renumbered by the rebuild of the specifications. The epic, the story issues and the pull request
are titled `FS-011`, and a pull request's title is never changed once set, so the directory and the
titles keep the number and the references in specs 001 and 013 name the directory.

**ADR:** none — a numbering clash, not a design choice.
