"""M08：规范普通可见文本中的特殊空白。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange
from mdpolish.text_ranges import physical_lines

from ._support import RangeIndex, common_protected_ranges, proposal_for_edit

_SPECIAL_REPLACEMENTS = {"\u00a0": " ", "\u200b": ""}
_LINK_RE = re.compile(r"!?\[[^\[\]\r\n]*\]\((?P<target>[^()\r\n]*)\)")
_TABLE_TAG_RE = re.compile(r"<\s*(?P<closing>/)?table\b[^<>]*>", re.IGNORECASE)
_REASON = {
    "\u00a0": "把普通可见文本中的不换行空格规范为 ASCII 空格。",
    "\u200b": "删除普通可见文本中的零宽空格。",
}


def _is_escaped(text: str, position: int) -> bool:
    backslashes = 0
    cursor = position - 1
    while cursor >= 0 and text[cursor] == "\\":
        backslashes += 1
        cursor -= 1
    return backslashes % 2 == 1


def _has_unescaped_pipe(text: str) -> bool:
    return any(character == "|" and not _is_escaped(text, index) for index, character in enumerate(text))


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
    for index in range(0, len(tokens), 2):
        if index + 1 >= len(tokens):
            return spans, True
        opening, opening_end = tokens[index]
        closing, closing_end = tokens[index + 1]
        if opening_end - opening != closing_end - closing:
            return spans, True
        spans.append((offset + opening, offset + closing_end))
    return spans, False


def _sensitive_ranges(text: str, offset: int) -> tuple[RangeIndex, bool]:
    html, malformed_html = _html_ranges(text, offset)
    links, malformed_links = _link_destination_ranges(text, offset)
    parentheses, malformed_parentheses = _paired_escape_math_ranges(text, offset, r"\(", r"\)")
    brackets, malformed_brackets = _paired_escape_math_ranges(text, offset, r"\[", r"\]")
    dollars, malformed_dollars = _dollar_math_ranges(text, offset)
    return RangeIndex.build((*html, *links, *parentheses, *brackets, *dollars)), any(
        (
            malformed_html,
            malformed_links,
            malformed_parentheses,
            malformed_brackets,
            malformed_dollars,
        )
    )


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


def build_m08_modifier() -> Modifier:
    """构造 M08 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        markdown = snapshot.markdown
        common = common_protected_ranges(markdown)
        html_tables = _html_table_ranges(markdown, common)
        proposals: list[ProposedChange] = []
        for line in physical_lines(markdown):
            text = markdown[line.content_start : line.content_end]
            if not any(character in text for character in _SPECIAL_REPLACEMENTS):
                continue
            if _has_unescaped_pipe(text) or html_tables.overlaps(line.content_start, line.content_end):
                continue
            sensitive, malformed = _sensitive_ranges(text, line.content_start)
            if malformed:
                continue
            for local_index, character in enumerate(text):
                replacement = _SPECIAL_REPLACEMENTS.get(character)
                if replacement is None:
                    continue
                start = line.content_start + local_index
                if common.contains(start) or sensitive.contains(start):
                    continue
                proposals.append(
                    proposal_for_edit(
                        snapshot,
                        start=start,
                        end=start + 1,
                        replacement=replacement,
                        reason=_REASON[character],
                    )
                )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.normalize_special_spaces",
        version="1.0.0",
        parameters={
            "replacements": {"U+00A0": "U+0020", "U+200B": ""},
            "unescaped_pipe_line_policy": "preserve",
            "html_table_policy": "preserve_block",
            "protected_contexts": (
                "code",
                "html_comment",
                "html_tag",
                "link_or_image_destination",
                "math",
            ),
        },
        applicability=(
            "规范普通可见文本中的 U+00A0 和 U+200B；保留代码、HTML、表格候选、"
            "链接或图片目标、公式和无法安全解析的行。"
        ),
        propose=propose,
    )
