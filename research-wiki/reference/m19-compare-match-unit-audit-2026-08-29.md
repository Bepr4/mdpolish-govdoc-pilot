# M19 对 Compare match unit 的只读审计（2026-08-29）

> **更新触发点：** 输入范围、M19 语义、核心 Pipeline、Compare 解析器或统计口径变化后，不回写本次结果；另建日期化
> 记录。本文只代表下列一次运行条件。

## 1. 要回答的问题

[`0008-handle-n02-m10-m19.md`](../design/0008-handle-n02-m10-m19.md) 批准先实现 M19，但要求在启用前确认两件事：

1. 它是否只删除批准形态中的一个多余反斜杠；
2. 这些变化是否真正进入 Compare 的匹配文字，又是否意外改变块、类型、来源关系或表格解析。

本次只比较进入 Compare 的 source block 和 match unit，没有运行 exact、SimHash、local-reuse 的完整分组，因此不评估最终
准确率，也不授权把 M19 加入核心 Pipeline。

## 2. 运行条件

| 项目 | 值 |
|---|---|
| 日期 | 2026-08-29 |
| 输入 | 根 README 授权的 45 份只读 Markdown，共 38,152,713 字节 |
| Python | 3.13.11 |
| `mdpolish` | 0.7.0，来自本项目 `.venv/lib/python3.13/site-packages` |
| pilot 基线提交 | `47bb2167e00f43ebeca64f3b04e4d33784fc6725` |
| M19 实现 | 0008 获批后的未提交工作树；5 个相关源码的 `sha256sum` 清单摘要为 `bd635ee4feb631dedafe47647f0b9317ef9f7b96b7cf8fc6aedfc70272b54066` |
| Compare 提交 | `77f2d3c9206559f0657276a25eed9a979b9ea9f4` |
| 基线顺序 | `M05 → M17 → M18c → M18b → M18a → M07` |
| 候选顺序 | `M05 → M17 → M18c → M18b → M18a → M19 → M07` |
| 运行次数 | 每个顺序各一次；单次计时不是性能基准 |

M19 相关源码清单是 `_support.py`、`m07_unescape_hyphen.py`、`m08_normalize_special_spaces.py`、
`m19_unescape_plain_punctuation.py` 和 `modifiers/__init__.py`，按表中顺序执行 `sha256sum` 后再对清单求摘要。

两条 Pipeline 都只在内存中运行。审计前后重新检查了输入数量、字节和聚合摘要，也检查了 `artifacts/` 的条目与元数据；
两者都未变化，没有调用真实入口或写出产物。

## 3. Modifier 结果

| 指标 | 当前六项基线 | 含 M19 候选 |
|---|---:|---:|
| 成功文档 | 45 / 45 | 45 / 45 |
| residual | 0 | 0 |
| 输出 code point | 20,851,422 | 20,850,964 |
| 输出 UTF-8 字节 | 36,915,157 | 36,914,699 |
| 单次 Pipeline 墙钟时间 | 138.559 秒 | 159.720 秒 |

M19 在 27 份文档产生 458 条提议和 458 个精确编辑；字符分布为 `\~` 423 条、`\#` 25 条、`\*` 10 条。前后全文
差异恰好是这 458 个批准反斜杠，标点和相邻文字均保留，没有额外变化。M19 在首次提议和稳定性复查中的 90 次
`propose()` 累计用时为 20.896 秒。

共用保护范围重构后，M07 独立审计仍为 1,240 条提议和编辑、涉及 37 份文档；M08 仍为 10 条、涉及 2 份文档。候选
Pipeline 中 M05、M17、M18c、M18b、M18a、M07 的阶段提议数也与基线完全相同。

## 4. Compare 输入变化

| 指标 | 基线 | 候选 | 差异 |
|---|---:|---:|---:|
| source block | 180,894 | 180,894 | 0 |
| match unit | 224,400 | 224,400 | 0 |
| 改变 raw text 的 source block | — | 367 | 367 |
| 改变 display text 的 match unit | — | 367 | 367 |
| 改变 canonical text 的 match unit | — | 367 | 367 |

367 个变化单元全部是 `prose`。两边没有新增或缺失 block/unit，没有 block kind、unit kind、原文 span 或来源关系不匹配，
也没有 8 字门槛造成的单元增减。display 和 canonical text 合计都只少掉同样 458 个反斜杠，没有其他字符变化。

因此 M19 的变化确实进入 exact、SimHash 和 local-reuse 共用的 Compare 文字输入；“会进入输入”是本次解析结果，
“会提高最终准确率”没有验证。

## 5. 表格职责复核

基线与候选的 Compare 表格 telemetry 完全一致：

| 指标 | 两边聚合值 |
|---|---:|
| 正常 HTML 表格块 | 6,809 |
| 恢复 HTML 表格块 | 741 |
| 隐式闭合行 | 688 |
| 跳过空行 | 15,036 |
| 整表解析失败块 | 0 |
| 无法归属片段 | 3 |

这同时复核了 0008 的 N02 判断：当前 Compare 已承担表格行文字的容错恢复，M19 没有越过表格保护边界，pilot 不需要为
本轮新增表格恢复器。

## 6. 结论

M19 v1.0.0 在当前 45 份输入上满足批准的窄编辑契约，并直接修复 Compare 消费的 367 个 prose match unit，没有观察到
结构、来源或表格副作用。它仍保持未启用：只有后续 design 可以决定是否加入核心 Pipeline；若需要证明最终收益，还要
另行设计并运行完整 Compare 分组 A/B。
