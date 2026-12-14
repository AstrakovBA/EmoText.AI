"""Create the Emotext.AI schema and seed the emotion dictionary.

Revision ID: 0001_initial
Revises:
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sessions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("client_ip", sa.String(length=45), nullable=True),
        sa.Column("user_agent", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "emotions",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("label_ru", sa.String(length=64), nullable=False),
        sa.Column("label_en", sa.String(length=64), nullable=False),
        sa.Column("color_hex", sa.String(length=7), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("code"),
    )
    op.create_table(
        "messages",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role", sa.String(length=16), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("char_count", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("role IN ('user', 'assistant', 'system')", name="ck_messages_role"),
        sa.ForeignKeyConstraint(["session_id"], ["sessions.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_messages_session_id", "messages", ["session_id"])
    op.create_table(
        "analyses",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("message_id", sa.Integer(), nullable=False),
        sa.Column("emotion_code", sa.String(length=32), nullable=False),
        sa.Column("intensity", sa.Float(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("rationale", sa.Text(), nullable=False),
        sa.Column("assistant_response", sa.Text(), nullable=False),
        sa.Column("model_name", sa.String(length=64), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("raw_response", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("status", sa.String(length=16), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("confidence >= 0 AND confidence <= 1", name="ck_analyses_confidence"),
        sa.CheckConstraint("intensity >= 0 AND intensity <= 1", name="ck_analyses_intensity"),
        sa.CheckConstraint("status IN ('ok', 'fallback', 'error')", name="ck_analyses_status"),
        sa.ForeignKeyConstraint(["emotion_code"], ["emotions.code"]),
        sa.ForeignKeyConstraint(["message_id"], ["messages.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("message_id"),
    )
    op.create_index("ix_analyses_emotion_code", "analyses", ["emotion_code"])
    op.create_table(
        "reformulations",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("analysis_id", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("char_count", sa.Integer(), nullable=False),
        sa.Column("model_name", sa.String(length=64), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=False),
        sa.Column("is_copied", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["analysis_id"], ["analyses.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_reformulations_analysis_id", "reformulations", ["analysis_id"])
    emotion_table = sa.table(
        "emotions",
        sa.column("code", sa.String()),
        sa.column("label_ru", sa.String()),
        sa.column("label_en", sa.String()),
        sa.column("color_hex", sa.String()),
        sa.column("sort_order", sa.Integer()),
        sa.column("is_active", sa.Boolean()),
        sa.column("description", sa.Text()),
    )
    op.bulk_insert(
        emotion_table,
        [
            {"code": "neutral", "label_ru": "Нейтральность", "label_en": "Neutral", "color_hex": "#64748B", "sort_order": 1, "is_active": True, "description": "Спокойное состояние"},
            {"code": "joy", "label_ru": "Радость", "label_en": "Joy", "color_hex": "#15803D", "sort_order": 2, "is_active": True, "description": "Положительные эмоции"},
            {"code": "sadness", "label_ru": "Грусть", "label_en": "Sadness", "color_hex": "#2563EB", "sort_order": 3, "is_active": True, "description": "Печаль или подавленность"},
            {"code": "anger", "label_ru": "Злость", "label_en": "Anger", "color_hex": "#DC2626", "sort_order": 4, "is_active": True, "description": "Раздражение или гнев"},
            {"code": "anxiety", "label_ru": "Тревога", "label_en": "Anxiety", "color_hex": "#B45309", "sort_order": 5, "is_active": True, "description": "Беспокойство или напряжение"},
            {"code": "fear", "label_ru": "Страх", "label_en": "Fear", "color_hex": "#7C3AED", "sort_order": 6, "is_active": True, "description": "Опасение или испуг"},
            {"code": "surprise", "label_ru": "Удивление", "label_en": "Surprise", "color_hex": "#0E7490", "sort_order": 7, "is_active": True, "description": "Неожиданная реакция"},
            {"code": "disgust", "label_ru": "Отвращение", "label_en": "Disgust", "color_hex": "#4D7C0F", "sort_order": 8, "is_active": True, "description": "Неприязнь или отторжение"},
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_reformulations_analysis_id", table_name="reformulations")
    op.drop_table("reformulations")
    op.drop_index("ix_analyses_emotion_code", table_name="analyses")
    op.drop_table("analyses")
    op.drop_index("ix_messages_session_id", table_name="messages")
    op.drop_table("messages")
    op.drop_table("emotions")
    op.drop_table("sessions")
