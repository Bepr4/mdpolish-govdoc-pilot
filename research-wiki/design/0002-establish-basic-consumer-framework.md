# 0002：建立 GovDoc 正式 wheel 基础消费框架

## 状态

已批准。2026-08-28，项目负责人要求参考 `mdpolish-wheel-pilot` 搭建整体框架，并明确授权在本文自审无问题后直接
实施。自审已确认输入边界、同名文件映射、空 Pipeline 含义和真实材料只读约束，按本文范围实施。本文自批准起冻结。

`extends: 0001`：保留独立仓库、相邻仓库只读、真实输入只读和产物只进入 `artifacts/` 的边界。

## 1. 问题与可观察现象

本项目目前只有治理和 Wiki 框架，尚不能验证正式 `mdpolish` wheel 的导入、GovDoc Markdown 文件发现、逐文档运行、
产物映射和评审报告交接。论文 pilot 已验证了薄消费骨架，但它的输入是单层目录中的 5 篇论文，并且绑定论文专用
Modifier，不能原样复制。

当前候选输入范围由根目录 `README.md` 指定。2026-08-28 只读检查发现，该范围内有 45 个 Markdown，分布在 7 个
`uploads` 目录，总大小为 38,152,713 字节；不同目录存在相同 basename。`gov_test_data` 中另有 9 个不在当前输入
范围内的 Markdown 说明或审计文件，不能因为使用递归扫描而把它们带入清洗。

因此第一版骨架除了复用论文 pilot 的 wheel 校验、换行保留、逐文档失败隔离和官方评审产物外，还必须解决多层输入
的精确发现与无碰撞输出。

## 2. 目标与非目标

### 目标

- 在本项目自己的 `.venv` 中安装并校验正式 `mdpolish v0.7.0` wheel；
- 只发现根 README 已授权范围内、扩展名严格为 `.md` 的普通文件；
- 保持输入目录和内容只读，所有写入只发生在被 Git 忽略的 `artifacts/`；
- 建立固定、容易读懂的 Pipeline 构造函数和逐文档运行入口；
- 保留输入相对路径，避免跨目录同名文件覆盖；
- 使用上游正式 review API 生成 Markdown report 和 full JSON，并可交给官方评审器；
- 用虚构 Markdown 和临时目录验证文件流程，不把真实内容放进测试、Wiki或日志结论。

### 非目标

本设计不做以下内容：

- 不实现或复制任何 GovDoc、论文项目 Modifier；
- 不选择上游通用 Modifier，不定义清洗语义、规则顺序或 profile；
- 不引入 `lexical` extra、词典或其他运行依赖；
- 不建立通用配置、动态规则注册、公共参数化 CLI、并发批处理或网页前端；
- 不递归处理 `gov_test_data` 下的其他 Markdown；
- 不运行 45 个真实文档的清洗，也不把零修改输出描述为清洗效果；
- 不修改 `mdpolish-wheel-pilot`、`mdpolish`、GovDoc-compare 或真实数据。

## 3. 候选方案

| 方案 | 优点 | 问题 | 决定 |
|---|---|---|---|
| 复制论文 pilot 全部代码 | 很快得到可运行项目 | 会带入论文 Modifier、单层路径假设和无关词典依赖 | 不采用 |
| 只建包和空 Pipeline，不建文件入口 | 不会误称已经清洗 | 无法验证本项目最关键的输入、输出和失败边界 | 不采用 |
| 移植薄骨架并做 GovDoc 路径适配 | 直接复用已验证公共 API，消费侧代码少 | 空 Pipeline 运行只会生成未变化副本，必须明确能力边界 | 采用 |
| 先建设通用 CLI 和 profile 系统 | 后续扩展方便 | 当前没有已批准的第二条使用路径，接口会提前固化未知需求 | 不采用 |

## 4. 决定与理由

### 4.1 版本与项目结构

固定使用正式 `mdpolish v0.7.0`，因为论文 pilot 已验证该版本的 Pipeline、review JSON 和官方评审器交接。本项目从
GitHub Release 独立下载 wheel 和 SHA-256 文件到自己的 `.wheel-cache/`，不得复制相邻仓库缓存，也不得从相邻源码树
导入。

新增最小结构：

```text
mdpolish-govdoc-pilot/
├── pyproject.toml
├── src/govdoc_pilot/
│   ├── __init__.py
│   ├── govdoc_pipeline.py
│   └── __main__.py
└── tests/
    └── test_govdoc_pipeline.py
```

`govdoc_pipeline.py` 只提供 `build_pipeline()`。当前返回不含 Modifier 的 `Pipeline`，使 wheel 调用、状态、报告和文件
流程可被真实组合方式验证，同时不暗中决定任何清洗规则。

`__main__.py` 只负责当前固定输入的发现、UTF-8 读写、调用 Pipeline、官方 review 渲染、逐文档状态和产物管理。
不接受命令行参数；未来确有第二条运行路径时再设计接口。

### 4.2 输入发现

代码以根 README 的当前范围为准，只匹配：

```text
/home/lihaoze/gov_test_data/compare/*/uploads/*.md
```

只接受匹配位置上的普通文件，不跟随目录递归，也不接受 `.MD`、各级 README、审计文档或非 Markdown 文件。发现结果按
完整路径排序，保证同一目录状态下的运行顺序确定。

### 4.3 产物映射

所有结果放在：

```text
artifacts/v0.7.0/
├── cleaned/<case>/uploads/<name>.md
├── reports/<case>/uploads/<name>.review.md
└── json/<case>/uploads/<name>.review.json
```

`<case>/uploads/<name>.md` 是输入相对于 `gov_test_data/compare/` 的路径。保留完整相对路径的代价是产物层级稍深，收益是
不会覆盖不同 case 中的同名文件，并且每份结果都能无歧义追溯到输入。代码不在仓库或 Wiki 中维护第二份 case 清单。

full JSON 和 Markdown report 都可能包含完整原文，只能留在被忽略的 `artifacts/`，不得提交。

### 4.4 运行与失败策略

每个文档独立执行：

1. 使用 UTF-8 和 `newline=""` 读取，不改变 LF、CRLF 或 CR；
2. 调用同一个 `Pipeline.transform()`；
3. 用 `build_review_document()`、`render_markdown_report()` 和
   `render_json_report(..., detail="full")` 建立正式评审产物；
4. `success` 时写 cleaned、report 和 full JSON；
5. `failed` 或 `unstable` 时保留可构建的 report 和 full JSON，并清除该文档可能残留的 cleaned；
6. 输入读取或 review 构建失败时清除该文档三类旧产物，报告错误并继续其他文档；
7. 任一文档有问题时最终返回非零退出码。

写入只允许位于 `artifacts/v0.7.0/`。清理只针对本轮文档映射到该目录的可再生产旧文件，不删除输入、其他版本产物或
不相关文件。

当前空 Pipeline 对合法输入应返回 `success`、零 Modifier、零 Change，cleaned 与输入逐字一致。这只证明基础框架可
运行，不表示已经清洗或适合生产。本文实施阶段不对 45 个真实文档运行入口。

## 5. 风险与边界

- 固定绝对输入路径只适用于当前本机 pilot；这是有意选择，不是公共接口承诺。
- 空 Pipeline 可能让 `cleaned/` 这个目录名产生误解；README 必须明确当前没有清洗规则，真实运行只会得到未变化副本。
- 45 个输入约 38 MB，full JSON 会重复保存阶段文本；本设计不实跑，因此不产生这批大型敏感产物。
- UTF-8 解码异常必须显式失败，不能替换字符或静默跳过。
- 当前不安装 `lexical` extra。以后任何上游通用 Modifier 或额外依赖都必须先由新 design 批准。
- 官方评审器只消费生成的 full JSON，不读取真实输入；本项目不包装其内部 HTTP API。

## 6. 实施范围

本文只授权：

1. 新增本 design，并更新 README 的当前阶段和准确安装、验证、运行说明；
2. 下载、校验并在本项目 `.venv` 安装正式 `mdpolish v0.7.0` 基础 wheel；
3. 新增 `pyproject.toml`、`govdoc_pilot` 三个源码文件和一个使用虚构文本的测试文件；
4. 验证正式 wheel 的版本和导入路径、`pip check`、自动测试、文档发现数量、Git 忽略与输入未被修改；
5. 如框架机制需要常青说明，新增对应 explanation。

不授权提交、推送、创建 PR、运行真实批量清洗、添加 Modifier、改变输入范围或修改任何相邻仓库。

## 7. 验收

- `mdpolish` 版本是 `0.7.0`，实际导入路径位于本项目 `.venv` 的 `site-packages`；
- wheel 的 SHA-256 校验通过，`pip check` 无损坏依赖；
- 测试使用虚构输入，覆盖空 Pipeline、精确 Markdown 发现、相对路径产物映射、换行保留、成功写出和失败隔离；
- 只读发现仍得到 45 个授权 Markdown，并排除范围外 9 个 Markdown；
- 本轮不创建真实 cleaned、report 或 full JSON，`artifacts/` 中不出现本轮真实产物；
- 真实输入在实施前后数量、总字节数和聚合 SHA-256 清单摘要一致；
- README 不把空 Pipeline、存在入口或通过测试描述为已经完成 GovDoc 清洗；
- Git diff 不包含真实正文、wheel、缓存、虚拟环境或敏感产物；
- `AGENTS.md` 与 `CLAUDE.md` 除第一行标题外逐字一致。
