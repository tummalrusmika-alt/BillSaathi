
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, Field

from tts.synthesize import (
    synthesize,
    TTSUnsupportedLanguage,
    TTSTextTooLong,
    TTSProviderFailure,
)

router = APIRouter(tags=["Text to Speech"])


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1)
    lang: str = Field(..., min_length=2)


@router.post("/tts")
def generate_speech(request: TTSRequest):

    try:
        audio_bytes, mime_type = synthesize(
            request.text,
            request.lang
        )

        return Response(
            content=audio_bytes,
            media_type=mime_type,
            headers={
                "Content-Disposition": "inline; filename=speech.wav"
            }
        )

    except TTSUnsupportedLanguage:
        raise HTTPException(
            status_code=501,
            detail={
                "error": {
                    "code": "TTS_UNSUPPORTED_LANGUAGE",
                    "message_key": "errors.tts_unsupported_language",
                    "details": {}
                }
            }
        )

    except TTSTextTooLong:
        raise HTTPException(
            status_code=413,
            detail={
                "error": {
                    "code": "TTS_TEXT_TOO_LONG",
                    "message_key": "errors.tts_text_too_long",
                    "details": {}
                }
            }
        )

    except TTSProviderFailure:
        raise HTTPException(
            status_code=502,
            detail={
                "error": {
                    "code": "TTS_PROVIDER_FAILURE",
                    "message_key": "errors.tts_provider_failure",
                    "details": {}
                }
            }
        )
