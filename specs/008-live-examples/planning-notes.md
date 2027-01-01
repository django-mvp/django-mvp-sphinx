# FS-008 planning notes

Built from:

- https://github.com/django-mvp/django-mvp-sphinx/blob/fe4971310a6b8da328bf0dff7ffea8d41477ac26/specs/008-live-examples/planning-notes.md (the whole file: its opening and the three notes, on the host base template, the frame setting and the frame height)

The maintainer's words are kept exactly as he wrote them. Each section opens with the old specification it came from: 008, live examples, written for issue #12. The research for the build answers each note under its own name in [research.md](research.md).

## Constraints set on the prototype

From 008.

Constraints the maintainer set when he reviewed the prototype on 2026-10-02. The research for the
build answers each one by name.

## Host base template

From 008.

"I don't really understand what you mean by 'the host's base.html extend a new package template'.
Why? MVP project's are supposed to extend mvp/base.html."

A host project's `base.html` keeps extending `mvp/base.html`. The build must not ask a host to
extend a template of this package. The prototype's `mvp_sphinx/base.html` is therefore not the
answer, and research has to find another means of showing a page of the site without the
application shell around it. If the right home for that is django-mvp itself, research says so and
stops for a decision. It is not to be worked around in this package.

## Frame setting

From 008.

"X_FRAME settings is fine as long as we document it."

`X_FRAME_OPTIONS = "SAMEORIGIN"` is accepted as a setup step for a host project that uses live
examples. The README has to document it.

## Frame height

From 008.

"We can talk about frame height later if we need to."

The frame keeps one fixed height for now, and a taller example scrolls inside it. Growing to fit
the example is not part of this build.
