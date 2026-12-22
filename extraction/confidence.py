
from typing import Any


LOW_CONFIDENCE_THRESHOLD = 0.6


def calculate_item_confidence(
    item: dict[str, Any],
    warnings: list[dict[str, Any]] | None = None,
    page_merge_uncertain: bool = False,
) -> float:
    confidence = 1.0

    uncertain_fields = item.get("uncertain_fields") or []

    if uncertain_fields:
        confidence = min(confidence, LOW_CONFIDENCE_THRESHOLD)

    if warnings:
        item_id = item.get("id")

        for warning in warnings:
            if warning.get("item_id") == item_id:
                if warning.get("code") in {
                    "FIELD_UNREADABLE",
                    "DATE_AMBIGUOUS",
                    "LOW_IMAGE_QUALITY",
                }:
                    confidence = min(
                        confidence,
                        LOW_CONFIDENCE_THRESHOLD,
                    )

    if page_merge_uncertain:
        confidence = min(
            confidence,
            LOW_CONFIDENCE_THRESHOLD,
        )

    return confidence


def apply_confidence(
    items: list[dict[str, Any]],
    warnings: list[dict[str, Any]] | None = None,
    page_merge_uncertain: bool = False,
) -> list[dict[str, Any]]:
    results = []

    for item in items:
        updated = dict(item)

        updated["confidence"] = calculate_item_confidence(
            updated,
            warnings,
            page_merge_uncertain,
        )

        # This is an extraction-internal field, not part of Item schema.
        updated.pop("uncertain_fields", None)

        results.append(updated)

    return results
