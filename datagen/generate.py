
import json
from decimal import Decimal
from pathlib import Path
from typing import Any

from datagen.truth_builder import build_truth, validate_truth_record


BASE_DIR = Path(__file__).resolve().parents[1]
DEV_DIR = BASE_DIR / "data" / "dev"
HELDOUT_DIR = BASE_DIR / "data" / "heldout"

LAYOUTS = ("L1", "L2", "L3")

# Held-out data must contain:
# - an ordinary clean bill
# - a hard negative
# - a legitimate repeat
# - multiple injected-error scenarios
HELDOUT_NUMBERS = {
    1, 6, 9, 12, 14, 18, 22, 25, 27, 30
}


def money(value: Decimal) -> str:
    return f"{value:.2f}"


def create_demo_bill(number: int, layout: str = "L1") -> dict[str, Any]:
    items = [
        {
            "id": "i1",
            "category": "Room",
            "description": "General ward bed charges",
            "date": "2026-12-20",
            "qty": 2,
            "unit_rate": "1500.00",
            "amount": "3000.00",
            "confidence": 1.0,
        },
        {
            "id": "i2",
            "category": "Consultation",
            "description": "Doctor consultation",
            "date": "2026-12-20",
            "qty": 1,
            "unit_rate": "800.00",
            "amount": "800.00",
            "confidence": 1.0,
        },
        {
            "id": "i3",
            "category": "Lab",
            "description": "Complete blood count",
            "date": "2026-12-20",
            "qty": 1,
            "unit_rate": "500.00",
            "amount": "500.00",
            "confidence": 1.0,
        },
        {
            "id": "i4",
            "category": "Pharmacy",
            "description": "Prescribed medicines",
            "date": "2026-12-21",
            "qty": 1,
            "unit_rate": "700.00",
            "amount": "700.00",
            "confidence": 1.0,
        },
    ]

    subtotal = sum(Decimal(item["amount"]) for item in items)

    hospitals = {
        "L1": "City Care Hospital",
        "L2": "Green Valley Nursing Home",
        "L3": "Metro Medical Centre",
    }

    return {
        "hospital": f"{hospitals[layout]} {number}",
        "bill_no": f"B{number:03d}",
        "admission_date": "2026-12-20",
        "discharge_date": "2026-12-22",
        "items": items,
        "subtotal": money(subtotal),
        "discount": "0.00",
        "tax": "0.00",
        "grand_total": money(subtotal),
        "advance": "1000.00",
        "balance": money(subtotal - Decimal("1000.00")),
        "_layout": layout,
    }


def add_item(
    bill: dict,
    description: str,
    category: str,
    date: str,
    qty: int,
    rate: str,
    amount: str | None = None,
) -> str:
    item_id = f"i{len(bill['items']) + 1}"
    calculated = Decimal(rate) * qty

    bill["items"].append({
        "id": item_id,
        "category": category,
        "description": description,
        "date": date,
        "qty": qty,
        "unit_rate": rate,
        "amount": amount if amount is not None else money(calculated),
        "confidence": 1.0,
    })

    return item_id


def recalculate(bill: dict) -> None:
    subtotal = sum(
        (
            Decimal(item["amount"])
            for item in bill["items"]
            if item.get("amount") is not None
        ),
        Decimal("0.00"),
    )

    discount = Decimal(bill.get("discount") or "0.00")
    tax = Decimal(bill.get("tax") or "0.00")
    advance = Decimal(bill.get("advance") or "0.00")

    grand_total = subtotal - discount + tax

    bill["subtotal"] = money(subtotal)
    bill["grand_total"] = money(grand_total)
    bill["balance"] = money(grand_total - advance)


def make_scenario(number: int):
    layout = LAYOUTS[(number - 1) // 10]
    bill = create_demo_bill(number, layout)

    flags = []
    note = None
    obscured = []

    if number <= 5:
        pass

    elif number <= 8:
        add_item(
            bill,
            "Additional prescribed medicine",
            "Pharmacy",
            "2026-12-21",
            1,
            "250.00",
        )
        recalculate(bill)

    elif number <= 10:
        a = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "600.00"
        )
        b = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "700.00"
        )
        recalculate(bill)

        flags = [{"check": "C6", "item_ids": [a, b]}]
        note = "Legitimate same-day repeat; expected review prompt."

    elif number == 11:
        bill["items"][1]["amount"] = "900.00"
        flags = [
            {"check": "C1", "item_ids": ["i2"]},
            {"check": "C2", "item_ids": []},
        ]

    elif number == 12:
        bill["subtotal"] = money(
            Decimal(bill["subtotal"]) + Decimal("200.00")
        )
        flags = [
            {"check": "C2", "item_ids": []},
            {"check": "C3", "item_ids": []},
        ]

    elif number == 13:
        a = add_item(
            bill, "X-ray charge", "Lab",
            "2026-12-21", 1, "450.00"
        )
        b = add_item(
            bill, "X-ray charge", "Lab",
            "2026-12-21", 1, "450.00"
        )
        recalculate(bill)
        flags = [{"check": "C4", "item_ids": [a, b]}]

    elif number == 14:
        a = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "600.00"
        )
        b = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "700.00"
        )
        recalculate(bill)
        flags = [{"check": "C6", "item_ids": [a, b]}]

    elif number == 15:
        a = add_item(
            bill, "Radiology imaging scan", "Lab",
            "2026-12-21", 1, "450.00"
        )
        b = add_item(
            bill, "Radiology imaging scans", "Lab",
            "2026-12-21", 1, "450.00"
        )
        recalculate(bill)
        flags = [{"check": "C5", "item_ids": [a, b]}]

    elif number == 16:
        a = add_item(
            bill, "Outpatient review", "Consultation",
            "2026-12-25", 1, "500.00"
        )
        recalculate(bill)
        flags = [{"check": "C7", "item_ids": [a]}]

    elif number == 17:
        a = add_item(
            bill, "Private room rent", "Room",
            "2026-12-20", 5, "2000.00"
        )
        recalculate(bill)
        flags = [{"check": "C8", "item_ids": ["i1", a]}]

    elif number == 18:
        bill["items"][2]["amount"] = "800.00"
        flags = [
            {"check": "C1", "item_ids": ["i3"]},
            {"check": "C2", "item_ids": []},
        ]

    elif number == 19:
        bill["items"][0]["date"] = None
        obscured = ["items.i1.date"]

        a = add_item(
            bill, "Outpatient review", "Consultation",
            "2026-12-25", 1, "500.00"
        )
        recalculate(bill)

        flags = [{"check": "C7", "item_ids": [a]}]
        note = "Missing item date; C7 must skip the unreadable date."

    elif number == 20:
        bill["discharge_date"] = None
        obscured = ["discharge_date"]

        a = add_item(
            bill, "Radiology imaging", "Lab",
            "2026-12-25", 1, "450.00", "650.00"
        )
        recalculate(bill)

        flags = [{"check": "C1", "item_ids": [a]}]
        note = "Missing discharge date; C7 and C8 must be skipped."

    elif number == 21:
        a = add_item(
            bill, "Ward bed charges", "Room",
            "2026-12-21", 5, "900.00"
        )
        recalculate(bill)
        flags = [{"check": "C8", "item_ids": ["i1", a]}]

    elif number == 22:
        bill["items"][3]["unit_rate"] = None
        obscured = ["items.i4.unit_rate"]

        a = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "600.00"
        )
        b = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "600.00"
        )
        recalculate(bill)

        flags = [{"check": "C4", "item_ids": [a, b]}]
        note = "Missing rate; C1 must skip that item."

    elif number == 23:
        bill["items"][1]["amount"] = "1000.00"

        # Fourth bill with an obscured field.
        bill["items"][3]["date"] = None
        obscured = ["items.i4.date"]

        a = add_item(
            bill, "Outpatient review", "Consultation",
            "2026-12-25", 1, "500.00"
        )

        flags = [
            {"check": "C1", "item_ids": ["i2"]},
            {"check": "C2", "item_ids": []},
            {"check": "C7", "item_ids": [a]},
        ]

        note = "One item date is unreadable; C7 skips that item."

    elif number == 24:
        bill["subtotal"] = money(
            Decimal(bill["subtotal"]) + Decimal("300.00")
        )

        a = add_item(
            bill, "Private room rent", "Room",
            "2026-12-20", 5, "1800.00"
        )

        flags = [
            {"check": "C2", "item_ids": []},
            {"check": "C3", "item_ids": []},
            {"check": "C8", "item_ids": ["i1", a]},
        ]

    elif number == 25:
        a = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "600.00"
        )
        b = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "600.00"
        )
        c = add_item(
            bill, "Nursing charge", "Other",
            "2026-12-21", 1, "700.00"
        )
        recalculate(bill)

        flags = [
            {"check": "C4", "item_ids": [a, b]},
            {"check": "C6", "item_ids": [a, b, c]},
        ]

    elif number == 26:
        a = add_item(
            bill, "Radiology imaging scan", "Lab",
            "2026-12-25", 1, "450.00"
        )
        b = add_item(
            bill, "Radiology imaging scans", "Lab",
            "2026-12-25", 1, "450.00"
        )
        recalculate(bill)

        flags = [
            {"check": "C5", "item_ids": [a, b]},
            {"check": "C7", "item_ids": [a]},
            {"check": "C7", "item_ids": [b]},
        ]

    elif number == 27:
        a = add_item(
            bill, "Ward bed charges", "Room",
            "2026-12-20", 5, "900.00"
        )
        b = add_item(
            bill, "Ward bed charges", "Room",
            "2026-12-20", 5, "900.00"
        )
        recalculate(bill)

        flags = [
            {"check": "C4", "item_ids": [a, b]},
            {"check": "C8", "item_ids": ["i1", a, b]},
        ]

    elif number == 28:
        bill["items"][2]["amount"] = "600.00"

        a = add_item(
            bill, "Doctor consultation", "Consultation",
            "2026-12-20", 1, "800.00"
        )

        flags = [
            {"check": "C1", "item_ids": ["i3"]},
            {"check": "C2", "item_ids": []},
            {"check": "C4", "item_ids": ["i2", a]},
        ]

    elif number == 29:
        bill["items"][0]["amount"] = "4000.00"
        bill["subtotal"] = money(
            Decimal(bill["subtotal"]) + Decimal("500.00")
        )

        a = add_item(
            bill, "Outpatient review", "Consultation",
            "2026-12-25", 1, "500.00"
        )

        flags = [
            {"check": "C1", "item_ids": ["i1"]},
            {"check": "C2", "item_ids": []},
            {"check": "C3", "item_ids": []},
            {"check": "C7", "item_ids": [a]},
        ]

    elif number == 30:
        a = add_item(
            bill, "Ward bed charges", "Room",
            "2026-12-20", 5, "900.00"
        )
        b = add_item(
            bill, "Radiology imaging scan", "Lab",
            "2026-12-25", 1, "450.00"
        )
        c = add_item(
            bill, "Radiology imaging scans", "Lab",
            "2026-12-25", 1, "450.00"
        )
        recalculate(bill)

        flags = [
            {"check": "C5", "item_ids": [b, c]},
            {"check": "C7", "item_ids": [b]},
            {"check": "C7", "item_ids": [c]},
            {"check": "C8", "item_ids": ["i1", a]},
        ]

    return bill, flags, note, obscured


# (calc_total, clarify_total), worked out by hand from the rules specification.
# Scenarios not listed expect (0, 0).
TOTALS = {
    9: (0, 700), 10: (0, 700),
    11: (100, 0), 12: (200, 0), 13: (0, 450), 14: (0, 700),
    15: (0, 450), 16: (0, 500), 17: (0, 6000), 18: (300, 0),
    19: (0, 500), 20: (200, 0), 21: (0, 3600), 22: (0, 600),
    23: (700, 500), 24: (9000, 6000), 25: (0, 1300), 26: (0, 900),
    27: (0, 12000), 28: (900, 800), 29: (1500, 500), 30: (0, 4500),
}


def save_record(
    bill: dict,
    output_dir: Path,
    expected_flags: list | None = None,
    legit_note: str | None = None,
    obscured_fields: list | None = None,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)

    clean_bill = {
        key: value
        for key, value in bill.items()
        if not key.startswith("_")
    }

    truth = build_truth(
        bill=clean_bill,
        expected_flags=expected_flags or [],
        calc_total=money(Decimal(TOTALS.get(int(bill["bill_no"][1:]), (0, 0))[0])),
        clarify_total=money(Decimal(TOTALS.get(int(bill["bill_no"][1:]), (0, 0))[1])),
        legit_note=legit_note,
        obscured_fields=obscured_fields or [],
    )

    validate_truth_record(truth)

    number = int(bill["bill_no"][1:])
    path = output_dir / f"bill_{number:03d}_truth.json"

    path.write_text(
        json.dumps(truth, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def generate_initial_dataset() -> None:
    # Remove old generated truth JSON files so the split is clean.
    for folder in (DEV_DIR, HELDOUT_DIR):
        folder.mkdir(parents=True, exist_ok=True)

        for old_file in folder.glob("bill_*_truth.json"):
            old_file.unlink()

    # Generate the 30 records using the current split.
    for number in range(1, 31):
        bill, flags, note, obscured = make_scenario(number)

        output_dir = (
            HELDOUT_DIR
            if number in HELDOUT_NUMBERS
            else DEV_DIR
        )

        save_record(
            bill=bill,
            output_dir=output_dir,
            expected_flags=flags,
            legit_note=note,
            obscured_fields=obscured,
        )

    print("Generated 30 synthetic ground-truth JSON records.")
    print("Development records: 20")
    print("Held-out records: 10")
    print("Layouts: 10 L1, 10 L2, 10 L3")
    print("Obscured-field bills: 4")


if __name__ == "__main__":
    generate_initial_dataset()