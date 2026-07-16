from __future__ import annotations

from pydantic import BaseModel, Field


class VoiceConfigRead(BaseModel):
    id: str
    robot_id: str
    wake_word_enabled: bool
    speaker_verification_enabled: bool
    allow_unregistered_emergency_stop: bool
    speech_to_text_enabled: bool
    intent_recognition_enabled: bool
    text_to_speech_enabled: bool
    voice_confirmations_enabled: bool
    vision_context_enabled: bool
    agent_runtime_enabled: bool
    interaction_history_enabled: bool
    language: str
    voice_name: str
    speaking_rate: float
    speaker_identified_threshold: float
    speaker_uncertain_threshold: float

    model_config = {"from_attributes": True}


class VoiceConfigUpdate(BaseModel):
    wake_word_enabled: bool | None = None
    speaker_verification_enabled: bool | None = None
    allow_unregistered_emergency_stop: bool | None = None
    speech_to_text_enabled: bool | None = None
    intent_recognition_enabled: bool | None = None
    text_to_speech_enabled: bool | None = None
    voice_confirmations_enabled: bool | None = None
    vision_context_enabled: bool | None = None
    agent_runtime_enabled: bool | None = None
    interaction_history_enabled: bool | None = None
    language: str | None = Field(None, max_length=10)
    voice_name: str | None = Field(None, max_length=100)
    speaking_rate: float | None = Field(None, ge=0.5, le=2.0)
    speaker_identified_threshold: float | None = Field(None, ge=0.0, le=1.0)
    speaker_uncertain_threshold: float | None = Field(None, ge=0.0, le=1.0)
