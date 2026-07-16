from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "rex-voice-assistant"
    APP_ENV: str = "development"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"

    # ── Database ─────────────────────────────────────────────────────────────
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_DATABASE: str = "rex_voice"
    MYSQL_USER: str = "rex_user"
    MYSQL_PASSWORD: str = "change-me"

    # ── Redis ────────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/7"

    # ── Qdrant ───────────────────────────────────────────────────────────────
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""
    QDRANT_SPEAKER_COLLECTION: str = "rex_speaker_embeddings"

    # ── MinIO ────────────────────────────────────────────────────────────────
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "rex-voice"
    MINIO_SECURE: bool = False

    # ── Kafka ────────────────────────────────────────────────────────────────
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_CLIENT_ID: str = "rex-voice-assistant"
    KAFKA_CONSUMER_GROUP: str = "rex-voice-assistant-v1"

    # ── Auth ─────────────────────────────────────────────────────────────────
    USER_JWT_SECRET_KEY: str = "change-me"
    USER_JWT_ALGORITHM: str = "HS256"
    USER_JWT_ISSUER: str = "rex-auth-service"
    USER_JWT_AUDIENCE: str = "rex-platform"

    # ── Internal ─────────────────────────────────────────────────────────────
    INTERNAL_SERVICE_TOKEN: str = "change-me"

    # ── Downstream Services ──────────────────────────────────────────────────
    ROBOT_SERVICE_URL: str = "http://rex-robot-service:8000"
    TELEMETRY_SERVICE_URL: str = "http://rex-telemetry-service:8000"
    VISION_SERVICE_URL: str = "http://rex-vision-ai:8000"
    FUSION_SERVICE_URL: str = "http://rex-sensor-fusion:8000"
    NAVIGATION_SERVICE_URL: str = "http://rex-navigation-engine:8000"
    AGENT_SERVICE_URL: str = "http://rex-agent-runtime:8000"
    MEMORY_SERVICE_URL: str = "http://rex-memory-engine:8000"

    OWNERSHIP_CACHE_TTL_SECONDS: int = 60

    # ── Device / Compute ─────────────────────────────────────────────────────
    DEVICE: str = "cuda"
    CUDA_VISIBLE_DEVICES: str = "0"

    # ── Speech-to-Text ───────────────────────────────────────────────────────
    WHISPER_MODEL_SIZE: str = "small"
    WHISPER_COMPUTE_TYPE: str = "float16"
    DEFAULT_LANGUAGE: str = "en"
    SUPPORTED_LANGUAGES: str = "en,si,ta"

    # ── Speaker Verification ─────────────────────────────────────────────────
    SPEAKER_MODEL_NAME: str = "speechbrain/spkrec-ecapa-voxceleb"
    SPEAKER_IDENTIFIED_THRESHOLD: float = 0.78
    SPEAKER_UNCERTAIN_THRESHOLD: float = 0.65
    MIN_SPEAKER_SAMPLE_SECONDS: float = 2.0
    MAX_AUDIO_DURATION_SECONDS: float = 15.0
    MIN_REGISTRATION_SAMPLES: int = 3

    # ── Anti-Spoofing ────────────────────────────────────────────────────────
    ANTI_SPOOF_ENABLED: bool = True
    ANTI_SPOOF_THRESHOLD: float = 0.70
    ALLOW_UNREGISTERED_EMERGENCY_STOP: bool = True

    # ── Voice Activity Detection ─────────────────────────────────────────────
    VAD_ENABLED: bool = True

    # ── Wake Word ────────────────────────────────────────────────────────────
    WAKE_WORD_ENABLED: bool = False
    WAKE_WORD: str = "hey rex"

    # ── Intent ───────────────────────────────────────────────────────────────
    INTENT_CONFIDENCE_THRESHOLD: float = 0.75
    CONFIRMATION_TIMEOUT_SECONDS: int = 20
    VOICE_SESSION_TIMEOUT_SECONDS: int = 600

    # ── TTS ──────────────────────────────────────────────────────────────────
    TTS_ENABLED: bool = True
    PIPER_MODEL_PATH: str = "models/piper/en_voice.onnx"
    TTS_AUDIO_RETENTION_HOURS: int = 24

    # ── Storage ──────────────────────────────────────────────────────────────
    MAX_UPLOAD_SIZE_MB: int = 10
    INTERACTION_HISTORY_ENABLED: bool = True
    RAW_AUDIO_RETENTION_ENABLED: bool = False

    # ── GHCR ─────────────────────────────────────────────────────────────────
    GHCR_IMAGE: str = "ghcr.io/OWNER/14-rex-voice-assistant"

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DATABASE}"
        )

    @property
    def supported_language_list(self) -> list[str]:
        return [lang.strip() for lang in self.SUPPORTED_LANGUAGES.split(",")]

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
