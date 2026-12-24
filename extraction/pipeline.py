"""The single extraction path, used by both the app and the evaluation."""
from pydantic import ValidationError

from extraction.confidence import LOW_CONFIDENCE_THRESHOLD, apply_confidence
from extraction.errors import ExtractionError
from extraction.file_validator import validate_file
from extraction.gemini_client import GeminiExtractionClient
from extraction.normalizers import normalize_date, normalize_item, normalize_money
from schemas import Bill

MONEY_FIELDS = ("subtotal", "discount", "tax", "grand_total", "advance", "balance")
CATEGORIES = {
    "Room", "Pharmacy", "Lab", "Procedure",
    "Consultation", "Consumables", "Other",
}


class ExtractionPipeline:

    def __init__(self, client=None):
        self.client = client

    def normalize(self, raw: dict) -> tuple[dict, list[dict]]:
        result = {key: raw.get(key) for key in Bill.model_fields}
        warnings = []
        items = []

        for index, item in enumerate(raw.get("items") or [], start=1):
            normalized, item_warnings = normalize_item({**item, "id": f"i{index}"})
            normalized["description"] = normalized["description"] or ""
            if normalized.get("category") not in CATEGORIES:
                normalized["category"] = None
            items.append(normalized)
            warnings.extend(item_warnings)

        items = apply_confidence(items, warnings)
        allowed = {"id", "category", "description", "date", "qty",
                   "unit_rate", "amount", "confidence"}
        result["items"] = [
            {key: value for key, value in item.items() if key in allowed}
            for item in items
        ]

        for field in MONEY_FIELDS:
            result[field] = normalize_money(raw.get(field))
            if raw.get(field) is not None and result[field] is None:
                warnings.append({"code": "FIELD_UNREADABLE", "field": field})

        for field in ("admission_date", "discharge_date"):
            result[field], warning = normalize_date(raw.get(field))
            if warning:
                warnings.append({"code": warning, "field": field})

        for item in result["items"]:
            if item["confidence"] <= LOW_CONFIDENCE_THRESHOLD:
                warnings.append({
                    "code": "LOW_ITEM_CONFIDENCE",
                    "item_id": item["id"],
                    "field": item["description"],
                })

        return result, warnings

    def extract(self, file_bytes: bytes) -> dict:
        mime_type = validate_file(file_bytes)["mime_type"]

        try:
            if self.client is None:
                self.client = GeminiExtractionClient()

            raw = self.client.extract(file_bytes, mime_type)
            normalized, warnings = self.normalize(raw)
            bill = Bill.model_validate(normalized)
        except ExtractionError:
            raise
        except (ValidationError, TypeError, AttributeError) as exc:
            raise ExtractionError(
                "EXTRACTION_FAILED", details={"reason": "SCHEMA_VALIDATION_FAILED"}
            ) from exc

        return {"bill": bill.model_dump(mode="json"), "warnings": warnings}