"""Write the two demo bills: a PDF to upload and a saved copy of its values.

Run: python -m datagen.make_samples
The saved copy lets the demo run when the AI service is unavailable.
"""
import json
from pathlib import Path

from datagen.generate import add_item, create_demo_bill, recalculate
from datagen.render import render_bill_pdf

OUTPUT = Path(__file__).resolve().parents[1] / "frontend" / "public" / "samples"


def base():
    bill = create_demo_bill(1)
    bill["hospital"] = "Sunrise Community Hospital (Fictional)"
    bill["items"] = bill["items"][:4]
    recalculate(bill)
    return bill


def main():
    clean = base()
    clean["bill_no"] = "SCH-DEMO-1001"

    issues = base()
    issues["bill_no"] = "SCH-DEMO-1002"
    add_item(issues, "Injection", "Pharmacy", "2026-12-21", 4, "250.00", "1200.00")
    add_item(issues, "ECG test", "Lab", "2026-12-21", 1, "300.00")
    add_item(issues, "ECG test", "Lab", "2026-12-21", 1, "300.00")
    recalculate(issues)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, bill in (("clean-demo", clean), ("discrepancy-demo", issues)):
        bill.pop("_layout")
        render_bill_pdf(bill, OUTPUT / f"{name}.pdf")
        (OUTPUT / f"{name}.json").write_text(json.dumps(bill, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()