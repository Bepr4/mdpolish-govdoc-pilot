"""M01：删除空 ATX 标题标记。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange
from mdpolish.text_ranges import physical_lines

from ._support import common_protected_ranges, proposal_for_edit

_EMPTY_HEADING_RE = re.compile(r" {0,3}#{1,6}[ \t]*")
_REASON = "删除没有标题正文的 ATX 标题标记，并保留原始换行。"


def build_m01_modifier() -> Modifier:
    """构造 M01 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        protected = common_protected_ranges(snapshot.markdown)
        proposals: list[ProposedChange] = []
        for line in physical_lines(snapshot.markdown):
            if protected.overlaps(line.content_start, line.content_end):
                continue
            content = snapshot.markdown[line.content_start : line.content_end]
            if _EMPTY_HEADING_RE.fullmatch(content) is None:
                continue
            proposals.append(
                proposal_for_edit(
                    snapshot,
                    start=line.content_start,
                    end=line.content_end,
                    replacement="",
                    reason=_REASON,
                )
            )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.remove_empty_atx_heading",
        version="1.0.0",
        parameters={
            "max_leading_spaces": 3,
            "min_hashes": 1,
            "max_hashes": 6,
            "preserve_line_ending": True,
        },
        applicability=(
            "删除普通 Markdown 中只有 1—6 个 # 和横向空白的空 ATX 标题标记；"
            "不处理正文标题、代码或 HTML 注释。"
        ),
        propose=propose,
    )
