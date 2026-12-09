"""A page of the docs build, written as Markdown.

Imports neither Sphinx nor docutils, and knows nothing of who reads the result: it
walks the HTML body Sphinx and sphinx-daisyui wrote and returns CommonMark with
GitHub tables. The caller decides what an address becomes.
"""

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from html.parser import HTMLParser

__all__ = ["to_markdown"]

VOID_TAGS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "source",
        "wbr",
    }
)
# Content that is never part of the page's text.
DROPPED_TAGS = frozenset(
    {
        "script",
        "style",
        "svg",
        "button",
        "template",
        "noscript",
        "head",
        "select",
        "textarea",
    }
)
DROPPED_CLASSES = frozenset({"linenos", "linenodiv", "headerlink"})
BLOCK_TAGS = frozenset(
    {
        "address",
        "article",
        "aside",
        "blockquote",
        "body",
        "details",
        "dd",
        "div",
        "dl",
        "dt",
        "fieldset",
        "figcaption",
        "figure",
        "footer",
        "form",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "header",
        "hr",
        "html",
        "li",
        "main",
        "nav",
        "ol",
        "p",
        "pre",
        "section",
        "summary",
        "table",
        "tbody",
        "td",
        "tfoot",
        "th",
        "thead",
        "tr",
        "ul",
    }
)
TITLE_CLASSES = frozenset({"admonition-title", "topic-title", "sidebar-title"})
TEMPLATE_REMNANT = re.compile(r"\{%.*?%\}|\{\{.*?\}\}|\{#.*?#\}", re.DOTALL)
LEADING_MARKER = re.compile(r"^(#|>|[-+](?=\s)|\d+(?=[.)]\s))")
ESCAPED = re.compile(r"([\\`*_\[\]<])")


@dataclass
class Node:
    """An element of the parsed body."""

    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list["Node | str"] = field(default_factory=list)

    @property
    def classes(self) -> set[str]:
        return set(self.attrs.get("class", "").split())


class TreeBuilder(HTMLParser):
    """Parse markup into a tree of ``Node`` objects, forgiving of unclosed tags."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, {name: value or "" for name, value in attrs})
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, {name: value or "" for name, value in attrs})
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for depth in range(len(self.stack) - 1, 0, -1):
            if self.stack[depth].tag == tag:
                del self.stack[depth:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def to_markdown(body: str, link: Callable[[str], str]) -> str:
    """Return a page body as Markdown.

    Args:
        body: The page's body as Sphinx wrote it to the docs build.
        link: Called with every link and image address in the body, and returns the
            address to write in its place.

    Returns:
        CommonMark text, with tables in the GitHub form. Highlighting, line
        numbers, permalinks, scripts, styles and template remnants are dropped.
    """
    builder = TreeBuilder()
    builder.feed(body)
    builder.close()
    return Converter(link).blocks_text(builder.root.children)


def is_dropped(node: Node) -> bool:
    return node.tag in DROPPED_TAGS or bool(node.classes & DROPPED_CLASSES)


def is_block(node: "Node | str") -> bool:
    return isinstance(node, Node) and node.tag in BLOCK_TAGS and not is_dropped(node)


def indent(text: str, prefix: str) -> str:
    """Prefix every line that holds text."""
    return "\n".join(prefix + line if line else line for line in text.split("\n"))


def quote(text: str) -> str:
    return "\n".join(f"> {line}" if line else ">" for line in text.split("\n"))


def escape(text: str) -> str:
    return ESCAPED.sub(r"\\\1", text)


def raw_text(nodes) -> str:
    """The text of nodes as written, line breaks included, nothing escaped."""
    parts = []
    for node in nodes:
        if isinstance(node, str):
            parts.append(node)
        elif is_dropped(node):
            continue
        elif node.tag == "br":
            parts.append("\n")
        else:
            parts.append(raw_text(node.children))
    return "".join(parts)


def fence_for(text: str, minimum: int = 3) -> str:
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    return "`" * max(minimum, longest + 1)


def encode_address(address: str) -> str:
    return address.replace(" ", "%20").replace("(", "%28").replace(")", "%29")


class Converter:
    """Render a tree of nodes as Markdown blocks.

    A block is a ``(kind, text)`` pair. The kind lets a list item keep a nested list
    on the lines directly below its own text.
    """

    def __init__(self, link: Callable[[str], str]):
        self.link = link

    # Blocks

    def blocks_text(self, nodes) -> str:
        return "\n\n".join(text for _, text in self.blocks(nodes))

    def blocks(self, nodes, language: str = "") -> list[tuple[str, str]]:
        blocks: list[tuple[str, str]] = []
        run: list = []

        def flush():
            text = self.inline(run).strip()
            run.clear()
            if text:
                blocks.append(("p", self.escape_leading(text)))

        for node in nodes:
            if is_block(node):
                flush()
                blocks.extend(self.block(node, language))
            else:
                run.append(node)
        flush()
        return blocks

    def block(self, node: Node, language: str) -> list[tuple[str, str]]:
        tag = node.tag
        if re.fullmatch(r"h[1-6]", tag):
            text = self.inline(node.children).strip()
            return [("h", f"{'#' * int(tag[1])} {text}")] if text else []
        if tag == "p":
            text = self.inline(node.children).strip()
            if not text:
                return []
            if node.classes & TITLE_CLASSES:
                return [("p", f"**{text}**")]
            return [("p", self.escape_leading(text))]
        if tag in ("ul", "ol"):
            return self.list_block(node)
        if tag == "pre":
            return self.code_block(node, language)
        if tag == "table":
            return self.table_block(node, language)
        if tag == "dl":
            return self.definition_list(node)
        if tag == "hr":
            return [("hr", "---")]
        if tag == "blockquote" or "admonition" in node.classes:
            text = self.blocks_text(node.children)
            return [("quote", quote(text))] if text else []
        for name in node.classes:
            if name.startswith("highlight-"):
                language = "" if name[10:] in ("default", "none") else name[10:]
        return self.blocks(node.children, language)

    def list_block(self, node: Node) -> list[tuple[str, str]]:
        ordered = node.tag == "ol"
        try:
            number = int(node.attrs.get("start", "1"))
        except ValueError:
            number = 1
        items = []
        for child in node.children:
            if not isinstance(child, Node) or child.tag != "li":
                continue
            marker = f"{number}. " if ordered else "- "
            number += 1
            items.append(self.list_item(child, marker))
        return [("list", "\n".join(items))] if items else []

    def list_item(self, item: Node, marker: str) -> str:
        text = ""
        previous = ""
        for kind, block in self.blocks(item.children):
            if previous:
                text += "\n" if kind == "list" and previous == "p" else "\n\n"
            text += block
            previous = kind
        padding = " " * len(marker)
        return (
            marker + indent(text, padding).removeprefix(padding)
            if text
            else marker.rstrip()
        )

    def code_block(self, node: Node, language: str) -> list[tuple[str, str]]:
        text = raw_text(node.children).strip("\n")
        fence = fence_for(text)
        return [("code", f"{fence}{language}\n{text}\n{fence}")]

    def definition_list(self, node: Node) -> list[tuple[str, str]]:
        entries: list[list[str]] = []
        after_definition = True
        for child in node.children:
            if not isinstance(child, Node):
                continue
            if child.tag == "dt":
                term = self.inline(child.children).strip()
                if after_definition:
                    entries.append([])
                    after_definition = False
                if term:
                    entries[-1].append(f"**{term}**")
            elif child.tag == "dd":
                if after_definition and not entries:
                    entries.append([])
                text = self.blocks_text(child.children)
                if text:
                    entries[-1].append(indent(text, "  "))
                after_definition = True
        text = "\n\n".join("\n".join(lines) for lines in entries if lines)
        return [("dl", text)] if text else []

    def table_block(self, node: Node, language: str) -> list[tuple[str, str]]:
        if "highlighttable" in node.classes:
            return self.blocks(self.cells_of(node), language)
        rows = self.rows_of(node)
        width = max((len(row) for row in rows), default=0)
        if not width:
            return []
        lines = []
        for number, row in enumerate(rows):
            cells = row + [""] * (width - len(row))
            lines.append("| " + " | ".join(cells) + " |")
            if number == 0:
                lines.append("| " + " | ".join(["---"] * width) + " |")
        return [("table", "\n".join(lines))]

    def cells_of(self, table: Node) -> list:
        """The children of every cell of a table, in order, for layout tables."""
        found: list = []
        for row in self.row_nodes(table):
            for cell in row.children:
                if (
                    isinstance(cell, Node)
                    and cell.tag in ("td", "th")
                    and not is_dropped(cell)
                ):
                    found.extend(cell.children)
        return found

    def row_nodes(self, node: Node) -> list[Node]:
        rows = []
        for child in node.children:
            if not isinstance(child, Node):
                continue
            if child.tag == "tr":
                rows.append(child)
            elif child.tag in ("thead", "tbody", "tfoot"):
                rows.extend(self.row_nodes(child))
        return rows

    def rows_of(self, table: Node) -> list[list[str]]:
        rows = []
        for row in self.row_nodes(table):
            cells: list[str] = []
            for cell in row.children:
                if not isinstance(cell, Node) or cell.tag not in ("td", "th"):
                    continue
                if is_dropped(cell):
                    continue
                text = " ".join(self.blocks_text(cell.children).split())
                cells.append(text.replace("|", "\\|"))
                try:
                    span = int(cell.attrs.get("colspan", "1"))
                except ValueError:
                    span = 1
                cells.extend([""] * (span - 1))
            if cells:
                rows.append(cells)
        return rows

    # Inline content

    def escape_leading(self, text: str) -> str:
        return LEADING_MARKER.sub(lambda match: "\\" + match.group(0), text, count=1)

    def inline(self, nodes) -> str:
        text = "".join(self.inline_node(node) for node in nodes)
        return re.sub(r"[ \t]{2,}", " ", text)

    def inline_node(self, node: "Node | str") -> str:
        if isinstance(node, str):
            text = TEMPLATE_REMNANT.sub("", node)
            return escape(re.sub(r"\s+", " ", text))
        if is_dropped(node):
            return ""
        tag = node.tag
        if tag == "br":
            return "\\\n"
        if tag == "img":
            return self.image(node)
        if tag in ("code", "kbd", "samp", "tt"):
            return self.code_span(node)
        if tag in ("em", "i"):
            return self.wrapped(node, "*")
        if tag in ("strong", "b"):
            return self.wrapped(node, "**")
        if tag == "a" and node.attrs.get("href"):
            text = self.inline(node.children).strip()
            address = encode_address(self.link(node.attrs["href"]))
            return f"[{text or address}]({address})"
        return self.inline(node.children)

    def wrapped(self, node: Node, marker: str) -> str:
        text = self.inline(node.children)
        inner = text.strip()
        if not inner:
            return text
        start = " " if text[:1].isspace() else ""
        end = " " if text[-1:].isspace() else ""
        return f"{start}{marker}{inner}{marker}{end}"

    def code_span(self, node: Node) -> str:
        text = re.sub(r"\s+", " ", raw_text(node.children)).strip()
        if not text:
            return ""
        fence = fence_for(text, minimum=1)
        if text.startswith("`") or text.endswith("`"):
            text = f" {text} "
        return f"{fence}{text}{fence}"

    def image(self, node: Node) -> str:
        source = node.attrs.get("src")
        if not source:
            return ""
        alt = escape(" ".join(node.attrs.get("alt", "").split()))
        return f"![{alt}]({encode_address(self.link(source))})"
