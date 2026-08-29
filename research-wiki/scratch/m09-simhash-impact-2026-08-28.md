# M09 暂缓记录：伪硬换行与 Compare 输入语义

## 1. 当前状态

M09 原计划把普通段落中的伪硬换行恢复为软换行。当前样本有 151,616 个行尾双空格，涉及 40 份文档，但这个数量只说明
问题覆盖面大，不能证明自动合并是安全的。

2026-08-28 经只读核对 GovDoc-compare 后，M09 已从本项目候选 Modifier 清单移除。本项目不实现、不启用也不实验运行
该规则；以后是否重新纳入，需要先研究 Compare 实际采用的算法、原文位置映射和普通段落识别边界，再通过新的 design
决定。本文件是未收敛的 scratch 记录，不是已批准规则。

## 2. 为什么暂缓

GovDoc-compare 不是直接对 Markdown 文件整体计算一个 SimHash。它先解析结构，再根据算法选择不同的匹配输入：

- `structured-simhash` 把空行分隔的普通正文块和表格行作为完整 match unit；
- `local-reuse` 把相邻普通正文 unit 用一个 ASCII 空格连接为连续文本流，表格和被排除结构是硬边界；
- `hybrid-table-prose` 只让表格行进入 SimHash，普通正文进入 `local-reuse`。

因此，“改一个换行”可能有三种不同后果：只改变 Markdown 版式、改变进入算法的规范文本，或者改变匹配单元与来源位置。
没有先固定算法和来源映射契约，就不能把 M09 当作普通格式清洗。

## 3. 已核对的行为

本轮只使用虚构中文文本验证，没有读取或复制真实正文。

### 3.1 同一现有正文块内

GovDoc-compare 会逐物理行执行既有 Markdown 清理，再用一个 ASCII 空格连接同一 source block 内的非空行。行尾两个空格
也会在逐行清理时被去掉。因此下面三种输入得到相同的 canonical text 和相同的 64-bit SimHash：

1. 两个空格加换行；
2. 普通单换行；
3. 把换行替换成一个 ASCII 空格。

如果 M09 删除换行时不保留空格，虚构样本的 SimHash Hamming distance 为 6；如果改写成 `<br>`，distance 为 7。
原因是当前 SimHash 使用 Unicode 字符 bigram，空格和 HTML 字符都会参与指纹。

即使 canonical text 相同，物理行合并后 source span 的数量和 offset 仍会变化。算法匹配结果不变，不等于查看器还能直接
定位到清洗前的原始 Markdown。

### 3.2 跨空行合并

对 `structured-simhash`，空行是 source block 和 match unit 边界。跨空行合并会把两个完整匹配单元变成一个，进而可能
改变 exact 分组、8 字门槛、SimHash 指纹、候选关系、相邻展示和来源位置。这不是单纯格式化，而是在重定义算法输入。

对 `local-reuse`，相邻普通正文原本就会用一个空格连成连续流。只在两个普通正文块之间跨空行合并并保留同一个空格时，
流文本可能保持不变；但 source block 和位置映射仍会变化。若中间存在表格、非正文、列表、标题、落款或其他有意义结构，
则不能从这个局部等价关系外推为安全。

## 4. 本轮结论

当前不保留 M09 候选，理由不是已经证明它永远不应实现，而是尚未确定它服务哪条 Compare 算法、是否必须回映原始文件，
以及如何可靠识别普通段落。151,616 行的覆盖规模会同时放大收益和误判，因此更需要先确定输入不变量。

M09 也不是 Compare 当前必需的预处理：对于同一 source block 内的物理换行，Compare 已经在解析阶段完成规范空格连接。
如果未来只追求 Compare 匹配效果，这一规则可能没有算法收益；如果还追求清洗后 Markdown 的可读性，则需要单独证明
版式收益值得承担来源映射成本。

## 5. 后续研究问题

重新评审 M09 前至少需要回答：

1. GovDoc 生产流程最终采用 `structured-simhash`、`local-reuse` 还是 `hybrid-table-prose`；
2. Compare 查看器必须定位清洗后的 Markdown，还是必须回映未经清洗的原始上传文件；
3. “普通段落”如何排除标题、列表、引用、地址、落款、图片、表格、代码和有意换行；
4. 安全型规则是否固定为“同一现有普通正文块内，将单换行替换成一个 ASCII 空格”；
5. 是否要求清洗前后的有序 `(block_kind, unit_kind, canonical_text)` 序列完全一致；
6. 在虚构样本通过后，如何对真实数据只做聚合 A/B，比较 match unit、exact 分组、fingerprint、候选边、最终分组和来源映射；
7. 若要高亮原始文件，如何保存并验证清洗编辑到原文 code-point offset 的映射。

## 6. 验证记录

2026-08-28 在 GovDoc-compare 的 `feature/mdpolish-preprocessing` 分支进行了只读核对：

- 检查结构解析、Markdown 行清理、SimHash、Pipeline 分流和 local stream 构建代码；
- 用虚构文本验证硬换行、单换行、空格连接、无空格连接、`<br>` 和跨空行场景；
- 运行 `test_text.py`、`test_structured_text.py`、`test_simhash.py`、`test_local_reuse.py` 和 `test_hybrid.py`，共 41 项测试通过；
- 没有修改 GovDoc-compare，也没有运行真实 GovDoc 清洗或 Compare 实验。
