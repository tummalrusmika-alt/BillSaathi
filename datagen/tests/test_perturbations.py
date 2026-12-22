
import pytest

from datagen.perturbations import (
    perturb_field,
    perturb_summary_field,
    perturb_multiple_fields,
)


def sample_bill():
    return {
        "bill_no": "B001",
        "items": [
            {
                "id": "i1",
                "description": "Room charges",
                "amount": "1000.00",
            },
            {
                "id": "i2",
                "description": "Lab charges",
                "amount": "500.00",
            },
        ],
        "grand_total": "1500.00",
    }


def test_perturb_item_field():
    original = sample_bill()

    changed = perturb_field(
        original,
        "i1",
        "amount",
        "1200.00",
    )

    assert changed["items"][0]["amount"] == "1200.00"
    assert original["items"][0]["amount"] == "1000.00"


def test_perturb_summary_field():
    original = sample_bill()

    changed = perturb_summary_field(
        original,
        "grand_total",
        "1700.00",
    )

    assert changed["grand_total"] == "1700.00"
    assert original["grand_total"] == "1500.00"


def test_perturb_multiple_fields():
    changed = perturb_multiple_fields(
        sample_bill(),
        [
            {
                "item_id": "i1",
                "field": "amount",
                "replacement": "1100.00",
            },
            {
                "item_id": "i2",
                "field": "amount",
                "replacement": "600.00",
            },
        ],
    )

    assert changed["items"][0]["amount"] == "1100.00"
    assert changed["items"][1]["amount"] == "600.00"


def test_perturb_unknown_item():
    with pytest.raises(ValueError):
        perturb_field(
            sample_bill(),
            "i99",
            "amount",
            "100.00",
        )


def test_perturb_unknown_field():
    with pytest.raises(ValueError):
        perturb_field(
            sample_bill(),
            "i1",
            "unknown",
            "100.00",
        )


def test_perturb_unknown_summary_field():
    with pytest.raises(ValueError):
        perturb_summary_field(
            sample_bill(),
            "unknown",
            "100.00",
        )
