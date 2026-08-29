from mdpolish import DocumentSnapshot, Pipeline, RunStatus

from govdoc_pilot.modifiers import build_m03_modifier


def test_m03_metadata_and_exact_label_replacement() -> None:
    modifier = build_m03_modifier()
    snapshot = DocumentSnapshot("[第一节](#_Toc123)\r\n[第二节](#_Toc456)\r\n")

    proposals = modifier.propose(snapshot)

    assert modifier.modifier_id == "govdoc.unlink_word_toc"
    assert modifier.version == "1.0.0"
    assert modifier.parameters
    assert modifier.applicability
    assert isinstance(proposals, tuple)
    assert [edit.expected_text for proposal in proposals for edit in proposal.edits] == [
        "[第一节](#_Toc123)",
        "[第二节](#_Toc456)",
    ]
    assert [edit.replacement for proposal in proposals for edit in proposal.edits] == ["第一节", "第二节"]
    assert all(proposal.snapshot_sha256 == snapshot.sha256 for proposal in proposals)
    assert all(
        edit.snapshot_sha256 == snapshot.sha256
        and snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text
        for proposal in proposals
        for edit in proposal.edits
    )


def test_m03_preserves_existing_anchor_and_unsupported_links() -> None:
    source = (
        "[删除链接](#_Toc123) [保留链接](#_Toc456)\r\n"
        '<a id="_Toc456"></a>\r\n'
        "[普通](#section) [带标题](#_Toc789 \"标题\") ![图片](#_Toc111)\r\n"
        "\\[转义文字](#_Toc555)\r\n"
        "`[代码](#_Toc222)`\r\n```\r\n[围栏](#_Toc333)\r\n```\r\n"
        "<!-- [注释](#_Toc444) -->\r\n"
    )
    expected = source.replace("[删除链接](#_Toc123)", "删除链接")

    result = Pipeline((build_m03_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert len(result.changes) == 1
    assert Pipeline((build_m03_modifier(),)).transform(expected).changes == ()
    assert build_m03_modifier().propose(DocumentSnapshot("")) == ()
