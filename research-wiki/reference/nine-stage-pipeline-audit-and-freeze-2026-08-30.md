# 九阶段 Pipeline 组合审计与冻结记录

## 1. 结论和当前边界

2026-08-30，
[`0012-accept-local-reuse-reordering-and-enable-m11.md`](../design/0012-accept-local-reuse-reordering-and-enable-m11.md)
获批后，M11 v1.0.0 已由未导出候选提升为正式 Modifier，并按批准位置接入 Compare 核心 Pipeline。完整虚构测试和 45 份
真实输入的不落盘组合审计均通过，当前代码中的九阶段顺序正式冻结为：

```text
M05 → M17(v2) → M18c(v2) → M18b(v2) → M18a(v2) → M18d → M11 → M19 → M07
```

该次不落盘审计没有调用真实入口；审计结束时，代码是九阶段，cleaned、report、full JSON 和 `json-all` 仍是 0010 于
2026-08-29 落下的八阶段产物。项目负责人随后另行明确授权真实覆盖，当前代码和产物现已都是九阶段；落盘与逐份验证见
[`nine-stage-pipeline-landing-2026-08-30.md`](nine-stage-pipeline-landing-2026-08-30.md)。两轮都没有修改、提交或迁移
GovDoc-compare。

M11 的完整 Compare A/B、旧契约下不通过的原因和新契约所接受的代价分别以
[`m11-full-compare-ab-2026-08-30.md`](m11-full-compare-ab-2026-08-30.md) 和 0012 为准，本文不重复维护一套 Compare
实验明细。

## 2. 固定环境和输入

| 项目 | 本轮值 |
|---|---|
| 日期与时区 | 2026-08-30，Asia/Shanghai |
| 本项目实施基线 | `97ac114b083c2cc795d74aa14ccc05245d7ae43d`；本轮改动尚未提交 |
| Python | 3.13.11 |
| `mdpolish` | 0.7.0 |
| `mdpolish` 导入位置 | 本项目 `.venv/lib/python3.13/site-packages/mdpolish/__init__.py` |
| M11 正式源码 SHA-256 | `960642048201c4486f1160b87aa01fa7cd842ea7cfb35ca2b42b92215f169634` |
| 原始输入 | 根 README 固定的 45 份只读 Markdown，38,152,713 字节、21,720,694 code point |
| 输入聚合摘要 | `040e070da22e0a35360dc70983861602bb58a3bb061ff14e151186b6417b9530` |

输入摘要沿用 M11 A/B 的明确口径：按相对路径排序，依次写入 `relative_path + NUL + 单文件原始字节 SHA-256 + NUL`，
再计算整体 SHA-256。审计前后上述文件数、字节数、code point 和摘要完全相同。

审计前后 `artifacts/` 都是 182 个非目录条目、1,503,296,652 字节，内容与元数据联合摘要均为
`f16e4ee3fac4b1bc267867f26fd9ecc4758a3677ed44c3e5c1211fb54b6734f5`。该摘要按相对路径、文件类型、权限、大小、
mtime、设备/inode/硬链接数和内容 SHA-256 组合；它只用于证明本轮没有写入现有产物，不能与旧 reference 的其他摘要
方法直接比较。

## 3. 代码和测试验证

正式接线只做以下语义等价变化：

- `build_m11_candidate_modifier()` 提升为唯一的 `build_m11_modifier()`；
- 删除 `candidate_only` 参数和候选限定文案，不改变目录检测、保护范围、编辑 span、reason 或版本；
- 从 `govdoc_pilot.modifiers` 导出正式工厂；
- 在 M18d 与 M19 之间接入 `build_pipeline()`；
- 组合测试改为九项成员、版本、顺序、阶段归因和 `modifier_count=9`。

实际运行的验证结果：

```text
mdpolish import: 本项目 .venv 的 site-packages
mdpolish version: 0.7.0
pip check: No broken requirements found.
pytest: 146 passed in 5.30s
```

其中 46 项为 M11 独立合成测试；定向 M11 与组合子集共 61 项，实际结果为 `61 passed in 2.05s`。没有为接入放宽
0011 的 Modifier 正确性断言。

## 4. 九阶段真实输入不落盘审计

对 45 份原始输入逐文档运行正式 `build_pipeline().transform()`，每份成功输出随即再次运行同一 Pipeline。首次运行
45/45 为 `success`、零 residual；复跑同样 45/45 为 `success`、零修改、零 residual，且输出逐字不变。

| 编号 | 版本 | 顺序应用后的提议 / 编辑 | 涉及文档 | 净减少字符 |
|---|---:|---:|---:|---:|
| M05 | 1.0.0 | 2,621 / 5,242 | 2 | 68,146 |
| M17 | 2.0.0 | 1,937 / 1,937 | 27 | 78,582 |
| M18c | 2.0.0 | 6 / 6 | 4 | 69,475 |
| M18b | 2.0.0 | 3 / 3 | 3 | 278,119 |
| M18a | 2.0.0 | 86 / 87 | 23 | 404,447 |
| M18d | 1.0.0 | 21 / 22 | 13 | 150,796 |
| M11 | 1.0.0 | 17 / 17 | 12 | 21,394 |
| M19 | 1.0.0 | 458 / 458 | 27 | 458 |
| M07 | 1.0.0 | 1,239 / 1,239 | 37 | 1,239 |
| **合计** |  | **6,388 / 9,011** |  | **1,072,656** |

输入共 21,720,694 个 code point，九阶段输出共 20,648,038 个。输出聚合摘要为
`7529511a29ca6f2412c571225c1c92a0c3f6d464ade5f99b27a9e5548c68e22b`，方法与输入摘要相同，但单文件摘要使用输出的
UTF-8 字节。该摘要只用于复核本次组合结果，不表示产物已经写出。

首次转换和显式二次幂等转换交错执行，合计墙钟 396.936 秒。计时包含 45 份两次完整 Pipeline，不含运行前后的
输入/产物内容摘要；只运行一次，未记录独立首次运行耗时或峰值内存，因此不能作为性能基准或与旧的不同计时范围直接
比较。

M11 的 17 / 17、12 份文档和 21,394 个字符与完整 Compare A/B 中的正式位置候选完全一致；其他八阶段指标也与 0010
组合审计一致。工厂提升、导出和正式接线没有引入可观察的清洗语义差异，因此按 0012 不需要重新执行长时间 Compare
A/B。

## 5. 冻结结论与迁移清单

当前 Compare profile 不再扩展 Modifier。后续迁移只应带走目标仓库实际需要的最小集合：

1. `src/govdoc_pilot/modifiers/m11_remove_high_confidence_toc_blocks.py` 的 M11 v1.0.0 规则；
2. 该规则直接依赖的项目内公共范围辅助，不从本 pilot 运行时导入；
3. `tests/modifiers/test_m11_remove_high_confidence_toc_blocks.py` 的合成边界与幂等测试；
4. 九阶段中的相对位置 `M18d → M11 → M19`；
5. 0011 的识别和删除语义、0012 的近似 local-reuse 接受契约；
6. M11 完整 Compare A/B reference 与本文九阶段组合审计事实。

不迁移真实输入、`artifacts/`、逐文件报告、pilot 的固定文件入口或可还原客户内容。GovDoc-compare 仍需先按自己的
AGENTS 和 design 门确认依赖、代码位置、profile 入口、测试与产物契约；本记录不授权跨仓写入。
