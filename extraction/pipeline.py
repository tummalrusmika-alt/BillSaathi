
import json

from pydantic import ValidationError

from schemas import Bill
from extraction.file_validator import validate_file
from extraction.normalizers import normalize_item, normalize_money, normalize_date
from extraction.confidence import apply_confidence
from extraction.gemini_client import GeminiExtractionClient
from extraction.cache_manager import CacheManager
from extraction.errors import ExtractionError


class ExtractionPipeline:

    def __init__(self):
        self.cache = CacheManager()
        self.client = None

    def _normalize_bill(self, raw: dict) -> tuple[dict, list[dict]]:
        result = dict(raw)
        warnings = []

        normalized_items = []

        for item in raw.get("items", []):
            normalized, item_warnings = normalize_item(item)
            normalized_items.append(normalized)
            warnings.extend(item_warnings)

        result["items"] = apply_confidence(normalized_items, warnings)

        for field in (
            "subtotal",
            "discount",
            "tax",
            "grand_total",
            "advance",
            "balance",
        ):
            original = raw.get(field)
            result[field] = normalize_money(original)

            if original is not None and result[field] is None:
                warnings.append({
                    "code": "FIELD_UNREADABLE",
                    "field": field,
                })

        for field in ("admission_date", "discharge_date"):
            original = raw.get(field)
            normalized, warning = normalize_date(original)
            result[field] = normalized

            if warning:
                warnings.append({
                    "code": warning,
                    "field": field,
                })

        return result, warnings

    def extract(self, file_bytes: bytes) -> dict:
        validation = validate_file(file_bytes)

        if self.cache.cache_enabled():
            cached = self.cache.get_demo_result()

            if cached is not None:
                cached["sample_data"] = True
                return cached

        try:
            if self.client is None:
                self.client = GeminiExtractionClient()

            raw = self.client.extract(
                file_bytes,
                validation["mime_type"],
            )

            normalized, warnings = self._normalize_bill(raw)

            for attempt in range(2):
                try:
                    bill = Bill.model_validate(normalized)
                    break

                except ValidationError as exc:
                    if attempt == 1:
                        raise ExtractionError(
                            "EXTRACTION_FAILED",
                            details={"reason": "SCHEMA_VALIDATION_FAILED"},
                        ) from exc

                    # Retry is handled by the extraction client in the next
                    # integration revision. Do not return invalid data.

            return {
                "schema_version": "1.0",
                "bill": bill.model_dump(mode="json"),
                "warnings": warnings,
                "sample_data": False,
            }

        except ExtractionError:
            raise
        except Exception as exc:
            raise ExtractionError(
                "EXTRACTION_FAILED",
                details={"reason": type(exc).__name__},
            ) from exc
