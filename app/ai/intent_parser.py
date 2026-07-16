"""Rule-based intent parser using regex and keyword matching."""
from __future__ import annotations

import re

from app.schemas.intent import CommandClassification, IntentCategory, IntentResult

# ── Intent pattern registry ───────────────────────────────────────────────────

_PATTERNS: list[tuple[IntentCategory, CommandClassification, list[re.Pattern[str]]]] = [
    # Robot commands
    (IntentCategory.STOP_ROBOT, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(stop|halt|freeze|emergency stop|e-stop)\b", re.I),
    ]),
    (IntentCategory.MOVE_ROBOT, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(move|go|drive|roll|travel)\s+(forward|backward|back|left|right)\b", re.I),
    ]),
    (IntentCategory.TURN_ROBOT, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(turn|rotate|spin)\s+(left|right|around|180|90)\b", re.I),
    ]),
    (IntentCategory.SET_BASE_SPEED, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(set|change|adjust)\s+(speed|velocity)\b", re.I),
    ]),

    # Arm commands
    (IntentCategory.MOVE_ARM_JOINT, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(move|rotate|set)\s+(the\s+)?(shoulder|elbow|wrist|joint)\b", re.I),
    ]),
    (IntentCategory.MOVE_ARM_POSE, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(move|set)\s+(arm|arm)\s+to\s+(home|rest|carry|reach)\b", re.I),
    ]),
    (IntentCategory.OPEN_GRIPPER, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\bopen\s+(the\s+)?(gripper|hand|claw)\b", re.I),
    ]),
    (IntentCategory.CLOSE_GRIPPER, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(close|grip|grab)\s+(the\s+)?(gripper|hand|claw)\b", re.I),
    ]),
    (IntentCategory.STOP_ARM, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\bstop\s+(the\s+)?arm\b", re.I),
    ]),
    (IntentCategory.MOVE_CAMERA, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(move|tilt|pan|rotate)\s+(the\s+)?(camera|cam)\b", re.I),
        re.compile(r"\blook\s+(up|down|left|right)\b", re.I),
    ]),
    (IntentCategory.CHANGE_ROBOT_MODE, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(switch|change|set)\s+(to\s+)?(mode|autonomous|manual|patrol)\b", re.I),
    ]),

    # Status queries
    (IntentCategory.GET_BATTERY_STATUS, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(battery|charge|power)\s*(level|status|percent|%)\b", re.I),
        re.compile(r"\bhow\s+(much\s+)?(battery|charge)\b", re.I),
    ]),
    (IntentCategory.GET_ROBOT_HEALTH, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(health|status|condition|diagnostics)\b", re.I),
        re.compile(r"\bare\s+you\s+okay\b", re.I),
    ]),
    (IntentCategory.GET_NETWORK_STATUS, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(network|wifi|wi-fi|internet|connection|signal)\b", re.I),
    ]),
    (IntentCategory.GET_SENSOR_STATUS, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(sensor|sensors|lidar|ultrasonic|sonar)\s*(status|working|ok)\b", re.I),
    ]),
    (IntentCategory.GET_CURRENT_MODE, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\bwhat\s+(mode|state)\s+(are\s+you|is\s+the\s+robot)\b", re.I),
    ]),

    # Vision queries
    (IntentCategory.DESCRIBE_SCENE, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(what|describe)\s+(can you see|do you see|is in front|is around)\b", re.I),
        re.compile(r"\bdescribe\s+(the\s+)?(scene|surroundings|environment|room)\b", re.I),
    ]),
    (IntentCategory.LIST_VISIBLE_OBJECTS, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(list|show|what)\s+(visible|objects|things|items)\b", re.I),
    ]),
    (IntentCategory.IDENTIFY_VISIBLE_PEOPLE, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(who|which person|identify)\s+(is|are)\s+(there|visible|around)\b", re.I),
        re.compile(r"\bwho\s+do\s+you\s+see\b", re.I),
    ]),
    (IntentCategory.FIND_OBJECT, CommandClassification.INFORMATION_QUERY, [
        re.compile(r"\b(find|locate|spot|where is|look for)\s+(the\s+)?\w+\b", re.I),
    ]),

    # Navigation goals — must come before MOVE_ROBOT
    (IntentCategory.NAVIGATE_TO_OBJECT, CommandClassification.MULTI_SERVICE_GOAL, [
        re.compile(r"\b(go|move|navigate|head)\s+(near|to|toward|towards|close to)\s+(the\s+)?\w+\b", re.I),
        re.compile(r"\bapproach\s+(the\s+)?\w+\b", re.I),
    ]),
    (IntentCategory.NAVIGATE_TO_PERSON, CommandClassification.MULTI_SERVICE_GOAL, [
        re.compile(r"\b(go|move|navigate)\s+(to|toward)\s+[A-Z][a-z]+\b"),
    ]),
    (IntentCategory.SEARCH_FOR_OBJECT, CommandClassification.MULTI_SERVICE_GOAL, [
        re.compile(r"\bsearch\s+(for|the)\s+(the\s+)?\w+\b", re.I),
        re.compile(r"\bfind\s+(the\s+)?\w+\s+(for me|please)\b", re.I),
    ]),
    (IntentCategory.FOLLOW_PERSON, CommandClassification.MULTI_SERVICE_GOAL, [
        re.compile(r"\bfollow\s+(me|him|her|them|[A-Z][a-z]+)\b", re.I),
    ]),
    (IntentCategory.RETURN_TO_DOCK, CommandClassification.MULTI_SERVICE_GOAL, [
        re.compile(r"\b(return|go back|dock|charge|go home)\b", re.I),
    ]),

    # Security
    (IntentCategory.ENABLE_SECURITY_MODE, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(enable|activate|start|turn on)\s+(security|guard|patrol)\s*(mode)?\b", re.I),
    ]),
    (IntentCategory.DISABLE_SECURITY_MODE, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(disable|deactivate|stop|turn off)\s+(security|guard)\s*(mode)?\b", re.I),
    ]),
    (IntentCategory.START_SECURITY_PATROL, CommandClassification.MULTI_SERVICE_GOAL, [
        re.compile(r"\b(start|begin|do)\s+(a\s+)?patrol\b", re.I),
    ]),

    # Assistant control
    (IntentCategory.SET_VOLUME, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(set|change|increase|decrease|raise|lower)\s+(the\s+)?volume\b", re.I),
        re.compile(r"\b(louder|quieter|mute)\b", re.I),
    ]),
    (IntentCategory.SET_LANGUAGE, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(speak|switch|change)\s+(to\s+)?(english|sinhala|tamil)\b", re.I),
    ]),
    (IntentCategory.REPEAT_RESPONSE, CommandClassification.CONVERSATIONAL_QUERY, [
        re.compile(r"\b(repeat|say that again|what did you say|pardon)\b", re.I),
    ]),
    (IntentCategory.CANCEL_ACTION, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(cancel|abort|never mind|forget it|stop that)\b", re.I),
    ]),
    (IntentCategory.CONFIRM_ACTION, CommandClassification.SIMPLE_COMMAND, [
        re.compile(r"\b(yes|confirm|proceed|do it|go ahead|affirmative)\b", re.I),
    ]),
    (IntentCategory.HELP, CommandClassification.CONVERSATIONAL_QUERY, [
        re.compile(r"\b(help|what can you do|commands|assist)\b", re.I),
    ]),
]

# Intents that require user confirmation before execution
_CONFIRMATION_REQUIRED = {
    IntentCategory.DISABLE_SECURITY_MODE,
    IntentCategory.START_SECURITY_PATROL,
    IntentCategory.ENABLE_SECURITY_MODE,
}

# Emergency stop keywords (bypass speaker verification when configured)
EMERGENCY_STOP_PATTERNS = re.compile(r"\b(stop|halt|emergency stop|e-stop|emergency)\b", re.I)


class IntentParser:
    """Deterministic rule-based intent parser."""

    def parse(self, text: str, confidence_threshold: float = 0.75) -> IntentResult:
        text = text.strip()

        for intent, classification, patterns in _PATTERNS:
            for pattern in patterns:
                if pattern.search(text):
                    confidence = self._estimate_confidence(text, pattern)
                    requires_confirmation = intent in _CONFIRMATION_REQUIRED
                    return IntentResult(
                        intent=intent,
                        confidence=confidence,
                        classification=classification,
                        requires_confirmation=requires_confirmation,
                        raw_text=text,
                    )

        return IntentResult(
            intent=IntentCategory.UNKNOWN,
            confidence=0.0,
            classification=CommandClassification.UNKNOWN,
            raw_text=text,
        )

    def is_emergency_stop(self, text: str) -> bool:
        return bool(EMERGENCY_STOP_PATTERNS.search(text.strip()))

    @staticmethod
    def _estimate_confidence(text: str, pattern: re.Pattern[str]) -> float:
        """Heuristic confidence: longer, cleaner matches score higher."""
        match = pattern.search(text)
        if not match:
            return 0.0
        word_count = len(text.split())
        base = 0.85
        # Penalise very long utterances with a short keyword match
        if word_count > 10:
            base -= 0.05
        return round(min(0.99, base), 2)
