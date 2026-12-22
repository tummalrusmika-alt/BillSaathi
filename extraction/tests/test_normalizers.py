
from extraction.normalizers import (
    normalize_money,
    normalize_date,
    normalize_quantity,
    normalize_text,
    normalize_item,
)


def test_normalize_money():
    assert normalize_money("₹1,500") == "1500.00"
    assert normalize_money("Rs. 250") == "250.00"
    assert normalize_money("125.50") == "125.50"
    assert normalize_money("-") is None
    assert normalize_money("N/A") is None
    assert normalize_money("invalid") is None


def test_normalize_date():
    assert normalize_date("20/12/2026") == ("2026-12-20", None)
    assert normalize_date("20-12-2026") == ("2026-12-20", None)
    assert normalize_date("5 Jan 2026") == ("2026-01-05", None)
    assert normalize_date("2026-12-20") == ("2026-12-20", None)
    assert normalize_date("-") == (None, None)
    assert normalize_date("not a date") == (None, "FIELD_UNREADABLE")


def test_normalize_quantity():
    assert normalize_quantity("2") == 2.0
    assert normalize_quantity("1.5") == 1.5
    assert normalize_quantity("1,000") == 1000.0
    assert normalize_quantity("-") is None
    assert normalize_quantity("invalid") is None


def test_normalize_text():
    assert normalize_text("  Room Charges  ") == "Room Charges"
    assert normalize_text("-") is None
    assert normalize_text("N/A") is None


def test_normalize_item():
    item = {
        "id": "i1",
        "category": "Room",
        "description": " Single Room ",
        "date": "20/12/2026",
        "qty": "2",
        "unit_rate": "₹1,500",
        "amount": "₹3,000",
        "confidence": 1.0,
    }

    normalized, warnings = normalize_item(item)

    assert normalized["description"] == "Single Room"
    assert normalized["date"] == "2026-12-20"
    assert normalized["qty"] == 2.0
    assert normalized["unit_rate"] == "1500.00"
    assert normalized["amount"] == "3000.00"
    assert warnings == []
