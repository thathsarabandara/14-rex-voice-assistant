"""Goal generation logic."""
from __future__ import annotations

import logging
import uuid
from typing import Any

from app.schemas.goal import GoalConstraints, GoalTarget, GoalType, NavigationGoal, SpeakerContext

logger = logging.getLogger(__name__)


class GoalService:
    def create_navigation_goal(
        self,
        user_id: str,
        robot_id: str,
        goal_type: GoalType,
        target_entities: dict[str, Any],
        speaker_context: dict[str, Any],
    ) -> NavigationGoal:
        """Create a structured navigation goal based on extracted entities."""
        
        # Build target
        target = GoalTarget(
            object_class=target_entities.get("object_class"),
            person_name=target_entities.get("person_name"),
            preferred_distance_cm=target_entities.get("preferred_distance_cm", 70),
        )
        
        # Build constraints
        constraints = GoalConstraints()
        if "speed" in target_entities:
            constraints.maximum_speed = min(100, max(10, target_entities["speed"]))
            
        # Build Speaker context
        speaker = SpeakerContext(
            speaker_profile_id=speaker_context.get("speaker_profile_id"),
            status=speaker_context.get("status", "UNKNOWN"),
            similarity=speaker_context.get("similarity", 0.0),
        )

        goal = NavigationGoal(
            goal_id=str(uuid.uuid4()),
            goal_type=goal_type,
            user_id=user_id,
            robot_id=robot_id,
            speaker_verification=speaker,
            target=target,
            constraints=constraints,
        )
        
        return goal

goal_service = GoalService()
