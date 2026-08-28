# 0001：建立独立的 GovDoc 清洗孵化项目

## 状态

已批准。2026-08-28，项目负责人决定新建 `mdpolish-govdoc-pilot`，不再把 GovDoc 流水线加入现有论文专用的
`mdpolish-wheel-pilot`。本文自批准起冻结。

## 1. 问题

`mdpolish-wheel-pilot` 的入口、项目 Modifier、Pipeline、测试和真实验收都绑定 5 篇英文论文。GovDoc 材料具有不同的
数据边界、转换噪声、规则证据和验收方法。如果在同一项目中维护第二条流水线，就需要提前引入 profile、通用 CLI、
多套文件适配和报告目录，也会让论文已经验收的能力边界与 GovDoc 的探索状态混在一起。

两类项目真正共享的稳定机制已经由正式 `mdpolish` wheel 提供。消费侧可复用的主要是少量运行方式，不足以支持现在
抽取一个跨项目公共框架。

## 2. 决定

建立独立私有仓库 `Bepr4/mdpolish-govdoc-pilot`，本地路径固定为：

```text
/home/lihaoze/work/mdpolish-govdoc-pilot
```

职责分工如下：

| 对象 | 职责 |
|---|---|
| `mdpolish` | 提供通用 Modifier、Pipeline、精确编辑、稳定性检查、报告和评审器 |
| `mdpolish-wheel-pilot` | 继续维护已经验收的英文论文流水线，不接入 GovDoc 规则 |
| `mdpolish-govdoc-pilot` | 孵化 GovDoc 专用规则、组合顺序、文件流程和真实材料评审 |
| GovDoc-compare | 继续维护对比算法；待规则成熟并另建设计后再决定怎样迁移 |

## 3. 复用边界

允许参考或机械移植的薄骨架包括：

- 从本项目虚拟环境导入固定正式 wheel 的校验方式；
- 保留原始换行的 UTF-8 Markdown 读写；
- 逐文档运行、失败隔离和旧产物处理原则；
- cleaned、Markdown report、full JSON 与官方评审器的交接方式。

以下内容不得作为 GovDoc 的默认能力复制：

- 论文项目的 4 个 Modifier；
- 论文专用精确断词例外、词典参数和 7 步 Pipeline；
- 论文文件名、输入输出目录、修改计数和真实验收结论；
- 为两个 pilot 提前建设的共享消费层、动态 profile 框架或通用 CLI。

GovDoc 是否使用某个上游通用 Modifier，也必须由本项目后续设计和证据决定，不能因为论文项目使用过就自动继承。

## 4. 数据边界

当前候选输入范围由根目录 `README.md` 维护。真实文件始终只读；本项目不在仓库中建立真实数据副本或软链接。
所有 cleaned、review、JSON 和实验结果只能写入被忽略的 `artifacts/`，不得进入 Git。

读取 `mdpolish`、论文 pilot 和 GovDoc-compare 只用于理解公共接口和职责，不授权修改这些相邻仓库。

## 5. 当前实施范围

本设计只批准以下框架工作：

1. 创建本地项目目录和私有 GitHub 仓库；
2. 建立根 `README.md`、同步的 `AGENTS.md` / `CLAUDE.md` 和 `.gitignore`；
3. 建立 `research-wiki` 的 design、explanation、reference、guides、scratch 分类；
4. 记录真实输入只读、产物只进 `artifacts/` 和相邻仓库默认只读的边界。

当前不批准安装依赖、复制代码、读取真实正文、定义 GovDoc 清洗语义、创建 profile、实现文件适配、运行实验或建立 CLI。
这些工作必须分别经过后续设计确认。

## 6. 跨仓后续

GovDoc-compare 的 `0019-mdpolish-preprocessing` 仍记录“在 `mdpolish-wheel-pilot` 孵化”的旧安排。本轮不修改该仓库。
在后续改变 GovDoc-compare 的当前职责或接入实现前，应在该仓新建下一编号 design，并用 `supersedes` 指向 `0019`，不能
回写已批准记录。

## 7. 验收

- 本地仓库只包含治理文件和 Wiki 框架，不包含真实数据、wheel 或清洗产物；
- `AGENTS.md` 与 `CLAUDE.md` 除第一行标题外逐字一致；
- `artifacts/`、`.wheel-cache/`、`.venv/` 和 `local-data/` 被 Git 忽略；
- README 明确当前没有可运行清洗能力；
- GitHub 仓库为 private，默认分支为 `main`；
- 初始提交推送后，本地工作区干净且与远端同步。
