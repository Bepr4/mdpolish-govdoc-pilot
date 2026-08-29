"""M16：删除当前 Markdown-only profile 中的无效图片引用。"""

from __future__ import annotations

import re

from mdpolish import DocumentSnapshot, Modifier, ProposedChange

from ._support import common_protected_ranges, proposal_for_edit

_INLINE_IMAGE_RE = re.compile(r"(?<!\\)!\[(?P<alt>[^\[\]\r\n]*)\]\((?P<target>[^()\r\n]*)\)")
_SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
_WINDOWS_ABSOLUTE_RE = re.compile(r"^[A-Za-z]:[\\/]")
_REASON = "删除当前 Markdown-only profile 中已确认无可用资产的完整图片引用。"


def _target_kind(target: str) -> str | None:
    normalized = target.strip()
    lowered = normalized.lower()
    if lowered.startswith("data:image/") and ";base64" in lowered and "..." in normalized:
        return "literal_base64_placeholder"
    if re.search(r"(?:^|[?&,])page\s*=", normalized, re.IGNORECASE) and re.search(
        r"(?:^|[?&,])bbox\s*=", normalized, re.IGNORECASE
    ):
        return "page_bbox_pseudo_url"
    if not normalized:
        return "relative_target"
    if lowered.startswith(("http://", "https://", "data:")):
        return None
    if normalized.startswith(("/", "\\", "//")) or _WINDOWS_ABSOLUTE_RE.match(normalized):
        return None
    if _SCHEME_RE.match(normalized):
        return None
    return "relative_target"


def build_m16_modifier() -> Modifier:
    """构造不访问文件系统的 M16 Modifier。"""

    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        protected = common_protected_ranges(snapshot.markdown)
        proposals: list[ProposedChange] = []
        for match in _INLINE_IMAGE_RE.finditer(snapshot.markdown):
            if protected.overlaps(match.start(), match.end()):
                continue
            if _target_kind(match.group("target")) is None:
                continue
            proposals.append(
                proposal_for_edit(
                    snapshot,
                    start=match.start(),
                    end=match.end(),
                    replacement="",
                    reason=_REASON,
                )
            )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.remove_markdown_image",
        version="1.0.0",
        parameters={
            "profile": "current_markdown_only_input_without_image_assets",
            "target_types": (
                "literal_base64_placeholder",
                "page_bbox_pseudo_url",
                "relative_target",
            ),
            "remove_alt_text": True,
            "filesystem_access": False,
            "supported_syntax": "single_line_simple_inline_image",
        },
        applicability=(
            "删除当前固定 Markdown-only 输入 profile 中的 Base64 省略占位、page+bbox 伪 URL 和相对图片引用；"
            "保留 HTTP(S)、真实 data URI、绝对路径、引用式、HTML 与不支持的嵌套图片语法。"
        ),
        propose=propose,
    )
