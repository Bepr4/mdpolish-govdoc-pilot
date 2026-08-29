"""M03：解除没有目标锚点的 Word TOC 链接。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange

from ._support import RangeIndex, common_protected_ranges, proposal_for_edit

_WORD_TOC_LINK_RE = re.compile(r"(?<![!\\])\[(?P<label>[^\[\]\r\n]*)\]\(#(?P<anchor>_Toc\d+)\)")
_HTML_TAG_RE = re.compile(r"<[A-Za-z][^<>\r\n]*>")
_ANCHOR_ATTRIBUTE_RE = re.compile(
    r"\b(?i:id|name)\s*=\s*(?:\"(?P<double>_Toc\d+)\"|'(?P<single>_Toc\d+)'|(?P<bare>_Toc\d+))",
)
_REASON = "解除目标锚点不存在的 Word TOC 链接，并保留目录可见文字。"


def _explicit_anchors(markdown: str, protected: RangeIndex) -> frozenset[str]:
    anchors: set[str] = set()
    for tag in _HTML_TAG_RE.finditer(markdown):
        if protected.overlaps(tag.start(), tag.end()):
            continue
        for attribute in _ANCHOR_ATTRIBUTE_RE.finditer(tag.group(0)):
            value = attribute.group("double") or attribute.group("single") or attribute.group("bare")
            anchors.add(value)
    return frozenset(anchors)


def build_m03_modifier() -> Modifier:
    """构造 M03 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        protected = common_protected_ranges(snapshot.markdown)
        anchors = _explicit_anchors(snapshot.markdown, protected)
        proposals: list[ProposedChange] = []
        for match in _WORD_TOC_LINK_RE.finditer(snapshot.markdown):
            if protected.overlaps(match.start(), match.end()):
                continue
            if match.group("anchor") in anchors:
                continue
            proposals.append(
                proposal_for_edit(
                    snapshot,
                    start=match.start(),
                    end=match.end(),
                    replacement=match.group("label"),
                    reason=_REASON,
                )
            )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.unlink_word_toc",
        version="1.0.0",
        parameters={
            "target_pattern": "#_Toc<decimal_digits>",
            "preserve_label": True,
            "anchor_attributes": ("id", "name"),
            "supported_syntax": "single_line_simple_inline_link",
        },
        applicability=(
            "把没有对应显式 HTML id/name 锚点的简单 Word _Toc 行内链接退化为可见文字；"
            "不猜造锚点，不处理嵌套、引用式、带 title 或损坏链接。"
        ),
        propose=propose,
    )
