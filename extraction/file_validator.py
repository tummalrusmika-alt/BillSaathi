
from pathlib import Path

import pymupdf


MAX_FILE_MB = 10
MAX_PAGES = 10


class FileValidationError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


def detect_file_type(data: bytes) -> str:
    if data.startswith(b"%PDF-"):
        return "application/pdf"

    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"

    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"

    raise FileValidationError("UNSUPPORTED_FILE_TYPE")


def validate_file(data: bytes) -> dict:
    if not data:
        raise FileValidationError("UNSUPPORTED_FILE_TYPE")

    if len(data) > MAX_FILE_MB * 1024 * 1024:
        raise FileValidationError("FILE_TOO_LARGE")

    mime_type = detect_file_type(data)

    result = {
        "mime_type": mime_type,
        "size_bytes": len(data),
        "pages": 1,
    }

    if mime_type == "application/pdf":
        try:
            document = pymupdf.open(
                stream=data,
                filetype="pdf",
            )

            if document.needs_pass:
                document.close()
                raise FileValidationError(
                    "PDF_PASSWORD_PROTECTED"
                )

            page_count = document.page_count
            document.close()

        except FileValidationError:
            raise
        except Exception as exc:
            raise FileValidationError("PDF_CORRUPTED") from exc

        if page_count == 0:
            raise FileValidationError("PDF_CORRUPTED")

        if page_count > MAX_PAGES:
            raise FileValidationError("TOO_MANY_PAGES")

        result["pages"] = page_count

    return result


def validate_file_path(file_path: str) -> dict:
    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    return validate_file(path.read_bytes())
