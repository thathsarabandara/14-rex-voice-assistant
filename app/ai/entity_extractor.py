"""Entity extraction from transcribed text."""
from __future__ import annotations

import re
from typing import Any

# ── Direction ─────────────────────────────────────────────────────────────────
_DIR_PATTERN = re.compile(
    r"\b(forward|backward|back|left|right|straight|ahead)\b", re.I
)

# ── Speed ─────────────────────────────────────────────────────────────────────
_SPEED_WORDS = {"slow": 20, "slowly": 20, "fast": 80, "quickly": 80, "normal": 50, "medium": 50}
_SPEED_PERCENT_PATTERN = re.compile(r"\b(\d{1,3})\s*(%|percent)\b", re.I)

# ── Distance ──────────────────────────────────────────────────────────────────
_DIST_CM = re.compile(r"\b(\d+)\s*(cm|centimeter|centimetre)\b", re.I)
_DIST_M = re.compile(r"\b(\d+(?:\.\d+)?)\s*(m|meter|metre)\b", re.I)

# ── Duration ──────────────────────────────────────────────────────────────────
_DUR_SEC = re.compile(r"\b(\d+)\s*(s|sec|second|seconds)\b", re.I)

# ── Joint name ────────────────────────────────────────────────────────────────
_JOINT_PATTERN = re.compile(
    r"\b(shoulder|elbow|wrist|base|gripper|joint\s*\d?)\b", re.I
)

# ── Joint angle ───────────────────────────────────────────────────────────────
_ANGLE_PATTERN = re.compile(r"\b(\d{1,3})\s*(degree|degrees|°)\b", re.I)

# ── Object class ─────────────────────────────────────────────────────────────
_OBJECT_CLASSES = {
    "chair", "table", "bottle", "cup", "book", "box", "door", "sofa", "couch",
    "bed", "desk", "monitor", "keyboard", "mouse", "phone", "bag", "backpack",
    "person", "plant", "lamp", "laptop", "remote", "tv", "television",
}
_OBJ_PATTERN = re.compile(
    r"\b(" + "|".join(sorted(_OBJECT_CLASSES, key=len, reverse=True)) + r")\b", re.I
)

# ── Preferred distance ────────────────────────────────────────────────────────
_NEAR_PATTERN = re.compile(r"\bnear\b", re.I)
_CLOSE_PATTERN = re.compile(r"\bclose to\b", re.I)

# ── Language ──────────────────────────────────────────────────────────────────
_LANG_PATTERN = re.compile(r"\b(english|sinhala|tamil)\b", re.I)
_LANG_MAP = {"english": "en", "sinhala": "si", "tamil": "ta"}

# ── Volume ────────────────────────────────────────────────────────────────────
_VOL_PATTERN = re.compile(r"\bvolume\s+(?:to\s+)?(\d{1,3})\b", re.I)
_VOL_WORDS = {"louder": 80, "quieter": 30, "mute": 0, "maximum": 100, "minimum": 10}

# ── Confirmation ─────────────────────────────────────────────────────────────
_CONFIRM_YES = re.compile(r"\b(yes|confirm|proceed|go ahead|affirmative|do it)\b", re.I)
_CONFIRM_NO = re.compile(r"\b(no|cancel|abort|stop|never mind|negative)\b", re.I)


class EntityExtractor:
    """Extract typed entities from transcribed text."""

    def extract(self, text: str) -> dict[str, Any]:
        entities: dict[str, Any] = {}
        text_lower = text.lower()

        # Direction
        m = _DIR_PATTERN.search(text)
        if m:
            entities["direction"] = m.group(1).upper()

        # Speed
        m = _SPEED_PERCENT_PATTERN.search(text)
        if m:
            entities["speed"] = int(m.group(1))
        else:
            for word, speed in _SPEED_WORDS.items():
                if word in text_lower:
                    entities["speed"] = speed
                    break

        # Distance
        m = _DIST_CM.search(text)
        if m:
            entities["distance_cm"] = int(m.group(1))
        else:
            m = _DIST_M.search(text)
            if m:
                entities["distance_cm"] = int(float(m.group(1)) * 100)

        # Duration
        m = _DUR_SEC.search(text)
        if m:
            entities["duration_seconds"] = int(m.group(1))

        # Joint name
        m = _JOINT_PATTERN.search(text)
        if m:
            entities["joint_name"] = m.group(1).upper().replace(" ", "_")

        # Joint angle
        m = _ANGLE_PATTERN.search(text)
        if m:
            entities["joint_angle"] = int(m.group(1))

        # Object class
        m = _OBJ_PATTERN.search(text)
        if m:
            entities["object_class"] = m.group(1).lower()

        # Preferred distance for navigation
        if _NEAR_PATTERN.search(text) or _CLOSE_PATTERN.search(text):
            entities.setdefault("preferred_distance_cm", 70)

        # Language
        m = _LANG_PATTERN.search(text)
        if m:
            entities["language"] = _LANG_MAP.get(m.group(1).lower(), "en")

        # Volume
        m = _VOL_PATTERN.search(text)
        if m:
            entities["volume"] = int(m.group(1))
        else:
            for word, vol in _VOL_WORDS.items():
                if word in text_lower:
                    entities["volume"] = vol
                    break

        # Confirmation
        if _CONFIRM_YES.search(text):
            entities["confirmation"] = True
        elif _CONFIRM_NO.search(text):
            entities["confirmation"] = False

        return entities
