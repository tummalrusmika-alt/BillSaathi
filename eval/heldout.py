
from pathlib import Path

from eval.run_eval import evaluate_folder


BASE_DIR = Path(__file__).resolve().parents[1]


def main() -> None:
    truth_folder = BASE_DIR / "data" / "heldout"
    prediction_folder = BASE_DIR / "eval" / "heldout_predictions"

    results = evaluate_folder(
        truth_folder,
        prediction_folder,
    )

    lines = [
        "# BillSaathi Held-out Extraction Evaluation",
        "",
        "**Dataset:** Held-out only",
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
        "held-out ground-truth records.",
        "",
        "Records are paired using their original source filenames.",
        "Extracted bill numbers are evaluated as ordinary fields.",
        "",
        "This report does not measure C1-C8 rule accuracy.",
        "",
        "Missing or unexpected item IDs are counted as extraction errors.",
        "",
    ])

    output_path = BASE_DIR / "eval" / "heldout_results.md"
    output_path.write_text("\n".join(lines), encoding="utf-8")

    print("Held-out extraction evaluation completed.")
    print(f"Bills evaluated: {results['bills_evaluated']}")
    print(f"Correct fields: {results['correct_fields']}")
    print(f"Total fields: {results['total_fields']}")
    print(f"Accuracy: {results['accuracy_percent']}%")
    print(f"Missing items: {results['missing_items']}")
    print(f"Unexpected items: {results['unexpected_items']}")
    print(f"Report saved: {output_path}")


if __name__ == "__main__":
    main()
