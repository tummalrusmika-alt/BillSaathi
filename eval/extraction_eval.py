"""Score extraction on PDFs and photos with the same code the app uses.

Needs GEMINI_API_KEY. Run: python -m eval.extraction_eval --split dev
"""
import argparse
import json
from pathlib import Path

from eval.metrics import calculate_field_accuracy
from extraction.errors import ExtractionError
from extraction.pipeline import ExtractionPipeline

BASE_DIR = Path(__file__).resolve().parents[1]
TIERS = {"clean PDF": ".pdf", "good photo": "_photo_good.jpg", "poor photo": "_photo_poor.jpg"}


def evaluate(split, pipeline):
    truth_paths = sorted((BASE_DIR / "data" / split).glob("bill_*_truth.json"))
    results = {}
    for tier, suffix in TIERS.items():
        expected, actual, failed = [], [], []
        for path in truth_paths:
            name = path.name.replace("_truth.json", "")
            try:
                prediction = pipeline.extract((path.parent / f"{name}{suffix}").read_bytes())
                predicted = prediction["bill"]
            except ExtractionError:
                predicted = {}
                failed.append(name)
            expected.append(json.loads(path.read_text(encoding="utf-8"))["bill"])
            actual.append(predicted)
        results[tier] = calculate_field_accuracy(expected, actual) | {"failed": failed}
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--split", choices=("dev", "heldout"), default="dev")
    split = parser.parse_args().split

    lines = [f"# Extraction evaluation ({split}, synthetic bills)", "",
             "| Input | Correct fields | Accuracy | Bills that failed |", "|---|---:|---:|---:|"]
    for tier, r in evaluate(split, ExtractionPipeline()).items():
        lines.append(f"| {tier} | {r['correct_fields']} of {r['total_fields']} | "
                     f"{r['accuracy_percent']}% | {len(r['failed'])} |")
    output = BASE_DIR / "eval" / f"extraction_{split}_results.md"
    output.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(output.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()