# GovDoc 基础 wheel 消费框架怎样工作

当前项目需要先验证正式 `mdpolish` wheel、真实文件边界和本地产物流程，再用 GovDoc 证据决定清洗规则。基础框架因此
刻意把“能运行文件流程”和“已经具备清洗能力”分开：前者已经实现，后者尚未开始。

## 当前数据流

入口只发现根 README 授权范围中的 `.md` 普通文件。它不会递归扫描 `gov_test_data`，也不会把 case README、审计文档、
大写 `.MD`、更深层文件或软链接加入输入。

每个文件按以下顺序独立处理：

1. 以 UTF-8 读取，并禁止 Python 自动改变原始换行；
2. 交给 `build_pipeline()` 返回的同一个 `mdpolish.Pipeline`；
3. 用上游正式 review API 建立 Markdown report 和 full JSON；
4. 成功时把 cleaned、report 和 JSON 写入当前版本的 `artifacts/`；
5. 失败时清理这篇文档可能残留的旧 cleaned，必要时清理无法确认有效的三类旧产物，再继续处理其他文档。

任一文档失败都会让整个命令返回非零退出码，不会因为其他文档成功而隐藏问题。

## 为什么保留相对目录

GovDoc 输入跨多个 case 存在相同 basename。若像论文 pilot 一样把结果全部写入一个平面目录，后写入的文件会覆盖先前
结果。当前框架保留输入相对于 `compare/` 的 `<case>/uploads/` 层级，使 cleaned、report 和 JSON 都能无歧义映射回
输入，同时不在代码中维护一份容易漂移的 case 清单。

这也意味着上游评审器需要逐个打开 JSON 叶子目录。评审器只读取显式目录的直属 JSON，本项目不为方便而包装其内部
接口或另写递归服务。

## 当前 Pipeline 为什么为空

项目尚未批准任何 GovDoc 清洗语义，也没有证据支持直接沿用英文论文规则。`build_pipeline()` 因此返回零 Modifier 的
Pipeline。这样可以真实验证 wheel 状态、review 交接、换行保留、输出映射和失败隔离，又不会把候选规则伪装成当前
能力。

空 Pipeline 的成功结果应与输入逐字一致，并报告零 Modifier、零 Change。这样的结果只能证明基础消费框架工作正常，
不能证明文档得到清洗、指标改善或适合生产。

## 安全边界

- 输入只以读取方式打开，框架没有任何写回输入目录的路径；
- cleaned、Markdown report 和 full JSON 都可能还原真实内容，只能位于被 Git 忽略的 `artifacts/`；
- UTF-8 解码异常会显式失败，不使用替换字符或静默降级；
- 只清理当前文档映射到当前版本目录的旧产物，不碰输入、其他版本或相邻仓库；
- 当前实现只安装 `mdpolish` 基础 wheel，不包含词典或论文项目 Modifier。

准确的安装、验证和运行命令只在根 README 维护。框架结构或运行行为变化时更新本文；规则选择和清洗原因应由后续
design 批准后另行说明。
