# 0003：实现首批九个 GovDoc Modifier

## 状态

草稿，待项目负责人批准。2026-08-29，项目负责人选择 M01、M02、M03、M04、M05、M06、M07、M08、M16 作为首批
实现范围，并要求每个 Modifier 单独放在 `src/govdoc_pilot/modifiers/` 下的一个 Python 文件中，便于逐项审查。

`extends: 0002`：保留正式 `mdpolish v0.7.0` wheel、固定输入发现、真实输入只读、产物只进入 `artifacts/`、逐文档失败
隔离和官方评审产物边界。本文获批前不实施；获批后只授权本文列出的九项，不自动扩展到其他候选。

## 1. 问题与证据

当前基础框架的 Pipeline 为空。问题盘点已经找到 16 个候选职责，但上下文推断、内容污染和表格恢复的风险差异很大，
不适合一次全部实现。首批九项具有局部、可复核的目标形态，其中 M06 还可直接复用 wheel 的公开通用能力。

职责、真实统计和匿名例子以
[`govdoc-modifier-responsibility-catalog.md`](../reference/govdoc-modifier-responsibility-catalog.md) 为准；上游扩展接口以
[`mdpolish-modifier-minimum-contract.md`](../reference/mdpolish-modifier-minimum-contract.md) 为准。本文只决定项目规则、
保真边界、代码组织、组合顺序和验收，不复制两份 reference 的完整统计。

2026-08-29 的补充只读结构核对得到以下实施相关事实：

- M01 的 143 个宽候选全部是 0 缩进、1—2 个 `#`；120 行另有两个尾部空格；
- M02 的 235 个宽候选全部是 H1，其中 223 个以中英文或批准标点开头，11 个以数字开头，1 个以 `[` 开头；
- M04 的 3,083 个空行全部是无属性 `<tr>…</tr>`，没有需要保留的行属性；
- M05 的 2,621 个开标签全部是字面量 `<div align="center">`；
- M07 的 1,474 个 `\-` 中，1,393 个左右均为 Unicode 字母或数字；另有至少 8 处位于含 `$` 的行、5 处位于 HTML 行；
- M08 的 10 个 NBSP 位于普通文本行，另外 1 个 NBSP 和 5 个 U+200B 位于含管道符的行；
- M16 的 8,471 个图片引用中有 1,398 个非空 alt，全部属于字面量 Base64 省略占位。删除完整图片语法会一并删除这些
  alt，这是已知且不可隐藏的代价。

这些数字是异常信号和结构分布，不是为了让实现“追平数量”而放宽规则的指标。

## 2. 目标与非目标

### 2.1 目标

- 每个职责单独构造一个标准 `mdpolish.Modifier`，只提议精确编辑，不直接改全文或文件；
- 每个 Modifier 使用单独的规则文件、稳定 ID、版本、参数、`applicability` 和中文 `reason`；
- 不确定内容默认保留，代码、公式、表格、损坏结构和不支持语法按各项边界 fail closed；
- M06 直接组合正式 wheel 的 `html_table_layout()`，不复制上游实现；
- 将九项按确定顺序加入现有 `build_pipeline()`，最终复查必须为 `success`；
- 每项用独立的虚构测试文件覆盖正例、反例、多命中、空文档、换行保留和幂等性；
- 初始实现完成后只对真实输入做不落盘的候选数量审计，不写回输入，也不生成可还原正文的 Git 内容。

### 2.2 非目标

本文不授权：

- 实现 M09—M15（除已选 M16）、M17、M18 或 N01—N06；
- 处理目录点线、页码、页眉页脚、标题片段合并、内容污染或损坏表格恢复；
- 引入 Markdown AST、HTML 容错解析器、`lexical` extra、词典或其他运行依赖；
- 建立动态规则注册、profile 系统、通用 CLI 或可配置规则顺序；
- 从相邻源码仓库导入、复制上游 Modifier，或修改 `mdpolish`、GovDoc-compare、论文 pilot；
- 读取图片资产、PDF/DOCX 或网络来补写内容；
- 在初始代码审查前运行真实批量入口或写出真实 cleaned、Markdown report、full JSON。

M18 和 N02 已确定必须治理，但各自需要单独 design，不因优先级高而并入这批局部规则。

## 3. 候选方案

| 方案 | 优点 | 问题 | 决定 |
|---|---|---|---|
| 九项写在一个 `govdoc_modifiers.py` | 文件少 | 职责、测试和 diff 混在一起，不便逐项审查 | 不采用 |
| 每项一个规则文件，只有最小共享偏移工具 | 规则边界可单独阅读，共同契约不重复造框架 | 文件数量较多 | 采用 |
| 所有规则都用全局正则替换 | 代码短 | 会进入代码围栏、公式、表格或损坏结构，无法处理配对标签 | 不采用 |
| 给本项目引入完整 Markdown/HTML 解析器 | 结构信息更多 | 依赖和行为面远超首批局部职责，N02 仍需单独恢复设计 | 不采用 |
| 复制上游 HTML table layout 并改 ID | ID 统一 | 重复实现正式 wheel，未来会漂移 | 不采用 |
| M16 在 `propose` 中访问文件系统验证图片 | 能判断相对资产是否存在 | 违反 Modifier 纯函数契约，`DocumentSnapshot` 也没有文件路径 | 不采用 |

## 4. 代码结构与公共形状

### 4.1 文件布局

获批后新增：

```text
src/govdoc_pilot/
├── govdoc_pipeline.py
└── modifiers/
    ├── __init__.py
    ├── _support.py
    ├── m01_remove_empty_atx_heading.py
    ├── m02_fix_atx_heading_spacing.py
    ├── m03_unlink_word_toc.py
    ├── m04_remove_empty_html_table_row.py
    ├── m05_unwrap_center_div.py
    ├── m06_format_strict_html_table.py
    ├── m07_unescape_hyphen.py
    ├── m08_normalize_special_spaces.py
    └── m16_remove_markdown_image.py

tests/modifiers/
├── test_m01_remove_empty_atx_heading.py
├── test_m02_fix_atx_heading_spacing.py
├── test_m03_unlink_word_toc.py
├── test_m04_remove_empty_html_table_row.py
├── test_m05_unwrap_center_div.py
├── test_m06_format_strict_html_table.py
├── test_m07_unescape_hyphen.py
├── test_m08_normalize_special_spaces.py
└── test_m16_remove_markdown_image.py
```

每个 `mNN_*.py` 只构造对应的一项 Modifier。`__init__.py` 只显式导出九个 `build_mNN_modifier()` 工厂；不在导入时扫描
文件、构造 Pipeline 或执行提议。`_support.py` 不是 Modifier，只提供物理行半开区间、保留原始行尾、围栏代码、行内代码、
HTML 注释保护范围和绑定快照的精确 `TextEdit` 构造辅助；不得放入任何 M 编号的业务判断。

如果实施时发现 `_support.py` 需要演变成通用 Markdown 解析器，应停止实施并回到 design，而不是扩大帮助函数。

### 4.2 元数据

| 编号 | 规则文件 | `modifier_id` | 首版版本 | 构造方式 |
|---|---|---|---|---|
| M01 | `m01_remove_empty_atx_heading.py` | `govdoc.remove_empty_atx_heading` | `1.0.0` | 项目纯提议函数 |
| M02 | `m02_fix_atx_heading_spacing.py` | `govdoc.fix_atx_heading_spacing` | `1.0.0` | 项目纯提议函数 |
| M03 | `m03_unlink_word_toc.py` | `govdoc.unlink_word_toc` | `1.0.0` | 项目纯提议函数 |
| M04 | `m04_remove_empty_html_table_row.py` | `govdoc.remove_empty_html_table_row` | `1.0.0` | 项目纯提议函数 |
| M05 | `m05_unwrap_center_div.py` | `govdoc.unwrap_center_div` | `1.0.0` | 项目纯提议函数 |
| M06 | `m06_format_strict_html_table.py` | `markdown.html_table_layout` | wheel `1.0.1` | 直接返回 `html_table_layout()` |
| M07 | `m07_unescape_hyphen.py` | `govdoc.unescape_hyphen` | `1.0.0` | 项目纯提议函数 |
| M08 | `m08_normalize_special_spaces.py` | `govdoc.normalize_special_spaces` | `1.0.0` | 项目纯提议函数 |
| M16 | `m16_remove_markdown_image.py` | `govdoc.remove_markdown_image` | `1.0.0` | 项目纯提议函数 |

M06 保留上游 ID、版本、参数、`applicability` 和 `reason`，概念编号只体现在本项目文件名和文档中。为统一 ID 而重新包装
或复制其 `propose` 都不允许。

项目 Modifier 的 `parameters` 必须记录所有影响结果的固定选择，例如允许的标题首字符类别、最大缩进、Word 锚点格式、
空表格行是否允许属性、M07 邻字符类别、M08 的两个替换值、M16 的目标类型和 `remove_alt_text=True`。不把规则只写成
代码常量而在报告中隐藏。

## 5. 九项精确语义

除 M06 使用上游自己的严格解析外，项目规则都必须先应用共同保护范围：围栏代码、行内代码、缩进代码和 HTML 注释中的
相似文本一律不编辑。下面各项再增加自己的表格、公式、链接或标签边界；共同保护不是允许规则扩大到其他上下文的替代品。

### 5.1 M01：删除空 ATX 标题标记

只处理围栏代码和缩进代码之外、物理行内容符合 `0—3 个空格 + 1—6 个 # + 可选横向空白` 的位置。编辑范围是该行除
LF、CRLF 或 CR 之外的完整内容，替换为空字符串，因此原有行尾和相邻块间距保持不变。

不删除换行，不处理 7 个以上 `#`、带标题文字的行、代码里的 `#` 或行内 `#`。尾部两个空格属于被删除的空标题标记
范围，但不会触发 M09 类段落重组。

### 5.2 M02：修复 ATX 标题标记后的缺失空格

只处理围栏/缩进代码之外、最多 3 个前导空格、1—6 个 `#` 后立即跟标题正文的物理行。编辑是紧随 `#` 的零长度插入，
插入一个 ASCII 空格；标题正文、前导缩进、尾部空格和行尾保持逐字不变。

首版只允许标题正文以 Unicode 字母或 `(`、`（`、`“`、`《` 开头。宽统计中 11 个数字开头和 1 个 `[` 开头候选默认
保留，因为它们可能是标签、编号或链接而非标题。`#######text`、已有空格、空标题和围栏代码不处理。

### 5.3 M03：解除悬空 Word TOC 链接

识别围栏/行内代码之外、单物理行内的简单 Markdown inline link：目标必须严格为 `#_Toc` 加十进制数字。若同一快照中
存在对应的显式 HTML `id` 或 `name` 锚点，保留链接；目标不存在时，把完整 `[label](#_Toc…)` 替换为原 `label`。

该规则只解除链接，不修改 label。以真实形态为例，`[〈目录文字〉](#_Toc123)` 变为 `〈目录文字〉`；目录页码仍保留，
以后是否由 M11 处理不属于本文。嵌套括号/方括号、引用式链接、目标带 title、非 `_Toc` 链接和语法不完整链接 fail closed。

### 5.4 M04：删除严格空 HTML 表格行

只删除围栏代码之外、开标签字面上无属性且开闭之间只有空白的 `<tr>…</tr>` 片段。允许标签间有 LF、CRLF、CR、空格或
制表符；编辑范围只覆盖该空 `tr` 元素，不吞元素外的缩进、相邻文字或换行。

带任意属性、`td`/`th`、注释、实体或可见文字的行不处理。M04 不判断表格是否整体完整，也不补标签、单元格或 span；
它只能删除内容为空且属性为空的节点。N02 的恢复职责不在本文。

### 5.5 M05：去除精确居中 `div` 外壳

只选择字面量 `<div align="center">`，并用同一快照内所有 `div` 开闭标签的栈式配对找到对应 `</div>`。只有开闭关系
完整、没有跨越围栏代码且配对唯一时才提议修改。一个外壳形成一条 `ProposedChange`，其中用两条 `TextEdit` 原子删除
开标签和对应闭标签；内部文字、Markdown、表格、缩进和换行全部保留。

大小写不同、属性顺序不同、含额外 class/style/id、未闭合、悬空关闭或配对不确定的 `div` 保持原样。嵌套 `div` 使用完整
栈配对，不能把最近出现的任意 `</div>` 当成结束。

### 5.6 M06：格式化严格完整的单行 HTML 表格

`m06_format_strict_html_table.py` 只调用并返回 `mdpolish.modifiers.html_table_layout()`。其正式语义保持 wheel 契约：只把
严格完整、受支持、当前为单物理行且行尾风格不混合的表格展开为一行一个外层表格行；复杂 HTML、损坏表格和已经换行的
表格保持原样。

本项目不复述或改写其解析器，不把 M04/N02 能力塞入包装文件。M04 先删除严格空行，M06 再按上游能力判断剩余表格是否
可布局。

### 5.7 M07：还原普通编号中的多余 `\-`

只处理左右相邻字符都满足 Python `str.isalnum()` 的 `\-`，把两个字符替换为一个普通 `-`。这覆盖当前主要的数字编号和
字母数字组合，同时排除行首列表逃逸、空白相邻和多数标点用法。

围栏代码、行内代码、HTML 注释、HTML 标签/属性、Markdown 链接目标、图片目标以及 `$...$`、`$$...$$`、`\(...\)`、
`\[...\]` 数学范围全部保护。数学分隔符不配对、HTML/Markdown 结构无法安全确定时，该行相关候选保持原文。M07 不处理
普通 `-`，也不改项目编号的其他字符。

### 5.8 M08：规范普通文本中的 NBSP 与 U+200B

只在普通正文、ATX 标题、列表可见文字和引用可见文字中执行：U+00A0 替换为一个 ASCII 空格，U+200B 替换为空字符串。
每个码位是独立、稳定排序的精确编辑。

围栏/行内/缩进代码、HTML 注释、HTML 标签、HTML 表格块、链接目标、图片目标和数学范围全部保持原样。首版把任何含
未转义 `|` 的物理行保守视为 GFM 表格候选并整行保持，因此当前其中的 1 个 NBSP 和 5 个 U+200B 不会为了追平 16 个
宽信号而被修改。

### 5.9 M16：删除当前 Markdown-only profile 的无效图片引用

`DocumentSnapshot` 没有文件路径，Modifier 也不得访问文件系统。因此 M16 不声称运行时验证资产存在性，而是落实当前
固定输入 profile 的已审计事实：输入目录没有可用图片资产。

首版只识别围栏/行内代码和 HTML 注释之外、单物理行内、无嵌套方括号和括号的 inline Markdown 图片，并删除以下完整
语法：

1. 字面量 `data:image/...;base64...` 省略占位；
2. 含 `page=...` 与 `bbox=...` 的伪 URL；
3. 所有相对图片目标。

HTTP(S)、真实非省略 data URI、绝对路径、引用式图片、HTML `<img>`、多行或不支持的嵌套语法保持原样。删除范围是完整
`![alt](target)`，不保留 alt、不生成缺失标记、不 OCR、不补图；因此当前 1,398 个非空 placeholder alt 也会删除。
如果未来输入获得资产目录或需要保留 alt，必须新增 superseding design 和升版，不能静默改变 M16。

## 6. 组合顺序和冲突

`build_pipeline()` 固定按编号顺序构造：

```text
M01 → M02 → M03 → M04 → M05 → M06 → M07 → M08 → M16
```

选择编号顺序是为了让报告和目录容易对应，同时存在两个必要依赖：M04 必须早于 M06，使严格空行先消失；M05 早于 M06，
使纯版式外壳不影响上游严格表格识别。M07/M08 即使在 M06 之后也必须继续屏蔽表格，不能修改展开后的单元格。

各 Modifier 读取前一项形成的新快照，不共享预先计算的 offset、缓存或候选。任何规则不得提议跨职责“顺手修复”。最终
只读复查出现 residual proposal 时整份文档为 `unstable`，不能通过重复运行掩盖顺序问题。

当前只建立这一条固定 Pipeline，不增加启停参数或替代顺序。改变成员或顺序属于新的设计变更。

## 7. 测试与验收

### 7.1 每个规则的虚构测试

每个独立测试文件至少覆盖：

- 元数据：准确 ID、版本、冻结参数和非空 `applicability`；
- 正例、无命中、多个命中和空文档；
- LF、CRLF、CR 相关位置保持，规则不负责时逐字保留；
- 围栏代码、行内代码、缩进代码和 HTML 注释保护；涉及规则还要覆盖公式、表格、链接、图片或损坏结构；
- `propose()` 返回 tuple，编辑绑定当前 SHA-256、`expected_text` 与半开区间准确；
- 通过 `Pipeline` 得到 `RunStatus.SUCCESS`，断言最终文本和实际 `Change`；
- 对成功输出再次运行时零 Change、无 residual proposal。

专项边界包括：

- M01 不吞换行和正文标题；M02 保留数字/`[` 开头宽候选；
- M03 保留实际存在的锚点和非 Word 链接；
- M04 保留带属性或带单元格的 `tr`；
- M05 验证成对双编辑的原子性、嵌套、悬空和不支持属性；
- M06 验证返回的是正式 wheel Modifier，并保留损坏/多行/混合行尾表格；
- M07 保留列表逃逸、公式、代码、HTML 和链接目标；
- M08 保留 GFM/HTML 表格、公式和代码中的特殊空白；
- M16 明确验证非空 alt 被一并删除，同时保留 HTTP(S)、真实 data URI、绝对路径和不支持语法。

### 7.2 组合测试

新增一个只含虚构文本的组合测试，至少在同一文档中触发九项，断言：

- Modifier 顺序和报告 ID 与本文一致；
- M04 删除空行后 M06 能稳定布局其支持的完整单行表格；
- M05 的双编辑没有和内部其他编辑冲突；
- 最终状态为 `success`，再次处理输出时全部 Modifier 零修改；
- 当前固定文件入口产生的 review JSON 按顺序记录九个 Modifier，不再断言 `modifier_count == 0`。

现有基础框架测试中“空 Pipeline”事实必须随实现更新，不能保留已过时断言或通过测试专用分支伪造空 Pipeline。

### 7.3 真实输入只读审计

代码和虚构测试通过后，可以在内存中对根 README 指定的 45 份输入运行各 Modifier 的 `propose()`，只记录每项候选数、
涉及文件数、失败数和耗时聚合，不输出原文、真实文件名、单条编辑或完整结果。审计前后重新检查输入文件数量和总字节数；
任何候选数与 reference 信号差异都要解释规则收窄原因，禁止为了对齐数字放宽边界。

初始实施不调用真实批量入口，不写 cleaned、Markdown report 或 full JSON。项目负责人完成代码审查并明确要求后，才能按
现有文件入口把真实产物写入被忽略的 `artifacts/`。

### 7.4 基础验收

- 每个 Modifier 恰好一个规则文件，目录和命名符合第 4.1 节；
- 正式 wheel 版本仍是 `0.7.0`，导入路径位于本项目 `.venv` 的 `site-packages`；
- `pip check`、全部自动测试和 `git diff --check` 通过；
- 不新增运行依赖，不从相邻源码树导入；
- Git diff 不包含真实正文、真实文件名、wheel、缓存、环境或 `artifacts/`；
- `AGENTS.md` 与 `CLAUDE.md` 除第一行标题外一致；
- README、当前机制 explanation 和测试只在本文获批并实施后更新，不能在草稿阶段把九项写成已有能力。

## 8. 风险与已接受代价

- M02 为保真放弃 12 个数字/`[` 开头宽候选；这是有意漏改，不是缺陷。
- M04 的“内容为空”不等于整个表格可恢复；它不能替代 N02。
- M05 只支持当前真实出现的精确标签形态，其他等价 HTML 保留。
- M06 的 ID 和版本不以 `govdoc.*` 开头；这是直接复用上游、避免复制实现的代价。
- M07 只处理字母数字两侧的 `\-`，会漏掉其他可能多余的转义。
- M08 会保留表格中的 6 个宽候选，避免在没有表格语义设计时改变单元格。
- M16 与当前 Markdown-only 数据边界强绑定，并删除 1,398 个非空 alt；它不是可迁移到有资产项目的通用图片规则。
- 简单保守的 Markdown 范围扫描不是完整 CommonMark 解析器；遇到未知或不闭合结构必须少改，不能猜测。

## 9. 实施授权边界

本文获批后只授权：

1. 新增第 4.1 节列出的 Modifier、最小内部辅助和虚构测试文件；
2. 按第 6 节把九项接入现有固定 Pipeline；
3. 更新受实现影响的 README、基础机制 explanation 和现有测试；
4. 执行第 7 节的环境、自动测试和真实输入不落盘聚合审计。

不授权提交、推送、创建 PR、修改相邻仓库、修改真实输入、运行真实批量入口或写出真实清洗产物。实施中如果必须改变任一
Modifier 的职责、M16 图片政策、Pipeline 顺序、依赖或公共接口，应停止并回到 design 评审。
