import asyncio
from contextlib import asynccontextmanager
import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from prometheus_client import make_asgi_app

from app.config.database import engine
from app.config.logging import setup_logging
from app.config.qdrant import ensure_collections
from app.config.settings import settings
from app.config.storage import ensure_bucket
from app.middleware.auth import AuthMiddleware
from app.middleware.error_handler import ErrorHandlerMiddleware
from app.middleware.internal_auth import InternalAuthMiddleware
from app.middleware.rate_limit import RateLimitMiddleware
from app.middleware.request_id import RequestIdMiddleware
from app.ai.model_manager import model_manager
from app.services.kafka_service import kafka_service
from app.workers.cleanup_worker import start_cleanup_worker, stop_cleanup_worker

from app.routes import (
    configuration,
    health,
    interactions,
    internal,
    models,
    speakers,
    voice,
    websockets,
)

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info(f"Starting {settings.APP_NAME} in {settings.APP_ENV} mode")

    # Start Kafka
    await kafka_service.start()

    # Init Storage
    try:
        ensure_bucket()
    except Exception as exc:
        logger.warning(f"MinIO bucket init failed (non-fatal): {exc}")

    # Init Vector DB
    try:
        await ensure_collections()
    except Exception as exc:
        logger.warning(f"Qdrant collection init failed (non-fatal): {exc}")

    # Load AI models based on feature flags
    try:
        model_manager.register("speaker-verifier", __import__("app.ai.speaker_verifier", fromlist=["SpeakerVerifier"]).SpeakerVerifier())
        model_manager.register("speech-to-text", __import__("app.ai.speech_to_text", fromlist=["SpeechToText"]).SpeechToText())
        model_manager.register("text-to-speech", __import__("app.ai.text_to_speech", fromlist=["TextToSpeech"]).TextToSpeech())
        
        # In a real startup sequence we'd conditionally load them
        model_manager.load_all_enabled()
    except Exception as exc:
        logger.warning(f"Model loading error (non-fatal): {exc}")

    # Start background workers
    await start_cleanup_worker()

    yield

    logger.info("Shutting down rex-voice-assistant...")
    await stop_cleanup_worker()
    await kafka_service.stop()
    await engine.dispose()


app = FastAPI(
    title="REX Voice Assistant Service",
    description="Speaker-aware voice interaction for the REX Smart Home Robot Platform",
    version="1.0.0",
    lifespan=lifespan,
)

# Middleware (Order matters: outermost first)
app.add_middleware(RequestIdMiddleware)
app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(InternalAuthMiddleware)
app.add_middleware(AuthMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Metrics
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)

# Routes
PREFIX = "/api/v1/robots/{robot_id}/voice"
app.include_router(voice.router, prefix=PREFIX)
app.include_router(speakers.router, prefix=f"{PREFIX}/speakers")
app.include_router(configuration.router, prefix=f"{PREFIX}/config")
app.include_router(models.router, prefix=f"{PREFIX}/models")
app.include_router(interactions.router, prefix=f"{PREFIX}/interactions")

# WebSockets
app.include_router(websockets.router, prefix="/api/v1/ws/robots/{robot_id}/voice")

# Internal Service Routes
app.include_router(internal.router, prefix="/internal/v1/robots/{robot_id}/voice")

# Health Probes
app.include_router(health.router)
