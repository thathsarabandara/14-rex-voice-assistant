from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class GoalType(str, Enum):
    NAVIGATE_TO_OBJECT = "NAVIGATE_TO_OBJECT"
    NAVIGATE_TO_PERSON = "NAVIGATE_TO_PERSON"
    APPROACH_OBJECT = "APPROACH_OBJECT"
    SEARCH_FOR_OBJECT = "SEARCH_FOR_OBJECT"
    FOLLOW_PERSON = "FOLLOW_PERSON"
    RETURN_TO_DOCK = "RETURN_TO_DOCK"
    MULTI_STEP_TASK = "MULTI_STEP_TASK"


class SpeakerContext(BaseModel):
    speaker_profile_id: str | None = None
    status: str
    similarity: float = 0.0


class GoalTarget(BaseModel):
    object_class: str | None = None
    person_name: str | None = None
    track_id: str | None = None
    preferred_distance_cm: int = 70
    descriptor: str | None = None  # "left", "nearest", "near table"


class GoalConstraints(BaseModel):
    maximum_speed: int = 35
    require_sensor_fusion: bool = True
    stop_when_target_lost: bool = True
    timeout_seconds: int = 90


class NavigationGoal(BaseModel):
    goal_id: str
    goal_type: GoalType
    user_id: str
    robot_id: str
    source: str = "VOICE"
    speaker_verification: SpeakerContext
    target: GoalTarget
    constraints: GoalConstraints = Field(default_factory=GoalConstraints)
    metadata: dict[str, Any] = {}
