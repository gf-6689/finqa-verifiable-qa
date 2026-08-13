from finqa_qa import data


def test_extract_operator_preserves_program_order() -> None:
    program = (
        "divide(100, const_100), "
        "subtract(const_1, #0), "
        "divide(#1, const_100)"
    )

    assert data.extract_operator(program) == [
        "divide",
        "subtract",
        "divide",
    ]


def test_summarize_split_counts_samples(tmp_path) -> None:
    source_path = tmp_path / "train.json"
    source_path.write_text("[]", encoding="utf-8")
    samples = [
        {"id": "sample-1"},
        {"id": "sample-2"},
    ]

    summary = data.summarize_split(samples, source_path)

    assert summary["sample_count"] == 2
