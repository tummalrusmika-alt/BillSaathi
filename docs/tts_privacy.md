
# BillSaathi – TTS Privacy and Security

## 1. Request Privacy
TTS request text is processed only for speech generation.

## 2. Logging
Request text, patient names and hospital bill details must never be logged.

## 3. Audio Storage
Live generated audio is not stored on the server.

## 4. Caching
Live TTS requests and generated audio are not cached.

## 5. API Security
TTS API keys are stored in environment variables.
API keys must never be committed to GitHub.

## 6. Demo Mode
Synthetic sample audio is used for offline demonstrations.

## 7. Language Support
Voice is enabled only for languages that have passed testing.

## 8. Error Handling
TTS failures use the shared BillSaathi error envelope.
