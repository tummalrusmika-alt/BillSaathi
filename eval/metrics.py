
from decimal import Decimal, InvalidOperation
from typing import Any


BILL_FIELDS = [
    "hospital",
    "bill_no",
    "admission_date",
    "discharge_date",
    "subtotal",
    "discount",
    "tax",
    "grand_total",
    "advance",
    "balance",
]

ITEM_FIELDS = [
    "category",
    "description",
    "date",
    "qty",
    "unit_rate",
    "amount",
]


def exact_match(expected: Any, actual: Any) -> bool:
    """Compare values while handling monetary and numeric formats."""

    if expected is None or actual is None:
        return expected is None and actual is None

    if isinstance(expected, (int, float, Decimal)) or isinstance(
        actual, (int, float, Decimal)
    ):
        try:
            return Decimal(str(expected)) == Decimal(str(actual))
        except InvalidOperation:
            return False

    return str(expected).strip() == str(actual).strip()


def calculate_field_accuracy(
    expected_records: list[dict[str, Any]],
    actual_records: list[dict[str, Any]],
) -> dict[str, Any]:
    """Calculate field-level extraction accuracy."""

    if len(expected_records) != len(actual_records):
        raise ValueError("Expected and actual record counts must match")

    field_results: dict[str, dict[str, int]] = {}
    correct = 0
    total = 0
    missing_items = 0
    unexpected_items = 0

    def record_result(name: str, matched: bool) -> None:
        nonlocal correct, total

        result = field_results.setdefault(
            name, {"correct": 0, "total": 0}
        )
        total += 1
        result["total"] += 1

        if matched:
            correct += 1
            result["correct"] += 1

    for expected, actual in zip(expected_records, actual_records):
        for field in BILL_FIELDS:
            record_result(
                field,
                exact_match(expected.get(field), actual.get(field)),
            )

        expected_items = expected.get("items") or []
        actual_items = actual.get("items") or []

        expected_by_id = {
            item["id"]: item
            for item in expected_items
        }
        actual_by_id = {
            item["id"]: item
            for item in actual_items
        }

        missing = set(expected_by_id) - set(actual_by_id)
        unexpected = set(actual_by_id) - set(expected_by_id)

        missing_items += len(missing)
        unexpected_items += len(unexpected)

        for item_id, expected_item in expected_by_id.items():
            actual_item = actual_by_id.get(item_id, {})

            for field in ITEM_FIELDS:
                record_result(
                    f"item.{field}",
                    exact_match(
                        expected_item.get(field),
                        actual_item.get(field),
                    ),
                )

        for _item_id in unexpected:
            for field in ITEM_FIELDS:
                record_result(f"item.{field}", False)

    return {
        "correct_fields": correct,
        "total_fields": total,
        "accuracy_percent": round(
            correct / total * 100, 2
        ) if total else 0.0,
        "missing_items": missing_items,
        "unexpected_items": unexpected_items,
        "per_field": {
            name: {
                "correct": values["correct"],
                "total": values["total"],
                "accuracy_percent": round(
                    values["correct"] / values["total"] * 100, 2
                ) if values["total"] else 0.0,
            }
            for name, values in field_results.items()
        },
    }
