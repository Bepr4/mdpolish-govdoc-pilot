"""只读处理已授权的 GovDoc Markdown，并把结果写入 artifacts。"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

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


def main(*, input_root: Path = INPUT_ROOT, artifact_root: Path = ARTIFACT_ROOT) -> int:
    paths = discover_markdown(input_root)
    if not paths:
        print(f"没有找到输入文件：{input_root}/*/uploads/*.md")
        return 1

    pipeline = build_pipeline()
    had_problem = False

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
                continue

            output_paths.cleaned.unlink(missing_ok=True)
            print(
                f"{relative_path}: {result.status.value}, changes={len(result.changes)}, "
                f"report={output_paths.report}, json={output_paths.json}"
            )
            had_problem = True
        except OSError as error:
            _remove_outputs(output_paths)
            print(f"{relative_path}: write_failed, error={error}")
            had_problem = True

    return 1 if had_problem else 0


if __name__ == "__main__":
    raise SystemExit(main())
