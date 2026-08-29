# mdpolish v0.7.0 Modifier 最小契约

## 1. 先用人话理解

`Modifier` 不是“拿到全文后直接返回另一篇全文”的清洗函数。它更像一支只画修订痕迹的笔：读取当前 Markdown 快照，
指出“从哪里到哪里、原文应是什么、替换成什么”，再由 `mdpolish` 统一校验和应用。

本页给人和生成代码的 AI 使用，适用于本项目固定的 `mdpolish v0.7.0`。它只解释上游已经实现的最小契约，不批准任何
GovDoc 清洗语义、参数或执行顺序；具体职责仍以
[`govdoc-modifier-responsibility-catalog.md`](govdoc-modifier-responsibility-catalog.md) 和后续 design 为准。若本文与正式 wheel
的代码或测试冲突，以 wheel 为准。

## 2. 一个 Modifier 最少要有什么

每个 `Modifier` 都由五部分组成：

- `modifier_id`：稳定的小写 ID，例如 `govdoc.remove_empty_heading`。格式必须匹配
  `^[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*$`，同一条 Pipeline 内不得重复；
- `version`：严格的三段数字，例如 `1.0.0`，不能写 `v1.0.0` 或预发布后缀；行为或参数语义改变时必须升版；
- `parameters`：所有会影响结果的配置。只放可确定复现的基本数据：字符串、整数、有限浮点数、布尔值、`None`、列表/
  元组或字符串键映射；
- `applicability`：用人话写清“处理什么、明确不处理什么”，不能为空；
- `propose`：普通函数，签名是
  `DocumentSnapshot -> tuple[ProposedChange, ...]`。

`Modifier` 本身不可变。不要继承它，也不要在运行中改元数据；普通函数加 `Modifier(...)` 就是正式扩展方式。

## 3. `propose` 的硬契约

1. 只读 `snapshot.markdown`，不直接改字符串或文件；无候选时返回 `()`，不能返回 `list` 或 `None`。
2. 相同快照、ID、版本和参数必须产生相同且顺序稳定的候选。不得依赖文件、网络、环境变量、当前时间或随机数。
3. 每个 `ProposedChange` 都绑定 `snapshot.sha256`，有非空 `reason`，并至少包含一个 `TextEdit`。
4. 每个 `TextEdit` 也绑定同一哈希；`TextSpan(start, end)` 使用 Python 字符串半开区间 `[start, end)`，不是字节位置；
   `expected_text` 必须严格等于 `snapshot.markdown[start:end]`，`replacement` 必须真的不同。
5. 全部候选中的编辑不能重复或冲突。任何一处哈希、范围、原文或冲突校验失败，当前 Modifier 的整批编辑都不会应用。

Modifier 只产出 `ProposedChange` 和 `TextEdit`；不要自己创建 `Change`、`TransformResult` 或整篇新文本。

三种编辑仍使用同一个 `TextEdit`：

- 插入：`start == end`、`expected_text == ""`；
- 删除：非空范围、`replacement == ""`；
- 替换：非空范围、`replacement` 为新文本。

通常一个独立命中写成一个 `ProposedChange`；只有同一语义动作必须一起成立时，才在其中放多条 `TextEdit`。分成多个
`ProposedChange` 不会获得独立事务：执行器仍会把一个 Modifier 本轮提出的全部候选作为一个原子批次校验。

## 4. 创建 Modifier 的三种方式

### 4.1 直接使用上游通用工厂

如果语义完全相同，直接从 `mdpolish.modifiers` 调用 `html_table_layout()`、`html_table_entity_unescape()` 或
`mapped_line_join(...)`。这是首选：项目只提供参数，不复制上游实现。不能因为名字接近就复用，适用边界也必须一致。

### 4.2 使用 `regex_replace()`

适合“每个非空正则命中都能独立、无歧义替换”的规则：

```python
from mdpolish import regex_replace

modifier = regex_replace(
    modifier_id="govdoc.example",
    version="1.0.0",
    pattern=r"明确且非空的模式",
    replacement="替换文本",
    applicability="处理什么；明确排除什么。",
)
```

它会负责生成精确范围和快照绑定。不要用它承担 Markdown 结构判断、跨位置联动或可能产生零长度匹配的规则。

### 4.3 用普通函数直接构造 `Modifier`

需要上下文、文档级证据或多处协同编辑时，自己写检测函数。代码形状保持如下；`detect_targets()` 由具体规则实现，并且
必须返回按原文位置稳定排序、互不冲突的目标：

```python
from mdpolish import DocumentSnapshot, Modifier, ProposedChange, TextEdit, TextSpan


def build_modifier() -> Modifier:
    def propose(snapshot: DocumentSnapshot) -> tuple[ProposedChange, ...]:
        proposals: list[ProposedChange] = []
        for start, end, replacement, reason in detect_targets(snapshot.markdown):
            expected = snapshot.markdown[start:end]
            if replacement == expected:
                continue
            proposals.append(
                ProposedChange(
                    snapshot_sha256=snapshot.sha256,
                    reason=reason,
                    edits=(
                        TextEdit(
                            snapshot_sha256=snapshot.sha256,
                            span=TextSpan(start, end),
                            expected_text=expected,
                            replacement=replacement,
                        ),
                    ),
                )
            )
        return tuple(proposals)

    return Modifier(
        modifier_id="govdoc.example",
        version="1.0.0",
        parameters={},
        applicability="处理什么；明确排除什么。",
        propose=propose,
    )
```

如果同类规则需要参数化，可以再包一层项目工厂函数，但最终仍应返回标准 `Modifier`，不要另造执行框架。

## 5. Pipeline 会怎样验收它

Pipeline 按调用方给出的顺序让每个 Modifier 执行一次，后一个读取前一个产生的新快照。全部执行后，它会让所有 Modifier
对最终快照再提议一次，但只复查、不再应用：

- 没有错误且没有残留候选：`success`；
- 仍有有效候选：`unstable`，说明规则自身或组合顺序不稳定；
- 提议函数抛错，或契约、编辑校验失败：`failed`。

因此“输出文字看起来对”还不够；可交付的组合必须得到 `success`，并且再次处理成功输出时为零修改。

## 6. AI 写完一个 Modifier 前的最低自检

- 只实现一个已批准职责，不顺手修别的问题；不确定内容保持原样；
- 所有配置都进入 `parameters`，适用与排除边界写进 `applicability`；
- 使用虚构测试覆盖：正例、无命中、误删边界、多个命中、空文档和幂等性；
- 断言 `RunStatus.SUCCESS`、最终文本和实际 `Change`，不能只断言某个内部 detector；
- 与已批准的相邻 Modifier 组合后再测一次，确认没有 `unstable`、重复 ID 或冲突范围；
- 不用宽泛异常捕获把失败改成静默跳过；
- 不读取或写入真实文档，不自行保存结果，不绕过 Pipeline 直接应用编辑。

## 7. 验证来源

2026-08-29 已核对本项目 `.venv` 实际导入的 `mdpolish v0.7.0`，并逐文件比对同标签源码中的 `modifier.py`、
`models.py`、`edits.py`、`pipeline.py`、`regex.py` 和三个公开通用 Modifier，内容一致。函数签名、默认参数和数据结构仍以
正式 wheel 的代码与测试为唯一权威。
