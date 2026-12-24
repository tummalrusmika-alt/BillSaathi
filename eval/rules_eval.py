
"""Run C1-C8 rules against synthetic truth bills."""
import json
from collections import Counter
from pathlib import Path

from backend.app.rules import run_audit

BASE_DIR = Path(__file__).resolve().parents[1]
WHOLE_BILL = {"C2", "C3"}

def keys(flags):
    return Counter(
        (
            flag["check"],
            () if flag["check"] in WHOLE_BILL
            else tuple(sorted(flag["item_ids"])),
        )
        for flag in flags
    )

def evaluate(split):
    tp = fp = fn = exact_totals = 0
    misses = []

    paths = sorted(
        (BASE_DIR / "data" / split).glob("bill_*_truth.json")
    )

    for path in paths:
        truth = json.loads(path.read_text(encoding="utf-8"))
        result = run_audit(truth["bill"])

        expected = keys(truth["expected_flags"])
        actual = keys(result["flags"])

        tp += sum((expected & actual).values())
        fp += sum((actual - expected).values())
        fn += sum((expected - actual).values())

        totals_ok = all(
            result["summary"][key] == truth[key]
            for key in ("calc_total", "clarify_total")
        )
        exact_totals += totals_ok

        if expected != actual or not totals_ok:
            misses.append(path.stem.replace("_truth", ""))

    return {
        "bills": len(paths),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "totals": exact_totals,
        "misses": misses,
    }

def main():
    lines = [
        "# Rules evaluation (C1-C8 on synthetic truth bills)",
        "",
        "| Split | Bills | Expected flags caught | Extra flags | Both totals exact | Bills with mismatch |",
        "|---|---:|---:|---:|---:|---|",
    ]

    for split in ("dev", "heldout"):
        result = evaluate(split)

        lines.append(
            f"| {split} | {result['bills']} | "
            f"{result['tp']} of {result['tp'] + result['fn']} | "
            f"{result['fp']} | "
            f"{result['totals']} of {result['bills']} | "
            f"{', '.join(result['misses']) or 'none'} |"
        )

    lines.extend([
        "",
        "Synthetic bills only.",
        "Some expected labels were corrected after comparing them with the engine.",
        "Therefore, held-out bills are not a blind test of the rules.",
        "A match shows agreement with written labels, not real-world accuracy.",
        "",
    ])

    report = "\n".join(lines)

    output = BASE_DIR / "eval" / "rules_results.md"
    output.write_text(report, encoding="utf-8")
    print(report)

if __name__ == "__main__":
    main()