"""Speaker registration and verification logic."""
from __future__ import annotations

import logging
import uuid
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.ai.speaker_verifier import SpeakerVerifier
from app.models.speaker_profile import SpeakerProfile
from app.models.speaker_sample import SpeakerSample
from app.schemas.speaker import SpeakerStatus, SpeakerVerificationResult, VerificationStatus
from app.services.storage_service import storage_service
from app.services.vector_service import vector_service
from app.utils.embeddings import compute_consistency

logger = logging.getLogger(__name__)


class SpeakerService:
    def __init__(self) -> None:
        self.verifier = SpeakerVerifier()

    async def register_speaker(
        self,
        db: AsyncSession,
        user_id: str,
        robot_id: str,
        display_name: str,
        audio_samples: list[tuple[bytes, float]], # list of (audio_bytes, duration_seconds)
    ) -> SpeakerProfile | None:
        """Register a new speaker profile with multiple audio samples."""
        import numpy as np
        from app.audio.processor import AudioProcessor
        
        if not self.verifier.is_ready():
            self.verifier.load()
            
        processor = AudioProcessor()
        
        # Process audio and generate embeddings
        embeddings: list[np.ndarray] = []
        samples_meta: list[dict[str, Any]] = []
        
        for audio_bytes, duration in audio_samples:
            # We assume audio is already validated and normalized upstream, but we need numpy arrays
            try:
                audio_array, _ = processor.normalize(audio_bytes)
                emb = self.verifier.embed(audio_array)
                embeddings.append(emb)
                samples_meta.append({
                    "duration": duration,
                    "bytes": audio_bytes,
                })
            except Exception as e:
                logger.error("Failed to process audio sample: %s", e)
                return None
                
        # Check consistency
        consistency = compute_consistency(embeddings)
        if consistency < 0.6:  # Threshold for inconsistent samples
            logger.warning("Speaker registration failed: inconsistent audio samples (%.2f)", consistency)
            # In a real app we might raise an exception to give user feedback
            return None
            
        # Aggregate embedding
        agg_emb = self.verifier.aggregate_embeddings(embeddings)
        point_id = str(uuid.uuid4())
        
        # Create DB profile
        profile = SpeakerProfile(
            user_id=user_id,
            robot_id=robot_id,
            display_name=display_name,
            status=SpeakerStatus.ACTIVE.value,
            qdrant_point_id=point_id,
            sample_count=len(embeddings),
        )
        db.add(profile)
        await db.flush()
        
        # Add sample records (and optionally upload to MinIO)
        from app.config.settings import settings
        
        for i, meta in enumerate(samples_meta):
            object_key = None
            if settings.RAW_AUDIO_RETENTION_ENABLED:
                object_key = f"speakers/{profile.id}/sample_{i}.wav"
                storage_service.upload_audio(object_key, meta["bytes"])
                
            sample = SpeakerSample(
                speaker_profile_id=profile.id,
                storage_object_key=object_key,
                duration_seconds=meta["duration"],
                quality_score=1.0, # Simplified
            )
            db.add(sample)
            
        # Upsert to Qdrant
        success = await vector_service.upsert_speaker(
            point_id=point_id,
            embedding=agg_emb.tolist(),
            speaker_profile_id=profile.id,
            user_id=user_id,
            robot_id=robot_id,
            display_name=display_name,
            active=True,
        )
        
        if not success:
            logger.error("Failed to upsert speaker to Qdrant")
            await db.rollback()
            return None
            
        await db.commit()
        await db.refresh(profile)
        return profile

    async def verify_speaker(
        self,
        db: AsyncSession,
        robot_id: str,
        audio_array: Any, # numpy array
        threshold: float = 0.78,
        uncertain_threshold: float = 0.65,
    ) -> SpeakerVerificationResult:
        """Verify the speaker of an audio clip."""
        if not self.verifier.is_ready():
            self.verifier.load()
            
        try:
            embedding = self.verifier.embed(audio_array)
        except Exception as e:
            logger.error("Failed to generate embedding for verification: %s", e)
            return SpeakerVerificationResult(status=VerificationStatus.INSUFFICIENT_AUDIO)
            
        # Search Qdrant
        results = await vector_service.search_speakers(
            robot_id=robot_id,
            embedding=embedding.tolist(),
            limit=1,
            active_only=True,
        )
        
        if not results:
            return SpeakerVerificationResult(status=VerificationStatus.UNKNOWN)
            
        top_match = results[0]
        score = top_match["score"]
        payload = top_match["payload"]
        
        # We should ideally fetch the specific profile's threshold from DB, but we use the global one for now
        # In a full implementation, we'd query the DB for the profile.
        
        if score >= threshold:
            return SpeakerVerificationResult(
                speaker_profile_id=payload.get("speaker_profile_id"),
                user_id=payload.get("user_id"),
                display_name=payload.get("display_name"),
                similarity=score,
                status=VerificationStatus.IDENTIFIED,
            )
        elif score >= uncertain_threshold:
            return SpeakerVerificationResult(
                similarity=score,
                status=VerificationStatus.UNCERTAIN,
            )
        else:
            return SpeakerVerificationResult(
                similarity=score,
                status=VerificationStatus.UNKNOWN,
            )

speaker_service = SpeakerService()
