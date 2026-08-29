from mdpolish import DocumentSnapshot, Pipeline, RunStatus

from govdoc_pilot.modifiers import build_m01_modifier


def test_m01_metadata_and_exact_edits() -> None:
    modifier = build_m01_modifier()
    snapshot = DocumentSnapshot("#  \r\n###\r\n")

    proposals = modifier.propose(snapshot)

    assert modifier.modifier_id == "govdoc.remove_empty_atx_heading"
    assert modifier.version == "1.0.0"
    assert modifier.parameters
    assert modifier.applicability
    assert isinstance(proposals, tuple)
    assert [edit.expected_text for proposal in proposals for edit in proposal.edits] == ["#  ", "###"]
    assert all(proposal.snapshot_sha256 == snapshot.sha256 for proposal in proposals)
    assert all(
        edit.snapshot_sha256 == snapshot.sha256
        and snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text
        for proposal in proposals
        for edit in proposal.edits
    )


def test_m01_preserves_line_endings_and_protected_contexts() -> None:
    source = (
        "#  \r\n# 标题\r###\n"
        "```md\r\n#\r\n```\r\n"
        "    ##\r\n<!--\r\n#\r\n-->\r\n"
    )
    expected = (
        "\r\n# 标题\r\n"
        "```md\r\n#\r\n```\r\n"
        "    ##\r\n<!--\r\n#\r\n-->\r\n"
    )

    result = Pipeline((build_m01_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert [change.before for change in result.changes] == ["#  ", "###"]
    assert Pipeline((build_m01_modifier(),)).transform(expected).changes == ()
    assert build_m01_modifier().propose(DocumentSnapshot("")) == ()


def test_m01_preserves_nonempty_and_invalid_hash_lines() -> None:
    source = "#######\n# 正文\n文字 #\n"
    assert Pipeline((build_m01_modifier(),)).transform(source).output_markdown == source
