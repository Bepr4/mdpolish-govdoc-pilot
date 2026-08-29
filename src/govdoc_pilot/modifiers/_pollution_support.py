"""内容污染 Modifier 共用的结构筛选与固定周期算法。"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass
import re

from mdpolish.text_ranges import physical_lines

from ._support import common_protected_ranges, has_unescaped_pipe, html_table_ranges

_ATX_RE = re.compile(r"#{1,6}(?:[ \t]+|$)")
_UNORDERED_LIST_RE = re.compile(r"[-+*][ \t]+")
_ORDERED_LIST_RE = re.compile(r"[0-9]{1,9}[.)][ \t]+")
_INLINE_LINK_OR_IMAGE_RE = re.compile(r"!?\[[^\]\r\n]*\]\([^()\r\n]*\)")


@dataclass(frozen=True, slots=True)
class PollutionLine:
    """一个允许内容污染规则检查的物理行及其正文视图。"""

    content_start: int
    content_end: int
    body_start: int
    body_end: int
    body: str


@dataclass(frozen=True, slots=True)
class PeriodicSpan:
    """正文中由同一固定周期连续构成的半开范围。"""

    start: int
    end: int
    unit_length: int
    repetitions: int

    @property
    def length(self) -> int:
        return self.end - self.start


def _body_span(content: str) -> tuple[int, int] | None:
    indent = min(len(content) - len(content.lstrip(" ")), 3)
    if content[:indent] != " " * indent:
        return None
    rest = content[indent:]
    if rest.startswith("\t") or rest.startswith(">") or _ORDERED_LIST_RE.match(rest):
        return None

    marker = _ATX_RE.match(rest)
    if marker is None:
        marker = _UNORDERED_LIST_RE.match(rest)
    body_start = indent + (marker.end() if marker is not None else 0)
    body_end = len(content.rstrip(" \t"))
    if body_start >= body_end:
        return None
    return body_start, body_end


def pollution_lines(markdown: str) -> Iterator[PollutionLine]:
    """按批准的结构边界产出可检查物理行。"""
    common = common_protected_ranges(markdown)
    tables = html_table_ranges(markdown, common)
    for line in physical_lines(markdown):
        if common.overlaps(line.content_start, line.full_end):
            continue
        if tables.overlaps(line.content_start, line.full_end):
            continue
        content = markdown[line.content_start : line.content_end]
        if has_unescaped_pipe(content):
            continue
        if "<" in content or ">" in content:
            continue
        if _INLINE_LINK_OR_IMAGE_RE.search(content) or "](" in content or "![" in content:
            continue
        span = _body_span(content)
        if span is None:
            continue
        body_start, body_end = span
        absolute_body_start = line.content_start + body_start
        absolute_body_end = line.content_start + body_end
        yield PollutionLine(
            content_start=line.content_start,
            content_end=line.content_end,
            body_start=absolute_body_start,
            body_end=absolute_body_end,
            body=markdown[absolute_body_start:absolute_body_end],
        )


def maximal_periodic_span(
    text: str,
    *,
    minimum_unit_length: int,
    maximum_unit_length: int,
    minimum_repetitions: int,
    unit_is_supported: Callable[[str], bool] | None = None,
) -> PeriodicSpan | None:
    """用固定周期字符比较找到确定性最大连续循环范围。"""
    best: PeriodicSpan | None = None
    for unit_length in range(minimum_unit_length, maximum_unit_length + 1):
        if len(text) < unit_length * minimum_repetitions:
            continue
        equal_run_start: int | None = None
        comparison_count = len(text) - unit_length
        for position in range(comparison_count + 1):
            equal = position < comparison_count and text[position] == text[position + unit_length]
            if equal:
                if equal_run_start is None:
                    equal_run_start = position
                continue
            if equal_run_start is not None:
                region_end = position + unit_length
                best = _select_periodic_candidate(
                    text,
                    region_start=equal_run_start,
                    region_end=region_end,
                    unit_length=unit_length,
                    minimum_repetitions=minimum_repetitions,
                    unit_is_supported=unit_is_supported,
                    best=best,
                )
                equal_run_start = None
    return best


def _select_periodic_candidate(
    text: str,
    *,
    region_start: int,
    region_end: int,
    unit_length: int,
    minimum_repetitions: int,
    unit_is_supported: Callable[[str], bool] | None,
    best: PeriodicSpan | None,
) -> PeriodicSpan | None:
    maximum_offset = min(
        unit_length - 1,
        region_end - region_start - unit_length * minimum_repetitions,
    )
    for offset in range(maximum_offset + 1):
        start = region_start + offset
        unit = text[start : start + unit_length]
        if unit_is_supported is not None and not unit_is_supported(unit):
            continue
        repetitions = (region_end - start) // unit_length
        if repetitions < minimum_repetitions:
            continue
        candidate = PeriodicSpan(
            start=start,
            end=start + repetitions * unit_length,
            unit_length=unit_length,
            repetitions=repetitions,
        )
        if best is None or (
            candidate.length,
            -candidate.unit_length,
            -candidate.start,
        ) > (
            best.length,
            -best.unit_length,
            -best.start,
        ):
            best = candidate
    return best
