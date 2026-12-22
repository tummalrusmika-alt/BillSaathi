
import os
import json
from pathlib import Path

CONFIG_PATH = Path(__file__).parent / "config.json"

MAX_TEXT_LENGTH = 2000


class TTSUnsupportedLanguage(Exception):
    pass


class TTSTextTooLong(Exception):
    pass


class TTSProviderFailure(Exception):
    pass


def synthesize(text: str, lang: str) -> tuple[bytes, str]:
    """
    Convert text into speech.

    Returns:
        audio_bytes: Generated audio
        mime_type: Audio MIME type
    """

    # Validate input
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Text cannot be empty")

    # Check text length
    if len(text) > MAX_TEXT_LENGTH:
        raise TTSTextTooLong()

    # Load language configuration
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as file:
            config = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        raise TTSProviderFailure(
            "Could not load TTS configuration."
        ) from exc

    # Check language availability
    language = config.get(lang)

    if not language or not language.get("voice", False):
        raise TTSUnsupportedLanguage()

    # Select provider
    provider = os.getenv("TTS_PROVIDER", "fake")

    # Fake provider for offline testing
    if provider == "fake":

        sample_path = (
            Path(__file__).parent
            / "samples"
            / f"sample_{lang}.wav"
        )

        if not sample_path.is_file():
            raise TTSProviderFailure(
                "Fake audio sample is unavailable."
            )

        try:
            audio_bytes = sample_path.read_bytes()

        except OSError as exc:
            raise TTSProviderFailure(
                "Could not read fake audio sample."
            ) from exc

        if not audio_bytes:
            raise TTSProviderFailure(
                "Fake audio sample is empty."
            )

        return audio_bytes, "audio/wav"

    # Real provider is not connected yet
    if provider != "real":
        raise TTSProviderFailure(
            "Unknown TTS provider."
        )

    raise TTSProviderFailure(
        "Real TTS provider integration is not configured yet."
    )
