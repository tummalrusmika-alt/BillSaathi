"""Run the C1-C8 rules on the truth bills (no AI) and report precision/recall."""
import json
from collections import Counter
from pathlib import Path

from backend.app.rules import run_audit

BASE_DIR = Path(__file__).resolve().parents[1]
# These checks cover the whole bill, so they are matched by check code only.
WHOLE_BILL = {"C2", "C3"}


def keys(flags):
    return Counter(
        (f["check"], () if f["check"] in WHOLE_BILL else tuple(sorted(f["item_ids"])))
        for f in flags
    )


def evaluate(split):
    tp = fp = fn = exact_totals = 0
    misses = []
    paths = sorted((BASE_DIR / "data" / split).glob("bill_*_truth.json"))
    for path in paths:
        truth = json.loads(path.read_text(encoding="utf-8"))
        result = run_audit(truth["bill"])
        expected, actual = keys(truth["expected_flags"]), keys(result["flags"])
        tp += sum((expected & actual).values())
        fp += sum((actual - expected).values())
        fn += sum((expected - actual).values())
        totals_ok = all(
            result["summary"][k] == truth[k] for k in ("calc_total", "clarify_total")
        )
        exact_totals += totals_ok
        if expected != actual or not totals_ok:
            misses.append(path.stem.replace("_truth", ""))
    return {"bills": len(paths), "tp": tp, "fp": fp, "fn": fn,
            "totals": exact_totals, "misses": misses}


def main():
    lines = [
        "# Rules evaluation (C1-C8 on truth bills, no AI)", "",
        "| Split | Bills | Expected flags caught | Extra flags | Both totals exact | Bills with a mismatch |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for split in ("dev", "heldout"):
        r = evaluate(split)
        lines.append(
            f"| {split} | {r['bills']} | {r['tp']} of {r['tp'] + r['fn']} | {r['fp']} | "
            f"{r['totals']} of {r['bills']} | {', '.join(r['misses']) or 'none'} |"
        )
    lines += [
        "",
        "Synthetic bills only. Some expected labels were corrected after comparing them with",
        "the engine, so the held-out bills are no longer a blind test of the rules.",
        "A match shows the code agrees with the written specification, not real-world accuracy.",
        "",
    ]
    report = "\n".join(lines)
    (BASE_DIR / "eval" / "rules_results.md").write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
    