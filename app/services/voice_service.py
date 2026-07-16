"""Core voice command orchestration."""
from __future__ import annotations

import logging
import time
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.audio.anti_spoof import AntiSpoofChecker, SpoofRisk
from app.audio.fingerprint import AudioFingerprinter
from app.audio.processor import AudioProcessor
from app.audio.quality import AudioQualityChecker
from app.audio.vad import VoiceActivityDetector
from app.config.kafka import (
    TOPIC_COMMAND_REQUESTED,
    TOPIC_GOAL_CREATED,
    TOPIC_INTENT_DETECTED,
    TOPIC_SPEAKER_IDENTIFIED,
    TOPIC_SPEAKER_REJECTED,
    TOPIC_TRANSCRIPTION_COMPLETED,
)
from app.config.redis import get_redis_client
from app.config.settings import settings
from app.models.voice_interaction import VoiceInteraction
from app.schemas.intent import CommandClassification
from app.schemas.speaker import VerificationStatus
from app.services.confirmation_service import confirmation_service
from app.services.goal_service import goal_service
from app.services.intent_service import intent_service
from app.services.kafka_service import kafka_service
from app.services.response_service import response_service
from app.services.session_service import session_service
from app.services.speaker_service import speaker_service
from app.services.transcription_service import transcription_service

logger = logging.getLogger(__name__)


class VoiceService:
    def __init__(self) -> None:
        self.audio_processor = AudioProcessor(settings.MAX_AUDIO_DURATION_SECONDS)
        self.vad = VoiceActivityDetector()
        self.quality_checker = AudioQualityChecker()
        self.anti_spoof = AntiSpoofChecker(settings.ANTI_SPOOF_THRESHOLD)
        self.fingerprinter = AudioFingerprinter()

    async def process_audio(
        self,
        db: AsyncSession,
        robot_id: str,
        user_id: str | None,
        audio_bytes: bytes,
        source: str,
        session_id: str | None = None,
        language: str | None = None,
    ) -> VoiceInteraction:
        """Process incoming audio to determine intent and execute action."""
        start_time = time.monotonic()
        redis = get_redis_client()
        
        # Create interaction record
        interaction = VoiceInteraction(
            robot_id=robot_id,
            user_id=user_id,
            source=source,
            language=language or settings.DEFAULT_LANGUAGE,
            session_id=session_id,
        )
        db.add(interaction)
        await db.commit()
        await db.refresh(interaction)

        # 1. Validation & Normalization
        val = self.audio_processor.validate(audio_bytes)
        if not val.valid:
            await self._fail_interaction(db, interaction, "REJECTED", val.reason or "Invalid audio")
            return interaction

        try:
            audio_array, sr = self.audio_processor.normalize(audio_bytes)
        except Exception as exc:
            await self._fail_interaction(db, interaction, "FAILED", f"Normalization error: {exc}")
            return interaction

        # 2. VAD
        if settings.VAD_ENABLED:
            if not self.vad.detect_speech(audio_array, sr):
                await self._fail_interaction(db, interaction, "REJECTED", "No speech detected")
                return interaction
            audio_array = self.vad.extract_speech_segments(audio_array, sr)

        # 3. Quality & Anti-spoofing
        quality = self.quality_checker.check(audio_array, sr)
        if not quality.acceptable:
            await self._fail_interaction(db, interaction, "REJECTED", quality.rejection_reason or "Low quality audio")
            return interaction

        if settings.ANTI_SPOOF_ENABLED:
            fingerprint = self.fingerprinter.compute(audio_array)
            is_dup = await self.fingerprinter.is_duplicate(fingerprint, redis)
            spoof_res = self.anti_spoof.assess(audio_array, is_dup)
            if spoof_res.is_high_risk:
                await self._fail_interaction(db, interaction, "REJECTED", spoof_res.reason or "Spoof suspected")
                return interaction
            await self.fingerprinter.record(fingerprint, redis)

        # 4. Speaker Verification
        if settings.SPEAKER_VERIFICATION_ENABLED:
            interaction.status = "VERIFYING_SPEAKER"
            await db.commit()
            
            speaker_res = await speaker_service.verify_speaker(
                db, 
                robot_id, 
                audio_array,
                settings.SPEAKER_IDENTIFIED_THRESHOLD,
                settings.SPEAKER_UNCERTAIN_THRESHOLD,
            )
            
            interaction.speaker_status = speaker_res.status.value
            interaction.speaker_similarity = speaker_res.similarity
            if speaker_res.speaker_profile_id:
                interaction.speaker_profile_id = speaker_res.speaker_profile_id
                
            await db.commit()
            
            # Emit Kafka event
            if speaker_res.status == VerificationStatus.IDENTIFIED:
                await kafka_service.publish(TOPIC_SPEAKER_IDENTIFIED, {
                    "interaction_id": interaction.id,
                    "robot_id": robot_id,
                    "speaker_profile_id": speaker_res.speaker_profile_id,
                })
            else:
                await kafka_service.publish(TOPIC_SPEAKER_REJECTED, {
                    "interaction_id": interaction.id,
                    "robot_id": robot_id,
                    "reason": speaker_res.status.value,
                })
        else:
            interaction.speaker_status = VerificationStatus.IDENTIFIED.value

        # 5. Transcription
        interaction.status = "TRANSCRIBING"
        await db.commit()
        
        trans_res = transcription_service.transcribe(audio_array, interaction.language)
        interaction.transcription = trans_res.text
        interaction.language = trans_res.language
        await db.commit()
        
        await kafka_service.publish(TOPIC_TRANSCRIPTION_COMPLETED, {
            "interaction_id": interaction.id,
            "robot_id": robot_id,
            "text": trans_res.text,
        })

        # 6. Intent Extraction
        intent_res = intent_service.extract_intent_and_entities(trans_res.text)
        interaction.intent = intent_res.intent.value
        interaction.intent_confidence = intent_res.confidence
        interaction.entities = intent_res.entities
        interaction.classification = intent_res.classification.value
        await db.commit()

        await kafka_service.publish(TOPIC_INTENT_DETECTED, {
            "interaction_id": interaction.id,
            "robot_id": robot_id,
            "intent": intent_res.intent.value,
        })

        # 7. Authorization Check (Unknown Speaker Behavior)
        is_identified = interaction.speaker_status == VerificationStatus.IDENTIFIED.value
        is_e_stop = intent_service.is_emergency_stop(trans_res.text)
        
        if not is_identified:
            if is_e_stop and settings.ALLOW_UNREGISTERED_EMERGENCY_STOP:
                pass # allowed
            else:
                error_intent = "UNKNOWN_SPEAKER_ERROR" if interaction.speaker_status == VerificationStatus.UNKNOWN.value else "UNCERTAIN_SPEAKER_ERROR"
                response_text = response_service.generate_response(error_intent, {})
                await self._complete_interaction(db, interaction, response_text, start_time)
                return interaction

        # Session Context
        session_id = await session_service.get_or_create_session(interaction.session_id, robot_id, user_id)
        interaction.session_id = session_id
        await session_service.update_session(session_id, {
            "last_intent": intent_res.intent.value,
            "last_entities": intent_res.entities,
        })

        # 8. Confirmation Flow
        if intent_res.requires_confirmation and settings.VOICE_CONFIRMATIONS_ENABLED:
            # check if they are currently confirming
            if intent_res.intent.value in ("CONFIRM_ACTION", "CANCEL_ACTION"):
                 # Handle resolution of pending confirmation - skipped for brevity in plan, 
                 # but would look up in Redis and proceed.
                 pass
            else:
                conf_id = await confirmation_service.request_confirmation(
                    robot_id, user_id or "unknown", intent_res.intent.value, intent_res.entities
                )
                interaction.status = "AWAITING_CONFIRMATION"
                interaction.response_text = "Please confirm that you want to do this."
                await db.commit()
                return interaction

        # 9. Execution routing based on classification
        result_data = {}
        
        if intent_res.classification == CommandClassification.SIMPLE_COMMAND:
            # Mock Robot Service call
            await kafka_service.publish(TOPIC_COMMAND_REQUESTED, {
                "robot_id": robot_id,
                "command": intent_res.intent.value,
            })
            result_data = {"status": "COMPLETED"}
            
        elif intent_res.classification == CommandClassification.MULTI_SERVICE_GOAL:
            speaker_ctx = {
                "speaker_profile_id": interaction.speaker_profile_id,
                "status": interaction.speaker_status,
                "similarity": interaction.speaker_similarity,
            }
            # For NAVIGATE_TO_OBJECT, it's a GoalType
            goal_type_str = intent_res.intent.value
            try:
                from app.schemas.goal import GoalType
                goal_type = GoalType(goal_type_str)
                goal = goal_service.create_navigation_goal(
                    user_id or "unknown", robot_id, goal_type, intent_res.entities, speaker_ctx
                )
                interaction.goal_reference = goal.goal_id
                
                await kafka_service.publish(TOPIC_GOAL_CREATED, {
                    "goal_id": goal.goal_id,
                    "robot_id": robot_id,
                    "goal_type": goal.goal_type.value,
                })
                result_data = {"status": "COMPLETED"} # In reality, we'd wait for completion or return pending
            except Exception as e:
                logger.error("Failed to map intent to goal: %s", e)
                result_data = {"status": "FAILED"}

        elif intent_res.classification == CommandClassification.INFORMATION_QUERY:
            if intent_res.intent.value == "GET_BATTERY_STATUS":
                result_data = {"battery_level": 78} # Mock telemetry call
            elif intent_res.intent.value == "DESCRIBE_SCENE":
                result_data = {"scene_description": "I can see Thathsara standing near a chair."} # Mock vision call
                
        # 10. Generate Response
        response_text = response_service.generate_response(intent_res.intent.value, result_data)
        
        await self._complete_interaction(db, interaction, response_text, start_time)
        return interaction

    async def _fail_interaction(self, db: AsyncSession, interaction: VoiceInteraction, status: str, reason: str) -> None:
        interaction.status = status
        interaction.response_text = f"Error: {reason}"
        await db.commit()
        await db.refresh(interaction)
        
    async def _complete_interaction(self, db: AsyncSession, interaction: VoiceInteraction, response_text: str, start_time: float) -> None:
        import time
        from app.utils.dates import utcnow
        
        interaction.status = "COMPLETED"
        interaction.response_text = response_text
        interaction.completed_at = utcnow()
        interaction.processing_time_ms = int((time.monotonic() - start_time) * 1000)
        await db.commit()
        await db.refresh(interaction)
        
        # Trigger TTS generation in background worker ideally, or inline
        if settings.TTS_ENABLED:
            audio_bytes = response_service.generate_tts(response_text)
            # Store audio_bytes in MinIO and record in VoiceResponse (omitted for brevity)

voice_service = VoiceService()
