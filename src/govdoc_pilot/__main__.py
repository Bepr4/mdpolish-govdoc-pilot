"""只读处理已授权的 GovDoc Markdown，并把结果写入 artifacts。"""

from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import tempfile

from mdpolish import RunStatus
from mdpolish.review import (
    ReviewBuildError,
    ReviewProjectionError,
    build_review_document,
    render_json_report,
    render_markdown_report,
)

from govdoc_pilot.govdoc_pipeline import build_pipeline

INPUT_ROOT = Path("/home/lihaoze/gov_test_data/compare")
ARTIFACT_ROOT = Path("artifacts/v0.7.0")


@dataclass(frozen=True)
class _ArtifactPaths:
    cleaned: Path
    report: Path
    json: Path

    def all(self) -> tuple[Path, Path, Path]:
        """返回该文档的全部可再生产物路径。"""
        return self.cleaned, self.report, self.json


def discover_markdown(input_root: Path) -> tuple[Path, ...]:
    """只发现一个 case 的 uploads 目录直属 Markdown 普通文件。"""
    return tuple(
        sorted(
            path
            for path in input_root.glob("*/uploads/*.md")
            if path.is_file() and not path.is_symlink()
        )
    )


def _artifact_paths(input_path: Path, input_root: Path, artifact_root: Path) -> _ArtifactPaths:
    relative_path = input_path.relative_to(input_root)
    review_path = relative_path.with_suffix(".review.md")
    json_path = relative_path.with_suffix(".review.json")
    return _ArtifactPaths(
        cleaned=artifact_root / "cleaned" / relative_path,
        report=artifact_root / "reports" / review_path,
        json=artifact_root / "json" / json_path,
    )


def _read_markdown(path: Path) -> str:
    # newline="" 防止 Python 在读取时自动转换原始换行。
    with path.open("r", encoding="utf-8", newline="") as stream:
        return stream.read()


def _write_text(path: Path, text: str) -> None:
    # 原样写入 mdpolish 返回的字符串，不做第二次换行转换。
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        stream.write(text)


def _remove_outputs(paths: _ArtifactPaths) -> None:
    # 只清理当前文档映射到当前版本目录的可再生产旧文件。
    for path in paths.all():
        path.unlink(missing_ok=True)


def _json_all_name(json_path: Path, artifact_root: Path) -> str:
    """把权威 JSON 路径转换为可读且可检查冲突的平面名称。"""
    json_root = artifact_root / "json"
    try:
        relative_path = json_path.relative_to(json_root)
    except ValueError as error:
        raise ValueError(f"JSON 不在权威目录中：{json_path}") from error
    if len(relative_path.parts) != 3 or relative_path.parts[1] != "uploads":
        raise ValueError(f"JSON 路径不符合 <case>/uploads/<name>：{json_path}")
    case_name, _, file_name = relative_path.parts
    if not file_name.endswith(".review.json"):
        raise ValueError(f"JSON 文件名不是 full review JSON：{json_path}")
    return f"{case_name}__{file_name}"


def _publish_json_all(staging: Path, target: Path, artifact_root: Path) -> None:
    """发布完整的新视图；失败时尽力恢复上一个完整目录。"""
    if target.is_symlink() or (target.exists() and not target.is_dir()):
        raise ValueError(f"json-all 目标必须是普通目录：{target}")

    backup_root = Path(tempfile.mkdtemp(prefix=".json-all-backup-", dir=artifact_root))
    backup = backup_root / "json-all"
    previous_moved = False
    try:
        if target.exists():
            target.rename(backup)
            previous_moved = True
        try:
            staging.rename(target)
        except OSError:
            if previous_moved and not target.exists():
                backup.rename(target)
                previous_moved = False
            raise
        if previous_moved:
            shutil.rmtree(backup)
            previous_moved = False
    finally:
        if previous_moved and not target.exists() and backup.exists():
            backup.rename(target)
        if backup_root.exists():
            shutil.rmtree(backup_root)


def _rebuild_json_all(json_paths: tuple[Path, ...], artifact_root: Path) -> None:
    """使用本轮权威 JSON 原子重建前端平面硬链接视图。"""
    artifact_root.mkdir(parents=True, exist_ok=True)
    staging_root = Path(tempfile.mkdtemp(prefix=".json-all-build-", dir=artifact_root))
    staging = staging_root / "json-all"
    staging.mkdir()
    try:
        named_sources: list[tuple[str, Path]] = []
        names: set[str] = set()
        for json_path in sorted(json_paths):
            if json_path.is_symlink() or not json_path.is_file():
                raise ValueError(f"权威 JSON 必须是普通文件：{json_path}")
            name = _json_all_name(json_path, artifact_root)
            if name in names:
                raise ValueError(f"json-all 平面文件名冲突：{name}")
            names.add(name)
            named_sources.append((name, json_path))

        for name, source in named_sources:
            destination = staging / name
            os.link(source, destination)
            if destination.is_symlink() or not destination.is_file() or not destination.samefile(source):
                raise OSError(f"json-all 硬链接校验失败：{destination}")

        if len(tuple(staging.iterdir())) != len(named_sources):
            raise OSError("json-all 临时目录数量校验失败")
        _publish_json_all(staging, artifact_root / "json-all", artifact_root)
    finally:
        if staging_root.exists():
            shutil.rmtree(staging_root)


def main(*, input_root: Path = INPUT_ROOT, artifact_root: Path = ARTIFACT_ROOT) -> int:
    paths = discover_markdown(input_root)
    if not paths:
        print(f"没有找到输入文件：{input_root}/*/uploads/*.md")
        return 1

    pipeline = build_pipeline()
    had_problem = False
    written_json: list[Path] = []

    # 每个文档独立处理；单个文档失败不会阻止后续文档保存结果。
    for path in paths:
        relative_path = path.relative_to(input_root)
        output_paths = _artifact_paths(path, input_root, artifact_root)

        try:
            input_markdown = _read_markdown(path)
        except (OSError, UnicodeError) as error:
            _remove_outputs(output_paths)
            print(f"{relative_path}: read_failed, error={error}")
            had_problem = True
            continue

        result = pipeline.transform(input_markdown)
        try:
            review = build_review_document(input_markdown, result)
            report_markdown = render_markdown_report(review)
            report_json = render_json_report(review, detail="full") + "\n"
        except (ReviewBuildError, ReviewProjectionError) as error:
            _remove_outputs(output_paths)
            print(f"{relative_path}: review_failed, error={error}")
            had_problem = True
            continue

        try:
            _write_text(output_paths.report, report_markdown)
            _write_text(output_paths.json, report_json)
            if result.status is RunStatus.SUCCESS:
                assert result.output_markdown is not None
                _write_text(output_paths.cleaned, result.output_markdown)
                print(
                    f"{relative_path}: success, changes={len(result.changes)}, "
                    f"cleaned={output_paths.cleaned}, report={output_paths.report}, "
                    f"json={output_paths.json}"
                )
            else:
                output_paths.cleaned.unlink(missing_ok=True)
                print(
                    f"{relative_path}: {result.status.value}, changes={len(result.changes)}, "
                    f"report={output_paths.report}, json={output_paths.json}"
                )
                had_problem = True
            written_json.append(output_paths.json)
        except OSError as error:
            _remove_outputs(output_paths)
            print(f"{relative_path}: write_failed, error={error}")
            had_problem = True

    try:
        _rebuild_json_all(tuple(written_json), artifact_root)
        print(
            f"json_all: success, files={len(written_json)}, "
            f"directory={artifact_root / 'json-all'}"
        )
    except (OSError, ValueError) as error:
        print(f"json_all: failed, error={error}")
        had_problem = True

    return 1 if had_problem else 0


if __name__ == "__main__":
    raise SystemExit(main())
