import logging
import uuid

from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.emotions import EMOTION_BY_CODE, normalize_emotion
from app.llm.gigachat import GigaChatClient, LLMError
from app.models import Analysis, ConversationSession, Emotion, Message, Reformulation


logger = logging.getLogger(__name__)


class PersistenceError(Exception):
    pass


def get_or_create_session(
    db: Session,
    session_id: uuid.UUID | None,
    client_ip: str | None,
    user_agent: str | None,
) -> ConversationSession:
    record = db.get(ConversationSession, session_id) if session_id else None
    if record:
        return record
    record = ConversationSession(
        client_ip=client_ip,
        user_agent=user_agent,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def analyze_message(
    db: Session,
    session: ConversationSession,
    text: str,
    llm: GigaChatClient,
) -> Analysis:
    result, raw_response, latency_ms = llm.analyze(text)
    emotion = normalize_emotion(result.emotion_code)
    original_emotion = str(raw_response.get("emotion_code", "")).strip().lower()
    status = "ok" if original_emotion in EMOTION_BY_CODE else "fallback"
    try:
        db_emotion = db.get(Emotion, emotion.code)
        if db_emotion is None:
            raise PersistenceError("Словарь эмоций не загружен. Примените миграции базы данных.")
        message = Message(
            session_id=session.id,
            role="user",
            content=text,
            char_count=len(text),
        )
        analysis = Analysis(
            message=message,
            emotion_code=emotion.code,
            intensity=result.intensity,
            confidence=result.confidence,
            rationale=result.rationale,
            assistant_response=result.assistant_response,
            model_name=llm.model_name,
            latency_ms=latency_ms,
            raw_response=raw_response,
            status=status,
        )
        db.add(analysis)
        db.commit()
        return db.scalar(
            select(Analysis)
            .options(joinedload(Analysis.emotion), joinedload(Analysis.message))
            .where(Analysis.id == analysis.id)
        )
    except SQLAlchemyError as error:
        db.rollback()
        logger.error("Database failed while saving an analysis (%s).", type(error).__name__)
        raise PersistenceError("Не удалось сохранить анализ. Проверьте подключение к базе данных.") from error


def create_reformulation(
    db: Session,
    analysis: Analysis,
    llm: GigaChatClient,
) -> Reformulation:
    text, latency_ms = llm.reformulate(analysis.message.content, analysis.emotion.label_ru)
    reformulation = Reformulation(
        analysis_id=analysis.id,
        content=text,
        char_count=len(text),
        model_name=llm.model_name,
        latency_ms=latency_ms,
    )
    try:
        db.add(reformulation)
        db.commit()
        db.refresh(reformulation)
        return reformulation
    except SQLAlchemyError as error:
        db.rollback()
        logger.error("Database failed while saving a reformulation (%s).", type(error).__name__)
        raise PersistenceError("Не удалось сохранить переформулировку.") from error


def get_analysis_for_session(
    db: Session, analysis_id: int, session_id: uuid.UUID
) -> Analysis | None:
    return db.scalar(
        select(Analysis)
        .join(Analysis.message)
        .options(
            joinedload(Analysis.emotion),
            joinedload(Analysis.message),
            selectinload(Analysis.reformulations),
        )
        .where(Analysis.id == analysis_id, Message.session_id == session_id)
    )


def get_history(
    db: Session, session_id: uuid.UUID, page: int, page_size: int
) -> tuple[list[Analysis], int]:
    query = (
        select(Analysis)
        .join(Analysis.message)
        .options(joinedload(Analysis.emotion), joinedload(Analysis.message))
        .where(Message.session_id == session_id)
        .order_by(Analysis.created_at.desc(), Analysis.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    items = list(db.scalars(query).unique())
    total = db.scalar(
        select(func.count(Analysis.id))
        .join(Analysis.message)
        .where(Message.session_id == session_id)
    ) or 0
    return items, total


def detail_payload(analysis: Analysis) -> dict:
    latest = analysis.reformulations[-1] if analysis.reformulations else None
    return {
        "id": analysis.id,
        "message": analysis.message.content,
        "emotion": {
            "code": analysis.emotion.code,
            "label": analysis.emotion.label_ru,
            "color": analysis.emotion.color_hex,
        },
        "intensity": analysis.intensity,
        "confidence": analysis.confidence,
        "rationale": analysis.rationale,
        "assistant_response": analysis.assistant_response,
        "created_at": analysis.created_at,
        "reformulation": latest.content if latest else None,
    }
