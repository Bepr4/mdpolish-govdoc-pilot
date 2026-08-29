from mdpolish import DocumentSnapshot, Pipeline, RunStatus

from govdoc_pilot.modifiers import build_m08_modifier


def test_m08_metadata_and_one_proposal_per_codepoint() -> None:
    modifier = build_m08_modifier()
    snapshot = DocumentSnapshot("甲\u00a0乙\u200b丙")

    proposals = modifier.propose(snapshot)

    assert modifier.modifier_id == "govdoc.normalize_special_spaces"
    assert modifier.version == "1.0.0"
    assert modifier.parameters
    assert modifier.applicability
    assert isinstance(proposals, tuple)
    assert len(proposals) == 2
    assert [edit.expected_text for proposal in proposals for edit in proposal.edits] == ["\u00a0", "\u200b"]
    assert [edit.replacement for proposal in proposals for edit in proposal.edits] == [" ", ""]
    assert all(proposal.snapshot_sha256 == snapshot.sha256 for proposal in proposals)
    assert all(
        edit.snapshot_sha256 == snapshot.sha256
        and snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text
        for proposal in proposals
        for edit in proposal.edits
    )


def test_m08_normalizes_visible_text_and_preserves_line_endings() -> None:
    source = "标题\u00a0文字\r\n- 列表\u200b内容\r引用\u00a0内容\n"
    expected = "标题 文字\r\n- 列表内容\r引用 内容\n"

    result = Pipeline((build_m08_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert len(result.changes) == 3
    assert Pipeline((build_m08_modifier(),)).transform(expected).changes == ()


def test_m08_preserves_code_tables_targets_math_and_html() -> None:
    source = (
        "`甲\u00a0乙` $甲\u00a0乙$ \\(甲\u200b乙\\) [链接](a\u00a0b)\n"
        '<span title="甲\u00a0乙">可见</span>\n'
        "| 甲\u00a0乙 |\n"
        "<table>\n<tr><td>甲\u200b乙</td></tr>\n</table>\n"
        "```\n甲\u00a0乙\n```\n    甲\u200b乙\n<!-- 甲\u00a0乙 -->\n"
        "$未闭合 甲\u00a0乙\n"
    )

    assert Pipeline((build_m08_modifier(),)).transform(source).output_markdown == source
    assert build_m08_modifier().propose(DocumentSnapshot("")) == ()
