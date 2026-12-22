
from fastapi import FastAPI
from fastapi.testclient import TestClient

from tts.router import router

app = FastAPI()
app.include_router(router)

client = TestClient(app)


def test_tts_returns_audio(monkeypatch):
    monkeypatch.setenv("TTS_PROVIDER", "fake")

    response = client.post(
        "/tts",
        json={
            "text": "This is a synthetic demo.",
            "lang": "en"
        }
    )

    assert response.status_code == 200
    assert response.headers["content-type"] == "audio/wav"
    assert len(response.content) > 0


def test_tts_unsupported_language():
    response = client.post(
        "/tts",
        json={
            "text": "Hello",
            "lang": "fr"
        }
    )

    assert response.status_code == 501
    assert response.json()["detail"]["error"]["code"] == (
        "TTS_UNSUPPORTED_LANGUAGE"
    )


def test_tts_text_too_long():
    response = client.post(
        "/tts",
        json={
            "text": "A" * 2001,
            "lang": "en"
        }
    )

    assert response.status_code == 413
    assert response.json()["detail"]["error"]["code"] == (
        "TTS_TEXT_TOO_LONG"
    )


def test_tts_empty_text():
    response = client.post(
        "/tts",
        json={
            "text": "",
            "lang": "en"
        }
    )

    assert response.status_code == 422
