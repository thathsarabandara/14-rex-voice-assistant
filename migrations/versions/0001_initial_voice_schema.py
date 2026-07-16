"""Initial voice schema

Revision ID: 0001
Revises: 
Create Date: 2026-07-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table('voice_configurations',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('robot_id', sa.String(length=36), nullable=False),
    sa.Column('wake_word_enabled', sa.Boolean(), nullable=False),
    sa.Column('speaker_verification_enabled', sa.Boolean(), nullable=False),
    sa.Column('allow_unregistered_emergency_stop', sa.Boolean(), nullable=False),
    sa.Column('speech_to_text_enabled', sa.Boolean(), nullable=False),
    sa.Column('intent_recognition_enabled', sa.Boolean(), nullable=False),
    sa.Column('text_to_speech_enabled', sa.Boolean(), nullable=False),
    sa.Column('voice_confirmations_enabled', sa.Boolean(), nullable=False),
    sa.Column('vision_context_enabled', sa.Boolean(), nullable=False),
    sa.Column('agent_runtime_enabled', sa.Boolean(), nullable=False),
    sa.Column('interaction_history_enabled', sa.Boolean(), nullable=False),
    sa.Column('language', sa.String(length=10), nullable=False),
    sa.Column('voice_name', sa.String(length=100), nullable=False),
    sa.Column('speaking_rate', sa.Float(), nullable=False),
    sa.Column('speaker_identified_threshold', sa.Float(), nullable=False),
    sa.Column('speaker_uncertain_threshold', sa.Float(), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_voice_configurations_robot_id'), 'voice_configurations', ['robot_id'], unique=True)
    
    op.create_table('speaker_profiles',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('user_id', sa.String(length=36), nullable=False),
    sa.Column('robot_id', sa.String(length=36), nullable=False),
    sa.Column('display_name', sa.String(length=200), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('qdrant_point_id', sa.String(length=36), nullable=True),
    sa.Column('sample_count', sa.Integer(), nullable=False),
    sa.Column('verification_threshold', sa.Float(), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_speaker_profiles_robot_id'), 'speaker_profiles', ['robot_id'], unique=False)
    op.create_index(op.f('ix_speaker_profiles_user_id'), 'speaker_profiles', ['user_id'], unique=False)
    op.create_index(op.f('ix_speaker_profiles_status'), 'speaker_profiles', ['status'], unique=False)

    op.create_table('speaker_samples',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('speaker_profile_id', sa.String(length=36), nullable=False),
    sa.Column('storage_object_key', sa.String(length=500), nullable=True),
    sa.Column('duration_seconds', sa.Float(), nullable=False),
    sa.Column('quality_score', sa.Float(), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.ForeignKeyConstraint(['speaker_profile_id'], ['speaker_profiles.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_speaker_samples_speaker_profile_id'), 'speaker_samples', ['speaker_profile_id'], unique=False)

    op.create_table('voice_interactions',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('robot_id', sa.String(length=36), nullable=False),
    sa.Column('user_id', sa.String(length=36), nullable=True),
    sa.Column('speaker_profile_id', sa.String(length=36), nullable=True),
    sa.Column('session_id', sa.String(length=36), nullable=True),
    sa.Column('source', sa.String(length=50), nullable=False),
    sa.Column('language', sa.String(length=10), nullable=True),
    sa.Column('transcription', sa.Text(), nullable=True),
    sa.Column('speaker_status', sa.String(length=30), nullable=True),
    sa.Column('speaker_similarity', sa.Float(), nullable=True),
    sa.Column('intent', sa.String(length=100), nullable=True),
    sa.Column('intent_confidence', sa.Float(), nullable=True),
    sa.Column('entities', sa.JSON(), nullable=True),
    sa.Column('classification', sa.String(length=50), nullable=True),
    sa.Column('status', sa.String(length=30), nullable=False),
    sa.Column('response_text', sa.Text(), nullable=True),
    sa.Column('command_reference', sa.String(length=36), nullable=True),
    sa.Column('goal_reference', sa.String(length=36), nullable=True),
    sa.Column('processing_time_ms', sa.Integer(), nullable=True),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('completed_at', sa.DateTime(), nullable=True),
    sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_voice_interactions_created_at'), 'voice_interactions', ['created_at'], unique=False)
    op.create_index(op.f('ix_voice_interactions_robot_id'), 'voice_interactions', ['robot_id'], unique=False)
    op.create_index(op.f('ix_voice_interactions_session_id'), 'voice_interactions', ['session_id'], unique=False)
    op.create_index(op.f('ix_voice_interactions_status'), 'voice_interactions', ['status'], unique=False)

    op.create_table('voice_responses',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('interaction_id', sa.String(length=36), nullable=True),
    sa.Column('response_text', sa.Text(), nullable=False),
    sa.Column('audio_object_key', sa.String(length=500), nullable=True),
    sa.Column('duration_seconds', sa.Float(), nullable=True),
    sa.Column('language', sa.String(length=10), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.Column('expires_at', sa.DateTime(), nullable=True),
    sa.ForeignKeyConstraint(['interaction_id'], ['voice_interactions.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )

    op.create_table('voice_models',
    sa.Column('id', sa.String(length=36), nullable=False),
    sa.Column('model_key', sa.String(length=100), nullable=False),
    sa.Column('status', sa.String(length=20), nullable=False),
    sa.Column('enabled', sa.Boolean(), nullable=False),
    sa.Column('model_path', sa.Text(), nullable=True),
    sa.Column('version', sa.String(length=100), nullable=True),
    sa.Column('error_message', sa.Text(), nullable=True),
    sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('model_key')
    )


def downgrade() -> None:
    op.drop_table('voice_models')
    op.drop_table('voice_responses')
    op.drop_table('voice_interactions')
    op.drop_table('speaker_samples')
    op.drop_table('speaker_profiles')
    op.drop_table('voice_configurations')
