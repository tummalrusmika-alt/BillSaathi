
from extraction.confidence import (
    calculate_item_confidence,
    apply_confidence,
)


def test_clean_item_has_full_confidence():
    item = {"id": "i1", "description": "Room charges"}

    assert calculate_item_confidence(item) == 1.0


def test_uncertain_field_reduces_confidence():
    item = {
        "id": "i1",
        "uncertain_fields": ["unit_rate"],
    }

    assert calculate_item_confidence(item) == 0.6


def test_unreadable_field_reduces_confidence():
    item = {"id": "i1"}

    warnings = [{
        "code": "FIELD_UNREADABLE",
        "item_id": "i1",
        "field": "unit_rate",
    }]

    assert calculate_item_confidence(item, warnings) == 0.6


def test_uncertain_page_merge_reduces_confidence():
    item = {"id": "i1"}

    assert calculate_item_confidence(
        item,
        page_merge_uncertain=True,
    ) == 0.6


def test_arithmetic_warning_does_not_reduce_confidence():
    item = {"id": "i1"}

    warnings = [{
        "code": "C1",
        "item_id": "i1",
    }]

    assert calculate_item_confidence(item, warnings) == 1.0


def test_apply_confidence_removes_uncertain_fields():
    items = [{
        "id": "i1",
        "uncertain_fields": ["amount"],
    }]

    result = apply_confidence(items)

    assert result[0]["confidence"] == 0.6
    assert "uncertain_fields" not in result[0]
