
from typing import Any


class ExtractionError(Exception):
    def __init__(
        self,
        code: str,
        message_key: str | None = None,
        details: dict[str, Any] | None = None,
    ):
        self.code = code
        self.message_key = message_key or code
        self.details = details or {}

        super().__init__(self.code)

    def to_dict(self) -> dict:
        return {
            "error": {
                "code": self.code,
                "message_key": self.message_key,
                "details": self.details,
            }
        }


class ExtractionValidationError(ExtractionError):
    pass


class PageMergeError(ExtractionError):
    pass
