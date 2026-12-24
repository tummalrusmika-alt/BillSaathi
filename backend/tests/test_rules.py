
from datetime import date
from decimal import Decimal

from app.rules import run_audit

def make_item(
    item_id="i1",
    description="Consultation",
    category="Consultation",
    item_date="2026-01-10",
    qty="1",
    rate="500.00",
    amount="500.00",
):
    return {
        "id": item_id,
        "description": description,
        "category": category,
        "date": item_date,
        "qty": Decimal(qty) if qty is not None else None,
        "unit_rate": rate,
        "amount": amount,
    }

def make_bill(items=None, **overrides):
    bill = {
        "hospital": "Demo Hospital",
        "bill_no": "DEMO-001",
        "admission_date": date(2026, 1, 10),
        "discharge_date": date(2026, 1, 12),
        "items": items or [make_item()],
        "subtotal": "500.00",
        "discount": "0.00",
        "tax": "0.00",
        "grand_total": "500.00",
        "advance": "0.00",
        "balance": "500.00",
    }
    bill.update(overrides)
    return bill

def audit(bill):
    return run_audit(bill)

def checks(bill):
    return {flag["check"] for flag in audit(bill)["flags"]}

def flags_for(bill, check):
    return [
        flag for flag in audit(bill)["flags"]
        if flag["check"] == check
    ]

def test_clean_bill_does_not_generate_false_flags():
    bill = make_bill(
        [
            make_item(item_id="i1", description="Consultation"),
            make_item(
                item_id="i2",
                description="Blood Test",
                category="Lab",
                rate="300.00",
                amount="300.00",
            ),
        ],
        subtotal="800.00",
        grand_total="800.00",
        balance="800.00",
    )
    assert checks(bill) == set()

def test_c1_quantity_rate_mismatch():
    bill = make_bill([
        make_item(qty="2", rate="500.00", amount="800.00")
    ])
    assert "C1" in checks(bill)

def test_c2_subtotal_mismatch():
    bill = make_bill(
        subtotal="600.00",
        grand_total="600.00",
        balance="600.00",
    )
    assert "C2" in checks(bill)

def test_c3_total_and_balance_mismatch():
    bill = make_bill(
        grand_total="700.00",
        balance="650.00",
    )
    assert "C3" in checks(bill)

def test_c4_exact_duplicate_entries():
    bill = make_bill([
        make_item(item_id="i1"),
        make_item(item_id="i2"),
    ])
    assert "C4" in checks(bill)

def test_c5_similar_description_same_date_and_amount():
    bill = make_bill([
        make_item(
            item_id="i1",
            description="Room charges",
            category="Other",
        ),
        make_item(
            item_id="i2",
            description="Room charge",
            category="Other",
        ),
    ])
    assert "C5" in checks(bill)

def test_c6_same_description_date_different_values():
    bill = make_bill(
        [
            make_item(
                item_id="i1",
                description="Blood Test",
                category="Lab",
                amount="500.00",
            ),
            make_item(
                item_id="i2",
                description="Blood Test",
                category="Lab",
                amount="700.00",
            ),
        ],
        subtotal="1200.00",
        grand_total="1200.00",
        balance="1200.00",
    )

    flag = flags_for(bill, "C6")[0]
    assert flag["review_amount"] == "700.00"
    assert flag["params"]["review_item_ids"] == ["i2"]

def test_c6_multiple_repeats_exclude_first_baseline():
    bill = make_bill(
        [
            make_item(
                item_id="i1",
                description="Nursing",
                category="Other",
                amount="600.00",
            ),
            make_item(
                item_id="i2",
                description="Nursing",
                category="Other",
                amount="700.00",
            ),
            make_item(
                item_id="i3",
                description="Nursing",
                category="Other",
                amount="600.00",
            ),
        ],
        subtotal="1900.00",
        grand_total="1900.00",
        balance="1900.00",
    )

    flag = flags_for(bill, "C6")[0]
    assert flag["review_amount"] == "1300.00"
    assert flag["params"]["review_item_ids"] == ["i2", "i3"]

def test_c7_item_outside_admission_period():
    bill = make_bill([
        make_item(item_date="2026-01-15")
    ])
    assert "C7" in checks(bill)

def test_c8_excess_room_days():
    bill = make_bill(
        [
            make_item(
                description="Room charges",
                category="Room",
                qty="5",
                rate="1000.00",
                amount="5000.00",
            )
        ],
        subtotal="5000.00",
        grand_total="5000.00",
        balance="5000.00",
    )
    assert "C8" in checks(bill)