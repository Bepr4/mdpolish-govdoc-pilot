"""组装当前已批准的 GovDoc Pipeline。"""

from mdpolish import Pipeline

from govdoc_pilot.modifiers import (
    build_m05_modifier,
    build_m07_modifier,
    build_m11_modifier,
    build_m17_modifier,
    build_m18a_modifier,
    build_m18b_modifier,
    build_m18c_modifier,
    build_m18d_modifier,
    build_m19_modifier,
)


def build_pipeline() -> Pipeline:
    """返回当前已批准的 Compare 核心清洗 Pipeline。"""
    return Pipeline(
        (
            build_m05_modifier(),
            build_m17_modifier(),
            build_m18c_modifier(),
            build_m18b_modifier(),
            build_m18a_modifier(),
            build_m18d_modifier(),
            build_m11_modifier(),
            build_m19_modifier(),
            build_m07_modifier(),
        )
    )
