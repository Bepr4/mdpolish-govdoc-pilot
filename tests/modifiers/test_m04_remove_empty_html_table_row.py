from mdpolish import DocumentSnapshot, Pipeline, RunStatus

from govdoc_pilot.modifiers import build_m04_modifier


def test_m04_metadata_and_multiline_exact_edit() -> None:
    modifier = build_m04_modifier()
    snapshot = DocumentSnapshot("<tr>\r\n \t</tr>")

    proposals = modifier.propose(snapshot)

    assert modifier.modifier_id == "govdoc.remove_empty_html_table_row"
    assert modifier.version == "1.0.0"
    assert modifier.parameters
    assert modifier.applicability
    assert isinstance(proposals, tuple)
    assert len(proposals) == 1
    assert proposals[0].snapshot_sha256 == snapshot.sha256
    assert proposals[0].edits[0].expected_text == "<tr>\r\n \t</tr>"
    assert proposals[0].edits[0].replacement == ""
    edit = proposals[0].edits[0]
    assert edit.snapshot_sha256 == snapshot.sha256
    assert snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text


def test_m04_deletes_only_strict_empty_rows() -> None:
    source = (
        "<table>\r\n<tr></tr>\r\n<tr> \t</tr>\r\n"
        '<tr class="empty"></tr>\r\n<tr><td></td></tr>\r\n<tr><!-- 注释 --></tr>\r\n</table>'
    )
    expected = (
        "<table>\r\n\r\n\r\n"
        '<tr class="empty"></tr>\r\n<tr><td></td></tr>\r\n<tr><!-- 注释 --></tr>\r\n</table>'
    )

    result = Pipeline((build_m04_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert len(result.changes) == 2
    assert Pipeline((build_m04_modifier(),)).transform(expected).changes == ()


def test_m04_preserves_code_comments_and_empty_document() -> None:
    source = "`<tr></tr>`\n```html\n<tr></tr>\n```\n<!-- <tr></tr> -->\n    <tr></tr>\n"
    assert Pipeline((build_m04_modifier(),)).transform(source).output_markdown == source
    assert build_m04_modifier().propose(DocumentSnapshot("")) == ()
