
import os
import json
import fitz

from dotenv import load_dotenv
from google import genai
from google.genai import types

from extraction.prompt import EXTRACTION_SYSTEM_PROMPT
from extraction.errors import ExtractionError


load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


class GeminiExtractionClient:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ExtractionError("GEMINI_API_KEY_MISSING")

        self.client = genai.Client(api_key=api_key)

    def extract(self, file_bytes: bytes, mime_type: str) -> dict:
        try:
            response = self.client.models.generate_content(
                model=MODEL_NAME,
                contents=[
                    types.Part.from_bytes(
                        data=file_bytes,
                        mime_type=mime_type,
                    ),
                    EXTRACTION_SYSTEM_PROMPT,
                ],
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json",
                ),
            )

            if not response.text:
                raise ExtractionError("EXTRACTION_FAILED")

            return json.loads(response.text)

        except ExtractionError:
            raise
        except Exception as exc:
            raise ExtractionError(
                "EXTRACTION_FAILED",
                details={"reason": type(exc).__name__},
            ) from exc
