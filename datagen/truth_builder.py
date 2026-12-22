
from copy import deepcopy
from typing import Any


def build_truth(
    bill: dict[str, Any],
    expected_flags: list[dict[str, Any]] | None = None,
    calc_total: str = "0.00",
    clarify_total: str = "0.00",
    legit_note: str | None = None,
    obscured_fields: list[str] | None = None,
) -> dict[str, Any]:
    """
    Build the ground-truth record for one synthetic hospital bill.

    The bill must contain the correct, unperturbed values.
    """

    return {
        "bill": deepcopy(bill),
        "expected_flags": deepcopy(expected_flags or []),
        "calc_total": calc_total,
        "clarify_total": clarify_total,
        "legit_note": legit_note,
        "obscured_fields": list(obscured_fields or []),
    }


def validate_truth_record(record: dict[str, Any]) -> None:
    """Raise ValueError when a ground-truth record is incomplete."""

    required_fields = {
        "bill",
        "expected_flags",
        "calc_total",
        "clarify_total",
        "legit_note",
        "obscured_fields",
    }

    missing = required_fields - record.keys()

    if missing:
        raise ValueError(
            f"Missing ground-truth fields: {', '.join(sorted(missing))}"
        )

    if not isinstance(record["bill"], dict):
        raise ValueError("'bill' must be a dictionary")

    if not isinstance(record["expected_flags"], list):
        raise ValueError("'expected_flags' must be a list")

    if not isinstance(record["obscured_fields"], list):
        raise ValueError("'obscured_fields' must be a list")

    for flag in record["expected_flags"]:
        if not isinstance(flag, dict):
            raise ValueError("Each expected flag must be a dictionary")

        if "check" not in flag or "item_ids" not in flag:
            raise ValueError(
                "Each expected flag needs 'check' and 'item_ids'"
            )

        if flag["check"] not in {
            "C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8"
        }:
            raise ValueError(
                f"Unsupported check code: {flag['check']}"
            )
