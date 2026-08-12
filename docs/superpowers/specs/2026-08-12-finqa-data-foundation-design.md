# FinQA 数据底座设计

## 目标

为 FinQA V1 Core 建立可复现的数据底座，保持官方 train、dev、test 划分不变，并生成可审计的数据质量报告。

## 数据来源与版本

数据来自 FinQA 官方 GitHub 仓库 `czyssrs/FinQA`。

下载时必须锁定具体 Git commit，不直接依赖会继续变化的 `main` 分支。项目记录：

- 官方仓库 URL；
- 固定 commit；
- 下载时间；
- train、dev、test 文件大小；
- 每个文件的 SHA-256。

原始数据保存到 `data/raw/finqa/`，不提交 Git。

## 组件设计

### `src/finqa_qa/data.py`

负责：

- 加载指定的官方 split；
- 只接受 `train`、`dev`、`test`；
- 校验 JSON 顶层必须为列表；
- 校验样本核心字段；
- 校验 `qa` 核心字段；
- 返回原始样本，不重新划分或改写数据。

核心字段：

- 顶层：`id`、`pre_text`、`post_text`、`table`、`qa`；
- QA：`question`、`answer`、`program`、`gold_inds`、`exe_ans`、`program_re`。

实际字段以固定版本的数据检查结果为准；若官方字段与预期不同，报告真实差异，不静默补造字段。

### `scripts/prepare_data.py`

提供统一命令，负责：

1. 检查三个官方 split 是否存在；
2. 调用数据加载与校验逻辑；
3. 计算文件 SHA-256；
4. 汇总字段、空值、重复 ID、证据类型和操作符；
5. 生成 `reports/data_report.md`。

脚本不负责随机划分数据，也不修改原始 JSON。

## 统计口径

报告至少包含：

- 每个 split 的报告/样本数量；
- 顶层字段和 `qa` 字段分布；
- 缺失字段与空值数量；
- split 内及跨 split 的重复 ID；
- `pre_text`、`post_text` 和 `table` 的结构统计；
- gold supporting facts 的文本、表格和混合证据类型；
- gold program 的操作符频次；
- 数据文件大小和 SHA-256；
- 数据来源、固定 commit 和生成命令。

统计必须按官方 split 分别报告，必要时再给出总计。

## 错误处理

遇到以下情况时，命令应以非零状态退出并给出明确错误：

- split 名称不合法；
- 文件不存在；
- JSON 无法解析；
- JSON 顶层不是列表；
- 核心字段缺失；
- 字段类型明显错误；
- 样本 ID 重复。

统计型异常可以进入报告，但不得被静默忽略。

## 测试

单元测试使用临时的小型 JSON fixture，不依赖网络：

- 正常 split 可读取；
- 非法 split 被拒绝；
- 缺少核心字段时报错；
- 非法 JSON 报错；
- 重复 ID 被识别；
- SHA-256 结果稳定；
- 操作符统计正确；
- 报告生成结果包含三个官方 split。

最后运行：

```bash
uv run pytest -q
uv run ruff check .
```

报告生成命令为：

```bash
uv run python scripts/prepare_data.py \
  --data-dir data/raw/finqa \
  --output reports/data_report.md
```

报告内容采用确定性排序，且不写入动态时间戳；相同输入连续运行两次应生成完全相同的文件。

## 验收标准

- 官方 train、dev、test 均可稳定读取；
- 未重新随机划分数据；
- 数据来源和固定 commit 已记录；
- 三个文件的数量、大小及 SHA-256 已记录；
- 字段、样本类型和操作符分布已记录；
- `reports/data_report.md` 可由统一命令重新生成；
- pytest 与 Ruff 全部通过。
