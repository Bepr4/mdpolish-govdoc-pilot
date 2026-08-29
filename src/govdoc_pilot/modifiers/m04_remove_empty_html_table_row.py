"""M04：删除严格为空的无属性 HTML 表格行。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange

from ._support import common_protected_ranges, proposal_for_edit

_EMPTY_ROW_RE = re.compile(r"<tr>[ \t\r\n]*</tr>")
_REASON = "删除没有属性、单元格或可见内容的严格空 HTML 表格行。"


def build_m04_modifier() -> Modifier:
    """构造 M04 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        protected = common_protected_ranges(snapshot.markdown)
        return tuple(
            proposal_for_edit(
                snapshot,
                start=match.start(),
                end=match.end(),
                replacement="",
                reason=_REASON,
            )
            for match in _EMPTY_ROW_RE.finditer(snapshot.markdown)
            if not protected.overlaps(match.start(), match.end())
        )

    return Modifier(
        modifier_id="govdoc.remove_empty_html_table_row",
        version="1.0.0",
        parameters={
            "allow_attributes": False,
            "allowed_inner_content": "whitespace_only",
            "tag_case": "lowercase_literal",
        },
        applicability=(
            "删除开标签无属性且开闭之间只有空白的字面量 <tr> 元素；"
            "保留有属性、单元格、注释、实体、文字以及代码中的相似内容。"
        ),
        propose=propose,
    )
