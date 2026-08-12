import json
import zipfile
from pathlib import Path

import pytest

from scripts.download_finqa import extract_dataset, validate_commit

COMMIT = "a" * 40
REPOSITORY_URL = "https://github.com/czyssrs/FinQA"


def write_archive(
    archive_path: Path,
    *,
    missing_split: str | None = None,
) -> dict[str, bytes]:
    files = {
        "train": b'[{"id": "train-1"}]',
        "dev": b'[{"id": "dev-1"}]',
        "test": b'[{"id": "test-1"}]',
    }

    with zipfile.ZipFile(archive_path, "w") as archive:
        for split, content in files.items():
            if split != missing_split:
                archive.writestr(
                    f"FinQA-{COMMIT}/dataset/{split}.json",
                    content,
                )

    return files


@pytest.mark.parametrize(
    "commit",
    [
        "",
        "abc123",
        "g" * 40,
        "a" * 39,
        "a" * 41,
    ],
)
def test_validate_commit_rejects_non_sha1_values(commit: str) -> None:
    with pytest.raises(ValueError, match="40"):
        validate_commit(commit)


def test_validate_commit_accepts_and_normalizes_sha1() -> None:
    commit = "ABCDEF0123456789ABCDEF0123456789ABCDEF01"

    assert validate_commit(commit) == commit.lower()


def test_extract_dataset_copies_only_official_splits(tmp_path: Path) -> None:
    archive_path = tmp_path / "finqa.zip"
    output_dir = tmp_path / "raw" / "finqa"
    expected_files = write_archive(archive_path)

    extract_dataset(archive_path, output_dir, COMMIT)

    for split, expected_content in expected_files.items():
        assert (output_dir / f"{split}.json").read_bytes() == expected_content

    metadata = json.loads(
        (output_dir / "source.json").read_text(encoding="utf-8")
    )
    assert metadata["repository"] == REPOSITORY_URL
    assert metadata["commit"] == COMMIT
    assert metadata["files"] == ["dev.json", "test.json", "train.json"]
    assert isinstance(metadata["downloaded_at"], str)
    assert metadata["downloaded_at"]


def test_extract_dataset_rejects_archive_missing_split(
    tmp_path: Path,
) -> None:
    archive_path = tmp_path / "finqa.zip"
    output_dir = tmp_path / "raw" / "finqa"
    write_archive(archive_path, missing_split="dev")

    with pytest.raises(ValueError, match="dev.json"):
        extract_dataset(archive_path, output_dir, COMMIT)

    assert not output_dir.exists()