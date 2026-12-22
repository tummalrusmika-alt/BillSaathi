
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any


def normalize_money(value: Any) -> str | None:
    if value is None:
        return None

    text = str(value).strip()

    if text.upper() in {"", "-", "N/A", "NA", "NULL"}:
        return None

    text = text.replace("₹", "")
    text = text.replace("Rs.", "").replace("Rs", "")
    text = text.replace(",", "").strip()

    try:
        amount = Decimal(text)

        if not amount.is_finite():
            return None

        amount = amount.quantize(
            Decimal("0.01"),
            rounding=ROUND_HALF_UP,
        )

        return format(amount, ".2f")

    except (InvalidOperation, ValueError):
        return None


def normalize_date(value: Any) -> tuple[str | None, str | None]:
    if value is None:
        return None, None

    text = str(value).strip()

    if text.upper() in {"", "-", "N/A", "NA", "NULL"}:
        return None, None

    formats = [
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d-%m-%y",
        "%d/%m/%y",
        "%d %b %Y",
        "%d %B %Y",
        "%Y-%m-%d",
    ]

    for fmt in formats:
        try:
            parsed = datetime.strptime(text, fmt)
            return parsed.date().isoformat(), None
        except ValueError:
            continue

    if re.fullmatch(r"\d{1,2}[-/]\d{1,2}[-/]\d{2,4}", text):
        return None, "DATE_AMBIGUOUS"

    return None, "FIELD_UNREADABLE"


def normalize_quantity(value: Any) -> float | None:
    if value is None:
        return None

    text = str(value).strip()

    if text.upper() in {"", "-", "N/A", "NA", "NULL"}:
        return None

    try:
        quantity = Decimal(text.replace(",", ""))

        if not quantity.is_finite():
            return None

        result = float(quantity)

        if result == float("inf") or result == float("-inf"):
            return None

        return result

    except (InvalidOperation, ValueError, OverflowError):
        return None


def normalize_text(value: Any) -> str | None:
    if value is None:
        return None

    text = str(value).strip()

    if text.upper() in {"", "-", "N/A", "NA", "NULL"}:
        return None

    return text


def normalize_item(item: dict) -> tuple[dict, list[dict]]:
    normalized = dict(item)
    warnings = []

    normalized["description"] = normalize_text(
        item.get("description")
    )

    normalized["qty"] = normalize_quantity(
        item.get("qty")
    )

    for field in ("unit_rate", "amount"):
        original = item.get(field)
        normalized[field] = normalize_money(original)

        if original is not None and normalized[field] is None:
            warnings.append({
                "code": "FIELD_UNREADABLE",
                "item_id": item.get("id"),
                "field": field,
            })

    original_date = item.get("date")

    normalized_date, date_warning = normalize_date(
        original_date
    )

    normalized["date"] = normalized_date

    if date_warning:
        warnings.append({
            "code": date_warning,
            "item_id": item.get("id"),
            "field": "date",
        })

    return normalized, warnings
