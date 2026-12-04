# Prototype: component documentation pages

This branch (`prototype-component-docs`) is a working prototype. It is never merged. It is the
reference for building the feature properly: its screens are the agreed design, and the notes below
say what was built, what it is made of, and what was faked.

## The idea

A page for each Cotton component the project can render. The component is drawn live in the
project's own theme and shell, and a form built from the component's annotations changes it.

- A regular django-mvp page, never a separate gallery design and never an iframe.
- The props form sits in a sidebar.
- A panel that folds out at the foot of the page shows the Cotton tag, the HTML it built, and
  fields for the slot content.
- The main area is an empty `div` filled by htmx. A view returns only the component, rendered with
  the form's values.
- A picker in the page heading changes the component. It is a Tom Select control that asks the
  server as you type, so the page never loads the whole catalogue.

## Principles, with sources

- **Controls come from the component's own description.** Storybook infers a control for each
  argument from its type, and a select for a fixed list of options
  ([Storybook, Controls](https://storybook.js.org/docs/essentials/controls)). Here every `@prop`
  annotation becomes one form field: `select` → a select, `boolean` → a switch, `number` → a number
  field, text → a text field.
- **The values live in the address.** Storybook writes the chosen arguments into the URL so a
  state can be shared ([Storybook, Args](https://storybook.js.org/docs/writing-stories/args)).
  Each render here replaces the address with only the values that differ from the defaults.
- **Show the source beside the output.** Lookbook gives each preview a Source tab and an Output
  tab, and parameters that change the preview
  ([Lookbook, Previews and parameters](https://lookbook.build/guide/previews/params)).
- **Draw the component in the real page.** Tools that use an iframe draw the component outside the
  application's shell, styles and scripts. Rendering into the page means the theme, the theme
  switcher and the shell's scripts apply exactly as they do everywhere else.
- **Return HTML, swap HTML.** The render view returns a fragment and htmx swaps it in
  ([htmx, hx-get](https://htmx.org/attributes/hx-get/), [HX-Replace-Url](https://htmx.org/reference/#response_headers)).

## The features

There is one new feature here: a developer can browse the project's Cotton components and try each
one with its props and slots, in the project's own theme.

| Screen | Address on the prototype | Seeded state | Widths |
|---|---|---|---|
| Start page with the picker | `/components/` | none needed | 390, 1440 |
| One package's components | `/components/?package=daisy-cotton` | none needed | 390, 1440 |
| A missing name, with suggestions | `/components/bagde/` | none needed | 390, 1440 |
| A component page | `/components/badge/` | none needed | 390, 1440 |
| A component page with values | `/components/badge/?text=Beta&variant=primary` | none needed | 390, 1440 |
| A component with a figure and named slots | `/components/card/` | none needed | 390, 1440 |

Pieces of the feature, in the order a rebuild would add them:

1. **Catalogue and search** (`catalog.py`, `ComponentSearchView`): daisy-cotton's
   `ComponentCatalog`, readable package names, and a ranked search (exact name, then name prefix,
   then name, then description) returning Tom Select options with a package group.
2. **The tag writer and renderer** (`tags.py`): writes the Cotton tag for the chosen values,
   escapes every value, filters extra attributes through an allow-list, compiles and renders it.
3. **The props form** (`forms.py`): one field per visible `@prop`, plus slot fields and an extra
   attributes field that belong to the same form.
4. **The page, the canvas and the panel** (`views.py`, the templates, `components.js`,
   `components.css`).
5. **The start page** (`index.html`, `ComponentIndexView`).
6. **The link in the sidebar menu** (`demo/menus.py`).

Work that gives nobody a new way to do something, to do separately:

- Lock file update to daisy-cotton 0.3.1 and django-mvp-forms 0.11.3 (already open as its own pull
  request).

## The shared pieces

- **Booleans that can be switched off.** `BooleanPropInput` (`forms.py`) writes a hidden empty
  input before the checkbox, so a cleared box still sends a value and a prop that defaults to on
  can be turned off. This belongs in django-mvp-forms if another form needs it.
- **Remote search for the Tom Select widget.** `components.js` (the `mvp-forms:tomselect`
  listener) adds a `load` function, option groups and custom renderers to the control after
  django-mvp-forms starts it. django-mvp-forms' `TomSelect` widget has no setting for a remote
  source. The rebuild should add one there (a search URL setting on the widget) rather than patch
  the control from outside.
- **Remembered view settings.** `remembered()` and `remember()` in `components.js` keep the
  stage's alignment and background, and the panel's tab, height and open state, in
  `localStorage`. These are display preferences, not user data.
- **Highlighted code.** `highlight()` in `tags.py` uses Pygments, with colours taken from the
  theme's colour variables in `components.css` ("Code"). If django-mvp or sphinx-daisyui already
  ships a code block style, use that.
- Checked against the existing components (`cotton_components`): the page uses `c-mvp.page`,
  the shell's right sidebar, `c-layout.toggle`, `c-button`, `c-tabs`,
  `c-tabs.tab`, `c-table`, `c-list` and `c-alert`. The props form is rendered with crispy-forms,
  laid out as django-mvp's list filter panel lays out its fields. Nothing in the list covers a resizable bottom panel, a canvas
  with background choices, or a component picker, so those are new.

## Duplication to remove

- The code view renders the component a second time to build the HTML tab. The render view could
  return the tag and the HTML together (for example as an out-of-band swap) so each change renders
  once.
- `canonical_params()` in `views.py` and `build_tag()` in `tags.py` both decide whether a value
  differs from its default. One function should decide that.

## The look

Every file below carries what the prototype settled. Port them, cleaned to the repo's standards;
don't redraw them.

| File | What it carries |
|---|---|
| `mvp_sphinx/components/templates/mvp_sphinx/components/page.html` | The page: heading with picker, stage toolbar, canvas, props in the shell's right sidebar |
| `mvp_sphinx/components/templates/mvp_sphinx/components/panel.html` | The bottom panel: tabs, resize handle, copy and fold buttons, slot fields |
| `mvp_sphinx/components/templates/mvp_sphinx/components/code.html` | The Code and HTML panes |
| `mvp_sphinx/components/templates/mvp_sphinx/components/reference.html` | The Reference pane: props, slots and facts |
| `mvp_sphinx/components/templates/mvp_sphinx/components/index.html` | The start page |
| `mvp_sphinx/components/templates/mvp_sphinx/components/picker.html` | The picker |
| `mvp_sphinx/components/templates/mvp_sphinx/components/render_error.html` | The message when a component fails to render |
| `mvp_sphinx/components/templates/mvp_sphinx/components/uses.html` | The "Used in" list |
| `mvp_sphinx/components/templates/mvp_sphinx/components/base.html` | Loads the picker's media, the stylesheet and the script |
| `mvp_sphinx/components/static/mvp_sphinx/components/components.css` | All of the page's own styles |
| `mvp_sphinx/components/static/mvp_sphinx/components/components.js` | Picker search, stage and panel behaviour |
| `mvp_sphinx/components/static/mvp_sphinx/components/placeholder.svg` | Stands in for example image files named in slot annotations |

Layout rules that the screens rely on:

- The page fills the window (`c-mvp.page fill`). On a desktop the panel opens at 40% of the
  window and can be dragged between 120 px and 80% of the window. Below 64rem it opens at 55%.
- On a phone the open panel and the stage share the height under the heading equally, and the
  props open from the right as a drawer through the toolbar's Props button.
- On a phone the reference tables become labelled blocks, so the panel never scrolls sideways.

## The data model

None. The feature stores nothing on the server. View preferences live in the browser.

## Decisions

Decided while building, without a ruling yet:

- The tag is written and rendered as a template rather than through django-cotton's
  `render_component`, because that helper takes attributes only and cannot fill a slot.
- daisy-cotton's catalogue and annotation parser are used. django-cotton-gallery is not installed
  in this project and is not added.
- Each render replaces the address with the values that differ from the defaults, so any state
  can be bookmarked or shared and Reset is a plain link.
- The `/` key stays with the site search, which already uses it. The picker has no shortcut.
- The pages are open while `DEBUG` is on and staff only otherwise (see "Faked or skipped").
- Renders are queued, never aborted, so the last values typed always win and no request is
  cancelled half way.

Sam's decisions:

- 2026-12-04: The picker takes the title's place in the page heading. The tag it shows is the
  title, so the heading itself is kept for screen readers only.
- 2026-12-04: The description is shown in full, across the page's width, never cut short.
- 2026-12-04: One loading indicator while a component renders. The page needs no rule of its
  own for this: queuing the renders fixed it.
- 2026-12-04: The picker scrolls on through every component: results come 30 at a time and the
  next page loads at the foot of the list.
- 2026-12-04: A typed value waits 450 ms after the last key before it renders (700 ms was too
  long, 300 ms too short). Selects and switches render straight away.
- 2026-12-04: The props are in the shell's right sidebar, with no markup or class names of the
  page's own. The Props button in the canvas toolbar opens and closes it at every width. The
  app header has no button for it.
- 2026-12-04: The header shows each action once.

## Faked or skipped

- **The page's own class names.** `components.css` invents `cdoc-*` classes for the head, stage,
  canvas, panel, code, slots and reference. The rebuild draws each from daisyUI components and
  Tailwind or django-mvp utilities (arbitrary values and variants where needed, Alpine for state)
  and adds no class names of its own without the maintainer's agreement. The screens stay the
  target; only how they are styled changes.
- **Slot content is compiled as a template.** Anyone who can open the pages can run template code
  through a slot, which is why the pages are limited to `DEBUG` or staff. The rebuild has to
  decide who may use the pages, and keep the restriction.
- **The header's right-sidebar button is hidden by a stylesheet rule** (`components.css`).
  django-mvp's header always draws one for a page with a right sidebar. The rebuild needs a way
  for a page to leave it out. The right sidebar's label, width and breakpoint are also set
  site-wide in `demo/settings.py`, for want of a per-page setting.
- **Remote search is patched onto django-mvp-forms' Tom Select control from outside** (see
  "The shared pieces").
- **The code view renders the component a second time** (see "Duplication to remove").
- **The catalogue is cached for five seconds in a module-level dictionary.** The rebuild should
  use Django's cache or daisy-cotton's own caching, if it has any.
- **Example image files named in slot annotations** (`cover.jpg` and the like) are swapped for a
  placeholder by a regular expression. daisy-cotton's annotations could carry a real example
  image instead.
- **Pygments and BeautifulSoup** come in through Sphinx, not as declared dependencies.
- **No tests, no documentation pages, no changelog entry.**
- **Accessibility not reviewed:** the resize handle has keyboard nudging, but the panel tabs, the
  picker's option groups and the live status line have not been checked with a screen reader.

## What it replaces

Nothing in this repository. django-cotton-gallery is not used here, so nothing is removed.
