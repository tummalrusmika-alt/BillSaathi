BillSaathi - TTS Privacy and Security
1. Request Privacy

TTS request text is processed only for speech generation. The explanation text sent to the TTS provider may contain hospital bill item names and amounts, but never the patient's name.

2. Logging

Request text, patient names and hospital bill details must never be logged.

3. Audio Storage

Live generated audio is not stored on the server. Only pre-generated audio for the synthetic sample bill is stored.

4. Caching

Live TTS requests and generated audio are not cached on the server.

5. API Security

TTS API keys are stored in environment variables and the hosting platform's secrets. API keys must never be committed to GitHub.

6. Demo Mode

Synthetic sample audio is used for offline demonstrations. No real patient bills or personal information are used in demos or tests.

7. Language Support

Voice is enabled only for languages that have passed testing.

8. Error Handling

TTS failures use the shared BillSaathi error envelope.

9. Provider Privacy

The TTS provider processes the explanation text to generate speech. The provider's data retention and usage terms must be checked and documented before production deployment.