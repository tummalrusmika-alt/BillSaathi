
from datetime import date
from decimal import Decimal

import pytest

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
        "items": items or [
            make_item()
        ],
        "subtotal": "500.00",
        "discount": "0.00",
        "tax": "0.00",
        "grand_total": "500.00",
        "advance": "0.00",
        "balance": "500.00",
    }

    bill.update(overrides)
    return bill


def checks(bill):
    result = run_audit(bill)
    return {flag["check"] for flag in result["flags"]}



def test_clean_bill_does_not_generate_false_flags():
    bill = make_bill([
        make_item(
            item_id="i1",
            description="Consultation",
            amount="500.00",
        ),
        make_item(
            item_id="i2",
            description="Blood Test",
            category="Lab",
            rate="300.00",
            amount="300.00",
        ),
    ], subtotal="800.00",
       grand_total="800.00",
       balance="800.00")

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
    first = make_item(item_id="i1")
    second = make_item(item_id="i2")

    bill = make_bill([first, second])

    assert "C4" in checks(bill)


def test_c5_similar_description_same_date_and_amount():
    first = make_item(
        item_id="i1",
        description="Room charges",
        category="Other",
    )

    second = make_item(
        item_id="i2",
        description="Room charge",
        category="Other",
    )

    bill = make_bill([first, second])

    assert "C5" in checks(bill)


def test_c6_same_description_date_different_values():
    first = make_item(
        item_id="i1",
        description="Blood Test",
        category="Lab",
        amount="500.00",
    )

    second = make_item(
        item_id="i2",
        description="Blood Test",
        category="Lab",
        amount="700.00",
    )

    bill = make_bill(
        [first, second],
        subtotal="1200.00",
        grand_total="1200.00",
        balance="1200.00",
    )

    assert "C6" in checks(bill)


def test_c7_item_outside_admission_period():
    item = make_item(item_date="2026-01-15")

    bill = make_bill([item])

    assert "C7" in checks(bill)


def test_c8_excess_room_days():
    item = make_item(
        description="Room charges",
        category="Room",
        qty="5",
        rate="1000.00",
        amount="5000.00",
    )

    bill = make_bill(
        [item],
        subtotal="5000.00",
        grand_total="5000.00",
        balance="5000.00",
    )

    assert "C8" in checks(bill)


def test_clean_bill_does_not_generate_false_flags():
    bill = make_bill([
        make_item(
            item_id="i1",
            description="Consultation",
            amount="500.00",
        ),
        make_item(
            item_id="i2",
            description="Blood Test",
category="Lab",
rate="300.00",
amount="300.00",
        ),
    ], subtotal="800.00",
       grand_total="800.00",
       balance="800.00")

    assert checks(bill) == set()
