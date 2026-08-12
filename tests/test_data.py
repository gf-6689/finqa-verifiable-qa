import json
from pathlib import Path

import pytest

from finqa_qa import data


def test_load_split_returns_samples_without_modification(
    tmp_path: Path,
) -> None:
    samples = [
        {
            "id": "sample-2",
            "pre_text": ["before"],
            "post_text": ["after"],
            "table": [["year", "revenue"], ["2025", "10"]],
            "qa": {
                "question": "What was the revenue?",
                "answer": "10",
                "program": "divide(10, 1)",
                "gold_inds": {"table_1": "2025 | 10"},
                "exe_ans": 10,
                "program_re": "divide(10, 1)",
            },
        },
        {
            "id": "sample-1",
            "pre_text": [],
            "post_text": [],
            "table": [["year", "revenue"], ["2024", "8"]],
            "qa": {
                "question": "What was the prior revenue?",
                "answer": "8",
                "program": "divide(8, 1)",
                "gold_inds": {"table_1": "2024 | 8"},
                "exe_ans": 8,
                "program_re": "divide(8, 1)",
            },
        },
    ]
    data_dir = tmp_path / "finqa"
    data_dir.mkdir()
    (data_dir / "train.json").write_text(
        json.dumps(samples),
        encoding="utf-8",
    )

    loaded = data.load_split(data_dir, "train")

    assert loaded == samples


def test_load_split_rejects_invalid_split(tmp_path: Path) -> None:
    with pytest.raises(data.FinQADataError):
        data.load_split(tmp_path, "validation")


def test_load_split_rejects_missing_file(tmp_path: Path) -> None:
    with pytest.raises(data.FinQADataError, match="train.json"):
        data.load_split(tmp_path, "train")


def test_load_split_rejects_invalid_json(tmp_path: Path) -> None:
    path = tmp_path / "dev.json"
    path.write_text("{not-json", encoding="utf-8")

    with pytest.raises(data.FinQADataError, match="dev.json"):
        data.load_split(tmp_path, "dev")


def test_load_split_rejects_invalid_utf8(tmp_path: Path) -> None:
    path = tmp_path / "test.json"
    path.write_bytes(b"\xff")

    with pytest.raises(data.FinQADataError, match="test.json"):
        data.load_split(tmp_path, "test")


def test_load_split_rejects_non_list_top_level(tmp_path: Path) -> None:
    path = tmp_path / "train.json"
    path.write_text(json.dumps({"id": "sample-1"}), encoding="utf-8")

    with pytest.raises(data.FinQADataError, match="list"):
        data.load_split(tmp_path, "train")


def test_load_split_rejects_non_object_sample(tmp_path: Path) -> None:
    path = tmp_path / "train.json"
    path.write_text(json.dumps(["not-an-object"]), encoding="utf-8")

    with pytest.raises(data.FinQADataError, match="sample 0"):
        data.load_split(tmp_path, "train")


@pytest.mark.parametrize(
    "missing_field",
    ["id", "pre_text", "post_text", "table", "qa"],
)
def test_load_split_rejects_missing_sample_field(
    tmp_path: Path, missing_field: str
) -> None:
    sample = {
        "id": "sample-1",
        "pre_text": [],
        "post_text": [],
        "table": [],
        "qa": {},
    }
    sample.pop(missing_field)
    (tmp_path / "train.json").write_text(
        json.dumps([sample]), encoding="utf-8"
    )

    with pytest.raises(data.FinQADataError, match=missing_field):
        data.load_split(tmp_path, "train")


@pytest.mark.parametrize(
    "missing_field",
    ["question", "answer", "program", "gold_inds", "exe_ans", "program_re"],
)
def test_load_split_rejects_missing_qa_field(
    tmp_path: Path, missing_field: str
) -> None:
    qa = {
        "question": "What was the revenue?",
        "answer": "10",
        "program": "divide(10, 1)",
        "gold_inds": {},
        "exe_ans": 10,
        "program_re": "divide(10, 1)",
    }
    qa.pop(missing_field)
    sample = {
        "id": "sample-1",
        "pre_text": [],
        "post_text": [],
        "table": [],
        "qa": qa,
    }
    (tmp_path / "train.json").write_text(
        json.dumps([sample]), encoding="utf-8"
    )

    with pytest.raises(data.FinQADataError, match=missing_field):
        data.load_split(tmp_path, "train")


def test_load_split_rejects_non_object_qa(tmp_path: Path) -> None:
    sample = {
        "id": "sample-1",
        "pre_text": [],
        "post_text": [],
        "table": [],
        "qa": "not-an-object",
    }
    (tmp_path / "train.json").write_text(
        json.dumps([sample]), encoding="utf-8"
    )

    with pytest.raises(data.FinQADataError, match="qa.*object"):
        data.load_split(tmp_path, "train")


def test_load_split_rejects_duplicate_ids(tmp_path: Path) -> None:
    sample = {
        "id": "duplicate-id",
        "pre_text": [],
        "post_text": [],
        "table": [],
        "qa": {
            "question": "Question?",
            "answer": "1",
            "program": "add(1, 0)",
            "gold_inds": {},
            "exe_ans": 1,
            "program_re": "add(1, 0)",
        },
    }
    (tmp_path / "train.json").write_text(
        json.dumps([sample, sample.copy()]), encoding="utf-8"
    )

    with pytest.raises(data.FinQADataError, match="duplicate-id"):
        data.load_split(tmp_path, "train")


def test_load_split_rejects_non_string_id(tmp_path: Path) -> None:
    sample = {
        "id": ["not", "a", "string"],
        "pre_text": [],
        "post_text": [],
        "table": [],
        "qa": {
            "question": "Question?",
            "answer": "1",
            "program": "add(1, 0)",
            "gold_inds": {},
            "exe_ans": 1,
            "program_re": "add(1, 0)",
        },
    }
    (tmp_path / "train.json").write_text(
        json.dumps([sample]), encoding="utf-8"
    )

    with pytest.raises(data.FinQADataError, match="id.*string"):
        data.load_split(tmp_path, "train")


def test_sha256_file_hashes_exact_bytes(tmp_path: Path) -> None:
    path = tmp_path / "sample.bin"
    path.write_bytes(b"abc")

    assert data.sha256_file(path) == (
        "ba7816bf8f01cfea414140de5dae2223"
        "b00361a396177a9cb410ff61f20015ad"
    )
