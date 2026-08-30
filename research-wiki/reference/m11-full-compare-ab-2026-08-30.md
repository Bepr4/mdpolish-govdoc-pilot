# M11 完整 Compare A/B：目录候选下降，但 local-reuse 正文结果无损门未通过

## 1. 结论和状态

2026-08-30 已完成
[`0011-remove-high-confidence-toc-blocks-and-freeze-pipeline.md`](../design/0011-remove-high-confidence-toc-blocks-and-freeze-pipeline.md)
第一阶段批准的候选实现、独立真实审计、结构化 SimHash 全量 A/B、local-reuse 默认预算 A/B 和必要的无墙钟补充运行。

结论分为两层：

- M11 候选实现本身通过：45/45 文档执行成功，17 个目录块各生成一条原子精确编辑，编辑区间守恒，二次提议为零；
  146 项项目测试全部通过。
- 完整 Compare A/B **不能整体判定通过**：exact、SimHash、表格和跨删除连接检查满足门槛，但 `003-10` 有 4 条 A 组
  local-reuse 持久化 evidence 的来源完全位于保留正文，B 组没有保留相同对齐窗口；最长一对为 1,428/1,418 字符，
  最远一对距目录删除位置 5,760 个 source code point。正文原文没有改写，变化来自 winnowing、common-seed 和星形分组
  重排，但现有结果不足以证明“正文结果无损”。

因此本轮只保留未导出的 `build_m11_candidate_modifier()`：没有导出正式工厂，没有修改当前八阶段 `build_pipeline()`，没有
覆盖 `artifacts/v0.7.0`，也没有修改 GovDoc-compare。按 0011 的门禁，不能进入第二阶段或宣称九阶段已经生效。

## 2. 固定环境和输入

| 项目 | 本轮值 |
|---|---|
| 日期与时区 | 2026-08-30，Asia/Shanghai |
| 本项目实施基线 | `97ac114b083c2cc795d74aa14ccc05245d7ae43d`；候选代码和本文尚未提交 |
| M11 候选源码 SHA-256 | `7f54adaa965a600a7507a62838c8690f2f446963c68bc8f117a1d26d928beb31` |
| Python | 3.13.11 |
| `mdpolish` | 0.7.0 |
| `mdpolish` 导入位置 | 本项目 `.venv/lib/python3.13/site-packages/mdpolish/__init__.py` |
| GovDoc-compare 提交 | `77f2d3c9206559f0657276a25eed9a979b9ea9f4` |
| 原始输入 | 根 README 固定的 45 份只读 Markdown，38,152,713 字节、21,720,694 code point |
| 本轮输入摘要 | `040e070da22e0a35360dc70983861602bb58a3bb061ff14e151186b6417b9530` |

本轮输入摘要按相对路径、NUL、单文件原始字节 SHA-256、NUL 的排序序列再做 SHA-256。它是本轮明确记录的方法口径，
不能与旧 reference 中其他聚合方法的摘要直接比较。

原始输入前后均为 45 份和 38,152,713 字节，上述摘要不变。审计前后当前 `artifacts/` 均为 182 个普通文件、
1,503,296,652 字节；临时 A/B 输入和结果曾写入本项目忽略目录，提取匿名聚合后已删除。GovDoc-compare 工作树原有的
`research-wiki/design/0019-mdpolish-preprocessing.md` 修改前后保持不变，本轮没有写入相邻仓库。

## 3. 候选实现和独立审计

### 3.1 Pipeline 与精确编辑

从同一批原始输入分别运行当前正式八阶段 A、运行到 M18d 的中间 Pipeline，以及不导出的九阶段候选 B：

- 三条路径均为 45/45 `success`、零失败、零 residual；
- 当前 `artifacts/v0.7.0/cleaned` 与 A 逐文档一致；
- M11 在正式位置输入与在 A 输出上独立调用，45/45 候选输出一致；
- B 输出再次调用 M11，45/45 均为零提议；
- 所有 `expected_text` 均与原 Markdown 对应区间逐字一致；按全部编辑逆序重建的全文与 wheel 正式应用结果逐字一致；
- 所有编辑范围外 code point 不变，末行换行和块外空白保持原样。

三条完整 Pipeline 和输入/产物守恒检查合计墙钟为 576.243 秒；这不是单次 Pipeline 性能基准。另一次只对当前 A 输出
调用 M11 的单轮计时为 14.458 秒，二次稳定性扫描为 14.214 秒，进程峰值 RSS 为 79,421,440 字节。

### 3.2 当前候选量

| 指标 | 结果 |
|---|---:|
| 高置信目录块 | 17 |
| 受影响文档 | 12 / 45 |
| 符合窄语法的目录项物理行 | 372 |
| 随块删除的专用目录标题 | 7 |
| 删除范围覆盖的物理行 | 525 |
| 原子 proposal / edit | 17 / 17 |
| 删除 code point | 21,394 |
| A / B code point | 20,669,432 / 20,648,038 |

525 个物理行包含 372 个目录项、7 个专用标题和块内已有空白行，不表示删除了 525 条 Compare 正文单元。17 块全部有
同文档后续标题精确重现证据，其中 7 块另有专用目录标题，1 块另有完整编号证据；页码形态为 313 个裸整数和 59 个同种
连字符成对包围整数。

design 前的 16 块、11 文档、358 行无法按冻结实现和现存 scratch 的严格形态明细重现：

- 冻结规则额外接受 1 个恰好 3 条的片段；三条标题均在后文以章节标题精确重现，满足明文最低门槛；
- 2026-08-29 scratch 中后来进入高置信候选的窄页码块按明细合计为当前 372 条，旧的 358 不是现存可执行检测器的输出；
- 本轮没有为追平旧数字放宽或收紧点线、页码、块大小和增强证据。

这 17 块中有两块分别紧邻同一条 31 字符正文的前后。M11 删除两侧目录后，该正文从 A 的混合 prose unit 中独立成为
1 个 B 组 match unit；原文逐字保留。该单元在 A 的其他文档中没有 exact，也没有 Hamming 距离小于等于 10 的
SimHash 关系。

## 4. 结构解析和表格守恒

| 指标 | A：八阶段 | B：增加 M11 | 差值 |
|---|---:|---:|---:|
| source block | 181,032 | 180,871 | -161 |
| prose source block | 166,958 | 166,797 | -161 |
| match unit | 222,121 | 221,967 | -154 |
| 短 prose block | 25,259 | 25,252 | -7 |
| 正常 HTML 表格 | 6,809 | 6,809 | 0 |
| 恢复 HTML 表格 | 741 | 741 | 0 |
| pipe table | 173 | 173 | 0 |
| 整表解析失败 | 0 | 0 | 0 |
| 隐式闭合行 / 不可恢复行 | 688 / 3 | 688 / 3 | 0 / 0 |
| 短 table row / 跳过空行 | 6,502 / 15,036 | 6,502 / 15,036 | 0 / 0 |

A 的 155 个 match unit 在 B 消失；前述 1 个保留正文单元在 B 被独立解析，因此净减少 154。154 个 A 单元的全部来源
span 都落在删除范围；另 1 个混合单元部分交叠目录范围。没有表格、代码、链接、图片或不支持的单行压缩目录被修改。

## 5. structured-simhash 完整 A/B

七个用例的 A、B 各以独立进程运行一次，配置为 `hamming_threshold=10`、`min_match_chars=8`、`max_blocks=120000`、
300 秒墙钟和默认结果字节预算；14 次均完整成功。

| 指标 | A | B | 差值 |
|---|---:|---:|---:|
| Compare 输入字节 | 36,665,919 | 36,631,563 | -34,356 |
| match unit / fingerprint | 222,121 / 161,154 | 221,967 / 161,000 | -154 / -154 |
| exact group | 8,068 | 8,068 | 0 |
| exact occurrence | 43,742 | 43,742 | 0 |
| candidate / verified pair | 52,579,628 | 52,506,611 | -73,017 |
| verified edge | 160,823 | 157,880 | -2,943 |
| similar group | 15,814 | 15,774 | -40 |
| permanent evidence edge | 20,459 | 20,346 | -113 |
| 结果 SQLite 合计 | 191,705,088 B | 191,471,616 B | -233,472 B |
| 七例墙钟合计 | 185.092 秒 | 185.624 秒 | +0.531 秒 |
| 单例峰值 RSS 最大值 | 334,868,480 B | 334,282,752 B | -585,728 B |

分组前按 canonical 文本哈希和距离建立 edge 签名后，B 的全部 verified edge 是 A 的严格子集，新增 0 条。被删除的
2,943 条 edge 距离分布为：

| 距离 | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 删除 edge | 2,011 | 37 | 166 | 62 | 124 | 186 | 124 | 62 | 39 | 70 | 62 |

星形分组重新选择代表后，持久化结果中有 74 条 B evidence 不是同文本对的 A permanent evidence；逐条回查后，它们全部
已存在于 A 的完整 verified edge 集合，不是 M11 生成的新 SimHash 候选。

design 前跨全部 45 文档、未按 Compare case 隔离的目录单元 pair 基线为 3,335 / 距离 0 为 3,251。本轮按实际删除或
改变的 155 个 A match unit 重新计算为 3,257 / 3,221；B 中这些 A 单元全部不存在。该差异与第 3.2 节候选口径差异一并
记录，不能把旧数值当作实现目标常量。正式 Compare 按 case 运行和先排除 exact canonical 的口径，则以上表 2,943 条
verified edge 为权威 A/B 差值。

## 6. local-reuse 默认预算与补充完成运行

local-reuse 固定使用 `stream_scope=prose`、16 字 k-gram、8 hash window、最短 48 字、seed gap 256、diagonal drift 64、
alignment band 96、最大编辑率 0.20、单 key 100,000、总 seed 5,000,000、alignment candidate 250,000 和
`max_blocks=120000`。

默认 300 秒和结果字节预算下，A/B 状态一致：

| 用例 | A | B | 说明 |
|---|---|---|---|
| `001-2` | 300 秒超时 | 输入逐字相同，复用 A | M11 无修改 |
| `002-21` | 300 秒超时 | 300 秒超时 | 均停在 alignment |
| `003-10` | 300 秒超时 | 300 秒超时 | 均停在 alignment |
| `004-2` | 完成 | 完成 | 15 exact / 74 similar 均不变 |
| `005-3` | 结果字节预算失败 | 输入逐字相同，复用 A | M11 无修改 |
| `006-3` | 完成 | 完成 | similar 83 → 81 |
| `007-4` | 完成 | 输入逐字相同，复用 A | M11 无修改 |

为了取得两个变化且默认超时用例的最终关系，另以双方相同配置关闭墙钟和结果字节发布上限；seed、candidate、block、
edge spool 和 4 GiB RSS 边界均保留：

| 用例 | 侧 | 墙钟 | 峰值 RSS | alignment candidate | accepted region | exact / similar | verified edge | 结果字节 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `002-21` | A | 1,137.472 s | 1,027,723,264 | 48,907 | 18,432 | 617 / 4,168 | 10,586 | 121,163,776 |
| `002-21` | B | 1,111.858 s | 1,021,853,696 | 48,172 | 18,430 | 617 / 4,167 | 10,584 | 121,085,952 |
| `003-10` | A | 558.572 s | 658,907,136 | 28,877 | 3,287 | 167 / 1,045 | 2,071 | 45,711,360 |
| `003-10` | B | 556.756 s | 657,944,576 | 28,809 | 3,282 | 167 / 1,044 | 2,067 | 45,682,688 |

四个变化用例合计，B 相对 A：

- local stream 字符 -21,169，selected fingerprint -9,981；
- emitted seed pair -21,158，alignment candidate -810，实际 alignment cell -101,284,040；
- accepted region -9，exact group 不变，similar group -4，verified edge -8；
- `002-21` 的 9,938 个 common-seed extension 降为 0，`003-10` 减少 6,644 个。

### 6.1 没有跨删除位置的有效 local-reuse 连接

B 的变化文档中有 47 个 selected fingerprint anchor 的 16 字窗口横跨目录删除点：`002-21` 36 个、`003-10` 3 个、
`004-2` 4 个、`006-3` 4 个。逐个检查 posting 后，这 47 个值都没有其他文档的匹配 posting，因此产生 0 个跨文档
`SeedPair`；没有 accepted region 或持久化 occurrence 横跨删除点。

持久化 evidence 因窗口和代表点重排出现 21 条 B-only 文本对：17 条与 A evidence 的来源范围重叠至少 95%，另 4 条
来自 A 中原本存在且未改写的正文范围。两个补充长跑用例中的 20 条长度为 102—2,130 字符，edit ratio 为
0.0244—0.20；默认预算完成用例中的另 1 条也通过 Compare verifier。21 条都没有 occurrence 接触或跨越删除边界。
这些属于候选选择后浮现的保留正文关系，不是目录两侧拼接。

### 6.2 仍不能证明正文结果无损

反向检查 A-only evidence 时，`003-10` 有 4 条来源完全位于删除范围外：

- 对齐两端长度分别为 92/106、100/102、115/93 和 1,428/1,418；
- edit ratio 为 0.0763—0.1913；
- 最近目录删除位置距离为 4—5,760 个 source code point；
- 其中两对的两个 canonical item 仍在 B 结果中但被分到不同 group；另外两对至少一个原对齐 item 不再持久化。

其正文 source span 在 A/B 中逐字相同，变化由目录删除后 fingerprint/common-seed 选择和全图星形分组传播造成，不是 M11
直接删掉正文。但 0011 的通过条件要求确认没有正文结果损失；当前不能把这 4 条结果变化归为纯目录删除或仅 offset 平移，
所以不能整体通过 A/B。继续接受这种全图重排、给 Compare 增加硬边界，或改变 local-reuse 验收单位都会改变冻结设计，
需要新的 superseding design，不能在候选实现中静默调整。

## 7. 验证和清理

本轮实际执行：

```text
mdpolish 导入/版本检查：通过，0.7.0 来自本项目 site-packages
pip check：No broken requirements found
pytest：146 passed in 5.38s
M11 候选独立审计：45/45 success，0 residual，二次提议 0
structured-simhash：A/B 各 7/7 完成
local-reuse 默认预算：两边状态逐例一致
local-reuse 补充完成运行：002-21、003-10 的 A/B 共 4 次完成
输入：前后 45 份、38,152,713 字节，聚合摘要不变
当前 artifacts：前后 182 个普通文件、1,503,296,652 字节
GovDoc-compare：提交和原有工作区修改不变
```

临时 A/B Markdown、SQLite、manifest、failure 和运行辅助脚本已删除，不能从本文还原客户正文。未运行真实 GovDoc 清洗
入口，未覆盖当前正式产物，未提交、推送、创建 PR 或发布。
