"""Validation utilities."""
from __future__ import annotations

from typing import Any

def validate_required_entities(entities: dict[str, Any], required: list[str]) -> list[str]:
    """Check if all required entities are present. Returns a list of missing entities."""
    missing = []
    for req in required:
        if req not in entities or entities[req] is None:
            missing.append(req)
    return missing
