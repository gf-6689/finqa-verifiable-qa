import argparse
import json
import re
import shutil
import tempfile
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path

REPOSITORY_URL = "https://github.com/czyssrs/FinQA"
ARCHIVE_URL = f"{REPOSITORY_URL}/archive/{{commit}}.zip"
OFFICIAL_SPLITS = ("train", "dev", "test")
SHA1_PATTERN = re.compile(r"^[0-9a-fA-F]{40}$")


def validate_commit(commit: str) -> str:
    """Validate and normalize a full 40-character Git commit."""
    if not SHA1_PATTERN.fullmatch(commit):
        raise ValueError("commit must be a full 40-character hexadecimal SHA-1")
    return commit.lower()


def extract_dataset(
    archive_path: Path,
    output_dir: Path,
    commit: str,
) -> None:
    """Extract the three official FinQA splits from a GitHub archive."""
    normalized_commit = validate_commit(commit)
    archive_root = f"FinQA-{normalized_commit}/dataset"

    with zipfile.ZipFile(archive_path) as archive:
        members = {
            split: f"{archive_root}/{split}.json"
            for split in OFFICIAL_SPLITS
        }

        missing = [
            f"{split}.json"
            for split, member in members.items()
            if member not in archive.namelist()
        ]
        if missing:
            missing_names = ", ".join(missing)
            raise ValueError(
                f"archive is missing official split files: {missing_names}"
            )

        output_dir.mkdir(parents=True, exist_ok=True)

        for split, member in members.items():
            destination = output_dir / f"{split}.json"
            with archive.open(member) as source:
                destination.write_bytes(source.read())

    metadata = {
        "repository": REPOSITORY_URL,
        "commit": normalized_commit,
        "downloaded_at": datetime.now(UTC).isoformat(
            timespec="seconds"
        ),
        "files": sorted(f"{split}.json" for split in OFFICIAL_SPLITS),
    }
    (output_dir / "source.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def download_dataset(commit: str, output_dir: Path) -> None:
    """Download a fixed FinQA GitHub archive and extract its dataset."""
    normalized_commit = validate_commit(commit)
    url = ARCHIVE_URL.format(commit=normalized_commit)

    output_dir.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(
        prefix="finqa-download-",
        dir=output_dir.parent,
    ) as temporary_directory:
        archive_path = Path(temporary_directory) / "finqa.zip"

        with (
            urllib.request.urlopen(url) as response,
            archive_path.open("wb") as destination,
        ):
            shutil.copyfileobj(response, destination)

        extract_dataset(archive_path, output_dir, normalized_commit)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Download fixed-version official FinQA data."
    )
    parser.add_argument(
        "--commit",
        required=True,
        help="Full 40-character FinQA Git commit.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("data/raw/finqa"),
        help="Directory for the official split files.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    download_dataset(args.commit, args.output_dir)


if __name__ == "__main__":
    main()
