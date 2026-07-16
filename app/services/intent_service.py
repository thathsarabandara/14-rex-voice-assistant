"""Intent and entity extraction orchestration."""
from __future__ import annotations

import logging

from app.ai.entity_extractor import EntityExtractor
from app.ai.intent_parser import IntentParser
from app.schemas.intent import IntentResult

logger = logging.getLogger(__name__)


class IntentService:
    def __init__(self) -> None:
        self.parser = IntentParser()
        self.extractor = EntityExtractor()

    def extract_intent_and_entities(self, text: str) -> IntentResult:
        """Parse intent and extract entities from text."""
        result = self.parser.parse(text)
        
        # If it's an emergency stop, we might override things, but parser handles it.
        if result.intent.value == "UNKNOWN" and self.parser.is_emergency_stop(text):
             # Handled as STOP_ROBOT generally, but parser should catch it.
             pass
             
        entities = self.extractor.extract(text)
        result.entities = entities
        
        return result
        
    def is_emergency_stop(self, text: str) -> bool:
        return self.parser.is_emergency_stop(text)

intent_service = IntentService()
