from __future__ import annotations

from pathlib import Path

import pytest
from mdpolish import DocumentSnapshot, Modifier, Pipeline, ProposedChange, RunStatus
from mdpolish.review import parse_json_report

import govdoc_pilot.__main__ as runner
from govdoc_pilot.govdoc_pipeline import build_pipeline


def test_empty_pipeline_preserves_markdown() -> None:
    markdown = "第一行\r\n\r\n第二行\r\n"

    result = build_pipeline().transform(markdown)

    assert result.status is RunStatus.SUCCESS
    assert result.output_markdown == markdown
    assert result.modifiers == ()
    assert result.changes == ()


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
        assert parsed["counts"]["modifier_count"] == 0
        assert parsed["counts"]["change_count"] == 0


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

    exit_code = runner.main(input_root=input_root, artifact_root=artifact_root)

    assert exit_code == 1
    assert (artifact_root / "cleaned" / "002" / "uploads" / "good.md").exists()
    assert all(not path.exists() for path in stale_paths.all())
