# mdpolish GovDoc pilot

本项目在 `mdpolish` 源码仓库之外消费正式发布的 wheel，用真实但不入库的 GovDoc Markdown 样本研究项目规则、
组合顺序、文件适配和本地评审。它不是 `mdpolish` 源码仓库，也不承担 GovDoc-compare 的匹配算法职责。

## 当前阶段

2026-08-28 已建立独立仓库的治理与 Wiki 框架，并批准
[`0001-establish-independent-govdoc-pilot.md`](research-wiki/design/0001-establish-independent-govdoc-pilot.md)。

当前尚未安装项目虚拟环境或正式 wheel，尚未创建 Python 包、GovDoc Modifier、profile、Pipeline、公共 CLI、测试或
清洗产物，也没有运行真实文书清洗。已有目录只表示项目边界已经建立，不表示具备可运行能力。

任何清洗语义、规则顺序、输入适配、输出格式、报告和验收口径，都必须先在本项目新增 design 并等待明确批准。

## 当前数据边界

当前候选输入是：

```text
/home/lihaoze/gov_test_data/compare/*/uploads/*.md
```

这些文件来自真实业务材料，始终只读。`/home/lihaoze/gov_test_data/` 下的其他文件不自动进入本项目输入范围。
后续实验产物只能写入本仓库被 Git 忽略的 `artifacts/`，不得覆盖、移动、重命名或提交真实输入。
完整 cleaned、Markdown report 和 full JSON 都可能还原原文，只能作为本地敏感产物保存。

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

## 当前目录

```text
mdpolish-govdoc-pilot/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── .gitignore
└── research-wiki/
    ├── README.md
    ├── design/
    ├── explanation/
    ├── reference/
    ├── guides/
    └── scratch/
```

当前没有可用的安装、运行或验证命令。后续实现完成并实际验证后，命令只在本文件或对应 guide 的唯一权威位置记录。
