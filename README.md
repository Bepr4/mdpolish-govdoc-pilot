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
  批准并实现 M01、M02、M03、M04、M05、M06、M07、M08、M16，按固定顺序组成首条 GovDoc Pipeline。

2026-08-28 还完成了
[`govdoc-markdown-cleaning-opportunities.md`](research-wiki/reference/govdoc-markdown-cleaning-opportunities.md) 的只读问题
盘点：当前证据可拆成 16 个候选 Modifier 职责，另有 6 类问题必须交给回源、表格恢复、OCR、资产或对比流程。该报告
不是已批准规则；只有 0003 明确选择的九项已经进入当前 Pipeline。

各候选的单一职责、真实统计、匿名例子和不处理边界统一查阅
[`govdoc-modifier-responsibility-catalog.md`](research-wiki/reference/govdoc-modifier-responsibility-catalog.md)。M18 已明确为
必须治理的清洗问题；N02 损坏 HTML 表格也必须治理，但它属于恢复流程，不计入字符串 Modifier 数量。两者的具体算法和
输出契约仍须经过后续 design。

当前项目有可运行的基础框架、9 个 Modifier 和 34 项虚构输入测试。九项规则各自位于独立文件，其中 M06 直接复用正式
wheel 的 `html_table_layout()`，其余八项是本项目的纯提议函数。M16 只适用于当前“Markdown 输入目录没有图片资产”的
固定 profile，不是通用图片清理规则。

2026-08-29 已完成一次只读、内存内的候选聚合审计；随后经项目负责人明确授权运行首批真实清洗。45 份输入中 44 份为
`success` 并写出 cleaned、Markdown report 和 full JSON，1 份为 `unstable`，只写出 report 和 full JSON、不提供 cleaned。
增加规则、改变语义、成员、顺序或 profile，仍须经过对应 design 和明确批准。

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
│   ├── govdoc_pipeline.py          # 按批准顺序组装九项 Modifier
│   ├── modifiers/                  # 每项规则一个文件，另含最小范围辅助
│   └── __main__.py                 # 固定输入发现、逐文档运行与产物写入
├── tests/
│   ├── modifiers/                  # 九项规则的独立虚构测试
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

该命令会读取当前真实输入并生成包含原文的敏感产物。2026-08-29 经明确授权首次运行；当前结果为 44 份 `success`、
1 份 `unstable`。不稳定文档的 M16 删除图片后留下 5 个空 ATX 标题，最终 M01 复查因此产生 residual proposal；入口
按约定不为它写出 cleaned。再次运行或改变规则仍需要对应授权。

产物按输入相对路径写入：

```text
artifacts/v0.7.0/
├── cleaned/<case>/uploads/<name>.md
├── reports/<case>/uploads/<name>.review.md
└── json/<case>/uploads/<name>.review.json
```

不同文档独立处理；读取或评审构建失败会清除该文档的同版本旧产物并继续，任一文档有问题时命令最终返回非零退出码。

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
  --port 8765
```

当前唯一的 `unstable` 文档位于 `007-4`，可用下面的命令打开其所在 case：

```bash
.venv/bin/mdpolish-reviewer \
  --review-dir artifacts/v0.7.0/json/007-4/uploads
```

评审器只监听本机地址；在终端按 `Ctrl+C` 停止。full JSON 含真实原文，不能复制到公开目录、提交 Git 或通过公网暴露。

完整的当前框架机制与限制见
[`basic-wheel-consumer-framework.md`](research-wiki/explanation/basic-wheel-consumer-framework.md)。
