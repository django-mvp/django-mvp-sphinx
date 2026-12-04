"""The two forms on a component page: the picker, and the component's props.

The props form is built from the component's own annotations, one field for each
``@prop``, so documenting a component in its template is all it takes to get its
controls. Slots and extra attributes belong to the same form, though they are
drawn in the bottom panel rather than the sidebar.
"""

from __future__ import annotations

from collections.abc import Mapping

from daisy_cotton.annotations import TRUTHY_TOKENS, ParsedComponent, Prop
from django import forms
from django.utils.html import format_html
from mvp_forms.widgets import TomSelect

from mvp_sphinx.components.tags import (
    DEFAULT_SLOT,
    EXTRA_ATTRS,
    NAMED_SLOT,
    slot_default,
)

FORM_ID = "component-props"


class PickerForm(forms.Form):
    """The component picker: a Tom Select control that searches as you type.

    The select holds only the current component. Every other choice is fetched
    from the search view as the reader types (see ``components.js``), so the
    page never carries the whole catalogue.
    """

    component = forms.ChoiceField(
        label="Component",
        required=False,
        widget=TomSelect(
            placeholder="Find a component…",
            attrs={"class": "select w-full", "data-component-picker": "", "aria-label": "Find a component"},
        ),
    )

    def __init__(self, *args, current: str = "", large: bool = False, **kwargs):
        super().__init__(*args, **kwargs)
        field = self.fields["component"]
        if large:
            field.widget.attrs["class"] += " select-lg"
        field.choices = [("", "")] + ([(current, current)] if current else [])
        field.initial = current


class BooleanPropInput(forms.CheckboxInput):
    """A checkbox that also sends a value when it is cleared.

    A cleared checkbox sends nothing, which the page would read as "use the
    default": a prop that defaults to on could then never be switched off. A
    hidden empty value before the box is sent either way, and the box's own
    value, sent after it, wins when it is ticked.
    """

    def render(self, name, value, attrs=None, renderer=None):
        hidden = format_html('<input type="hidden" name="{}" value="">', name)
        return hidden + super().render(name, value, attrs, renderer)


def _help(prop: Prop) -> str:
    parts = []
    if prop.description:
        parts.append(prop.description.rstrip(".") + ".")
    if prop.deprecated:
        parts.append(f"Deprecated: {prop.deprecated}")
    if prop.name.startswith(":"):
        parts.append("Read as a Python value.")
    return " ".join(parts)


def prop_field(prop: Prop) -> forms.Field:
    """The form field that sets one prop."""
    label = prop.clean_name + (" *" if prop.required else "")
    common = {"label": label, "required": False, "help_text": _help(prop)}
    if prop.type == "boolean":
        return forms.BooleanField(
            widget=BooleanPropInput(attrs={"class": "toggle toggle-sm"}), **common
        )
    if prop.type == "select":
        choices = [(o, o) for o in prop.options]
        if not prop.has_default or prop.default not in prop.options:
            choices.insert(0, ("", "—"))
        return forms.ChoiceField(choices=choices, **common)
    if prop.type == "number":
        return forms.CharField(
            widget=forms.NumberInput(
                attrs={"placeholder": prop.example or "", "step": "any"}
            ),
            **common,
        )
    attrs = {"placeholder": prop.example or ("" if prop.has_default else "—")}
    if prop.name.startswith(":"):
        attrs["class"] = "font-mono"
    return forms.CharField(widget=forms.TextInput(attrs=attrs), **common)


def initial_value(prop: Prop, params: Mapping[str, str]) -> object:
    """What the field shows: the value in the address, else the declared default."""
    raw = params.get(prop.clean_name)
    if prop.type == "boolean":
        return (raw in TRUTHY_TOKENS) if raw is not None else prop.default is True
    if raw is not None:
        return raw
    return prop.default if prop.has_default else ""


def props_form(parsed: ParsedComponent, params: Mapping[str, str]) -> forms.Form:
    """An unbound form holding one field per visible prop, filled from ``params``."""
    fields: dict[str, forms.Field] = {}
    initial: dict[str, object] = {}
    for prop in parsed.props:
        if prop.hidden:
            continue
        fields[prop.clean_name] = prop_field(prop)
        initial[prop.clean_name] = initial_value(prop, params)
    if parsed.accepts_attrs:
        fields[EXTRA_ATTRS] = forms.CharField(
            label="Extra attributes",
            required=False,
            help_text="Passed to its element. Event handlers are dropped.",
            widget=forms.TextInput(attrs={"placeholder": 'class="mt-4" data-id="1"', "class": "font-mono", "autocomplete": "off", "spellcheck": "false"}),
        )
        initial[EXTRA_ATTRS] = params.get(EXTRA_ATTRS, "")
    form_class = type("PropsForm", (forms.Form,), dict(fields))
    return form_class(initial=initial, auto_id="prop-%s")


def slot_values(
    parsed: ParsedComponent, params: Mapping[str, str]
) -> list[dict[str, str]]:
    """Each slot with the name of its field and its current content."""
    rows = []
    for slot in parsed.slots:
        field = DEFAULT_SLOT if slot.name is None else f"{NAMED_SLOT}{slot.name}"
        raw = params.get(field)
        default = slot_default(slot)
        rows.append(
            {
                "field": field,
                "label": "Default slot" if slot.name is None else slot.name,
                "named": slot.name is not None,
                "description": slot.description,
                "value": default if raw is None else raw,
                "default": default,
            }
        )
    return rows


def extra_attrs_value(params: Mapping[str, str]) -> str:
    """The extra attributes typed so far."""
    return params.get(EXTRA_ATTRS, "")
