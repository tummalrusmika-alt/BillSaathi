
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

OCR_API_URL = "https://api.ocr.space/parse/image"


def extract_text_with_ocr(file_path: Path) -> str:

    api_key = os.getenv("OCR_SPACE_API_KEY")

    if not api_key:
        raise ValueError("OCR API key is missing")

    if not file_path.exists():
        raise FileNotFoundError("Bill file not found")

    if file_path.suffix.lower() not in [".pdf", ".jpg", ".jpeg", ".png"]:
        raise ValueError("Unsupported file format")

    if file_path.stat().st_size > 1_000_000:
        raise ValueError("File exceeds the 1 MB free-plan limit")

    content_type = {
        ".pdf": "application/pdf",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png"
    }[file_path.suffix.lower()]

    try:
        with file_path.open("rb") as bill_file:
            response = requests.post(
                OCR_API_URL,
                headers={"apikey": api_key},
                files={
                    "file": (
                        file_path.name,
                        bill_file,
                        content_type
                    )
                },
                data={
                    "language": "eng",
                    "OCREngine": "2",
                    "isOverlayRequired": "false"
                },
                timeout=60
            )

        result = response.json()

        if response.status_code != 200:
            raise RuntimeError(
                f"OCR.space HTTP {response.status_code}: "
                f"{result.get('ErrorMessage', 'No error details returned')}"
            )

    except requests.RequestException as error:
        raise RuntimeError(
            f"OCR request failed: {error}"
        ) from error

    if result.get("IsErroredOnProcessing"):
        raise RuntimeError(
            f"OCR processing failed: {result.get('ErrorMessage')}"
        )

    parsed_results = result.get("ParsedResults", [])

    if not parsed_results:
        raise RuntimeError("No OCR results returned")

    extracted_text = "\n".join(
        page.get("ParsedText", "")
        for page in parsed_results
    ).strip()

    if not extracted_text:
        raise RuntimeError("No readable text found")

    return extracted_text
