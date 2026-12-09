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
class _Node:
    """An element of the parsed body."""

    tag: str
    attrs: dict[str, str] = field(default_factory=dict)
    children: list["_Node | str"] = field(default_factory=list)

    @property
    def classes(self) -> set[str]:
        """The element's class names."""
        return set(self.attrs.get("class", "").split())


class _TreeBuilder(HTMLParser):
    """Parse markup into a tree of ``Node`` objects, forgiving of unclosed tags."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = _Node("root")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        """Open an element."""
        node = _Node(tag, {name: value or "" for name, value in attrs})
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        """Add an element that has no content."""
        node = _Node(tag, {name: value or "" for name, value in attrs})
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        """Close the nearest open element of this name, if there is one."""
        for depth in range(len(self.stack) - 1, 0, -1):
            if self.stack[depth].tag == tag:
                del self.stack[depth:]
                return

    def handle_data(self, data):
        """Add text to the open element."""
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
    builder = _TreeBuilder()
    builder.feed(body)
    builder.close()
    return _Converter(link).blocks_text(builder.root.children)


def _is_dropped(node: _Node) -> bool:
    """Whether an element and everything in it is left out.

    Args:
        node: The element.

    Returns:
        True for scripts, styles, icons, line numbers and permalinks.
    """
    return node.tag in DROPPED_TAGS or bool(node.classes & DROPPED_CLASSES)


def _is_block(node: "_Node | str") -> bool:
    """Whether a node starts a block of its own.

    Args:
        node: An element or a piece of text.

    Returns:
        True for a block-level element that is not dropped.
    """
    return isinstance(node, _Node) and node.tag in BLOCK_TAGS and not _is_dropped(node)


def _indent(text: str, prefix: str) -> str:
    """Prefix every line that holds text.

    Args:
        text: The lines to indent.
        prefix: What to put before each.

    Returns:
        The indented text.
    """
    return "\n".join(prefix + line if line else line for line in text.split("\n"))


def _quote(text: str) -> str:
    """Mark every line as quoted.

    Args:
        text: The lines to quote.

    Returns:
        The text as a blockquote.
    """
    return "\n".join(f"> {line}" if line else ">" for line in text.split("\n"))


def _escape(text: str) -> str:
    """Escape the characters Markdown reads as markup.

    Args:
        text: Plain text.

    Returns:
        The text with a backslash before each such character.
    """
    return ESCAPED.sub(r"\\\1", text)


def _raw_text(nodes) -> str:
    """The text of nodes as written, line breaks included, nothing escaped.

    Args:
        nodes: Elements and pieces of text.

    Returns:
        Their text, a line break as a newline.
    """
    parts = []
    for node in nodes:
        if isinstance(node, str):
            parts.append(node)
        elif _is_dropped(node):
            continue
        elif node.tag == "br":
            parts.append("\n")
        else:
            parts.append(_raw_text(node.children))
    return "".join(parts)


def _fence_for(text: str, minimum: int = 3) -> str:
    """Choose a backtick fence that nothing inside can close.

    Args:
        text: What the fence will hold.
        minimum: The shortest fence allowed.

    Returns:
        A run of backticks longer than any in the text.
    """
    longest = max((len(run) for run in re.findall(r"`+", text)), default=0)
    return "`" * max(minimum, longest + 1)


def _encode_address(address: str) -> str:
    """Make an address safe inside the parentheses of a link.

    Args:
        address: An address as the caller wrote it.

    Returns:
        The address with spaces and parentheses encoded.
    """
    return address.replace(" ", "%20").replace("(", "%28").replace(")", "%29")


class _Converter:
    """Render a tree of nodes as Markdown blocks.

    A block is a ``(kind, text)`` pair. The kind lets a list item keep a nested list
    on the lines directly below its own text.
    """

    def __init__(self, link: Callable[[str], str]):
        self.link = link

    # Blocks

    def blocks_text(self, nodes) -> str:
        """Render nodes as blocks, separated by blank lines."""
        return "\n\n".join(text for _, text in self.blocks(nodes))

    def blocks(self, nodes, language: str = "") -> list[tuple[str, str]]:
        """Render nodes as blocks, wrapping loose inline content in paragraphs."""
        blocks: list[tuple[str, str]] = []
        run: list = []

        def flush():
            text = self.inline(run).strip()
            run.clear()
            if text:
                blocks.append(("p", self.escape_leading(text)))

        for node in nodes:
            if _is_block(node):
                flush()
                blocks.extend(self.block(node, language))
            else:
                run.append(node)
        flush()
        return blocks

    def block(self, node: _Node, language: str) -> list[tuple[str, str]]:
        """Render one block-level element."""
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
            return [("quote", _quote(text))] if text else []
        for name in node.classes:
            if name.startswith("highlight-"):
                language = "" if name[10:] in ("default", "none") else name[10:]
        return self.blocks(node.children, language)

    def list_block(self, node: _Node) -> list[tuple[str, str]]:
        """Render an ordered or unordered list."""
        ordered = node.tag == "ol"
        try:
            number = int(node.attrs.get("start", "1"))
        except ValueError:
            number = 1
        items = []
        for child in node.children:
            if not isinstance(child, _Node) or child.tag != "li":
                continue
            marker = f"{number}. " if ordered else "- "
            number += 1
            items.append(self.list_item(child, marker))
        return [("list", "\n".join(items))] if items else []

    def list_item(self, item: _Node, marker: str) -> str:
        """Render one list item, indenting what nests in it to its marker."""
        text = ""
        previous = ""
        for kind, block in self.blocks(item.children):
            if previous:
                text += "\n" if kind == "list" and previous == "p" else "\n\n"
            text += block
            previous = kind
        padding = " " * len(marker)
        return (
            marker + _indent(text, padding).removeprefix(padding)
            if text
            else marker.rstrip()
        )

    def code_block(self, node: _Node, language: str) -> list[tuple[str, str]]:
        """Render a ``pre`` element as a fenced block."""
        text = _raw_text(node.children).strip("\n")
        fence = _fence_for(text)
        return [("code", f"{fence}{language}\n{text}\n{fence}")]

    def definition_list(self, node: _Node) -> list[tuple[str, str]]:
        """Render a definition list as bold terms with indented definitions."""
        entries: list[list[str]] = []
        after_definition = True
        for child in node.children:
            if not isinstance(child, _Node):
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
                    entries[-1].append(_indent(text, "  "))
                after_definition = True
        text = "\n\n".join("\n".join(lines) for lines in entries if lines)
        return [("dl", text)] if text else []

    def table_block(self, node: _Node, language: str) -> list[tuple[str, str]]:
        """Render a table as a pipe table, or a layout table as its content."""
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

    def cells_of(self, table: _Node) -> list:
        """The children of every cell of a table, in order, for layout tables."""
        found: list = []
        for row in self.row_nodes(table):
            for cell in row.children:
                if (
                    isinstance(cell, _Node)
                    and cell.tag in ("td", "th")
                    and not _is_dropped(cell)
                ):
                    found.extend(cell.children)
        return found

    def row_nodes(self, node: _Node) -> list[_Node]:
        """The rows of a table or of its sections, in order."""
        rows = []
        for child in node.children:
            if not isinstance(child, _Node):
                continue
            if child.tag == "tr":
                rows.append(child)
            elif child.tag in ("thead", "tbody", "tfoot"):
                rows.extend(self.row_nodes(child))
        return rows

    def rows_of(self, table: _Node) -> list[list[str]]:
        """The rendered cells of every row, a spanning cell followed by empty ones."""
        rows = []
        for row in self.row_nodes(table):
            cells: list[str] = []
            for cell in row.children:
                if not isinstance(cell, _Node) or cell.tag not in ("td", "th"):
                    continue
                if _is_dropped(cell):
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
        """Escape a marker that would turn a paragraph into a heading, quote or list."""
        return LEADING_MARKER.sub(lambda match: "\\" + match.group(0), text, count=1)

    def inline(self, nodes) -> str:
        """Render nodes as one line of text, line breaks aside."""
        text = "".join(self.inline_node(node) for node in nodes)
        return re.sub(r"[ \t]{2,}", " ", text)

    def inline_node(self, node: "_Node | str") -> str:
        """Render one node as inline text."""
        if isinstance(node, str):
            text = TEMPLATE_REMNANT.sub("", node)
            return _escape(re.sub(r"\s+", " ", text))
        if _is_dropped(node):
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
            address = _encode_address(self.link(node.attrs["href"]))
            return f"[{text or address}]({address})"
        return self.inline(node.children)

    def wrapped(self, node: _Node, marker: str) -> str:
        """Render an element's text between markers, spaces outside them."""
        text = self.inline(node.children)
        inner = text.strip()
        if not inner:
            return text
        start = " " if text[:1].isspace() else ""
        end = " " if text[-1:].isspace() else ""
        return f"{start}{marker}{inner}{marker}{end}"

    def code_span(self, node: _Node) -> str:
        """Render an element's text as inline code."""
        text = re.sub(r"\s+", " ", _raw_text(node.children)).strip()
        if not text:
            return ""
        fence = _fence_for(text, minimum=1)
        if text.startswith("`") or text.endswith("`"):
            text = f" {text} "
        return f"{fence}{text}{fence}"

    def image(self, node: _Node) -> str:
        """Render an image through the link callback."""
        source = node.attrs.get("src")
        if not source:
            return ""
        alt = _escape(" ".join(node.attrs.get("alt", "").split()))
        return f"![{alt}]({_encode_address(self.link(source))})"
