"""M02：修复 ATX 标题标记后的缺失空格。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange
from mdpolish.text_ranges import physical_lines

from ._support import common_protected_ranges, proposal_for_edit

_HEADING_PREFIX_RE = re.compile(r"(?P<indent> {0,3})(?P<hashes>#{1,6})(?P<first>.)")
_ALLOWED_PUNCTUATION = frozenset("(（“《")
_REASON = "在 ATX 标题标记与可信标题正文之间补入一个 ASCII 空格。"


def build_m02_modifier() -> Modifier:
    """构造 M02 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        protected = common_protected_ranges(snapshot.markdown)
        proposals: list[ProposedChange] = []
        for line in physical_lines(snapshot.markdown):
            content = snapshot.markdown[line.content_start : line.content_end]
            match = _HEADING_PREFIX_RE.match(content)
            if match is None:
                continue
            first = match.group("first")
            if not (first.isalpha() or first in _ALLOWED_PUNCTUATION):
                continue
            insertion = line.content_start + match.start("first")
            if protected.contains(insertion):
                continue
            proposals.append(
                proposal_for_edit(
                    snapshot,
                    start=insertion,
                    end=insertion,
                    replacement=" ",
                    reason=_REASON,
                )
            )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.fix_atx_heading_spacing",
        version="1.0.0",
        parameters={
            "max_leading_spaces": 3,
            "min_hashes": 1,
            "max_hashes": 6,
            "allowed_first_character_categories": ("unicode_letter",),
            "allowed_first_characters": tuple(sorted(_ALLOWED_PUNCTUATION)),
            "insert": " ",
        },
        applicability=(
            "为普通 Markdown 中以 Unicode 字母或批准标点开头的 ATX 标题补空格；"
            "保留数字、方括号开头的候选以及代码和 HTML 注释。"
        ),
        propose=propose,
    )
