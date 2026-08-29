"""M18a：删除短周期片段主导的退化循环行。"""

from __future__ import annotations

from mdpolish import DocumentSnapshot, Modifier, ProposedChange

from ._pollution_support import maximal_periodic_span, pollution_lines
from ._support import proposal_for_edit

_MINIMUM_UNIT_LENGTH = 1
_MAXIMUM_UNIT_LENGTH = 20
_MINIMUM_REPETITIONS = 10
_MINIMUM_SPAN_LENGTH = 500
_MINIMUM_COVERAGE = 0.95
_REASON = "M18a：删除短周期片段主导的退化循环行。"


def build_m18a_modifier() -> Modifier:
    """构造 M18a Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        proposals: list[ProposedChange] = []
        for line in pollution_lines(snapshot.markdown):
            if len(line.body) < _MINIMUM_SPAN_LENGTH:
                continue
            span = maximal_periodic_span(
                line.body,
                minimum_unit_length=_MINIMUM_UNIT_LENGTH,
                maximum_unit_length=_MAXIMUM_UNIT_LENGTH,
                minimum_repetitions=_MINIMUM_REPETITIONS,
            )
            if span is None or span.length < _MINIMUM_SPAN_LENGTH:
                continue
            if span.length / len(line.body) < _MINIMUM_COVERAGE:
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
        modifier_id="govdoc.remove_low_diversity_cycle",
        version="1.0.0",
        parameters={
            "minimum_unit_length": _MINIMUM_UNIT_LENGTH,
            "maximum_unit_length": _MAXIMUM_UNIT_LENGTH,
            "minimum_repetitions": _MINIMUM_REPETITIONS,
            "minimum_span_length": _MINIMUM_SPAN_LENGTH,
            "minimum_line_coverage": _MINIMUM_COVERAGE,
            "tie_break": ("longer_span", "shorter_unit", "earlier_start"),
            "unicode_normalization": None,
            "supported_line_wrappers": ("plain", "atx_heading", "unordered_list"),
            "protected_contexts": (
                "code",
                "html_comment",
                "html_table_block",
                "gfm_table_candidate",
                "html_tag",
                "markdown_link",
                "markdown_image",
                "unsupported_markdown_wrapper",
            ),
            "delete_full_line_content": True,
            "preserve_line_ending": True,
        },
        applicability=(
            "删除由 1—20 字符固定周期连续循环至少 10 次、范围至少 500 字符且覆盖正文至少 95% 的完整行内容；"
            "保留代码、HTML、表格、链接、图片、未达到全部门槛和非连续重复内容。"
        ),
        propose=propose,
    )
