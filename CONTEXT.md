# django-mvp-sphinx

Domain vocabulary for django-mvp-sphinx, which serves a project's Sphinx
documentation inside its django-mvp application shell.

The terms below are the ones to use in issues, commits and tests. Sphinx,
Django and django-mvp each already use several of these words for something
else, which is why the list exists.

## Core concepts

**Host project**:
The Django project that installs this package. It owns the theme, the base
template, the URLs, and the docs build. This package renders into it and decides
none of those.
_Avoid_: consumer, client, downstream, user (a user is a person using the host
project, not the project itself).

**Docs build**:
The directory `sphinx-build -b json` writes: one `.fjson` file per page, the
images and downloads the pages link to, and the navigation file. It is the
package's only input. The host project produces it before a request arrives,
and serving a page never runs Sphinx.
_Avoid_: output, site, HTML build (Sphinx's HTML builder is a different
builder, and its output is not what this package reads).

**Language build**:
A docs build for one language, in its own folder of the documentation app's
`build_dir`, named for the language. The app serves each request from the one
for Django's active language, or the nearest it has.
_Avoid_: translation (a translation is the catalogue the build is made from).

**Documentation app**:
The mounted app that serves one docs build under one URL prefix, with the
contents in the app sidebar. A host project serving two docs builds mounts two
of them.
_Avoid_: docs site, docs server.

**Reader rule**:
The documentation app's `check`: who may read it. There is one per documentation
app, and it is asked on every request. It covers every address under the app and
the app's menu entry.
_Avoid_: permission (a Django permission is one thing a rule can test), access
control.

**Page**:
One document of the docs build, served at its own URL under the documentation
app.
_Avoid_: doc (it also means the documentation as a whole), file, article
(the `<article>` element is only the page's body).

**Front page**:
The page Sphinx builds from the project's root document, served at the
documentation app's own address.
_Avoid_: index (the Sphinx file name, not what a reader sees), home (the host
project's home page, where the sidebar's back link goes).

**Contents**:
The tree of every page, grouped the way the root document's toctrees group
them, drawn as the app sidebar's menu on every page of the documentation app.
_Avoid_: toctree (the Sphinx directive the contents is built from), sidebar (the
shell's region the contents is drawn in), table of contents (ambiguous with On
this page).

**Contents group**:
A named part of the contents, made from one captioned toctree on the root
document, drawn as a section header in the sidebar.
_Avoid_: section (that is a part of a page, headed by a heading).

**On this page**:
The headings of the current page, listed beside it on wide screens and in a
closed panel above its title on narrower ones. Only the current page's headings
appear here, never other pages.
_Avoid_: toc, table of contents, local contents.

**Reference entry**:
One documented object as Sphinx writes it into a page: a signature, a
description, optional field groups such as parameters and return values, and
optionally other entries nested inside it. The package styles every entry the
same way, whatever its language and however it was written.
_Avoid_: definition (Sphinx's word for the link on an entry, and for any
definition list), API doc, autodoc entry (an entry may be written by hand).

**Signature**:
The line of a reference entry that names the object and shows how it is called
or declared.
_Avoid_: header, prototype, title.

**Maths**:
Mathematical notation an author wrote into a page, either inside a sentence or
set out on its own line, optionally numbered. Sphinx marks it with the class
`math`, and the reader's browser typesets it after the page loads.
_Avoid_: equation (only notation on its own line is one), LaTeX
(the notation is one input, not the thing the package serves).

**Navigation file**:
`navigation.json`, which this package's Sphinx extension writes into the docs
build. It holds the whole contents and the front page's title, because
Sphinx's per-page data only opens the branch of the page being built.
_Avoid_: manifest, index.

**Search data**:
The record of which words each page holds, which Sphinx writes into the docs build
as `searchindex.json`, with the stopword list in `_static/language_data.js`. The
search reads it on every search, along with each result's page for its passage.
_Avoid_: index (Sphinx's general index, `genindex`, is a different thing), search
index, database.

**Results page**:
The page at `search/` under a documentation app that shows a search and the pages
it found, inside the app shell. Its address carries the words, so the same address
shows the same search again.
_Avoid_: search page (Sphinx's own search page is the one this replaces), search
results view.

**Live example**:
A page of the host project shown running in a frame inside a page, beside the
code that makes it. It is the host project's own page at its own address and not
a copy, so it answers as the host project does, to the reader's own session. It
has that address and one or more example sources.
_Avoid_: demo, embed, preview (a preview is a copy, and a live example is the
page itself), playground (the reader cannot change the source).

**Example source**:
The code shown beside a live example: a file, or part of one, as it was when the
docs build was made. Each has a name the reader sees and a language. It is a copy
and a rebuild refreshes it.
_Avoid_: snippet, listing, code sample.

**Page extract**:
The content of one page of a documentation app, taken for use outside it, such as
in a view's page info dialog. It holds the page's body without its title, drawn in
the documentation app's styles with every link and image leading into the
documentation app, the page's title as plain text and the page's address in the
documentation app. It is read from the docs build each time it is asked for.
_Avoid_: snippet, excerpt, embed, fragment.

**Preview tags**:
The tags in the head of every served page that a shared link's preview is drawn
from: a canonical link and Open Graph and card tags holding the page's absolute
address, the site's name, its type, its title and description, its image and the
size of its card. They are computed from the request and the page, and any tag the page's author wrote into its metadata
takes the place of the one of the same name. The results page carries none.
_Avoid_: meta tags (those are the author's own), social tags, SEO tags.

**Sitemap**:
The list of a documentation app's pages that search engines read, in Django's
sitemap form: one address and last modification per page. It holds the front
page and every page in the contents, each once, and is read from the docs build
each time it is asked for. It lists nothing to a reader the app turns away.
_Avoid_: page index, site map page, general index (that is Sphinx's own list of
names).

## Terms deliberately not used

**Theme**, for anything this package ships. The host project's django-mvp theme
styles every page, and this package ships no Sphinx theme. Calling its
stylesheet a theme invites someone to port a Sphinx theme's look into it.

**Version**, for a docs build. The package serves one current build per
documentation app and has no notion of versions. Using the word invites
version pickers and versioned URLs, which are out of scope.

**Hosting**. The package serves the host project's own documentation alongside
the application. "Hosting" suggests uploads, several projects, and a docs
platform, which is a different kind of product.
