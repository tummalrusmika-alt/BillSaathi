
from copy import deepcopy
from typing import Any


def perturb_field(
    bill: dict[str, Any],
    item_id: str,
    field: str,
    replacement: Any,
) -> dict[str, Any]:
    """
    Create a modified copy of a bill for extraction-error testing.

    The original bill is never modified.
    """

    result = deepcopy(bill)

    for item in result.get("items", []):
        if item.get("id") == item_id:
            if field not in item:
                raise ValueError(
                    f"Field '{field}' does not exist in item '{item_id}'"
                )

            item[field] = replacement
            return result

    raise ValueError(f"Item '{item_id}' was not found")


def perturb_summary_field(
    bill: dict[str, Any],
    field: str,
    replacement: Any,
) -> dict[str, Any]:
    """Modify a bill-level summary field in a copied bill."""

    allowed_fields = {
        "subtotal",
        "discount",
        "tax",
        "grand_total",
        "advance",
        "balance",
    }

    if field not in allowed_fields:
        raise ValueError(f"Unsupported summary field: {field}")

    result = deepcopy(bill)
    result[field] = replacement

    return result


def perturb_multiple_fields(
    bill: dict[str, Any],
    changes: list[dict[str, Any]],
) -> dict[str, Any]:
    """Apply multiple controlled changes to a copied bill."""

    result = deepcopy(bill)

    for change in changes:
        required = {"item_id", "field", "replacement"}

        if not required.issubset(change):
            raise ValueError(
                "Each change needs item_id, field and replacement"
            )

        result = perturb_field(
            result,
            change["item_id"],
            change["field"],
            change["replacement"],
        )

    return result
