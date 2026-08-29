from mdpolish import DocumentSnapshot, Pipeline, RunStatus
from mdpolish.modifiers import html_table_layout

from govdoc_pilot.modifiers import build_m06_modifier


def test_m06_is_the_unmodified_upstream_modifier() -> None:
    modifier = build_m06_modifier()
    upstream = html_table_layout()

    assert modifier.modifier_id == upstream.modifier_id == "markdown.html_table_layout"
    assert modifier.version == upstream.version == "1.0.1"
    assert modifier.parameters == upstream.parameters
    assert modifier.applicability == upstream.applicability
    snapshot = DocumentSnapshot("<table><tr><td>甲</td></tr></table>\n")
    proposals = modifier.propose(snapshot)
    assert isinstance(proposals, tuple)
    assert proposals == upstream.propose(snapshot)
    assert all(
        proposal.snapshot_sha256 == snapshot.sha256
        and all(
            edit.snapshot_sha256 == snapshot.sha256
            and snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text
            for edit in proposal.edits
        )
        for proposal in proposals
    )


def test_m06_formats_only_supported_single_line_table() -> None:
    source = "<table><tr><td>甲</td><td>乙</td></tr></table>\r\n"
    expected = "<table>\r\n  <tr><td>甲</td><td>乙</td></tr>\r\n</table>\r\n"

    result = Pipeline((build_m06_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert len(result.changes) == 1
    assert Pipeline((build_m06_modifier(),)).transform(expected).changes == ()


def test_m06_preserves_multiline_damaged_mixed_endings_and_empty_document() -> None:
    cases = (
        "<table>\n<tr><td>甲</td></tr>\n</table>\n",
        "<table><tr><td>甲</tr></table>\n",
        "甲\r\n<table><tr><td>乙</td></tr></table>\n",
        "",
    )
    for source in cases:
        assert build_m06_modifier().propose(DocumentSnapshot(source)) == ()
