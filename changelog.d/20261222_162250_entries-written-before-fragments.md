### Added

- The app names a Tailwind source file, `mvp_sphinx/tailwind/index.css`, on
  `MvpSphinxConfig.tailwind_css`. A project built with django-mvp's `mvp_tailwind`
  now gets every class the package writes from its own build, with nothing to
  configure. A project with a Tailwind build of its own can import the file
  instead (see Install in the README).
