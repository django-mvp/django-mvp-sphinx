"""Pages and fragments of the component documentation.

Five views:

- ``ComponentIndexView``: the start page, a picker and the packages to browse.
- ``ComponentPageView``: one component, with its props form in the right
  sidebar, an empty canvas htmx fills, and the bottom panel.
- ``ComponentRenderView``: the component itself and nothing else, drawn with the
  values in the query string. The canvas is filled from it, and only from it.
- ``ComponentCodeView``: the Cotton tag and the HTML for the same values, for
  the bottom panel's Code and HTML tabs.
- ``ComponentSearchView``: picker options as JSON, as the reader types.
"""

from __future__ import annotations

import json
from urllib.parse import urlencode

from daisy_cotton.annotations import TRUTHY_TOKENS, ParsedComponent
from django.conf import settings
from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpResponse, JsonResponse
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils.html import format_html
from django.views import View
from mvp.views import MVPTemplateView

from mvp_sphinx.components import catalog
from mvp_sphinx.components.forms import (
    FORM_ID,
    PickerForm,
    extra_attrs_value,
    props_form,
    slot_values,
)
from mvp_sphinx.components.tags import (
    DEFAULT_SLOT,
    EXTRA_ATTRS,
    NAMED_SLOT,
    RenderFailed,
    build_tag,
    highlight,
    pretty_html,
    pretty_tag,
    render_tag,
    slot_default,
)

RENDERED_EVENT = "component-rendered"


class ComponentAccess:
    """Open while DEBUG is on, and to staff otherwise.

    Slot content is compiled as a template so a slot can hold other
    components, which makes these pages a way to run template code. A visitor
    who is not staff is sent to sign in, or refused once signed in.
    """

    def dispatch(self, request, *args, **kwargs):
        if not settings.DEBUG and not request.user.is_staff:
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            raise PermissionDenied
        return super().dispatch(request, *args, **kwargs)  # type: ignore[misc]


def find_component(name: str):
    try:
        return catalog.get(name)
    except catalog.ComponentNotFound as error:
        raise Http404(error.name) from error


def canonical_params(parsed: ParsedComponent, params) -> dict[str, str]:
    """The values that differ from the component's defaults, for a shareable address."""
    out: dict[str, str] = {}
    for prop in parsed.props:
        if prop.hidden:
            continue
        raw = params.get(prop.clean_name)
        if raw is None:
            continue
        if prop.type == "boolean":
            on = raw in TRUTHY_TOKENS
            if on != (prop.default is True):
                out[prop.clean_name] = "on" if on else "off"
        elif raw != (str(prop.default) if prop.has_default else ""):
            out[prop.clean_name] = raw
    for slot in parsed.slots:
        key = DEFAULT_SLOT if slot.name is None else f"{NAMED_SLOT}{slot.name}"
        raw = params.get(key)
        if raw is not None and raw.strip() != slot_default(slot).strip():
            out[key] = raw
    if params.get(EXTRA_ATTRS, "").strip():
        out[EXTRA_ATTRS] = params[EXTRA_ATTRS].strip()
    return out


def page_address(name: str, query: dict[str, str]) -> str:
    url = reverse("components:component", args=[name])
    return f"{url}?{urlencode(query)}" if query else url


class ComponentIndexView(ComponentAccess, MVPTemplateView):
    """The start page: find a component, or browse one package's components."""

    template_name = "mvp_sphinx/components/index.html"
    page_title = "Components"
    page_lead = (
        "Every Cotton component this project can render, drawn live in its own theme."
    )
    breadcrumbs = [{"text": "Components"}]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        package = self.request.GET.get("package", "")
        counts = catalog.package_counts()
        listed = []
        if package:
            listed = [
                {
                    "name": c.name,
                    "summary": c.summary,
                    "package": catalog.package_name(c.package),
                }
                for c in catalog.components()
                if catalog.package_name(c.package) == package
            ]
        context.update(
            picker_form=PickerForm(large=True),
            packages=counts,
            total=sum(n for _, n in counts),
            package=package,
            listed=listed,
            missing=self.request.GET.get("missing", ""),
            suggestions=[
                s for s in self.request.GET.get("closest", "").split(",") if s
            ],
        )
        return context


class ComponentPageView(ComponentAccess, MVPTemplateView):
    """One component: the props form, the canvas and the bottom panel."""

    template_name = "mvp_sphinx/components/page.html"

    def get(self, request, *args, **kwargs):
        try:
            self.component = catalog.get(kwargs["name"])
        except catalog.ComponentNotFound as error:
            query = {"missing": error.name, "closest": ",".join(error.suggestions)}
            response = HttpResponse(status=302)
            response["Location"] = f"{reverse('components:index')}?{urlencode(query)}"
            return response
        return super().get(request, *args, **kwargs)

    def get_page_title(self):
        return self.component.tag

    def get_page_eyebrow(self):
        return catalog.package_name(self.component.package)

    def get_page_lead(self):
        return " ".join(self.component.documentation.description.split())

    def get_breadcrumbs(self):
        return [
            {"text": "Components", "href": reverse("components:index")},
            {"text": self.component.name},
        ]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        component = self.component
        parsed = component.documentation
        params = self.request.GET
        form = props_form(parsed, params)
        visible_props = [p for p in parsed.props if not p.hidden]
        context.update(
            component=component,
            parsed=parsed,
            package=catalog.package_name(component.package),
            overrides=[catalog.package_name(p) for p in component.overrides],
            picker_form=PickerForm(current=component.name),
            props_form=form,
            form_id=FORM_ID,
            visible_props=visible_props,
            hidden_count=len(parsed.props) - len(visible_props),
            slots=slot_values(parsed, params),
            extra_attrs=extra_attrs_value(params),
            render_url=reverse("components:render", args=[component.name]),
            code_url=reverse("components:code", args=[component.name]),
            uses_url=reverse("components:uses", args=[component.name]),
            reset_url=reverse("components:component", args=[component.name]),
            source_html=highlight(component.source),
            source_path=_short_path(component.path),
            changed=bool(canonical_params(parsed, params)),
        )
        return context


def _short_path(path) -> str:
    text = str(path)
    marker = "site-packages/"
    if marker in text:
        return text.split(marker, 1)[1]
    base = str(settings.BASE_DIR) + "/" if hasattr(settings, "BASE_DIR") else ""
    return text.removeprefix(base)


class ComponentRenderView(ComponentAccess, View):
    """The component, drawn with the values in the query string, and nothing else.

    The response also tells htmx to replace the page's address with one that
    holds the values that differ from the defaults, so the page can be shared or
    reloaded as it stands, and announces the render so the Code and HTML tabs
    refresh.
    """

    def get(self, request, name: str):
        component = find_component(name)
        parsed = component.documentation
        tag = build_tag(component.name, parsed, request.GET)
        try:
            body = render_tag(request, tag).strip()
            status = "ok" if body else "empty"
        except RenderFailed as error:
            body = render_to_string(
                "mvp_sphinx/components/render_error.html",
                {"message": str(error), "tag": tag},
                request=request,
            )
            status = "error"
        response = HttpResponse(body)
        response["HX-Replace-Url"] = page_address(
            component.name, canonical_params(parsed, request.GET)
        )
        response["HX-Trigger"] = json.dumps({RENDERED_EVENT: {"status": status}})
        return response


class ComponentCodeView(ComponentAccess, View):
    """The Cotton tag and the rendered HTML for the values in the query string."""

    def get(self, request, name: str):
        component = find_component(name)
        tag = build_tag(component.name, component.documentation, request.GET)
        try:
            rendered = render_tag(request, tag)
            failed = ""
        except RenderFailed as error:
            rendered, failed = "", str(error)
        pretty = pretty_html(rendered)
        return HttpResponse(
            render_to_string(
                "mvp_sphinx/components/code.html",
                {
                    "cotton_text": pretty_tag(tag),
                    "cotton_html": highlight(pretty_tag(tag)),
                    "html_text": pretty,
                    "html_html": highlight(pretty, "html") if pretty else "",
                    "failed": failed,
                },
                request=request,
            )
        )


class ComponentUsesView(ComponentAccess, View):
    """The templates that write the component's tag, for the Reference tab."""

    def get(self, request, name: str):
        component = find_component(name)
        from daisy_cotton.catalog import ComponentCatalog

        uses = [_short_path(p) for p in ComponentCatalog().uses(component)]
        return HttpResponse(
            render_to_string(
                "mvp_sphinx/components/uses.html", {"uses": uses}, request=request
            )
        )


class ComponentSearchView(ComponentAccess, View):
    """Picker options for what the reader has typed so far."""

    def get(self, request):
        hits = catalog.search(request.GET.get("q", ""))
        try:
            page = max(1, int(request.GET.get("page", 1)))
        except ValueError:
            page = 1
        start = (page - 1) * catalog.PAGE_SIZE
        chunk = hits[start : start + catalog.PAGE_SIZE]
        return JsonResponse(
            {"options": [hit.as_option() for hit in chunk], "more": start + catalog.PAGE_SIZE < len(hits)}
        )


def component_link(name: str) -> str:
    return format_html(
        '<a class="link" href="{}">{}</a>', page_address(name, {}), f"<c-{name}>"
    )
