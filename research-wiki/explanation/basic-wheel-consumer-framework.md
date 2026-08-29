# GovDoc 基础 wheel 消费框架怎样工作

当前项目用正式 `mdpolish` wheel 处理固定范围内的 GovDoc Markdown。文件发现、产物映射与失败隔离属于消费框架；首批
九项已实现职责由
[`0003-implement-first-nine-govdoc-modifiers.md`](../design/0003-implement-first-nine-govdoc-modifiers.md) 决定，0006 曾把
Compare 核心收缩为 M05、M07，当前又由
[`0007-add-content-pollution-modifiers.md`](../design/0007-add-content-pollution-modifiers.md) 增加 M17、M18a、M18b、M18c。
[`0008-handle-n02-m10-m19.md`](../design/0008-handle-n02-m10-m19.md) 进一步确认 N02 已由 Compare 承担、M10 暂缓，
并实现了尚未启用的 M19。
不同设计分开保存历史实现与当前选择，避免文件流程替规则猜测语义，也避免“未启用”被误解为“实现已删除”。

## 当前数据流

入口只发现根 README 授权范围中的 `.md` 普通文件。它不会递归扫描 `gov_test_data`，也不会把 case README、审计文档、
大写 `.MD`、更深层文件或软链接加入输入。

每个文件按以下顺序独立处理：

1. 以 UTF-8 读取，并禁止 Python 自动改变原始换行；
2. 交给 `build_pipeline()` 返回的同一个 `mdpolish.Pipeline`；
3. 用上游正式 review API 建立 Markdown report 和 full JSON；
4. 成功时把 cleaned、report 和 JSON 写入当前版本的 `artifacts/`；
5. 失败时清理这篇文档可能残留的旧 cleaned，必要时清理无法确认有效的三类旧产物，再继续处理其他文档。
6. 全部文档结束后，只用本轮实际写出的 full JSON 重建 `json-all/` 前端聚合视图。

任一文档失败都会让整个命令返回非零退出码，不会因为其他文档成功而隐藏问题。

## 为什么保留相对目录

GovDoc 输入跨多个 case 存在相同 basename。若像论文 pilot 一样把结果全部写入一个平面目录，后写入的文件会覆盖先前
结果。当前框架保留输入相对于 `compare/` 的 `<case>/uploads/` 层级，使 cleaned、report 和 JSON 都能无歧义映射回
输入，同时不在代码中维护一份容易漂移的 case 清单。

保留层级的 `json/<case>/uploads/` 始终是评审事实来源。由于上游评审器只读取显式目录的直属普通 JSON，入口在每轮末尾
按照已批准的 [`0005-rebuild-json-all-review-view.md`](../design/0005-rebuild-json-all-review-view.md) 额外生成平面
`json-all/`：文件名加 case 前缀，每项是指向权威 JSON 同一 inode 的普通硬链接，不使用评审器拒绝的符号链接，也不复制
大体积内容。

聚合视图先在同版本 `artifacts/` 内的临时目录完整构建并校验，再替换上一轮完整视图。它只收集本轮确实写成功的 JSON，
所以读取或评审失败的文档不会留下陈旧聚合项。硬链接或发布失败会让入口返回非零；权威分层 JSON 不受影响，半成品不会
作为正式 `json-all/` 发布。

## 当前 Pipeline 怎样组合规则

`build_pipeline()` 固定按 `M05 → M17 → M18c → M18b → M18a → M07` 构造六项 Compare 核心 Modifier。M05 先删除能
可靠配对的纯居中 `div` 外壳；M17 删除命中批准固定模板的完整物理行内容；M18c、M18b、M18a 再分别处理 LaTeX 视觉
命令循环、灾难性视觉填充和通用短周期循环；M07 最后在普通文本的保守范围内把确定多余的 `\-` 还原为 `-`。每项读取
前一项应用后的新快照，最终再由正式 Pipeline 复查六项；仍有提议时结果是 `unstable`，不会靠重复运行补第二遍。

每个项目规则只读取 `DocumentSnapshot.markdown` 并返回绑定当前哈希的精确编辑；M05 的开闭标签必须作为同一条原子提议
一起删除，M07 继续保护公式、HTML、链接目标、代码和表格等非普通文本范围。M17 与三个 M18 Modifier 只检查普通行、
ATX 标题和无序列表的可见正文，保护代码、HTML、表格、链接、图片和不支持的 Markdown 外层；命中后删除整行内容但
保留原行结束符，不建立 `unresolved`、隔离或运行时人工审核分支。模板、周期、覆盖率、命令和填充字符的精确边界以
0007、代码元数据和测试为准。

M19 v1.0.0 已实现，但 `build_pipeline()` 当前不调用它。它只在字母或数字之间还原批准的 `\~`、`\#` 和整行唯一
`\*`，并与 M07、M08 共用代码、HTML、表格、链接目标和公式等保护范围。只读审计中，M19 产生 458 个精确编辑，
对应改变 367 个 prose match unit 的 display/canonical text，没有改变 match unit 数量、类型或块边界。这证明它会进入
Compare 的匹配文字，不等于已经证明最终精度提高；是否启用仍须下一份 design。

M01、M02、M03、M04、M06、M08、M16、M19 的文件、工厂和独立测试继续保留，但当前 Pipeline 不调用它们。M01、M02、
M03、M06、M08 已因 Compare 输入影响不足或副作用移出核心；M04 不改变 Compare 的表格匹配文字，且当前坏表恢复已由
Compare 0009 承担；M16 等待图片资产、alt 和正文块边界策略；M19 等待启用决策。M10 当前没有实现，只有批准映射、
生效范围和 Compare 消费契约都具备后才重新设计。精确理由和重新评审条件以 0006、0008 为准，不能把这些规则静默加回
当前组合。

Pipeline 返回 `success` 只证明当前规则稳定执行；真实候选数量、内容质量改善和生产适用性仍需分别评估，不能由自动测试
结果替代。

## 安全边界

- 输入只以读取方式打开，框架没有任何写回输入目录的路径；
- cleaned、Markdown report 和 full JSON 都可能还原真实内容，只能位于被 Git 忽略的 `artifacts/`；
- `json-all/` 与分层权威 JSON 共享 inode，只用于只读评审，不应手工编辑；
- UTF-8 解码异常会显式失败，不使用替换字符或静默降级；
- 只清理当前文档映射到当前版本目录的旧产物，不碰输入、其他版本或相邻仓库；
- 当前实现只安装 `mdpolish` 基础 wheel，不包含词典或论文项目 Modifier，也没有新增运行依赖。

准确的安装、验证和运行命令只在根 README 维护。框架结构或运行行为变化时更新本文；规则选择和清洗原因应由后续
design 批准后另行说明。
