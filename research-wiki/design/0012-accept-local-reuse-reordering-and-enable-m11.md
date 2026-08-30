# 0012：接受 local-reuse 重排并启用 M11

## 状态

已批准。2026-08-30，项目负责人明确接受已观测的 local-reuse 候选窗口和星形分组重排，并批准按本文新契约接入
M11、完成九阶段不落盘组合审计和冻结当前 Pipeline。

`supersedes: 0011`

本文获批后冻结，不改写
[`0011-remove-high-confidence-toc-blocks-and-freeze-pipeline.md`](0011-remove-high-confidence-toc-blocks-and-freeze-pipeline.md)
的历史结论。0011 按其冻结的“正文 evidence 一条都不能少”门槛确实没有通过；本文重新界定 M11 对近似匹配算法应承担的
验收契约，并在明确接受已观测代价后进入第二阶段。本文实施完成前，0010 的八阶段 Pipeline 仍是当前机制，M11 仍是
未导出的候选。

本文获批后冻结。改变 M11 的识别语法、删除范围、Pipeline 位置、本文定义的 Compare 安全门、九阶段冻结范围，或把
迁移和真实产物覆盖纳入本轮，都必须另建 design。

## 1. 问题与可观察现象

0011 第一阶段已经完成候选实现和完整 Compare A/B。结果表明两件事同时成立：

1. M11 的文本修改边界正确。45/45 份文档执行成功，17 个高置信目录块被原子删除，编辑范围外 code point 逐字不变，
   二次运行没有残余提议；没有表格、代码、链接、图片或不支持的目录形态被修改。
2. local-reuse 的持久化 evidence 身份不稳定。B 组有 4 条 A-only evidence 的两端都位于保留正文，但没有保留相同的
   对齐窗口；正文没有被删改，也没有匹配跨越目录删除位置，变化来自 winnowing 取点、common-seed 扩展、局部对齐
   候选和星形分组重排。

完整输入、配置、耗时和匿名聚合值以
[`m11-full-compare-ab-2026-08-30.md`](../reference/m11-full-compare-ab-2026-08-30.md)
为本次实验事实。本文只记录基于该事实作出的契约选择，不复制一套新的实验口径。

0011 把“非目录正文的每条持久化 evidence 身份不变”设为通过条件。这个条件适合证明确定性精确算法的输出守恒，却比
local-reuse 当前研究候选自身的契约更严格：删除合法噪声会改变取点和有限候选集合，即使保留正文逐字不变，也不保证
候选窗口、代表点、group ID 或持久化星形边逐条单调。

如果为了保留这 4 条 evidence 而修改 M11，就会让一个已经证明边界正确的清洗规则迁就近似候选算法的偶然内部身份，
并不能提升正文保真。local-reuse 如果将来需要更强的召回稳定性，应在 GovDoc-compare 自己的设计和评估中解决。

## 2. 目标与非目标

### 2.1 目标

- 明确 M11 保证的是清洗文本、来源范围和删除边界安全，不保证近似 local-reuse 的逐条候选身份稳定；
- 依据已经完成的 A/B，接受已观测的 local-reuse 候选窗口和星形分组重排；
- 不改变 0011 已冻结的 M11 v1.0.0 识别、保护、删除和顺序语义；
- 把现有候选工厂提升为正式工厂并接入 Compare 核心 Pipeline；
- 完成九阶段组合测试和不落盘真实输入审计后，冻结当前 Compare profile 的九阶段 Modifier 集合；
- 记录迁移所需的代码、测试、版本和验证事实，但不在本轮修改 GovDoc-compare。

### 2.2 非目标

- 不修改 M11 的目录项语法、三类增强证据、块边界、空 replacement 或保护上下文；
- 不为追回 4 条 A-only evidence 插入隐藏标记、保留目录内容或调整 M11 删除范围；
- 不修改 local-reuse 的 winnowing、seed、对齐、分组、预算、结果格式或验收契约；
- 不把 local-reuse 描述为零漏召回或候选单调的生产算法；
- 不重新运行已经完成的完整 Compare A/B，也不把本次 A/B 外推为其他输入或参数的一般结论；
- 不扩展 M12、残余低熵文本、单行压缩目录或其他 Modifier；
- 不覆盖当前 `artifacts/v0.7.0`，不修改真实输入，不修改相邻仓库；
- 不提交、推送、创建 PR、发布或实际执行迁移。

## 3. 候选方案与决定

| 方案 | 优点 | 主要问题 | 决定 |
|---|---|---|---|
| 维持 0011 的逐条 evidence 无损门 | 对现有一次结果最保守 | 把近似算法的内部非单调性错误转嫁给文本清洗 | 不采用 |
| 修改 M11 以追回 4 条 evidence | 可能保住当前持久化窗口 | 会扭曲已证明正确的目录删除边界，且不能保证其他输入稳定 | 不采用 |
| 修改 Compare 稳定性 | 可能形成更清楚的长期契约 | 属于相邻仓库和另一项算法研究，本轮无授权 | 本轮不采用 |
| 接受近似候选重排，改以文本和来源边界验收 | 与各组件真实职责一致，保留已证明的目录降噪收益 | 必须公开接受逐条 evidence 可能增减 | 采用 |

决定采用最后一项。M11 的责任止于确定性删除高置信目录块；Compare A/B 用来证明它没有删除或跨接正文，并量化匹配结果
变化，不要求 local-reuse 的候选窗口和持久化分组逐条相同。

## 4. 新的 Compare 接受契约

本文只替代 0011 第 11.3 节中“非目录 local-reuse evidence 逐条无损”的部分。0011 对固定输入、环境、M11 本身正确性、
表格守恒、匿名报告和相邻仓库只读的要求继续有效。

M11 接入必须同时满足以下五项：

### 4.1 非目录正文逐字不变

- 所有 M11 编辑都完整位于第 5—7 节定义的高置信目录块；
- 对每份 A/B 文档按编辑 span 做映射后，编辑范围外 code point 顺序和值完全相同；
- 表格、代码、链接、图片、保留正文和不支持的目录形态不被重写；
- M11 二次运行零提议，精确编辑、snapshot、哈希和字符数一致。

这项要求验证清洗保真，不以 Compare 是否持久化某条 evidence 代替文本核对。

### 4.2 不产生跨删除位置的匹配

允许规范化流中的 winnowing 窗口接触或横跨删除点，但这些窗口不得形成跨文档 `SeedPair`、accepted region 或持久化
occurrence。exact、SimHash 和 local-reuse 均不得产生把目录两侧原本不相邻的正文连接成新关系的结果；仅有 anchor
而没有匹配 posting 不算匹配。

### 4.3 exact 不损失

非目录 exact canonical 关系必须保持不变；聚合 exact group 和 occurrence 不得因 M11 丢失。若未来复跑与已记录 A/B
不同，必须停止接入并解释，不能以“近似算法重排”豁免 exact。

### 4.4 SimHash 不新增正文误配

以分组前 verified edge 的 canonical 文本关系为准，B 不得出现 A 中不存在的非目录正文 edge。星形代表变化造成的
B-only permanent evidence 只有在它已经存在于 A 的 verified edge 集合时才允许，必须与真正的新候选分开报告。

### 4.5 local-reuse 允许候选与分组重排

local-reuse 继续记录 A/B 的 seed、candidate、accepted region、verified edge、持久化 evidence 和结果数量，但接受：

- 保留正文逐字不变时，候选窗口、对齐边界、group ID、代表点和星形持久化边可以增减；
- B-only 正文 evidence 的两端都必须位于保留正文、不得接触或跨越删除位置，并通过当前 Compare verifier；
- A-only 正文 evidence 必须确认对应原始正文仍在 B 中逐字保留，并匿名记录数量、长度、编辑率和距删除位置范围；
- 目录 evidence 消失是目标效果；目录删除引发的候选预算释放或 common-seed 重排必须与正文改写、跨边界连接分开；
- 不要求 A/B 持久化 evidence 身份形成子集，也不因 4 条已解释的 A-only evidence 单独判定 M11 失败。

本文接受的是当前一次 A/B 已量化的非单调代价，不是取消 local-reuse 验证器、来源 span 或跨边界检查。

## 5. 现有 A/B 对新契约的判定

按第 4 节重新解释已完成的 A/B：

- M11 编辑范围外逐字不变，候选实现 45/45 `success`、零 residual、二次提议为零；
- 没有正式 `SeedPair`、accepted region 或持久化 occurrence 横跨删除点；
- exact group 和 occurrence 完全不变；
- structured-simhash 的 B 组 verified edge 是 A 组严格子集，删除 2,943 条、增加 0 条；
- 21 条 B-only local-reuse evidence 全部来自保留正文且通过当前 verifier，没有 occurrence 接触或跨越删除位置；
- 4 条位于保留正文的 A-only evidence 对应原文仍在 B 中逐字存在，消失可归因于候选和星形分组重排。

因此现有 A/B 满足本文新契约。该判断不改变 0011 在旧契约下“不通过”的历史事实，也不宣称 local-reuse 召回提升或
总体匹配精度已经得到人工金标验证。

## 6. 正式代码接线

本文获批后，实施范围固定为：

1. 把 `build_m11_candidate_modifier()` 提升为 `build_m11_modifier()`，继续使用
   `govdoc.remove_high_confidence_toc_blocks` 和 `1.0.0`；
2. 删除 candidate-only 命名和元数据，不长期维护候选与正式两套行为；
3. 从 `govdoc_pilot.modifiers` 导出 `build_m11_modifier()`；
4. 按 0011 已批准的位置接入正式 Pipeline：

```text
M05 → M17(v2) → M18c(v2) → M18b(v2) → M18a(v2) → M18d → M11 → M19 → M07
```

5. 把组合测试更新为九项，验证固定成员、版本、顺序、M11 阶段归因、`modifier_count=9`、幂等性、零 residual，以及
   文件发现、失败隔离、报告和 `json-all` 行为不回归；
6. 保留 0011 的 46 项 M11 独立虚构测试，不因验收契约变化放宽 Modifier 正确性断言。

本文不授权修改 M11 检测器或其他八项 Modifier 的运行语义。

## 7. 实施验证与文档更新

代码接线后依次执行：

1. 根 README 规定的 `mdpolish` 导入位置、版本和 `pip check`；
2. 完整项目测试；
3. 对根 README 固定的 45 份只读输入运行九阶段内存组合审计，不调用真实入口、不写出 cleaned/report/JSON；
4. 校验 45/45 状态、residual、各阶段提议和编辑、字符变化、输入守恒、当前 `artifacts/` 守恒以及九阶段输出二次零修改；
5. 新增日期化九阶段组合 reference，只记录聚合值和匿名边界，不复制真实正文、真实文件名或逐文件哈希；
6. 更新根 README、当前机制 explanation 和 Modifier 职责目录，使“代码已接入九阶段”成为唯一当前事实，同时明确现有
   `artifacts/v0.7.0` 仍是 0010 的八阶段结果；
7. 形成迁移清单，列出 M11 代码、合成测试、正式顺序、版本和 A/B reference，供后续独立迁移 design 使用。

本轮复用 0011 已完成的完整 Compare A/B，不再重复四次长时间 local-reuse 补充运行。若接线没有改变 M11 代码、版本、
位置或其他 Modifier 语义，组合审计足以证明正式 Pipeline 与已评估候选等价；若出现任何语义差异，必须停止并重新 A/B。

## 8. 九阶段冻结与后续权限

第 7 节全部通过后，当前 Compare profile 的 Modifier 集合冻结为九项。冻结表示：

- 当前样本和契约下，不再为了“清得更干净”扩展 Modifier；
- 新真实输入若暴露正文误删、边界错误或可证明的高价值噪声，可以另建 design；
- local-reuse 的稳定性、召回和分组契约在 GovDoc-compare 中单独研究，不反向改变 M11；
- “代码和机制已冻结”不等于当前真实产物已更新，也不等于已经迁移或适合生产。

再次运行 `.venv/bin/python -m govdoc_pilot` 会覆盖当前敏感产物，仍需单独明确授权。提交、推送、创建 PR、发布和修改
GovDoc-compare 同样不在本文权限内。实际迁移必须遵守目标仓库自己的 design 门。

## 9. 已知代价

- cleaned 会删除合法但不适合作为当前 Compare 证据的高置信目录，因此不再是通用阅读用途的完整 Markdown；
- local-reuse 可能因合法输入变化增减保留正文的候选窗口和持久化关系，逐条 evidence 身份不再是 M11 的回归契约；
- 本文只证明目录删除没有改写或跨接正文，不能证明 local-reuse 对全部潜在复用关系零漏召回；
- structured-simhash 的候选和分组减少是噪声下降证据，不等于人工金标下的总体精度结论；
- 当前 `artifacts/v0.7.0` 在另获落盘授权前继续反映八阶段结果，代码与本地产物会暂时处于不同阶段；
- 迁移前仍需在 GovDoc-compare 中重新确认依赖、入口、职责归属和目标仓库测试，不能直接复制整个 pilot。
