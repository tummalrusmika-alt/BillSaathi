
import hashlib
import json
from decimal import Decimal, InvalidOperation

from pydantic import ValidationError

from schemas import Bill


def validate_bill(data):
    """Validate and normalize a bill using the shared root schema."""
    try:
        bill = Bill.model_validate(data)
    except ValidationError as exc:
        raise ValueError("INVALID_BILL") from exc

    return bill


def money(value):
    """Convert a money string to Decimal without using floats."""
    if value is None:
        return Decimal("0.00")

    try:
        return Decimal(str(value)).quantize(Decimal("0.01"))
    except InvalidOperation as exc:
        raise ValueError("Invalid money value") from exc


def canonical_bill_data(bill):
    """
    Produce the canonical bill used for hashing.
    Item confidence is deliberately excluded.
    Item order is preserved.
    """
    if hasattr(bill, "model_dump"):
        data = bill.model_dump(mode="json")
    else:
        data = dict(bill)

    items = data.get("items", [])

    for item in items:
        item.pop("confidence", None)

    return data


def calculate_bill_hash(bill):
    data = canonical_bill_data(bill)

    canonical_json = json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )

    return hashlib.sha256(
        canonical_json.encode("utf-8")
    ).hexdigest()


def verify_bill_hash(bill, expected_hash):
    if not expected_hash:
        return False

    return calculate_bill_hash(bill) == expected_hash
