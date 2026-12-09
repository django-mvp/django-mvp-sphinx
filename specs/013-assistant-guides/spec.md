# Feature Specification: Let a project's AI assistant search and read its guides

**Feature Branch**: `013-assistant-guides`

**Created**: 2026-12-09

**Status**: Draft

**Serves**: G5, G6 · **Roadmap**: — · **Issue**: [#190](https://github.com/django-mvp/django-mvp-sphinx/issues/190)

**Input**: "A project that runs its own MCP server with django-mcpz should be able to give an AI
assistant its user guides, so that the assistant answers from the project's documentation rather
than guessing."

## Overview

A project that serves its user guides through a documentation app may also run an MCP server with
[django-mcpz](https://pypi.org/project/django-mcpz/), so that an AI assistant can work with the site
for its users. Today the assistant cannot read the guides. It answers questions about the site from
what it guesses, even though the project has already written the answers down.

This feature lets a developer give an assistant a documentation app's guide. When they create the
documentation app, they pass it their MCP server. The app then adds two tools to that server: one
that searches the guide and one that reads a page of it. A developer chooses this for each
documentation app, so a project serving a user guide and a staff handbook can give the assistant
one, both or neither.

The tools are named after the documentation app's namespace. The app with the default namespace
adds `search_guides` and `read_guide`, and an app with the namespace `handbook` adds
`search_handbook_guides` and `read_handbook_guide`. Each tool's description comes from the
documentation app's description, so an assistant can tell which guide holds what.

A page is read as clean Markdown, with no MyST, reStructuredText or template markup in it. It is
converted from the page the docs build already holds, at the moment it is asked for, so Sphinx is
never needed to serve it, and a rebuild shows without a restart. A link to another page of the same
guide becomes that page's path, which the read tool accepts. The read tool also accepts the page's
address on the site, so an assistant can follow a link a user pastes.

The tools follow the documentation app's reader rule and its language, exactly as its pages do. An
assistant reading for a person sees what that person may read, in their language.

django-mcpz stays optional. A project that never passes an MCP server to a documentation app never
loads any of this, and nothing new is installed with the package.

This feature builds on the search from
[#7](https://github.com/django-mvp/django-mvp-sphinx/issues/7) and the reader rule from
[#9](https://github.com/django-mvp/django-mvp-sphinx/issues/9). It depends on mounted apps having a
description, from
[django-mvp/django-mvp#842](https://github.com/django-mvp/django-mvp/issues/842). It leaves out:

- MCP resources and prompts: the guides reach an assistant through tools only
- running live examples or rendering maths for an assistant: a live example arrives as its code, and
  maths as its source

## Clarifications

### Session 2026-12-09

- Q: Where does a developer say which MCP server gets a guide's tools? → A: On the documentation app,
  by passing the server when the app is created. django-mcpz has no server of its own: each project
  creates its server and may create several, so a setting that only switches the tools on could not
  say where they go. Integrated into FR-001 and User Story 1.
- Q: What does a developer who passes a server without django-mcpz installed get? → A: Nothing the
  package adds. They cannot have created a server without django-mcpz, and the documentation says
  the integration needs it. The package adds no check of its own. Integrated into FR-002 and
  recorded under Assumptions.
- Q: Which language is a page read in? → A: The one Django has chosen for the assistant's request,
  with the same fallbacks as a page, because Article XII settles the language a documentation app
  serves. The tools take no language of their own. Integrated into FR-011.
- Q: Who may use the tools? → A: Whoever the documentation app's reader rule admits for the
  assistant's request. django-mcpz authenticates the request and sets its user, so the rule is asked
  exactly as it is for a page. A reader it excludes gets an error that says the guide is not
  available to them, never the page. Integrated into FR-010 and User Story 2.
- Q: What does reading a guide with no page given return? → A: The guide's table of contents, as a
  Markdown list of page titles and paths, so an assistant can see the guide's shape before choosing a
  page. Integrated into FR-007.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - A developer gives their project's assistant its guides (Priority: P1)

A developer's project serves a user guide through a documentation app and runs an MCP server with
django-mcpz. They pass their server to the documentation app where they create it. The server now
lists a search tool and a read tool for the guide, described in the guide's own words. When they
also mount a staff handbook under the namespace `handbook` and pass it the same server, the server
lists a second pair named after the handbook. A guide they create without the server stays out of
the assistant's reach.

**Why this priority**: This is the feature. Without it nothing reaches an assistant.

**Independent Test**: Mount two documentation apps on a test project, one with the default namespace
and one under `handbook`, give both the same django-mcpz server, and list the server's tools.

**Acceptance Scenarios**:

1. **Given** a documentation app created with an MCP server, **When** the server's tools are listed,
   **Then** they include a search tool and a read tool for that guide.
2. **Given** a documentation app with the default namespace, **When** it adds its tools, **Then**
   they are named `search_guides` and `read_guide`.
3. **Given** a documentation app with the namespace `handbook`, **When** it adds its tools, **Then**
   they are named `search_handbook_guides` and `read_handbook_guide`.
4. **Given** a namespace holding a hyphen or a full stop, **When** its tools are named, **Then** each
   becomes an underscore.
5. **Given** a documentation app with a description, **When** its tools are listed, **Then** each
   tool's description holds the app's description, and holds its name when it has no description.
6. **Given** two documentation apps given the same server, **When** its tools are listed, **Then**
   each guide has its own pair and neither replaces the other.
7. **Given** a documentation app created without an MCP server, **When** the project's servers list
   their tools, **Then** none belongs to that guide.
8. **Given** a project with django-mcpz not installed, **When** it creates documentation apps without
   a server, **Then** they serve their pages as before and nothing from django-mcpz is imported.
9. **Given** two documentation apps with the same namespace given the same server, **When** the
   project starts, **Then** it fails with django-mcpz's error that the tool name is taken.

---

### User Story 2 - A user's assistant answers from the guide (Priority: P1)

A user asks their AI assistant, connected to the project's MCP server, how to do something on the
site. The assistant searches the guide, gets back the pages that match with a short passage from
each, and reads the best one. The page arrives as clean Markdown: headings, lists, tables, code,
admonitions and links, with no directive or template syntax. The assistant follows a link in it to
another page of the guide, and reads a page from an address the user pasted. It never sees a guide
the user may not read.

**Why this priority**: A tool that is listed but returns markup or the wrong page gives the assistant
nothing to answer from. This story is what makes the first one worth having.

**Independent Test**: Build the demo's guide, including its page of every element, give it to a
django-mcpz server, and call both tools through the server as an authenticated user.

**Acceptance Scenarios**:

1. **Given** a guide holding a word, **When** the assistant searches it for that word, **Then** it
   gets each matching page's title, its path, and a passage from the page.
2. **Given** a search that matches nothing, **When** the assistant runs it, **Then** it gets an
   empty result, not an error.
3. **Given** a page's path, **When** the assistant reads it, **Then** it gets the page's title and
   its body as Markdown.
4. **Given** the page of every element, **When** it is read, **Then** its headings, paragraphs,
   lists, tables, code blocks, admonitions, images and links each appear as their Markdown
   equivalent, and no HTML tag, MyST directive, reStructuredText role or template syntax remains.
5. **Given** a page linking to another page of the same guide, **When** it is read, **Then** the link
   is that page's path, and reading that path returns that page.
6. **Given** a page linking to another guide or to another site, **When** it is read, **Then** the
   link is the full address of the page it leads to.
7. **Given** the address of a page on the site, with or without the host and with or without an
   anchor, **When** the assistant reads it, **Then** it gets that page.
8. **Given** a path or address that names no page of the guide, **When** the assistant reads it,
   **Then** it gets an error saying no such page exists, and when the address belongs to another
   guide given the same server, the error names that guide's read tool.
9. **Given** a read with no page, **When** the assistant makes it, **Then** it gets the guide's
   table of contents with each page's title and path.
10. **Given** a page with a live example, **When** it is read, **Then** the example's source code is
    there as a code block.
11. **Given** a guide whose reader rule excludes the user the request belongs to, **When** the
    assistant searches or reads it, **Then** it gets an error saying the guide is not available,
    and no page content.
12. **Given** a guide built in several languages, **When** a request arrives in one of them, **Then**
    search and read answer from that language's build, with the same fallbacks as a page.
13. **Given** a page that changes in a rebuild, **When** it is read after the rebuild, **Then** the
    new content is returned without the site restarting.
14. **Given** a missing docs build, **When** either tool is called, **Then** it returns an error
    saying the guide is not built, and the server keeps answering other tools.

### Edge Cases

- A search result that points at a section of a page: its path carries the section's anchor, and
  reading it returns the whole page.
- An image in a page: it appears with its alternative text and its full address on the site.
- A page path given with or without a trailing slash: both read the same page.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: A documentation app MUST accept an MCP server when it is created, and add its search
  and read tools to that server.
- **FR-002**: The package MUST NOT import django-mcpz anywhere except in the integration module that
  adds the tools, and MUST load that module only for a documentation app given a server.
- **FR-003**: A documentation app's tools MUST be named `search_guides` and `read_guide` for the
  default namespace, and `search_<namespace>_guides` and `read_<namespace>_guide` otherwise, with
  every hyphen and full stop in the namespace turned into an underscore.
- **FR-004**: Each tool's description MUST hold the documentation app's description, or its name
  when it has none.
- **FR-005**: The search tool MUST return, for each matching page, its title, its path within the
  guide and a passage from the page, using the guide's existing search.
- **FR-006**: The read tool MUST return a page's title and body as Markdown, converted from the page
  held in the docs build at the time it is asked for, holding no HTML tag, directive, role or
  template syntax.
- **FR-007**: The read tool, given no page, MUST return the guide's table of contents with each
  page's title and path.
- **FR-008**: The read tool MUST accept a page's path within the guide and the page's address on the
  site, with or without host, anchor or trailing slash.
- **FR-009**: Links in a returned page MUST be page paths when they lead within the same guide, and
  full addresses otherwise.
- **FR-010**: Both tools MUST apply the documentation app's reader rule to the request, and return an
  error with no page content when it refuses.
- **FR-011**: Both tools MUST answer from the build for the request's language, with the fallbacks a
  page uses.
- **FR-012**: Both tools MUST be read-only, and MUST report a missing build or page as a tool error
  rather than failing the request.
- **FR-013**: Sphinx MUST NOT be imported to answer a tool call.
- **FR-014**: The documentation MUST describe how a developer gives a guide to their MCP server, the
  tool names it produces, and that django-mcpz must be installed for it.

### Key Entities

- **Guide tools**: The search tool and the read tool a documentation app adds to an MCP server, named
  from its namespace and described by its description.
- **Page path**: A page's address within its documentation app, below the app's prefix, as the read
  tool accepts it and as links in a returned page carry it.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A developer gives a guide to their MCP server by adding one argument where they create
  the documentation app.
- **SC-002**: Every page of the demo's guides, read through the tool, contains no HTML tag, MyST
  directive, reStructuredText role or template syntax.
- **SC-003**: Every link to a page of the same guide in a page read through the tool can be passed
  back to the read tool and returns that page.
- **SC-004**: A project without django-mcpz installed runs its full test suite with this feature
  present and no import of django-mcpz.
- **SC-005**: No tool call returns page content to a request the guide's reader rule refuses.

## Assumptions

- The project runs a django-mcpz server whose authentication sets the request's user, as both of
  django-mcpz's own authentication options do.
- Mounted apps carry a description once
  [django-mvp/django-mvp#842](https://github.com/django-mvp/django-mvp/issues/842) is released, and
  this feature requires that release.
- A developer who passes a server without django-mcpz installed meets the import error, and the
  documentation is how they learn it is needed. The package adds no check.
- Maths arrives as the source Sphinx wrote into the page, and a live example as its code.
