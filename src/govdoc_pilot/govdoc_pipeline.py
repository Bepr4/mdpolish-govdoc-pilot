"""组装当前已批准的 GovDoc Pipeline。"""

from mdpolish import Pipeline


def build_pipeline() -> Pipeline:
    """返回尚未加入清洗规则的基础 Pipeline。"""
    return Pipeline(())
