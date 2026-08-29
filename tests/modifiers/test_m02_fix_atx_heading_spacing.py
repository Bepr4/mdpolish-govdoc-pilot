from mdpolish import DocumentSnapshot, Pipeline, RunStatus

from govdoc_pilot.modifiers import build_m02_modifier


def test_m02_metadata_and_insertions() -> None:
    modifier = build_m02_modifier()
    snapshot = DocumentSnapshot("#标题\n##（说明）\n")

    proposals = modifier.propose(snapshot)

    assert modifier.modifier_id == "govdoc.fix_atx_heading_spacing"
    assert modifier.version == "1.0.0"
    assert modifier.parameters
    assert modifier.applicability
    assert isinstance(proposals, tuple)
    assert [edit.expected_text for proposal in proposals for edit in proposal.edits] == ["", ""]
    assert [edit.replacement for proposal in proposals for edit in proposal.edits] == [" ", " "]
    assert all(proposal.snapshot_sha256 == snapshot.sha256 for proposal in proposals)
    assert all(
        edit.snapshot_sha256 == snapshot.sha256
        and snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text
        for proposal in proposals
        for edit in proposal.edits
    )


def test_m02_fixes_approved_prefixes_and_preserves_line_endings() -> None:
    source = "#标题\r\n##（说明）\r###“引语”\n####《文件》"
    expected = "# 标题\r\n## （说明）\r### “引语”\n#### 《文件》"

    result = Pipeline((build_m02_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert len(result.changes) == 4
    assert Pipeline((build_m02_modifier(),)).transform(expected).changes == ()


def test_m02_preserves_ambiguous_and_protected_candidates() -> None:
    source = (
        "#1编号\n#[链接]\n#######标题\n# 已有空格\n"
        "`#代码`\n    #缩进代码\n```\n#围栏代码\n```\n<!-- #注释 -->\n"
    )

    assert Pipeline((build_m02_modifier(),)).transform(source).output_markdown == source
    assert build_m02_modifier().propose(DocumentSnapshot("")) == ()
