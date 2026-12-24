"""Does the review screen point at a misread value before the patient confirms?

Uses the same simulated misreads as eval.perturbation_eval and runs the real
frontend code (readCheck.js) with Node.

    python -m eval.read_check_eval
"""
import json
import subprocess
from pathlib import Path

from backend.app.rules import run_audit
from datagen.perturbations import perturb_field, perturb_summary_field
from eval.perturbation_eval import ITEM_FIELDS, SUMMARY_FIELDS, misreads

BASE_DIR = Path(__file__).resolve().parents[1]
OUTPUT = BASE_DIR / "eval" / "read_check_results.md"
MODULE = (BASE_DIR / "frontend" / "src" / "services" / "readCheck.js").as_uri()

NODE = f"""
const {{ readCheck }} = await import({json.dumps(MODULE)});
let input = "";
for await (const chunk of process.stdin) input += chunk;
const out = JSON.parse(input).map((bill) => {{
  const r = readCheck(bill);
  return {{ items: Object.keys(r.items), totals: [...r.totals] }};
}});
console.log(JSON.stringify(out));
"""


def cases(bill):
    """Yield (item id or None, field, corrupted bill)."""
    for item in bill["items"]:
        for field in ITEM_FIELDS:
            for wrong in misreads(item.get(field)):
                yield item["id"], field, perturb_field(bill, item["id"], field, wrong)
    for field in SUMMARY_FIELDS:
        for wrong in misreads(bill.get(field)):
            yield None, field, perturb_summary_field(bill, field, wrong)


def read_checks(bills):
    result = subprocess.run(
        ["node", "--input-type=module", "-e", NODE],
        input=json.dumps(bills), capture_output=True, text=True,
        encoding="utf-8", check=True,
    )
    return json.loads(result.stdout)


def agrees_with_rules(bill, hint):
    """The screen and the audit rules C1 to C3 must agree on what does not add up."""
    flags = run_audit(bill)["flags"]
    lines = {f["item_ids"][0] for f in flags if f["check"] == "C1"}
    has_total = any(f["check"] in ("C2", "C3") for f in flags)
    return lines == set(hint["items"]) and has_total == bool(hint["totals"])


def main():
    lines = [
        "# Review-screen highlighting of simulated misreads",
        "",
        "| Split | Misreads | Wrong value itself highlighted | Something highlighted | Same as rules C1-C3 |",
        "|---|---:|---:|---:|---:|",
    ]
    for split in ("dev", "heldout"):
        found = []
        for path in sorted((BASE_DIR / "data" / split).glob("bill_*_truth.json")):
            found += cases(json.loads(path.read_text(encoding="utf-8"))["bill"])
        hints = read_checks([bill for _, _, bill in found])
        exact = sum(
            item_id in hint["items"] if item_id else field in hint["totals"]
            for (item_id, field, _), hint in zip(found, hints)
        )
        some = sum(bool(hint["items"] or hint["totals"]) for hint in hints)
        same = sum(agrees_with_rules(bill, hint) for (_, _, bill), hint in zip(found, hints))
        total = len(found)
        lines.append(
            f"| {split} | {total} | {exact} ({100 * exact / total:.1f}%) | "
            f"{some} ({100 * some / total:.1f}%) | {same} of {total} |"
        )
    lines += [
        "",
        "Simulation on synthetic bills. It does not show whether patients act on a highlight.",
        "",
    ]
    report = "\n".join(lines)
    OUTPUT.write_text(report, encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
