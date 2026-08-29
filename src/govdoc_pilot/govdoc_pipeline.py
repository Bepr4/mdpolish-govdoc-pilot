"""组装当前已批准的 GovDoc Pipeline。"""

from mdpolish import Pipeline

from govdoc_pilot.modifiers import (
    build_m01_modifier,
    build_m02_modifier,
    build_m03_modifier,
    build_m04_modifier,
    build_m05_modifier,
    build_m06_modifier,
    build_m07_modifier,
    build_m08_modifier,
    build_m16_modifier,
)


def build_pipeline() -> Pipeline:
    """按已批准的固定顺序返回九项 GovDoc 清洗 Pipeline。"""
    return Pipeline(
        (
            build_m16_modifier(),
            build_m01_modifier(),
            build_m02_modifier(),
            build_m03_modifier(),
            build_m04_modifier(),
            build_m05_modifier(),
            build_m06_modifier(),
            build_m07_modifier(),
            build_m08_modifier(),
        )
    )
