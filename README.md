# mdpolish GovDoc pilot

本项目在 `mdpolish` 源码仓库之外消费正式发布的 wheel，用真实但不入库的 GovDoc Markdown 样本研究项目规则、
组合顺序、文件适配和本地评审。它不是 `mdpolish` 源码仓库，也不承担 GovDoc-compare 的匹配算法职责。

## 当前阶段

已批准并实施：

- [`0001-establish-independent-govdoc-pilot.md`](research-wiki/design/0001-establish-independent-govdoc-pilot.md)：建立独立仓库、
  数据边界和 Wiki 治理；
- [`0002-establish-basic-consumer-framework.md`](research-wiki/design/0002-establish-basic-consumer-framework.md)：安装并校验
  `mdpolish v0.7.0` 正式 wheel，建立固定输入发现、逐文档运行和官方评审产物骨架；
- [`0003-implement-first-nine-govdoc-modifiers.md`](research-wiki/design/0003-implement-first-nine-govdoc-modifiers.md)：2026-08-29
  批准并实现 M01、M02、M03、M04、M05、M06、M07、M08、M16，组成首条 GovDoc Pipeline；
- [`0004-stabilize-image-removal-order.md`](research-wiki/design/0004-stabilize-image-removal-order.md)：2026-08-29 修正 M16
  删除图片后产生下游格式候选的顺序问题，并改为复用 wheel 的公开物理行范围；
- [`0005-rebuild-json-all-review-view.md`](research-wiki/design/0005-rebuild-json-all-review-view.md)：2026-08-29 批准每次
  批处理后依据本轮实际写出的 full JSON 重建可由官方前端一次打开的 `json-all/` 硬链接视图；
- [`0006-narrow-compare-core-pipeline.md`](research-wiki/design/0006-narrow-compare-core-pipeline.md)：2026-08-29 根据
  Compare match-unit 影响审计，把当时的 Pipeline 收缩为 M05、M07，其他七项实现和独立测试继续保留；
- [`0007-add-content-pollution-modifiers.md`](research-wiki/design/0007-add-content-pollution-modifiers.md)：2026-08-29
  批准并实现 M17 与拆分后的 M18a、M18b、M18c；命中批准形态时直接删除完整物理行内容，并加入 Compare 核心
  Pipeline；
- [`0008-handle-n02-m10-m19.md`](research-wiki/design/0008-handle-n02-m10-m19.md)：2026-08-29 明确损坏 HTML 表格
  已由 Compare 0009 的容错解析承担，M10 因缺少批准映射和消费契约暂缓；实现并只读审计 M19，但暂不加入核心
  Pipeline；
- [`0009-refine-pollution-edits-and-table-cycles.md`](research-wiki/design/0009-refine-pollution-edits-and-table-cycles.md)：
  2026-08-29 将 M17 收紧为四类强模板和批准完整正文摘要，将 M18a、M18b、M18c 改为证据区间删除与剩余正文判定，
  并新增同表连续 raw-exact 行周期 M18d；
- [`0010-enable-m19-and-land-eight-stage-pipeline.md`](research-wiki/design/0010-enable-m19-and-land-eight-stage-pipeline.md)：
  2026-08-29 批准 M17/M18 v2 独立 A/B 后接入 M18d 与 M19，形成八阶段 Pipeline，并授权完整覆盖当前本地产物；
- [`0011-remove-high-confidence-toc-blocks-and-freeze-pipeline.md`](research-wiki/design/0011-remove-high-confidence-toc-blocks-and-freeze-pipeline.md)：
  2026-08-30 实现 M11 高置信目录块候选并完成完整 Compare A/B；目录边界、exact、SimHash 和跨删除连接检查通过，但
  按其冻结的逐条 local-reuse evidence 无损门没有通过；
- [`0012-accept-local-reuse-reordering-and-enable-m11.md`](research-wiki/design/0012-accept-local-reuse-reordering-and-enable-m11.md)：
  2026-08-30 明确 M11 保证文本与来源边界安全、不保证近似 local-reuse 候选身份稳定；接受已量化的重排代价，接入
  M11 并冻结九阶段 Pipeline。

2026-08-28 还完成了
[`govdoc-markdown-cleaning-opportunities.md`](research-wiki/reference/govdoc-markdown-cleaning-opportunities.md) 的只读问题
盘点：当时的证据可拆成 16 个 umbrella Modifier 职责，另有 6 类问题必须交给回源、表格恢复、OCR、资产或对比流程。
该报告不是已批准规则；0003 批准了首批九项实现，0007 把 M18 umbrella 拆成三个运行时 Modifier，0008 新增 M19，
0009 又新增表格行周期 M18d，因此当前共有 20 个具体职责。

各候选的单一职责、真实统计、匿名例子和不处理边界统一查阅
[`govdoc-modifier-responsibility-catalog.md`](research-wiki/reference/govdoc-modifier-responsibility-catalog.md)。M17 与
M18a、M18b、M18c 的当前修改策略及 M18d 由 0009 批准；M19 的窄字符范围由 0008 批准，启用决定由 0010 批准。
M11 的目录语义由 0011 批准，近似匹配验收与启用决定由 0012 批准。N02 不计入字符串 Modifier 数量；Compare 0009
已承担当前可见表格行文字的容错恢复，本项目不再重复实现恢复器。

当前项目有可运行的基础框架、16 个已实现 Modifier 和 146 项虚构输入测试。各项规则位于独立文件，其中 M06 直接复用
正式 wheel 的 `html_table_layout()`，其余十五项是本项目的纯提议函数。面向 Compare 的当前 Pipeline 固定为
`M05 → M17(v2) → M18c(v2) → M18b(v2) → M18a(v2) → M18d → M11 → M19 → M07`；M01、M02、M03、M06、M08
已移出核心，M04、M16 保持未启用，M10 暂缓研究；这些状态不等于删除已有实现或否定独立职责。当前 profile 的
Modifier 集合已冻结，新的正确性证据仍可另开 design，但不再只为提高表面清洗率扩规则。

2026-08-29 已完成一次只读、内存内的候选聚合审计；随后经项目负责人明确授权运行首批九项真实清洗，45 份输入中 44 份
为 `success`、1 份为 `unstable`。0007 实施并通过内存审计后，项目负责人又明确授权按当时六项 Pipeline 重新落盘；该轮
45/45 为 `success`。增加规则、改变语义、成员、顺序或 profile，仍须经过对应 design 和明确批准。

上述 44/1 是首次九项 Pipeline 的历史运行状态。0004 随后把当时的顺序调整为 M16、M01—M08，并在内存审计中
得到 45/45 `success`、零 residual。之后逐阶段比较清洗前后的 Compare match unit，只有 M05、M07 已证明按自身职责
改善直接算法输入；0006 因此把当时代码收缩为 `M05 → M07`，并在不落盘审计中得到 45/45 `success`、零 residual。
M05 为 2,621 条提议/5,242 个编辑，M07 为 1,240 条提议和编辑；单次纯 Pipeline 用时 45.604 秒，输入与当时的
`artifacts/` 均未改变。

0007 实施后又对当时六项 Pipeline 做了一次只读、内存内审计：45/45 `success`、零 residual；M17、M18c、M18b、M18a
依次产生 2,031、5、3、64 条整行删除提议。审计本身没有写出结果；随后获授权的真实入口运行成功覆盖了旧产物，当前
版本目录当时含 45 份 cleaned、45 份 Markdown report、45 份权威 full JSON 和 45 个 `json-all` 硬链接。输入
聚合摘要在落盘前后相同。完整审计口径和各阶段耗时见职责目录。

0008 实施后没有运行真实入口或覆盖产物，只在内存中比较当时六项基线与把 M19 放在 M18a、M07 之间的候选顺序。
两边均为 45/45 `success`、零 residual；M19 在 27 份文档产生 458 个精确编辑，只删除 `\~`、`\#`、`\*` 前的
批准反斜杠。Compare 的 source block 和 match unit 数量、类型均不变，367 个 prose match unit 的 display 与
canonical text 发生对应变化，没有其他文字或结构差异。该历史结果支持了 0010 的启用决定；固定口径见
[`m19-compare-match-unit-audit-2026-08-29.md`](research-wiki/reference/m19-compare-match-unit-audit-2026-08-29.md)。

0009 独立 A/B 通过、0010 获批后，八阶段组合先在内存中完成 45/45 `success`、零 residual 和二次运行零修改检查，
输入与旧产物均未变化；随后真实入口成功覆盖 `artifacts/v0.7.0`。当前目录含 45 份 cleaned、45 份 Markdown report、
45 份权威 full JSON 和 45 个 `json-all` 硬链接，全部逐份通过输入/输出哈希、字符数、阶段链、阶段计数、版本和硬链接
一致性校验。八阶段共记录 8,994 个精确编辑，输入 21,720,694 个 code point，输出 20,669,432 个，减少 1,051,262；
完整聚合口径见
[`eight-stage-pipeline-audit-and-landing-2026-08-29.md`](research-wiki/reference/eight-stage-pipeline-audit-and-landing-2026-08-29.md)。

0011 随后以当前八阶段输出为 A、增加正式位置 M11 为 B 完成完整 Compare A/B。M11 删除 17 个高置信目录块；exact
完全不变，structured-simhash 分组前 verified edge 减少 2,943 条且新增 0 条，没有匹配跨越目录删除位置。local-reuse
有 4 条保留正文 evidence 因近似候选和星形分组重排未保持相同窗口；正文原文逐字存在。0012 明确接受这项非单调代价，
不把逐条 evidence 身份稳定性作为 M11 契约。完整口径见
[`m11-full-compare-ab-2026-08-30.md`](research-wiki/reference/m11-full-compare-ab-2026-08-30.md)。

0012 实施后，正式九阶段先在内存中完成 45/45 `success`、零 residual 和输出复跑零修改检查；共 9,011 个精确编辑，
输出 20,648,038 个 code point，比原始输入减少 1,072,656。输入与当时的 `artifacts/` 前后不变。随后经项目负责人另行
明确授权，正式入口成功覆盖 `artifacts/v0.7.0`：四类产物各 45 份，全部 full JSON、cleaned、九阶段快照链、哈希、
字符数、阶段聚合和 `json-all` 硬链接逐份验证通过。当前代码和产物均为九阶段。组合审计、迁移清单和真实落盘口径见
[`nine-stage-pipeline-audit-and-freeze-2026-08-30.md`](research-wiki/reference/nine-stage-pipeline-audit-and-freeze-2026-08-30.md)、
[`nine-stage-pipeline-landing-2026-08-30.md`](research-wiki/reference/nine-stage-pipeline-landing-2026-08-30.md)。

## 当前数据边界

当前候选输入是：

```text
/home/lihaoze/gov_test_data/compare/*/uploads/*.md
```

这些文件来自真实业务材料，始终只读。`/home/lihaoze/gov_test_data/` 下的其他文件不自动进入本项目输入范围。
后续实验产物只能写入本仓库被 Git 忽略的 `artifacts/`，不得覆盖、移动、重命名或提交真实输入。
完整 cleaned、Markdown report 和 full JSON 都可能还原原文，只能作为本地敏感产物保存。

2026-08-28 只读检查得到 45 个范围内 Markdown，分布在 7 个 `uploads` 目录；范围外另有 9 个 Markdown，基础框架不会
递归扫描或处理它们。跨目录存在相同 basename，因此产物保留输入相对于 `compare/` 的目录层级。

## 仓库关系

| 对象 | 路径 | 当前职责 |
|---|---|---|
| `mdpolish` | `/home/lihaoze/work/mdpolish` | 上游源码仓库；默认只读，提供通用能力和正式 wheel |
| `mdpolish-wheel-pilot` | `/home/lihaoze/work/mdpolish-wheel-pilot` | 英文论文消费项目；默认只读，只参考已验证的薄运行骨架 |
| 本项目 | `/home/lihaoze/work/mdpolish-govdoc-pilot` | 孵化 GovDoc 专用规则、组合、文件流程和真实材料评审 |
| GovDoc-compare | `/home/lihaoze/work/GovDoc-compare` | 维护对比算法研究；在后续设计批准前不接入本项目 |

本项目优先直接组合正式 wheel 的公共能力，不复制论文 Modifier，不重新实现 `mdpolish` 核心，也不提前抽取两个 pilot
共用的消费侧框架。规则成熟后，迁移目标是必要的规则代码、合成测试和匿名验证事实，不是把本项目变成
GovDoc-compare 的长期运行依赖。

## 项目结构

```text
mdpolish-govdoc-pilot/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── .gitignore
├── pyproject.toml
├── src/govdoc_pilot/
│   ├── __init__.py
│   ├── govdoc_pipeline.py          # 按批准顺序组装九项 Compare 核心规则
│   ├── modifiers/                  # 十六项规则各自实现，另含最小范围辅助
│   └── __main__.py                 # 固定输入发现、逐文档运行与产物写入
├── tests/
│   ├── modifiers/                  # 十六项规则的独立虚构测试
│   └── test_govdoc_pipeline.py     # 组合、文件发现和临时产物测试
└── research-wiki/
    ├── README.md
    ├── design/
    ├── explanation/
    ├── reference/
    ├── guides/
    └── scratch/
```

## 安装

正式 wheel 来自 private GitHub Release。新环境在仓库根目录执行：

```bash
gh auth status
python -m venv .venv
mkdir -p .wheel-cache
gh release download v0.7.0 \
  --repo Bepr4/mdpolish \
  --pattern 'mdpolish-0.7.0-py3-none-any.whl*' \
  --dir .wheel-cache
(cd .wheel-cache && sha256sum -c mdpolish-0.7.0-py3-none-any.whl.sha256)
.venv/bin/python -m pip install .wheel-cache/mdpolish-0.7.0-py3-none-any.whl
.venv/bin/python -m pip install -e '.[dev]'
```

当前没有规则需要 `lexical` extra；未来引入额外依赖必须先经过 design。

## 验证

```bash
.venv/bin/python -c \
  'import importlib.metadata, mdpolish; print(mdpolish.__file__); print(importlib.metadata.version("mdpolish"))'
.venv/bin/python -m pip check
.venv/bin/python -m pytest -q
```

实际导入路径必须位于本项目 `.venv` 的 `site-packages`，版本必须是 `0.7.0`，不能来自相邻 `mdpolish` 源码仓库。

## 运行边界

固定入口是：

```bash
.venv/bin/python -m govdoc_pilot
```

该命令会读取当前真实输入并生成包含原文的敏感产物。2026-08-29 经明确授权首次运行九项 Pipeline、按 0007 六项
Pipeline 重跑，并最终按 0010 八阶段 Pipeline 覆盖产物；最新一轮 45/45 为 `success`，`json-all` 重建并逐项验证
成功。2026-08-30 项目负责人又明确授权按 0012 九阶段 Pipeline 覆盖；最新九阶段一轮同样 45/45 为 `success`，四类
产物和阶段链逐份验证通过。再次运行仍需要对应授权，并会按同一输入的固定路径覆盖当前 `v0.7.0` report/JSON，
`success` 时覆盖 cleaned，非 `success` 时删除旧 cleaned。

产物按输入相对路径写入：

```text
artifacts/v0.7.0/
├── cleaned/<case>/uploads/<name>.md
├── reports/<case>/uploads/<name>.review.md
├── json/<case>/uploads/<name>.review.json
└── json-all/<case>__<name>.review.json
```

不同文档独立处理；读取或评审构建失败会清除该文档的同版本旧产物并继续。全部文档结束后，入口只用本轮实际写出的
full JSON 原子重建 `json-all/`；任一文档或聚合构建有问题时命令最终返回非零退出码。

## 前端查看评审结果

官方评审器只读取指定目录直属的 full JSON，不递归扫描 `json/`，因此需要一次打开一个 case。在仓库根目录启动，例如查看
`001-2`：

```bash
.venv/bin/mdpolish-reviewer \
  --review-dir artifacts/v0.7.0/json/001-2/uploads
```

命令启动后会打印类似 `http://127.0.0.1:<自动端口>` 的本机地址；在浏览器中打开该地址即可逐篇查看原文、当前文本、
Modifier 阶段和精确编辑。需要固定端口时使用：

```bash
.venv/bin/mdpolish-reviewer \
  --review-dir artifacts/v0.7.0/json/001-2/uploads \
  --port 8766
```

每次批处理都会在 `json-all/` 中为本轮 full JSON 建立带 case 前缀的普通硬链接，以避免同名冲突和重复占用约 517 MiB
存储。当前目录含 45 份；一次查看全部文档使用：

```bash
.venv/bin/mdpolish-reviewer \
  --review-dir artifacts/v0.7.0/json-all
```

评审器启动时会一次解析全部 full JSON，因此这个入口会比按 case 打开明显更慢；终端打印本机地址前不要重复启动。
`json-all/` 是每轮可重建、被 Git 忽略的本地聚合视图，不是第二份评审事实，原始 JSON 仍以
`json/<case>/uploads/` 为准。硬链接构建或发布失败会让批处理返回非零，并且不会把部分目录冒充为新视图。

评审器只监听本机地址；在终端按 `Ctrl+C` 停止。full JSON 含真实原文，不能复制到公开目录、提交 Git 或通过公网暴露。

完整的当前框架机制与限制见
[`basic-wheel-consumer-framework.md`](research-wiki/explanation/basic-wheel-consumer-framework.md)。
