"""What happens if a value is misread and nobody corrects it? (simulation, no AI)

Each run changes ONE number on a truth bill and audits it. The result is compared
with the audit of the unchanged bill. Every possible case is tried, so the output
is the same on every run.

    python -m eval.perturbation_eval
"""
import json
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

from backend.app.rules import run_audit
from datagen.perturbations import perturb_field, perturb_summary_field
from eval.rules_eval import keys

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT = BASE_DIR / "eval" / "perturbation_results.md"

# Digits that are easy to confuse on a blurred print.
CONFUSED = {"0": "8", "1": "7", "3": "8", "5": "6", "6": "5", "7": "1", "8": "3", "9": "4"}
ITEM_FIELDS = ("qty", "unit_rate", "amount")
SUMMARY_FIELDS = ("subtotal", "discount", "tax", "grand_total", "advance", "balance")


def misreads(value):
    """Return every simulated misreading of one number, in the same format."""
    if value is None:
        return []

    money = isinstance(value, str)
    text = value if money else str(value)
    whole = text.split(".")[0]
    found = set()

    # One confused digit in the rupee (or quantity) part.
    for i, digit in enumerate(whole):
        new = CONFUSED.get(digit)
        if new and not (i == 0 and new == "0"):
            found.add(text[:i] + new + text[i + 1:])

    # Decimal point shifted one place.
    for factor in (Decimal("10"), Decimal("0.1")):
        shifted = Decimal(text) * factor
        found.add(f"{shifted:.2f}" if money else str(shifted))

    changed = [v for v in found if Decimal(v) != Decimal(text)]
    return sorted(changed) if money else sorted(float(v) for v in changed)


def cases(bill):
    """Yield (field name, corrupted copy of the bill)."""
    for item in bill["items"]:
        for field in ITEM_FIELDS:
            for wrong in misreads(item.get(field)):
                yield field, perturb_field(bill, item["id"], field, wrong)

    for field in SUMMARY_FIELDS:
        for wrong in misreads(bill.get(field)):
            yield field, perturb_summary_field(bill, field, wrong)


def evaluate(split):
    bills = 0
    by_field = defaultdict(lambda: {"cases": 0, "false": 0, "hidden": 0, "silent": 0})

    for path in sorted((BASE_DIR / "data" / split).glob("bill_*_truth.json")):
        bill = json.loads(path.read_text(encoding="utf-8"))["bill"]
        clean = run_audit(bill)
        clean_keys = keys(clean["flags"])
        bills += 1

        for field, wrong_bill in cases(bill):
            result = run_audit(wrong_bill)
            wrong_keys = keys(result["flags"])
            row = by_field[field]
            row["cases"] += 1
            row["false"] += bool(wrong_keys - clean_keys)   # new, wrong flag
            row["hidden"] += bool(clean_keys - wrong_keys)  # real flag lost
            row["silent"] += (
                wrong_keys == clean_keys
                and result["summary"] == clean["summary"]
            )

    return bills, by_field


def percent(part, total):
    return f"{part} ({100 * part / total:.0f}%)" if total else "0"


def main():
    lines = [
        "# Misread simulation (no confirm step)",
        "",
        "One number is changed per case, on synthetic truth bills.",
    ]

    for split in ("dev", "heldout"):
        bills, by_field = evaluate(split)
        total = {k: sum(row[k] for row in by_field.values())
                 for k in ("cases", "false", "hidden", "silent")}

        lines += [
            "",
            f"## {split}: {bills} bills, {total['cases']} simulated misreads",
            "",
            "| Field misread | Cases | Raised a wrong flag | Hid a real flag | No visible change |",
            "|---|---:|---:|---:|---:|",
        ]
        for name, row in [*by_field.items(), ("**All**", total)]:
            lines.append(
                f"| {name} | {row['cases']} | {percent(row['false'], row['cases'])} | "
                f"{percent(row['hidden'], row['cases'])} | {percent(row['silent'], row['cases'])} |"
            )

    lines += [
        "",
        "Limits: this is a simulation. It does not measure how often the AI misreads,",
        "or how many misreads a patient notices on the review screen.",
        "",
    ]
    report = "\n".join(lines)
    OUTPUT.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()