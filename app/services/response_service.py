"""Generate grounded text responses and TTS audio."""
from __future__ import annotations

import logging
from typing import Any

from app.ai.text_to_speech import TextToSpeech

logger = logging.getLogger(__name__)


class ResponseService:
    def __init__(self) -> None:
        self.tts = TextToSpeech()

    def generate_response(self, intent: str, result_data: dict[str, Any]) -> str:
        """Generate grounded text response based on intent and execution result."""
        
        if intent == "GET_BATTERY_STATUS":
            level = result_data.get("battery_level", 0)
            return f"The robot battery is at {level} percent."
            
        elif intent == "DESCRIBE_SCENE":
            desc = result_data.get("scene_description")
            if desc:
                return desc
            return "I cannot see anything clearly right now."
            
        elif intent == "NAVIGATE_TO_OBJECT":
            status = result_data.get("status")
            if status == "COMPLETED":
                return "I reached the target and stopped at a safe distance."
            elif status == "OBJECT_NOT_FOUND":
                return "I cannot currently find that object."
            else:
                return "I could not complete the navigation task."
                
        elif intent == "MOVE_ROBOT":
            status = result_data.get("status")
            if status == "COMPLETED":
                return "Moving."
            else:
                return "I cannot move right now."
                
        elif intent == "UNKNOWN_SPEAKER_ERROR":
            return "I cannot execute that command because your voice is not registered."
            
        elif intent == "UNCERTAIN_SPEAKER_ERROR":
            return "I could not verify your voice. Please repeat the command or use the mobile application."
            
        # Generic fallback
        return "I have processed your request."

    def generate_tts(self, text: str) -> bytes | None:
        """Generate TTS audio for the given text."""
        if not self.tts.is_ready():
            self.tts.load()
        try:
            return self.tts.synthesise(text)
        except Exception as exc:
            logger.error("TTS generation failed: %s", exc)
            return None

response_service = ResponseService()
