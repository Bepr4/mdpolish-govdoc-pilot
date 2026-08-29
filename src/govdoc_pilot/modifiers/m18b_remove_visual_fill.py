"""M18b：删除灾难性视觉填充行。"""

from __future__ import annotations

from mdpolish import DocumentSnapshot, Modifier, ProposedChange

from ._pollution_support import fill_spans, pollution_lines, proposal_for_pollution_spans
from ._support import proposal_for_edit

_FILL_CHARACTERS = frozenset(".·…_-–—~＊*•●○▪▫□■─━ \t")
_MINIMUM_SPAN_LENGTH = 500
_MINIMUM_COVERAGE = 0.95
_REASON = "M18b：删除灾难性点线或视觉填充主导的行。"


def _longest_fill_span(text: str) -> tuple[int, int]:
    best_start = 0
    best_end = 0
    current_start: int | None = None
    for position in range(len(text) + 1):
        is_fill = position < len(text) and text[position] in _FILL_CHARACTERS
        if is_fill:
            if current_start is None:
                current_start = position
            continue
        if current_start is not None and position - current_start > best_end - best_start:
            best_start, best_end = current_start, position
        current_start = None
    return best_start, best_end


def build_m18b_modifier() -> Modifier:
    """构造 M18b Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        proposals: list[ProposedChange] = []
        for line in pollution_lines(snapshot.markdown):
            if len(line.body) < _MINIMUM_SPAN_LENGTH:
                continue
            start, end = _longest_fill_span(line.body)
            span_length = end - start
            if span_length < _MINIMUM_SPAN_LENGTH:
                continue
            if span_length / len(line.body) < _MINIMUM_COVERAGE:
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
        modifier_id="govdoc.remove_visual_fill",
        version="1.0.0",
        parameters={
            "fill_characters": tuple(sorted(_FILL_CHARACTERS)),
            "minimum_span_length": _MINIMUM_SPAN_LENGTH,
            "minimum_line_coverage": _MINIMUM_COVERAGE,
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
            "删除批准视觉填充字符连续范围至少 500 字符且覆盖正文至少 95% 的完整行内容；"
            "保留普通目录点线、短占位、代码、HTML、表格、链接、图片和未达到全部门槛的内容。"
        ),
        propose=propose,
    )


def build_m18b_v2_candidate_modifier() -> Modifier:
    """构造只供 0009 第一阶段独立审计的 M18b v2 候选。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        proposals: list[ProposedChange] = []
        for line in pollution_lines(snapshot.markdown, support_ordered_list=True):
            spans = fill_spans(
                line.body,
                fill_characters=_FILL_CHARACTERS,
                minimum_span_length=_MINIMUM_SPAN_LENGTH,
            )
            if not spans:
                continue
            proposals.append(
                proposal_for_pollution_spans(
                    snapshot,
                    line=line,
                    body_spans=spans,
                    rule_id="M18b",
                    evidence_type="灾难性视觉填充区间",
                )
            )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.remove_visual_fill",
        version="2.0.0",
        parameters={
            "fill_characters": tuple(sorted(_FILL_CHARACTERS)),
            "minimum_span_length": _MINIMUM_SPAN_LENGTH,
            "select_all_non_overlapping_spans": True,
            "residue_without_text": ("whitespace", "unicode_punctuation", "unicode_symbol"),
            "supported_line_wrappers": (
                "plain",
                "atx_heading",
                "unordered_list",
                "ordered_list",
            ),
            "protected_contexts": (
                "code",
                "html_comment",
                "html_table_block",
                "gfm_table_candidate",
                "html_tag",
                "markdown_link",
                "markdown_image",
                "blockquote",
                "unsupported_markdown_wrapper",
            ),
            "edit_policy": "delete_spans_then_classify_residue",
            "preserve_line_ending": True,
        },
        applicability=(
            "删除批准视觉填充字符组成且长度至少 500 字符的全部最大连续区间；保留区间外正文，"
            "仅在正文为空、纯空白或纯 Unicode 标点/符号时删除完整行内容。"
        ),
        propose=propose,
    )
