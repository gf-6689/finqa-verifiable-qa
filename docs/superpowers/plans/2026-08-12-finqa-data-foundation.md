# FinQA Data Foundation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 下载并固定 FinQA 官方数据，实现严格加载、质量统计和确定性报告生成。

**Architecture:** 下载脚本把固定 Git commit 中的三个官方 split 保存到 `data/raw/finqa/`，并记录来源元数据。`finqa_qa.data` 只负责读取、校验和统计；`prepare_data.py` 负责命令行编排与 Markdown 报告生成。

**Tech Stack:** Python 3.12、标准库、pytest、Ruff、uv。

## Global Constraints

- 只使用官方 `train.json`、`dev.json`、`test.json`。
- 禁止重新随机划分数据。
- 下载必须锁定 40 位 Git commit。
- 原始 JSON 不提交 Git。
- 报告必须使用确定性排序，不写入每次运行都会变化的时间戳。
- 所有测试均不得依赖网络。

---

### Task 1: 固定来源并下载官方数据

**Files:**

- Create: `scripts/download_finqa.py`
- Create: `tests/test_download_finqa.py`
- Modify: `.gitignore`
- Runtime output: `data/raw/finqa/{train,dev,test}.json`
- Runtime output: `data/raw/finqa/source.json`

**Interfaces:**

- CLI:
  `uv run python scripts/download_finqa.py --commit <40位commit> --output-dir data/raw/finqa`
- `validate_commit(commit: str) -> str`
- `extract_dataset(archive: Path, output_dir: Path, commit: str) -> None`

- [ ] 编写失败测试，覆盖非法 commit、缺失 split、成功提取三个 split。
- [ ] 运行：

```bash
uv run pytest tests/test_download_finqa.py -q
```

预期：因下载模块尚未实现而失败。

- [ ] 使用 `argparse`、`urllib.request`、`zipfile` 实现下载与安全提取。
- [ ] `source.json` 记录仓库 URL、固定 commit、下载时间和三个文件名。
- [ ] 在 `.gitignore` 中忽略 `data/raw/finqa/`，保留已有 `.gitkeep`。
- [ ] 再次运行测试并执行 Ruff。
- [ ] 提交：

```bash
git add .gitignore scripts/download_finqa.py tests/test_download_finqa.py
git commit -m "feat: add reproducible FinQA downloader"
```

### Task 2: 实现严格数据加载与校验

**Files:**

- Modify: `src/finqa_qa/data.py`
- Create: `tests/test_data.py`

**Interfaces:**

```python
VALID_SPLITS = ("train", "dev", "test")

class FinQADataError(ValueError):
    pass

def split_path(data_dir: Path, split: str) -> Path:
    ...

def load_split(data_dir: Path, split: str) -> list[dict[str, object]]:
    ...

def sha256_file(path: Path) -> str:
    ...
```

`load_split` 必须验证：

- split 名称合法；
- 文件存在且为合法 UTF-8 JSON；
- JSON 顶层是列表；
- 顶层字段含 `id`、`pre_text`、`post_text`、`table`、`qa`；
- `qa` 字段含实际官方数据需要的核心字段；
- split 内 ID 唯一；
- 不改变样本顺序和内容。

- [ ] 编写失败测试，覆盖正常读取、非法 split、缺失文件、非法 JSON、错误顶层类型、缺字段和重复 ID。
- [ ] 运行：

```bash
uv run pytest tests/test_data.py -q
```

预期：新测试失败。

- [ ] 实现最小加载和校验逻辑。
- [ ] 运行：

```bash
uv run pytest tests/test_data.py -q
uv run pytest -q
uv run ruff check .
```

- [ ] 提交：

```bash
git add src/finqa_qa/data.py tests/test_data.py
git commit -m "feat: validate official FinQA splits"
```

### Task 3: 实现统计与确定性报告

**Files:**

- Modify: `src/finqa_qa/data.py`
- Modify: `scripts/prepare_data.py`
- Create: `tests/test_data_report.py`

**Interfaces:**

```python
def extract_operator(program: str) -> list[str]:
    ...

def summarize_split(
    samples: list[dict[str, object]],
    source_path: Path,
) -> dict[str, object]:
    ...

def build_report(
    data_dir: Path,
    source_metadata: dict[str, object],
) -> str:
    ...
```

CLI：

```bash
uv run python scripts/prepare_data.py \
  --data-dir data/raw/finqa \
  --output reports/data_report.md
```

报告包含：

- 数据来源和固定 commit；
- split 文件大小与 SHA-256；
- 每个 split 的报告/问题数量；
- 顶层字段和 `qa` 字段；
- 缺失值与重复 ID；
- 文本段落数、表格行列统计；
- supporting facts 的文本、表格、混合类型；
- gold program 操作符频次；
- 跨 split 重复 ID；
- 可复现命令。

- [ ] 编写失败测试，验证操作符提取、SHA-256、三个 split、确定性排序以及重复运行结果一致。
- [ ] 运行：

```bash
uv run pytest tests/test_data_report.py -q
```

预期：新测试失败。

- [ ] 实现统计函数和 CLI。
- [ ] 运行：

```bash
uv run pytest tests/test_data_report.py -q
uv run pytest -q
uv run ruff check .
```

- [ ] 提交：

```bash
git add src/finqa_qa/data.py scripts/prepare_data.py tests/test_data_report.py
git commit -m "feat: generate FinQA data quality report"
```

### Task 4: 在真实官方数据上验收

**Files:**

- Create: `reports/data_report.md`
- Modify: `README.md`

- [ ] 获取官方 `main` 当前 commit：

```bash
git ls-remote https://github.com/czyssrs/FinQA.git refs/heads/main
```

记录输出中的完整 40 位 commit。

- [ ] 使用固定 commit 下载：

```bash
uv run python scripts/download_finqa.py \
  --commit <上一步得到的40位commit> \
  --output-dir data/raw/finqa
```

尖括号内容必须替换为真实 commit，命令中不能保留 `<` 或 `>`。

- [ ] 生成第一份报告：

```bash
uv run python scripts/prepare_data.py \
  --data-dir data/raw/finqa \
  --output reports/data_report.md

cp reports/data_report.md /tmp/finqa_data_report_first.md
```

- [ ] 再生成一次并比较：

```bash
uv run python scripts/prepare_data.py \
  --data-dir data/raw/finqa \
  --output reports/data_report.md

diff -u /tmp/finqa_data_report_first.md reports/data_report.md
```

预期：`diff` 无输出。

- [ ] 人工检查 split 数量、字段、hash、操作符和异常统计。
- [ ] 在 README 增加下载、报告生成和测试命令。
- [ ] 最终验证：

```bash
uv lock --check
uv run pytest -q
uv run ruff check .
git diff --check
git status --short
```

- [ ] 提交：

```bash
git add README.md reports/data_report.md
git commit -m "docs: record FinQA data audit"
```
