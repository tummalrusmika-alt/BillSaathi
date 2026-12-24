import json
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

from extraction.errors import ExtractionError
from extraction.prompt import EXTRACTION_SYSTEM_PROMPT

load_dotenv()

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


class GeminiExtractionClient:

    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ExtractionError(
                "EXTRACTION_FAILED", details={"reason": "GEMINI_API_KEY_MISSING"}
            )

        self.client = genai.Client(api_key=api_key)

    def extract(self, file_bytes: bytes, mime_type: str) -> dict:
        try:
            for attempt in range(3):
                try:
                    response = self.client.models.generate_content(
                        model=MODEL_NAME,
                        contents=[
                            types.Part.from_bytes(data=file_bytes, mime_type=mime_type),
                            EXTRACTION_SYSTEM_PROMPT,
                        ],
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                        ),
                    )
                    break
                except errors.ServerError:
                    if attempt == 2:
                        raise
                    time.sleep(2 ** (attempt + 1))

            return json.loads(response.text)

        except Exception as exc:
            raise ExtractionError(
                "EXTRACTION_FAILED", details={"reason": type(exc).__name__}
            ) from exc