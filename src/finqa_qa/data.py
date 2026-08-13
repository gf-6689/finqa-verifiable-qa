import hashlib
import json
import re
from pathlib import Path

VALID_SPLITS = ("train", "dev", "test")
REQUIRED_SAMPLE_FIELDS = ("id", "pre_text", "post_text", "table", "qa")
REQUIRED_QA_FIELDS = (
    "question", "answer", "program", "gold_inds", "exe_ans", "program_re"
)


class FinQADataError(ValueError):
    pass


def split_path(data_dir: Path, split: str) -> Path:
    if split not in VALID_SPLITS:
        raise FinQADataError(f"invalid split: {split}")
    return data_dir / f"{split}.json"


def load_split(
    data_dir: Path, split: str
) -> list[dict[str, object]]:
    path = split_path(data_dir, split)
    if not path.is_file():
        raise FinQADataError(f"missing split file: {path.name}")
    try:
        samples = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise FinQADataError(f"invalid JSON in {path.name}") from error
    if not isinstance(samples, list):
        raise FinQADataError(f"{path.name} JSON top level must be a list")
    seen_ids: set[str] = set()
    for index, sample in enumerate(samples):
        if not isinstance(sample, dict):
            raise FinQADataError(f"{path.name} sample {index} must be an object")
        missing_fields = [
            field for field in REQUIRED_SAMPLE_FIELDS if field not in sample
        ]
        if missing_fields:
            missing = ", ".join(missing_fields)
            raise FinQADataError(f"{path.name} sample {index} missing: {missing}")
        sample_id = sample["id"]
        if not isinstance(sample_id, str):
            raise FinQADataError(
                f"{path.name} sample {index} id must be a string"
            )
        if sample_id in seen_ids:
            raise FinQADataError(
                f"{path.name} duplicate sample id: {sample_id}"
            )
        seen_ids.add(sample_id)
        qa = sample["qa"]
        if not isinstance(qa, dict):
            raise FinQADataError(
                f"{path.name} sample {index} qa must be an object"
            )
        missing_qa_fields = [
            field for field in REQUIRED_QA_FIELDS if field not in qa
        ]
        if missing_qa_fields:
            missing = ", ".join(missing_qa_fields)
            raise FinQADataError(
                f"{path.name} sample {index} qa missing: {missing}"
            )
    return samples


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract_operator(program: str) -> list[str]:
    return re.findall(r"([A-Za-z_][A-Za-z0-9_]*)\s*\(", program)
