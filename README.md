# 14-rex-voice-assistant

REX Voice Assistant Microservice for the REX Smart Home Robot Platform.

Provides secure voice interaction, speaker verification, speech recognition, intent extraction, and text-to-speech capabilities.

## Tech Stack
- Python 3.12
- FastAPI
- SQLAlchemy 2 (async) / MySQL
- Redis (Session state, caching, rate limiting)
- Qdrant (Speaker embeddings)
- MinIO (Audio storage)
- Kafka (Event streams)
- ML: faster-whisper, SpeechBrain, Piper TTS

## Development

```bash
# Setup
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

# Run
uvicorn app.main:app --reload

# Tests
pytest
```
