from __future__ import annotations

from pathlib import Path

import pytest
from mdpolish import (
    DocumentSnapshot,
    Modifier,
    Pipeline,
    ProposedChange,
    RunStatus,
    TextEdit,
    TextSpan,
)
from mdpolish.review import parse_json_report

import govdoc_pilot.__main__ as runner
from govdoc_pilot.govdoc_pipeline import build_pipeline


def test_pipeline_preserves_clean_markdown_and_has_fixed_modifier_order() -> None:
    markdown = "第一行\r\n\r\n第二行\r\n"

    result = build_pipeline().transform(markdown)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == markdown
    assert tuple(modifier.modifier_id for modifier in result.modifiers) == (
        "govdoc.unwrap_center_div",
        "govdoc.remove_known_template_pollution",
        "govdoc.remove_repeated_latex_visual",
        "govdoc.remove_visual_fill",
        "govdoc.remove_low_diversity_cycle",
        "govdoc.remove_repeated_html_table_rows",
        "govdoc.remove_high_confidence_toc_blocks",
        "govdoc.unescape_plain_punctuation",
        "govdoc.unescape_hyphen",
    )
    assert tuple(modifier.version for modifier in result.modifiers) == (
        "1.0.0",
        "2.0.0",
        "2.0.0",
        "2.0.0",
        "2.0.0",
        "1.0.0",
        "1.0.0",
        "1.0.0",
        "1.0.0",
    )
    assert result.changes == ()


def test_pipeline_combines_nine_core_modifiers_and_is_idempotent() -> None:
    repeated_row = "<tr><td>" + "表格" * 25 + "</td></tr>"
    source = (
        '<div align="center">The steps are:</div>\r\n'
        + r"\rightarrow " * 50
        + "\r\n"
        + "." * 500
        + "\r\n"
        + "甲乙" * 250
        + "\r\n"
        + "<table>\r\n"
        + (repeated_row + "\r\n") * 10
        + "</table>\r\n"
        + "# 目录\r\n"
        + "投标函......1\r\n"
        + "资格文件......2\r\n"
        + "技术方案......3\r\n"
        + "代号 A\\~1\r\n"
        "编号 A\\-1\r\n"
    )
    expected = (
        "\r\n"
        "\r\n"
        "\r\n"
        "\r\n"
        + "<table>\r\n"
        + repeated_row
        + "\r\n\r\n</table>\r\n"
        + "\r\n"
        + "代号 A~1\r\n"
        "编号 A-1\r\n"
    )

    result = build_pipeline().transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == expected
    assert tuple(dict.fromkeys(change.modifier_id for change in result.changes)) == (
        "govdoc.unwrap_center_div",
        "govdoc.remove_known_template_pollution",
        "govdoc.remove_repeated_latex_visual",
        "govdoc.remove_visual_fill",
        "govdoc.remove_low_diversity_cycle",
        "govdoc.remove_repeated_html_table_rows",
        "govdoc.remove_high_confidence_toc_blocks",
        "govdoc.unescape_plain_punctuation",
        "govdoc.unescape_hyphen",
    )
    rerun = build_pipeline().transform(expected)
    assert rerun.status is RunStatus.SUCCESS
    assert rerun.changes == ()
    assert rerun.residual_proposals == ()


def test_pipeline_preserves_inputs_only_targeted_by_retained_inactive_modifiers() -> None:
    source = (
        "#  \n"
        "#标题\n"
        "[目录](#_Toc123)\n"
        "<tr></tr>\n"
        "<table><tr></tr><tr><td>甲</td></tr></table>\n"
        "正文\u00a0分隔\u200b\n"
        "# ![虚构图片](images/example.png)\n"
    )

    result = build_pipeline().transform(source)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == source
    assert result.changes == ()
    assert result.residual_proposals == ()


def test_discovers_only_direct_lowercase_markdown_files(tmp_path: Path) -> None:
    expected = tmp_path / "001" / "uploads" / "document.md"
    expected.parent.mkdir(parents=True)
    expected.write_text("正文\n", encoding="utf-8")
    (expected.parent / "document.MD").write_text("不匹配\n", encoding="utf-8")
    nested = expected.parent / "nested"
    nested.mkdir()
    (nested / "nested.md").write_text("不递归\n", encoding="utf-8")
    (tmp_path / "001" / "README.md").write_text("说明\n", encoding="utf-8")
    symlink = expected.parent / "linked.md"
    symlink.symlink_to(expected)

    assert runner.discover_markdown(tmp_path) == (expected,)


def test_artifact_paths_preserve_case_and_uploads(tmp_path: Path) -> None:
    input_root = tmp_path / "compare"
    input_path = input_root / "001" / "uploads" / "same.md"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"

    paths = runner._artifact_paths(input_path, input_root, artifact_root)

    assert paths.cleaned == artifact_root / "cleaned" / "001" / "uploads" / "same.md"
    assert paths.report == artifact_root / "reports" / "001" / "uploads" / "same.review.md"
    assert paths.json == artifact_root / "json" / "001" / "uploads" / "same.review.json"


def test_read_and_write_preserve_crlf(tmp_path: Path) -> None:
    source = tmp_path / "source.md"
    output = tmp_path / "nested" / "output.md"
    raw = b"first\r\n\r\nsecond\r\n"
    source.write_bytes(raw)

    markdown = runner._read_markdown(source)
    runner._write_text(output, markdown)

    assert output.read_bytes() == raw


def test_no_input_preserves_previous_json_all_view(tmp_path: Path) -> None:
    input_root = tmp_path / "compare"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    previous = artifact_root / "json-all" / "previous.review.json"
    previous.parent.mkdir(parents=True)
    previous.write_text("旧完整视图\n", encoding="utf-8")

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 1
    assert previous.read_text(encoding="utf-8") == "旧完整视图\n"


def test_main_writes_collision_free_official_review_outputs(tmp_path: Path) -> None:
    input_root = tmp_path / "compare"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    for case, markdown in (("001", "甲\n"), ("002", "乙\n")):
        path = input_root / case / "uploads" / "same.md"
        path.parent.mkdir(parents=True)
        path.write_text(markdown, encoding="utf-8", newline="")

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 0
    for case, markdown in (("001", "甲\n"), ("002", "乙\n")):
        relative_parent = Path(case) / "uploads"
        cleaned = artifact_root / "cleaned" / relative_parent / "same.md"
        report = artifact_root / "reports" / relative_parent / "same.review.md"
        json = artifact_root / "json" / relative_parent / "same.review.json"
        assert cleaned.read_text(encoding="utf-8") == markdown
        assert report.exists()
        parsed = parse_json_report(json.read_text(encoding="utf-8"), expected_detail="full")
        assert parsed["status"] == "success"
        assert parsed["counts"]["modifier_count"] == 9
        assert parsed["counts"]["change_count"] == 0

    aggregate = artifact_root / "json-all"
    assert tuple(path.name for path in sorted(aggregate.iterdir())) == (
        "001__same.review.json",
        "002__same.review.json",
    )
    for case in ("001", "002"):
        aggregate_json = aggregate / f"{case}__same.review.json"
        authoritative_json = artifact_root / "json" / case / "uploads" / "same.review.json"
        assert aggregate_json.is_file()
        assert not aggregate_json.is_symlink()
        assert aggregate_json.samefile(authoritative_json)


def test_failed_document_does_not_block_successful_document(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    input_root = tmp_path / "compare"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    bad = input_root / "001" / "uploads" / "bad.md"
    good = input_root / "002" / "uploads" / "good.md"
    for path, markdown in ((good, "正常\n"), (bad, "[FAIL]\n")):
        path.parent.mkdir(parents=True)
        path.write_text(markdown, encoding="utf-8")

    stale_cleaned = artifact_root / "cleaned" / "001" / "uploads" / "bad.md"
    stale_cleaned.parent.mkdir(parents=True)
    stale_cleaned.write_text("旧结果\n", encoding="utf-8")

    def fail_on_marker(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        if "[FAIL]" in snapshot.markdown:
            raise RuntimeError("synthetic failure")
        return ()

    pipeline = Pipeline(
        (
            Modifier(
                modifier_id="test.fail_on_marker",
                version="1.0.0",
                parameters={},
                applicability="仅用于验证逐文档失败隔离",
                propose=fail_on_marker,
            ),
        )
    )
    monkeypatch.setattr(runner, "build_pipeline", lambda: pipeline)

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 1
    assert (artifact_root / "cleaned" / "002" / "uploads" / "good.md").exists()
    assert not stale_cleaned.exists()
    failed_json = artifact_root / "json" / "001" / "uploads" / "bad.review.json"
    parsed = parse_json_report(failed_json.read_text(encoding="utf-8"), expected_detail="full")
    assert parsed["status"] == "failed"
    assert tuple(path.name for path in sorted((artifact_root / "json-all").iterdir())) == (
        "001__bad.review.json",
        "002__good.review.json",
    )


def test_read_failure_removes_stale_outputs_and_continues(tmp_path: Path) -> None:
    input_root = tmp_path / "compare"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    bad = input_root / "001" / "uploads" / "bad.md"
    good = input_root / "002" / "uploads" / "good.md"
    good.parent.mkdir(parents=True)
    bad.parent.mkdir(parents=True)
    good.write_text("正常\n", encoding="utf-8")
    bad.write_bytes(b"\xff\xfe")

    stale_paths = runner._artifact_paths(bad, input_root, artifact_root)
    for path in stale_paths.all():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("旧结果\n", encoding="utf-8")
    stale_aggregate = artifact_root / "json-all" / "stale.review.json"
    stale_aggregate.parent.mkdir(parents=True)
    stale_aggregate.write_text("旧聚合结果\n", encoding="utf-8")

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 1
    assert (artifact_root / "cleaned" / "002" / "uploads" / "good.md").exists()
    assert all(not path.exists() for path in stale_paths.all())
    aggregate_files = tuple((artifact_root / "json-all").iterdir())
    assert tuple(path.name for path in aggregate_files) == ("002__good.review.json",)
    assert aggregate_files[0].samefile(
        artifact_root / "json" / "002" / "uploads" / "good.review.json"
    )


def test_unstable_document_json_is_in_json_all(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    input_root = tmp_path / "compare"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    source = input_root / "001" / "uploads" / "unstable.md"
    source.parent.mkdir(parents=True)
    source.write_text("正文\n", encoding="utf-8")

    def always_insert(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        return (
            ProposedChange(
                snapshot_sha256=snapshot.sha256,
                reason="仅用于验证不稳定评审产物",
                edits=(
                    TextEdit(
                        snapshot_sha256=snapshot.sha256,
                        span=TextSpan(0, 0),
                        expected_text="",
                        replacement="前缀",
                    ),
                ),
            ),
        )

    pipeline = Pipeline(
        (
            Modifier(
                modifier_id="test.always_insert",
                version="1.0.0",
                parameters={},
                applicability="仅用于验证不稳定评审产物",
                propose=always_insert,
            ),
        )
    )
    monkeypatch.setattr(runner, "build_pipeline", lambda: pipeline)

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 1
    authoritative = artifact_root / "json" / "001" / "uploads" / "unstable.review.json"
    aggregate = artifact_root / "json-all" / "001__unstable.review.json"
    parsed = parse_json_report(authoritative.read_text(encoding="utf-8"), expected_detail="full")
    assert parsed["status"] == "unstable"
    assert aggregate.samefile(authoritative)
    assert not (artifact_root / "cleaned" / "001" / "uploads" / "unstable.md").exists()


def test_json_all_name_collision_preserves_previous_complete_view(tmp_path: Path) -> None:
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    first = artifact_root / "json" / "a" / "uploads" / "b__c.review.json"
    second = artifact_root / "json" / "a__b" / "uploads" / "c.review.json"
    for path in (first, second):
        path.parent.mkdir(parents=True)
        path.write_text("{}\n", encoding="utf-8")
    previous = artifact_root / "json-all" / "previous.review.json"
    previous.parent.mkdir(parents=True)
    previous.write_text("旧完整视图\n", encoding="utf-8")

    with pytest.raises(ValueError, match="平面文件名冲突"):
        runner._rebuild_json_all((first, second), artifact_root)

    assert previous.read_text(encoding="utf-8") == "旧完整视图\n"
    assert not tuple(artifact_root.glob(".json-all-*"))


def test_json_all_hardlink_failure_preserves_previous_complete_view(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    source = artifact_root / "json" / "001" / "uploads" / "source.review.json"
    source.parent.mkdir(parents=True)
    source.write_text("{}\n", encoding="utf-8")
    previous = artifact_root / "json-all" / "previous.review.json"
    previous.parent.mkdir(parents=True)
    previous.write_text("旧完整视图\n", encoding="utf-8")

    def fail_hardlink(_source: Path, _destination: Path) -> None:
        raise OSError("synthetic hardlink failure")

    monkeypatch.setattr(runner.os, "link", fail_hardlink)

    with pytest.raises(OSError, match="synthetic hardlink failure"):
        runner._rebuild_json_all((source,), artifact_root)

    assert previous.read_text(encoding="utf-8") == "旧完整视图\n"
    assert not tuple(artifact_root.glob(".json-all-*"))


def test_json_all_publish_failure_restores_previous_complete_view(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    source = artifact_root / "json" / "001" / "uploads" / "source.review.json"
    source.parent.mkdir(parents=True)
    source.write_text("{}\n", encoding="utf-8")
    previous = artifact_root / "json-all" / "previous.review.json"
    previous.parent.mkdir(parents=True)
    previous.write_text("旧完整视图\n", encoding="utf-8")
    original_rename = Path.rename

    def fail_staging_publish(path: Path, target: Path) -> Path:
        if path.name == "json-all" and path.parent.name.startswith(".json-all-build-"):
            raise OSError("synthetic publish failure")
        return original_rename(path, target)

    monkeypatch.setattr(Path, "rename", fail_staging_publish)

    with pytest.raises(OSError, match="synthetic publish failure"):
        runner._rebuild_json_all((source,), artifact_root)

    assert previous.read_text(encoding="utf-8") == "旧完整视图\n"
    assert not tuple(artifact_root.glob(".json-all-*"))


def test_main_returns_nonzero_when_json_all_rebuild_fails(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    input_root = tmp_path / "compare"
    artifact_root = tmp_path / "artifacts" / "v0.7.0"
    source = input_root / "001" / "uploads" / "document.md"
    source.parent.mkdir(parents=True)
    source.write_text("正文\n", encoding="utf-8")

    def fail_rebuild(_json_paths: tuple[Path, ...], _artifact_root: Path) -> None:
        raise OSError("synthetic aggregate failure")

    monkeypatch.setattr(runner, "_rebuild_json_all", fail_rebuild)

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 1
    assert (artifact_root / "cleaned" / "001" / "uploads" / "document.md").exists()
    assert (artifact_root / "reports" / "001" / "uploads" / "document.review.md").exists()
    assert (artifact_root / "json" / "001" / "uploads" / "document.review.json").exists()
