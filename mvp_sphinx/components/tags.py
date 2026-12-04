"""Write the Cotton tag for a component and its chosen values, and render it.

The tag is what a developer would write in a template, so the Code tab shows
exactly what produced the canvas. django-cotton's ``render_component`` helper
was the first choice, but it passes attributes only: it has no way to fill a
slot, and slots are half of what a component takes.

The value of each prop arrives as text from the query string. Every value is
escaped for the attribute it lands in, and extra attributes go through an
allow-list, so a crafted link cannot add an event handler. Slot content is
compiled as a template on purpose, so a slot can hold other components: the
pages are therefore for developers only (see ``views.ComponentAccess``).
"""

from __future__ import annotations

import html
import re
from collections.abc import Mapping
from functools import lru_cache

from bs4 import BeautifulSoup
from daisy_cotton.annotations import TRUTHY_TOKENS, ParsedComponent, Prop
from django.http import HttpRequest
from django.template import engines
from django.templatetags.static import static
from django_cotton.compiler_regex import CottonCompiler

DEFAULT_SLOT = "_slot"
NAMED_SLOT = "_slot__"
EXTRA_ATTRS = "_attrs"

_ATTR = re.compile(
    r"([A-Za-z_@:][\w:.@-]*)"
    r"(?:\s*=\s*"
    r'(?:"([^"<>\x00]*)"|'
    r"'([^'<>\x00]*)'"
    r"))?"
)
_EVENT_HANDLER = re.compile(r"^(on[a-z]|@|x-on:|hx-on)", re.IGNORECASE)
_EXAMPLE_IMAGE = re.compile(
    r'src="(?![a-z]+:|/|\{)[^"]+\.(?:jpe?g|png|webp|gif|svg)"', re.IGNORECASE
)


def slot_default(slot) -> str:
    """A slot's example content, its made-up image files pointed at a placeholder that exists."""
    placeholder = static("mvp_sphinx/components/placeholder.svg")
    return _EXAMPLE_IMAGE.sub(f'src="{placeholder}"', slot.content or "")


def build_tag(name: str, parsed: ParsedComponent, params: Mapping[str, str]) -> str:
    """The Cotton tag for the component with the values in ``params``.

    A value missing from ``params`` takes the prop's declared default, which is
    then left out of the tag, as a developer would leave it out.
    """
    attrs: list[str] = []
    for prop in parsed.props:
        if prop.hidden:
            continue
        attr = _prop_attr(prop, params.get(prop.clean_name))
        if attr:
            attrs.append(attr)
    if parsed.accepts_attrs:
        extra = sanitise_attrs(params.get(EXTRA_ATTRS, ""))
        if extra:
            attrs.append(extra)

    default_content = ""
    named: list[str] = []
    for slot in parsed.slots:
        if slot.name is None:
            raw = params.get(DEFAULT_SLOT)
            default_content = slot_default(slot) if raw is None else raw
        else:
            raw = params.get(f"{NAMED_SLOT}{slot.name}")
            content = slot_default(slot) if raw is None else raw
            if content.strip():
                named.append(f'<c-slot name="{slot.name}">{content}</c-slot>')

    head = " ".join([f"c-{name}", *attrs])
    inner = parsed.trigger + "".join(named) + default_content
    if inner.strip():
        return f"<{head}>{inner}</c-{name}>"
    return f"<{head} />"


def _prop_attr(prop: Prop, raw: str | None) -> str:
    if prop.type == "boolean":
        on = (raw in TRUTHY_TOKENS) if raw is not None else bool(prop.default is True)
        if on and prop.default is not True:
            return prop.clean_name
        if not on and prop.default is True:
            # Leaving it out would let the component's own default switch it back on.
            return f':{prop.clean_name}="False"'
        return ""
    value = prop.default if raw is None else raw
    if value in (None, "") or (
        raw is not None and prop.has_default and str(raw) == str(prop.default)
    ):
        return ""
    return _quote(prop.name, str(value))


def _quote(name: str, value: str) -> str:
    # Cotton does not decode entities in attribute values, so a value holding a
    # double quote is wrapped in single quotes rather than escaped.
    if '"' in value and "'" not in value:
        return f"{name}='{value.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')}'"
    escaped = (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )
    return f'{name}="{escaped}"'


def sanitise_attrs(raw: str) -> str:
    """Keep the well-formed attributes in ``raw`` and drop every event handler."""
    text = (raw or "").strip()
    out: list[str] = []
    pos = 0
    while pos < len(text):
        while pos < len(text) and text[pos].isspace():
            pos += 1
        if pos >= len(text):
            break
        match = _ATTR.match(text, pos)
        if not match or match.start() != pos:
            break
        attr, double, single = match.groups()
        pos = match.end()
        if _EVENT_HANDLER.match(attr):
            continue
        if double is not None:
            out.append(f'{attr}="{double.replace("&", "&amp;")}"')
        elif single is not None:
            out.append(f"{attr}='{single.replace('&', '&amp;')}'")
        else:
            out.append(attr)
    return " ".join(out)


@lru_cache(maxsize=1)
def _compiler() -> CottonCompiler:
    return CottonCompiler()


class RenderFailed(Exception):
    """The component raised while rendering."""


def render_tag(request: HttpRequest, tag: str) -> str:
    """Render a Cotton tag the way a page template would.

    Raises:
        RenderFailed: carrying the message of whatever the component raised.
    """
    try:
        template = engines["django"].from_string(_compiler().process(tag))
        return template.render(context=None, request=request)
    except Exception as error:
        raise RenderFailed(f"{type(error).__name__}: {error}") from error


def pretty_html(markup: str) -> str:
    """The rendered HTML, indented one element per line."""
    if not markup.strip():
        return ""
    return BeautifulSoup(markup, "html.parser").prettify().strip()


def highlight(code: str, language: str = "html+django") -> str:
    """Code as highlighted HTML, or escaped text if Pygments is not installed."""
    try:
        from pygments import highlight as pyg_highlight
        from pygments.formatters import HtmlFormatter
        from pygments.lexers import get_lexer_by_name
    except ImportError:  # pragma: no cover
        return f"<pre>{html.escape(code)}</pre>"
    lexer = get_lexer_by_name(language)
    return pyg_highlight(code, lexer, HtmlFormatter(nowrap=False, cssclass="highlight"))


def pretty_tag(tag: str) -> str:
    """The Cotton tag laid out as a developer would write it.

    Attributes go on lines of their own when there are more than two, and the
    content of each slot is indented under the opening tag.
    """
    match = re.match(r"<(c-[\w.-]+)((?:\s+[^>]*?)?)\s*(/?)>(.*?)(?:</\1>)?$", tag, re.S)
    if not match:
        return tag
    name, attrs, selfclose, inner = match.groups()
    parts = _split_attrs(attrs.strip())
    if len(parts) > 2:
        pad = " " * (len(name) + 2)
        head = f"<{name} " + f"\n{pad}".join(parts)
    else:
        head = f"<{name}" + "".join(f" {p}" for p in parts)
    if selfclose and not inner:
        return f"{head} />"
    body = inner.strip()
    body = re.sub(r"(<c-slot [^>]*>)", r"\n\1", body).strip()
    lines = "\n".join(f"  {line}" for line in body.splitlines() if line.strip())
    return f"{head}>\n{lines}\n</{name}>"


def _split_attrs(attrs: str) -> list[str]:
    return [
        m.group(0) for m in re.finditer(r"""[^\s=]+(?:=(?:"[^"]*"|'[^']*'))?""", attrs)
    ]
