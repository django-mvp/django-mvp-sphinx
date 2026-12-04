// Component documentation pages: the picker, the canvas toolbar and the bottom panel.
//
// The picker is django-mvp-forms' Tom Select widget. That widget's script starts
// the control and announces it with mvp-forms:tomselect; this script then hands
// the control a source to search as the reader types, so the page never holds
// the whole catalogue. Choosing a component opens its page.
(function () {
  "use strict";

  const script = document.currentScript;
  const SEARCH_URL = script.dataset.searchUrl;
  const PAGE_URL = script.dataset.pageUrl;
  const STORE = "mvp-sphinx-components:";

  function remembered(key, fallback) {
    try {
      const value = localStorage.getItem(STORE + key);
      return value === null ? fallback : JSON.parse(value);
    } catch (error) {
      return fallback;
    }
  }

  function remember(key, value) {
    try {
      localStorage.setItem(STORE + key, JSON.stringify(value));
    } catch (error) {
      /* private mode: forget quietly */
    }
  }

  // ---- The picker ---------------------------------------------------------

  document.addEventListener("mvp-forms:tomselect", function (event) {
    const select = event.target;
    if (!select.hasAttribute("data-component-picker")) return;
    const control = event.detail.tomselect;
    const current = select.value;
    let loaded = false;
    // Results come a page at a time: scrolling to the foot of the list asks for
    // the next page of the same search.
    const pages = {};
    let fetching = false;

    function fetchPage(query, page) {
      return fetch(SEARCH_URL + "?q=" + encodeURIComponent(query) + "&page=" + page, {
        headers: { Accept: "application/json" },
      })
        .then(function (response) {
          return response.json();
        })
        .then(function (data) {
          data.options.forEach(function (option) {
            if (!control.optgroups[option.optgroup]) {
              control.addOptionGroup(option.optgroup, { value: option.optgroup, label: option.optgroup });
            }
          });
          pages[query] = { page: page, more: data.more };
          return data.options;
        });
    }

    Object.assign(control.settings, {
      searchField: ["text", "summary"],
      optgroupField: "optgroup",
      lockOptgroupOrder: true,
      maxOptions: null,
      shouldLoad: function () {
        return true;
      },
      load: function (query, callback) {
        fetchPage(query, 1)
          .then(function (options) {
            loaded = true;
            callback(options);
          })
          .catch(function () {
            callback();
          });
      },
    });
    control.settings.render = Object.assign({}, control.settings.render, {
      option: function (data, escape) {
        const summary = data.summary
          ? '<div class="cdoc-option-summary">' + escape(data.summary) + "</div>"
          : "";
        return (
          '<div class="cdoc-option"><div class="cdoc-option-name">&lt;c-' +
          escape(data.text) +
          "&gt;</div>" +
          summary +
          "</div>"
        );
      },
      item: function (data, escape) {
        return '<div class="cdoc-option-name">&lt;c-' + escape(data.text) + "&gt;</div>";
      },
      optgroup_header: function (data, escape) {
        return '<div class="optgroup-header cdoc-optgroup">' + escape(data.label) + "</div>";
      },
      no_results: function (data, escape) {
        return '<div class="no-results">No component matches ' + escape(data.input) + "</div>";
      },
      loading: function () {
        return '<div class="cdoc-option-loading">Searching…</div>';
      },
    });
    // The item drawn at start-up used the default template: draw it again.
    if (current) {
      control.updateOption(current, { value: current, text: current });
    }
    control.dropdown_content.addEventListener("scroll", function () {
      const list = control.dropdown_content;
      if (fetching || list.scrollTop + list.clientHeight < list.scrollHeight - 48) return;
      const query = control.inputValue();
      const state = pages[query];
      if (!state || !state.more) return;
      fetching = true;
      fetchPage(query, state.page + 1)
        .then(function (options) {
          const top = list.scrollTop;
          options.forEach(function (option) {
            control.addOption(option);
          });
          control.refreshOptions(false);
          list.scrollTop = top;
        })
        .finally(function () {
          fetching = false;
        });
    });
    control.on("focus", function () {
      if (!loaded) control.load("");
    });
    control.on("change", function (value) {
      if (value && value !== current) {
        window.location.href = PAGE_URL.replace("__name__", encodeURIComponent(value));
      }
    });
  });

  // ---- After each render --------------------------------------------------

  document.addEventListener("htmx:afterSettle", function (event) {
    if (!event.target || event.target.id !== "component-canvas") return;
    const reset = document.querySelector("[data-cdoc-reset]");
    if (reset) reset.hidden = !window.location.search;
  });

  // ---- Alpine pieces ------------------------------------------------------

  document.addEventListener("alpine:init", function () {
    const Alpine = window.Alpine;

    Alpine.data("cdocStage", function () {
      return {
        align: remembered("align", "centre"),
        surface: remembered("surface", "grid"),
        status: "",
        init: function () {
          const stage = this;
          document.body.addEventListener("component-rendered", function (event) {
            const status = event.detail && event.detail.status;
            stage.status =
              status === "error"
                ? "Failed to render"
                : status === "empty"
                  ? "Drew nothing"
                  : "Updated " + new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
          });
        },
        set: function (key, value) {
          this[key] = value;
          remember(key, value);
        },
      };
    });

    Alpine.data("cdocPanel", function () {
      return {
        open: remembered("panel-open", false),
        tab: remembered("panel-tab", "code"),
        height: remembered("panel-height", 0),
        copied: false,
        show: function (tab) {
          if (this.open && this.tab === tab) {
            this.close();
            return;
          }
          this.tab = tab;
          this.open = true;
          remember("panel-tab", tab);
          remember("panel-open", true);
        },
        toggle: function () {
          this.open = !this.open;
          remember("panel-open", this.open);
        },
        close: function () {
          this.open = false;
          remember("panel-open", false);
        },
        copy: function () {
          const pane = this.$el.closest(".cdoc-panel").querySelector("#panel-" + this.tab + " [data-copy]");
          if (!pane) return;
          const text = pane.dataset.copyText || pane.innerText;
          const panel = this;
          navigator.clipboard.writeText(text.trim()).then(function () {
            panel.copied = true;
            setTimeout(function () {
              panel.copied = false;
            }, 1500);
          });
        },
        resetSlot: function (id) {
          const field = document.getElementById(id);
          field.value = field.dataset.default;
          field.dispatchEvent(new Event("input", { bubbles: true }));
        },
        limits: function () {
          return { min: 120, max: Math.round(window.innerHeight * 0.8) };
        },
        setHeight: function (value) {
          const range = this.limits();
          this.height = Math.max(range.min, Math.min(range.max, Math.round(value)));
          remember("panel-height", this.height);
        },
        nudge: function (by) {
          const now = this.height || this.$root.getBoundingClientRect().height;
          this.setHeight(now + by);
        },
        startDrag: function (event) {
          if (event.button !== 0) return;
          event.preventDefault();
          const panel = this;
          const root = this.$root;
          const bottom = root.getBoundingClientRect().bottom;
          root.classList.add("is-dragging");
          function move(e) {
            panel.setHeight(bottom - e.clientY);
          }
          function stop() {
            root.classList.remove("is-dragging");
            window.removeEventListener("pointermove", move);
            window.removeEventListener("pointerup", stop);
          }
          window.addEventListener("pointermove", move);
          window.addEventListener("pointerup", stop);
        },
      };
    });
  });
})();
