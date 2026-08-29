"""M08：规范普通可见文本中的特殊空白。"""

from __future__ import annotations

from mdpolish import DocumentSnapshot, Modifier, ProposedChange
from mdpolish.text_ranges import physical_lines

from ._support import (
    common_protected_ranges,
    has_unescaped_pipe,
    html_table_ranges,
    proposal_for_edit,
    sensitive_ranges,
)

_SPECIAL_REPLACEMENTS = {"\u00a0": " ", "\u200b": ""}
_REASON = {
    "\u00a0": "把普通可见文本中的不换行空格规范为 ASCII 空格。",
    "\u200b": "删除普通可见文本中的零宽空格。",
}


def build_m08_modifier() -> Modifier:
    """构造 M08 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        markdown = snapshot.markdown
        common = common_protected_ranges(markdown)
        html_tables = html_table_ranges(markdown, common)
        proposals: list[ProposedChange] = []
        for line in physical_lines(markdown):
            text = markdown[line.content_start : line.content_end]
            if not any(character in text for character in _SPECIAL_REPLACEMENTS):
                continue
            if has_unescaped_pipe(text) or html_tables.overlaps(line.content_start, line.content_end):
                continue
            sensitive, malformed = sensitive_ranges(text, line.content_start)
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
