"""M07：还原普通编号中的多余反斜杠连字符。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange
from mdpolish.text_ranges import physical_lines

from ._support import RangeIndex, common_protected_ranges, proposal_for_edit

_ESCAPED_HYPHEN_RE = re.compile(r"\\-")
_LINK_RE = re.compile(r"!?\[[^\[\]\r\n]*\]\((?P<target>[^()\r\n]*)\)")
_TABLE_TAG_RE = re.compile(r"<\s*(?P<closing>/)?table\b[^<>]*>", re.IGNORECASE)
_REASON = "删除字母或数字之间连字符前的多余 Markdown 反斜杠。"


def _is_escaped(text: str, position: int) -> bool:
    backslashes = 0
    cursor = position - 1
    while cursor >= 0 and text[cursor] == "\\":
        backslashes += 1
        cursor -= 1
    return backslashes % 2 == 1


def _html_ranges(text: str, offset: int) -> tuple[list[tuple[int, int]], bool]:
    spans: list[tuple[int, int]] = []
    cursor = 0
    while True:
        start = text.find("<", cursor)
        if start < 0:
            return spans, False
        end = text.find(">", start + 1)
        if end < 0 or text.find("<", start + 1, end) >= 0:
            return spans, True
        spans.append((offset + start, offset + end + 1))
        cursor = end + 1


def _link_destination_ranges(text: str, offset: int) -> tuple[list[tuple[int, int]], bool]:
    matches = tuple(_LINK_RE.finditer(text))
    spans = [
        (offset + match.start("target"), offset + match.end("target"))
        for match in matches
    ]
    for marker in re.finditer(r"\]\(", text):
        if not any(match.start() <= marker.start() < match.end() for match in matches):
            return spans, True
    return spans, False


def _paired_escape_math_ranges(
    text: str,
    offset: int,
    opening: str,
    closing: str,
) -> tuple[list[tuple[int, int]], bool]:
    spans: list[tuple[int, int]] = []
    cursor = 0
    while cursor < len(text):
        opening_at = text.find(opening, cursor)
        closing_at = text.find(closing, cursor)
        if closing_at >= 0 and (opening_at < 0 or closing_at < opening_at):
            return spans, True
        if opening_at < 0:
            return spans, False
        closing_at = text.find(closing, opening_at + len(opening))
        if closing_at < 0:
            return spans, True
        end = closing_at + len(closing)
        spans.append((offset + opening_at, offset + end))
        cursor = end
    return spans, False


def _dollar_math_ranges(text: str, offset: int) -> tuple[list[tuple[int, int]], bool]:
    tokens: list[tuple[int, int]] = []
    cursor = 0
    while cursor < len(text):
        if text[cursor] != "$" or _is_escaped(text, cursor):
            cursor += 1
            continue
        end = cursor + 1
        while end < len(text) and text[end] == "$":
            end += 1
        if end - cursor > 2:
            return [], True
        tokens.append((cursor, end))
        cursor = end

    spans: list[tuple[int, int]] = []
    token_index = 0
    while token_index < len(tokens):
        if token_index + 1 >= len(tokens):
            return spans, True
        opening, opening_end = tokens[token_index]
        closing, closing_end = tokens[token_index + 1]
        if opening_end - opening != closing_end - closing:
            return spans, True
        spans.append((offset + opening, offset + closing_end))
        token_index += 2
    return spans, False


def _sensitive_ranges(text: str, offset: int) -> tuple[RangeIndex, bool]:
    spans: list[tuple[int, int]] = []
    html, malformed_html = _html_ranges(text, offset)
    links, malformed_links = _link_destination_ranges(text, offset)
    parentheses, malformed_parentheses = _paired_escape_math_ranges(text, offset, r"\(", r"\)")
    brackets, malformed_brackets = _paired_escape_math_ranges(text, offset, r"\[", r"\]")
    dollars, malformed_dollars = _dollar_math_ranges(text, offset)
    spans.extend((*html, *links, *parentheses, *brackets, *dollars))
    malformed = any(
        (
            malformed_html,
            malformed_links,
            malformed_parentheses,
            malformed_brackets,
            malformed_dollars,
        )
    )
    return RangeIndex.build(spans), malformed


def _html_table_ranges(markdown: str, common: RangeIndex) -> RangeIndex:
    stack: list[int] = []
    spans: list[tuple[int, int]] = []
    lines = physical_lines(markdown)
    for match in _TABLE_TAG_RE.finditer(markdown):
        if common.overlaps(match.start(), match.end()):
            continue
        if not match.group("closing"):
            stack.append(match.start())
            continue
        if stack:
            spans.append((stack.pop(), match.end()))
            continue
        for line in lines:
            if line.content_start <= match.start() < line.full_end:
                spans.append((line.content_start, line.full_end))
                break
    if stack:
        spans.append((min(stack), len(markdown)))
    return RangeIndex.build(spans)


def build_m07_modifier() -> Modifier:
    """构造 M07 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        markdown = snapshot.markdown
        common = common_protected_ranges(markdown)
        html_tables = _html_table_ranges(markdown, common)
        proposals: list[ProposedChange] = []
        for line in physical_lines(markdown):
            text = markdown[line.content_start : line.content_end]
            if r"\-" not in text:
                continue
            sensitive, malformed = _sensitive_ranges(text, line.content_start)
            if malformed:
                continue
            for match in _ESCAPED_HYPHEN_RE.finditer(text):
                start = line.content_start + match.start()
                end = line.content_start + match.end()
                if start == line.content_start or end >= line.content_end:
                    continue
                if not (markdown[start - 1].isalnum() and markdown[end].isalnum()):
                    continue
                if (
                    common.overlaps(start, end)
                    or html_tables.overlaps(start, end)
                    or sensitive.overlaps(start, end)
                ):
                    continue
                proposals.append(
                    proposal_for_edit(
                        snapshot,
                        start=start,
                        end=end,
                        replacement="-",
                        reason=_REASON,
                    )
                )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.unescape_hyphen",
        version="1.0.0",
        parameters={
            "left_character": "str.isalnum",
            "right_character": "str.isalnum",
            "replacement": "-",
            "protected_contexts": (
                "code",
                "html_comment",
                "html_tag",
                "html_table_block",
                "link_or_image_destination",
                "math",
            ),
            "malformed_context_policy": "preserve_line_candidates",
        },
        applicability=(
            "把普通可见文字中左右紧邻 Unicode 字母或数字的 \\- 还原为 -；"
            "保留列表逃逸、代码、HTML、链接或图片目标、公式和无法安全解析的行。"
        ),
        propose=propose,
    )
