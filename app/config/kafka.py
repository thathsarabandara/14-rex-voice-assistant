"""Kafka topic constants and client helpers."""
from __future__ import annotations

# ── Topics Published ──────────────────────────────────────────────────────────
TOPIC_SESSION_STARTED = "rex.voice.session.started.v1"
TOPIC_SPEAKER_IDENTIFIED = "rex.voice.speaker.identified.v1"
TOPIC_SPEAKER_REJECTED = "rex.voice.speaker.rejected.v1"
TOPIC_TRANSCRIPTION_COMPLETED = "rex.voice.transcription.completed.v1"
TOPIC_INTENT_DETECTED = "rex.voice.intent.detected.v1"
TOPIC_COMMAND_REQUESTED = "rex.voice.command.requested.v1"
TOPIC_GOAL_CREATED = "rex.voice.goal.created.v1"
TOPIC_CONFIRMATION_REQUESTED = "rex.voice.confirmation.requested.v1"
TOPIC_RESPONSE_GENERATED = "rex.voice.response.generated.v1"
TOPIC_COMMAND_FAILED = "rex.voice.command.failed.v1"
TOPIC_MODEL_FAILED = "rex.voice.model.failed.v1"

# ── Topics Consumed ───────────────────────────────────────────────────────────
TOPIC_AGENT_TASK_PROGRESS = "rex.agent.task.progress.v1"
TOPIC_AGENT_TASK_COMPLETED = "rex.agent.task.completed.v1"
TOPIC_AGENT_TASK_FAILED = "rex.agent.task.failed.v1"
TOPIC_NAV_GOAL_PROGRESS = "rex.navigation.goal.progress.v1"
TOPIC_NAV_GOAL_COMPLETED = "rex.navigation.goal.completed.v1"
TOPIC_NAV_GOAL_FAILED = "rex.navigation.goal.failed.v1"
TOPIC_ROBOT_COMMAND_COMPLETED = "rex.robot.command.completed.v1"
TOPIC_ROBOT_COMMAND_FAILED = "rex.robot.command.failed.v1"
TOPIC_VISION_CONTEXT_UPDATED = "rex.vision.context.updated.v1"

CONSUMED_TOPICS = [
    TOPIC_AGENT_TASK_PROGRESS,
    TOPIC_AGENT_TASK_COMPLETED,
    TOPIC_AGENT_TASK_FAILED,
    TOPIC_NAV_GOAL_PROGRESS,
    TOPIC_NAV_GOAL_COMPLETED,
    TOPIC_NAV_GOAL_FAILED,
    TOPIC_ROBOT_COMMAND_COMPLETED,
    TOPIC_ROBOT_COMMAND_FAILED,
    TOPIC_VISION_CONTEXT_UPDATED,
]
