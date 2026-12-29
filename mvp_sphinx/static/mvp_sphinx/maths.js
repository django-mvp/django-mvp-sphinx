// Typeset only what Sphinx marked as maths, and leave the rest of the page alone:
// nothing outside those elements is scanned, the host project's shell included.
// The theme puts an equation's notation in a `math` element inside the equation's
// own, and one that holds another is skipped so the notation is set once.
window.MathJax = {
  startup: {
    elements: [".math:not(:has(.math))"],
  },
  options: {
    ignoreHtmlClass: "daisy-sphinx-content",
    processHtmlClass: "math",
  },
  // An unknown command shows in the theme's error colour, not MathJax's red. The
  // colour is mixed toward the text colour: the error colour alone reads below
  // 4.5:1 on the light theme's page.
  tex: {
    noundefined: {
      color: "color-mix(in oklab, var(--color-error) 60%, var(--color-base-content))",
    },
  },
};
