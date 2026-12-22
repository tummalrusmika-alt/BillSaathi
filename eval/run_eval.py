
import json
from pathlib import Path
from typing import Any

from eval.metrics import calculate_field_accuracy


BASE_DIR = Path(__file__).resolve().parents[1]


def load_records(
    folder: Path,
    suffix: str,
) -> dict[str, dict[str, Any]]:
    """
    Load bill records indexed by their original filename ID.

    Example:
    bill_001_truth.json       -> bill_001
    bill_001_prediction.json  -> bill_001

    Extracted bill_no is evaluated as a field, not used for matching.
    """

    records = {}

    for path in sorted(folder.glob(f"bill_*_{suffix}.json")):

        with path.open("r", encoding="utf-8") as file:
            record = json.load(file)

        if not isinstance(record, dict):
            raise ValueError(
                f"Invalid JSON record in {path.name}"
            )

        bill = record.get("bill", record)

        if not isinstance(bill, dict):
            raise ValueError(
                f"Invalid bill data in {path.name}"
            )

        file_id = path.name.replace(
            f"_{suffix}.json",
            "",
        )

        if file_id in records:
            raise ValueError(
                f"Duplicate file ID: {file_id}"
            )

        records[file_id] = bill

    return records


def evaluate_folder(
    truth_folder: Path,
    prediction_folder: Path,
) -> dict[str, Any]:

    expected = load_records(truth_folder, "truth")
    actual = load_records(prediction_folder, "prediction")

    if not expected:
        raise ValueError(
            f"No truth records found in {truth_folder}"
        )

    if not actual:
        raise ValueError(
            f"No prediction records found in {prediction_folder}"
        )

    missing = sorted(set(expected) - set(actual))
    unexpected = sorted(set(actual) - set(expected))

    if missing or unexpected:
        raise ValueError(
            f"File mismatch. Missing predictions: {missing}; "
            f"unexpected predictions: {unexpected}"
        )

    file_ids = sorted(expected)

    results = calculate_field_accuracy(
        [expected[file_id] for file_id in file_ids],
        [actual[file_id] for file_id in file_ids],
    )

    results["bills_evaluated"] = len(file_ids)

    return results


def create_report(results: dict[str, Any]) -> str:

    lines = [
        "# BillSaathi Extraction Evaluation",
        "",
        "**Dataset:** Development only",
        "**Matching method:** Original source filename",
        f"**Bills evaluated:** {results['bills_evaluated']}",
        "",
        "## Overall results",
        "",
        f"- Correct fields: {results['correct_fields']}",
        f"- Total fields: {results['total_fields']}",
        f"- Extraction accuracy: {results['accuracy_percent']}%",
        f"- Missing items: {results['missing_items']}",
        f"- Unexpected items: {results['unexpected_items']}",
        "",
        "## Field-level results",
        "",
        "| Field | Correct | Total | Accuracy |",
        "|---|---:|---:|---:|",
    ]

    for field, values in sorted(results["per_field"].items()):
        lines.append(
            f"| {field} | {values['correct']} | "
            f"{values['total']} | "
            f"{values['accuracy_percent']}% |"
        )

    lines.extend([
        "",
        "## Interpretation",
        "",
        "This report measures extraction accuracy against synthetic "
        "ground-truth records.",
        "",
        "Records are paired using their original source filenames. "
        "Extracted bill numbers are evaluated as ordinary fields.",
        "",
        "This report does not measure C1-C8 rule accuracy.",
        "",
        "Missing or unexpected item IDs are counted as extraction errors.",
        "",
    ])

    return "\n".join(lines)


def main() -> None:

    truth_folder = BASE_DIR / "data" / "dev"
    prediction_folder = BASE_DIR / "eval" / "predictions"

    results = evaluate_folder(
        truth_folder,
        prediction_folder,
    )

    output_path = BASE_DIR / "eval" / "results.md"

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path.write_text(
        create_report(results),
        encoding="utf-8",
    )

    print("Extraction evaluation completed.")
    print(f"Bills evaluated: {results['bills_evaluated']}")
    print(f"Correct fields: {results['correct_fields']}")
    print(f"Total fields: {results['total_fields']}")
    print(f"Accuracy: {results['accuracy_percent']}%")
    print(f"Missing items: {results['missing_items']}")
    print(f"Unexpected items: {results['unexpected_items']}")
    print(f"Report saved: {output_path}")


if __name__ == "__main__":
    main()
