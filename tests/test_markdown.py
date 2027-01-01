"""Tests for the converter that turns a page body into Markdown."""

import json
import re

import pytest

from mvp_sphinx.markdown import to_markdown


def link(address):
    return f"/m/{address}"


def convert(html):
    return to_markdown(html, link)


class TestHeadings:
    @pytest.mark.parametrize("level", range(1, 7))
    def test_each_level_becomes_hash_marks(self, level):
        assert convert(f"<h{level}>Title</h{level}>") == f"{'#' * level} Title"

    def test_permalink_anchor_is_dropped(self):
        html = (
            '<h2>Title<a class="headerlink" aria-label="Link" href="#title" '
            'title="Link to this heading">¶</a></h2>'
        )
        assert convert(html) == "## Title"

    def test_an_eyebrow_is_its_own_line_above_the_title(self):
        html = (
            '<hgroup class="daisy-sphinx-title-group"><p class="daisy-sphinx-eyebrow">'
            "Eine Fahrkarte kaufen</p><h1>Buy a ticket</h1>\n</hgroup>\n<p>Lead.</p>"
        )
        assert convert(html) == "Eine Fahrkarte kaufen\n\n# Buy a ticket\n\nLead."


class TestInline:
    def test_paragraph_with_emphasis_strong_and_code(self):
        html = "<p>a <em>b</em> <strong>c</strong> <code>d</code></p>"
        assert convert(html) == "a *b* **c** `d`"

    def test_whitespace_is_collapsed(self):
        assert convert("<p>a\n     b\t c</p>") == "a b c"

    def test_line_break_is_a_hard_break(self):
        assert convert("<p>a<br/>b</p>") == "a\\\nb"

    def test_space_inside_emphasis_moves_outside_the_markers(self):
        assert convert("<p>a<em> b </em>c</p>") == "a *b* c"

    def test_unknown_tag_yields_its_text(self):
        assert convert("<p>a <blink>hi</blink></p>") == "a hi"

    def test_blank_runs_between_blocks_are_reduced_to_one(self):
        assert convert("<p>a</p>\n\n\n\n<p>b</p>") == "a\n\nb"

    def test_inline_code_holding_backticks_gets_a_longer_fence(self):
        assert convert("<p><code>a`b</code></p>") == "``a`b``"


class TestEscaping:
    def test_significant_characters_are_escaped(self):
        assert convert("<p>2 * 3 _x_ [y] `z`</p>") == r"2 \* 3 \_x\_ \[y\] \`z\`"

    def test_leading_hash_is_escaped(self):
        assert convert("<p># not a heading</p>") == r"\# not a heading"

    def test_code_is_not_escaped(self):
        assert convert("<p><code>a_*b[c]</code></p>") == "`a_*b[c]`"

    def test_pipe_in_a_table_cell_is_escaped(self):
        html = "<table><tr><th>A</th></tr><tr><td>a|b</td></tr></table>"
        assert convert(html) == "| A |\n| --- |\n| a\\|b |"

    def test_pipe_outside_a_table_is_left_alone(self):
        assert convert("<p>a|b</p>") == "a|b"


class TestLists:
    def test_unordered_list_nests(self):
        html = (
            "<ul><li><p>one</p><ul><li><p>nested</p></li></ul></li>"
            "<li><p>two</p></li></ul>"
        )
        assert convert(html) == "- one\n  - nested\n- two"

    def test_ordered_list_is_numbered(self):
        assert convert("<ol><li>a</li><li>b</li></ol>") == "1. a\n2. b"

    def test_ordered_list_keeps_its_start(self):
        assert convert('<ol start="3"><li>a</li><li>b</li></ol>') == "3. a\n4. b"

    def test_nested_ordered_list_indents_to_the_marker(self):
        html = "<ol><li>a<ol><li>b</li></ol></li></ol>"
        assert convert(html) == "1. a\n   1. b"

    def test_code_block_nests_in_a_list_item(self):
        html = (
            '<ul><li><p>run</p><div class="highlight-bash notranslate">'
            '<div class="highlight"><pre>make\n</pre></div></div></li></ul>'
        )
        assert convert(html) == "- run\n\n  ```bash\n  make\n  ```"


class TestCodeBlocks:
    def test_language_comes_from_the_wrapper_and_spans_are_flattened(self):
        html = (
            '<div class="highlight-python notranslate"><div class="highlight">'
            '<pre><span></span><span class="kn">import</span> '
            '<span class="n">os</span>\n</pre></div></div>'
        )
        assert convert(html) == "```python\nimport os\n```"

    def test_block_without_a_language_has_a_bare_fence(self):
        assert convert("<pre>x &lt; y\n</pre>") == "```\nx < y\n```"

    def test_default_language_is_no_language(self):
        html = '<div class="highlight-default notranslate"><pre>x</pre></div>'
        assert convert(html) == "```\nx\n```"

    def test_fence_is_longer_than_any_run_of_backticks_inside(self):
        assert convert("<pre>```\nx</pre>") == "````\n```\nx\n````"

    def test_whitespace_in_a_block_is_kept(self):
        assert convert("<pre>a\n    b</pre>") == "```\na\n    b\n```"

    def test_line_number_span_is_dropped(self):
        html = (
            '<pre><span class="linenos">1</span>a\n'
            '<span class="linenos">2</span>b</pre>'
        )
        assert convert(html) == "```\na\nb\n```"

    def test_line_number_table_keeps_only_the_code(self):
        html = (
            '<div class="highlight-python notranslate"><table class="highlighttable">'
            '<tr><td class="linenos"><div class="linenodiv"><pre>1\n2</pre></div></td>'
            '<td class="code"><div class="highlight"><pre>a\nb</pre></div></td></tr>'
            "</table></div>"
        )
        assert convert(html) == "```python\na\nb\n```"


class TestAdmonitions:
    def test_becomes_a_blockquote_led_by_its_bold_title(self):
        html = (
            '<div class="admonition note"><p class="admonition-title">Note</p>'
            "<p>Be careful.</p></div>"
        )
        assert convert(html) == "> **Note**\n>\n> Be careful."

    def test_title_icon_is_dropped(self):
        html = (
            '<div class="admonition tip"><p class="admonition-title">'
            '<svg viewBox="0 0 1 1"><title>icon</title><path d="M0"/></svg>Tip</p>'
            "<p>Text.</p></div>"
        )
        assert convert(html) == "> **Tip**\n>\n> Text."

    def test_list_and_code_nest_inside(self):
        html = (
            '<div class="admonition warning"><p class="admonition-title">Warning</p>'
            "<ul><li>a</li><li>b</li></ul>"
            '<div class="highlight-python"><pre>x = 1</pre></div></div>'
        )
        assert convert(html) == (
            "> **Warning**\n>\n> - a\n> - b\n>\n> ```python\n> x = 1\n> ```"
        )


class TestDefinitionLists:
    def test_term_is_bold_with_the_definition_indented_below(self):
        html = (
            '<dl><dt id="t">Theme<a class="headerlink" href="#t">¶</a></dt>'
            "<dd><p>A named set of colours.</p></dd></dl>"
        )
        assert convert(html) == "**Theme**\n  A named set of colours."

    def test_entries_are_separated_by_a_blank_line(self):
        html = "<dl><dt>A</dt><dd><p>one</p></dd><dt>B</dt><dd><p>two</p></dd></dl>"
        assert convert(html) == "**A**\n  one\n\n**B**\n  two"

    def test_block_content_nests_in_a_definition(self):
        html = (
            "<dl><dt>A</dt><dd><p>one</p><ul><li>x</li></ul>"
            '<div class="highlight-python"><pre>y</pre></div></dd></dl>'
        )
        assert convert(html) == ("**A**\n  one\n\n  - x\n\n  ```python\n  y\n  ```")


class TestTables:
    def test_header_row_and_body_rows(self):
        html = (
            "<table><thead><tr><th><p>A</p></th><th><p>B</p></th></tr></thead>"
            "<tbody><tr><td><p>1</p></td><td><p>2</p></td></tr></tbody></table>"
        )
        assert convert(html) == "| A | B |\n| --- | --- |\n| 1 | 2 |"

    def test_first_row_is_the_header_without_a_thead(self):
        html = (
            "<table><tr><td>A</td><td>B</td></tr><tr><td>1</td><td>2</td></tr></table>"
        )
        assert convert(html) == "| A | B |\n| --- | --- |\n| 1 | 2 |"

    def test_cell_spanning_columns_is_followed_by_empty_cells(self):
        html = (
            "<table><thead><tr><th>A</th><th>B</th><th>C</th></tr></thead>"
            '<tbody><tr><td colspan="2">x</td><td>y</td></tr></tbody></table>'
        )
        assert convert(html) == "| A | B | C |\n| --- | --- | --- |\n| x |  | y |"

    def test_block_content_in_a_cell_is_kept_on_one_line(self):
        html = (
            "<table><tr><th>A</th></tr><tr><td><p>one</p><p>two</p></td></tr></table>"
        )
        assert convert(html) == "| A |\n| --- |\n| one two |"

    def test_short_rows_are_padded_to_the_table_width(self):
        html = "<table><tr><th>A</th><th>B</th></tr><tr><td>1</td></tr></table>"
        assert convert(html) == "| A | B |\n| --- | --- |\n| 1 |  |"


class TestLinksAndImages:
    def test_link_goes_through_the_callback(self):
        assert convert('<p><a href="b/">text</a></p>') == "[text](/m/b/)"

    def test_image_goes_through_the_callback(self):
        html = '<p><img alt="Logo [x]" src="../_images/a.png" style="width: 1px;"/></p>'
        assert convert(html) == r"![Logo \[x\]](/m/../_images/a.png)"

    def test_anchor_without_an_address_yields_its_text(self):
        assert convert('<p><a id="here">text</a></p>') == "text"

    def test_spaces_and_brackets_in_an_address_are_encoded(self):
        assert convert('<p><a href="a b(c)">t</a></p>') == "[t](/m/a%20b%28c%29)"

    def test_link_wrapping_code_keeps_the_code(self):
        assert convert('<p><a href="x"><code>f()</code></a></p>') == "[`f()`](/m/x)"


class TestDroppedContent:
    def test_script_and_style_are_dropped(self):
        html = "<p>a</p><script>alert(1)</script><style>p {color: red}</style>"
        assert convert(html) == "a"

    def test_template_remnants_are_dropped_outside_code(self):
        assert convert("<p>a {{ user }} b {% if x %}c</p>") == "a b c"

    def test_empty_body_is_empty(self):
        assert convert("") == ""


FENCED_CODE = re.compile(r"^( *)(`{3,})[^\n]*\n.*?^\1\2 *$", re.DOTALL | re.MULTILINE)
LEFTOVERS = {
    "an HTML tag": re.compile(r"(?<!\\)</?[A-Za-z][^>\n]*>"),
    "template syntax": re.compile(r"\{%|\{\{"),
    "a MyST fence": re.compile(r"^\s*(:{3,}|`{3,})\s*\{", re.MULTILINE),
    "a MyST directive or role": re.compile(r"\{[A-Za-z][\w:+-]*\}"),
    "a reStructuredText role": re.compile(r":[A-Za-z][\w:+-]*:`"),
}


def leftovers(markdown):
    """Name what a page's Markdown still holds that belongs to its source."""
    prose = FENCED_CODE.sub("", markdown)
    return [name for name, pattern in LEFTOVERS.items() if pattern.search(prose)]


class TestDemoBuilds:
    @pytest.mark.parametrize(
        "build", ["demo_docs_json_build", "demo_staff_guide_json_build"]
    )
    def test_no_page_keeps_markup_from_its_source(self, build, request):
        root = request.getfixturevalue(build)
        pages = sorted(root.rglob("*.fjson"))
        assert pages
        found = {}
        for page in pages:
            body = json.loads(page.read_text(encoding="utf-8")).get("body", "")
            if problems := leftovers(to_markdown(body, link)):
                found[str(page.relative_to(root))] = problems
        assert not found

    @pytest.mark.parametrize(
        "markdown",
        [
            "<div>x</div>",
            "{% if x %}",
            "{{ x }}",
            ":::{note}\nx\n:::",
            "see {ref}`x`",
            "see :ref:`x`",
        ],
    )
    def test_the_check_finds_markup_left_in_prose(self, markdown):
        assert leftovers(markdown)

    def test_the_check_ignores_fenced_code_and_escaped_angle_brackets(self):
        assert not leftovers("```html\n<div>{{ x }}</div>\n```\n\n\\<name>")
