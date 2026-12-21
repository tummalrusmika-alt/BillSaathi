
import pytest

from tts.synthesize import (
    synthesize,
    TTSUnsupportedLanguage,
    TTSTextTooLong,
)


def test_fake_provider_returns_audio(monkeypatch):
    monkeypatch.setenv("TTS_PROVIDER", "fake")

    audio, mime_type = synthesize(
        "This is a synthetic demo.",
        "en"
    )

    assert isinstance(audio, bytes)
    assert len(audio) > 0
    assert mime_type == "audio/wav"


def test_unsupported_language():
    with pytest.raises(TTSUnsupportedLanguage):
        synthesize("Hello", "fr")


def test_text_too_long():
    with pytest.raises(TTSTextTooLong):
        synthesize("A" * 2001, "en")
