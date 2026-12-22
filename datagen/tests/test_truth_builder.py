
import pytest

from datagen.truth_builder import (
    build_truth,
    validate_truth_record,
)


def test_build_truth_record():
    bill = {
        "bill_no": "B001",
        "items": [],
    }

    truth = build_truth(
        bill=bill,
        expected_flags=[
            {"check": "C1", "item_ids": ["i1"]}
        ],
        calc_total="100.00",
        clarify_total="50.00",
        legit_note="Repeated legitimate charge",
        obscured_fields=["i1.unit_rate"],
    )

    validate_truth_record(truth)

    assert truth["bill"]["bill_no"] == "B001"
    assert truth["calc_total"] == "100.00"
    assert truth["clarify_total"] == "50.00"


def test_truth_record_rejects_missing_fields():
    with pytest.raises(ValueError):
        validate_truth_record({"bill": {}})


def test_truth_record_rejects_invalid_check():
    truth = build_truth(
        bill={"bill_no": "B001"},
        expected_flags=[
            {"check": "C9", "item_ids": ["i1"]}
        ],
    )

    with pytest.raises(ValueError):
        validate_truth_record(truth)


def test_truth_record_requires_flag_item_ids():
    truth = build_truth(
        bill={"bill_no": "B001"},
        expected_flags=[{"check": "C1"}],
    )

    with pytest.raises(ValueError):
        validate_truth_record(truth)
