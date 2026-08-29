"""M06：复用正式 wheel 的严格 HTML 表格布局 Modifier。"""

from mdpolish import Modifier
from mdpolish.modifiers import html_table_layout


def build_m06_modifier() -> Modifier:
    """直接返回上游公开 Modifier，不包装或复制其语义。"""
    return html_table_layout()
