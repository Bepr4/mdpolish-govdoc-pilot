from mdpolish import DocumentSnapshot, Pipeline, RunStatus

from govdoc_pilot.modifiers import build_m16_modifier


def test_m16_metadata_and_removes_complete_image_with_alt() -> None:
    modifier = build_m16_modifier()
    snapshot = DocumentSnapshot("前![替代文字](images/sample.png)后")

    proposals = modifier.propose(snapshot)

    assert modifier.modifier_id == "govdoc.remove_markdown_image"
    assert modifier.version == "1.0.0"
    assert modifier.parameters
    assert modifier.applicability
    assert isinstance(proposals, tuple)
    assert len(proposals) == 1
    assert proposals[0].snapshot_sha256 == snapshot.sha256
    assert proposals[0].edits[0].expected_text == "![替代文字](images/sample.png)"
    assert proposals[0].edits[0].replacement == ""
    edit = proposals[0].edits[0]
    assert edit.snapshot_sha256 == snapshot.sha256
    assert snapshot.markdown[edit.span.start : edit.span.end] == edit.expected_text


def test_m16_removes_three_approved_target_types() -> None:
    source = (
        "甲![相对](../images/a.png)乙\r\n"
        "![占位](data:image/png;base64...)\r"
        "![定位](render?page=2&bbox=1,2,3,4)\n"
    )
    expected = "甲乙\r\n\r\n"

    result = Pipeline((build_m16_modifier(),)).transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert len(result.changes) == 3
    assert Pipeline((build_m16_modifier(),)).transform(expected).changes == ()


def test_m16_preserves_supported_assets_and_unsupported_syntax() -> None:
    source = (
        "![远程](https://example.invalid/a.png)\n"
        "![真实数据](data:image/png;base64,QUJD)\n"
        "![绝对路径](/images/a.png)\n"
        "![引用][asset]\n[asset]: images/a.png\n"
        '<img src="images/a.png">\n'
        "![嵌套 [文字]](images/a.png)\n"
        "\\![转义语法](images/a.png)\n"
        "`![代码](images/a.png)`\n```\n![围栏](images/a.png)\n```\n"
        "<!-- ![注释](images/a.png) -->\n"
    )

    assert Pipeline((build_m16_modifier(),)).transform(source).output_markdown == source
    assert build_m16_modifier().propose(DocumentSnapshot("")) == ()
