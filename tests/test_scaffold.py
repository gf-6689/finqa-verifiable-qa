from pathlib import Path

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def test_required_directories_exist() -> None:
    required_directories = [
        "configs",
        "data/raw",
        "data/processed",
        "src/finqa_qa",
        "scripts",
        "tests",
        "reports",
        "artifacts",
        "logs",
    ]

    for relative_path in required_directories:
        assert (PROJECT_ROOT / relative_path).is_dir(), relative_path


def test_base_config_preserves_official_splits() -> None:
    config_path = PROJECT_ROOT / "configs/base.yaml"

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    assert config["reproducibility"]["seed"] == 42
    assert config["data"]["preserve_official_splits"] is True
    assert config["data"]["validation_split"] == "dev"
    assert config["data"]["test_split"] == "test"
    assert config["evaluation"]["checkpoint_selection_metric"] == "dev_mrr"
    assert config["evaluation"]["test_for_tuning"] is False


def test_package_imports() -> None:
    import finqa_qa

    assert finqa_qa is not None
