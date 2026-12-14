import logging
import uuid
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.emotions import EMOTIONS
from app.llm.gigachat import GigaChatClient, LLMError
from app.models import Analysis, ConversationSession
from app.schemas import (
    AnalysisResponse,
    AnalyzeRequest,
    EmotionResponse,
    HistoryItem,
    HistoryPage,
    ReformulationResponse,
)
from app.services import (
    PersistenceError,
    analyze_message,
    create_reformulation,
    detail_payload,
    get_analysis_for_session,
    get_history,
    get_or_create_session,
)


logger = logging.getLogger(__name__)
router = APIRouter()
SESSION_COOKIE = "emotext_session"


def session_for_request(
    request: Request,
    response: Response,
    db: Session,
) -> ConversationSession:
    session_id = None
    cookie = request.cookies.get(SESSION_COOKIE)
    if cookie:
        try:
            session_id = uuid.UUID(cookie)
        except ValueError:
            session_id = None
    try:
        session = get_or_create_session(
            db,
            session_id,
            request.client.host if request.client else None,
            request.headers.get("user-agent", "")[:512],
        )
    except SQLAlchemyError as error:
        logger.error("Could not establish a browser session (%s).", type(error).__name__)
        raise HTTPException(
            status_code=503, detail="Хранилище истории временно недоступно."
        ) from error
    response.set_cookie(
        SESSION_COOKIE,
        str(session.id),
        httponly=True,
        secure=settings.session_cookie_secure,
        samesite="lax",
        max_age=60 * 60 * 24 * 365,
    )
    return session


def _analysis_response(analysis: Analysis) -> AnalysisResponse:
    return AnalysisResponse.model_validate(detail_payload(analysis))


@router.get("/health")
def health(db: Session = Depends(get_db)) -> dict[str, str]:
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError as error:
        logger.error("Health check database query failed (%s).", type(error).__name__)
        raise HTTPException(status_code=503, detail="База данных недоступна.") from error
    return {"status": "ok"}


@router.get("/api/emotions", response_model=list[EmotionResponse])
def list_emotions() -> list[dict[str, str]]:
    return [
        {"code": item.code, "label": item.label_ru, "color": item.color}
        for item in EMOTIONS
    ]


@router.post("/api/analyze", response_model=AnalysisResponse)
def analyze(
    payload: AnalyzeRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    session = session_for_request(request, response, db)
    try:
        analysis = analyze_message(db, session, payload.text, GigaChatClient())
        return _analysis_response(analysis)
    except LLMError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except PersistenceError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error


@router.post(
    "/api/analyses/{analysis_id}/reformulate", response_model=ReformulationResponse
)
def reformulate(
    analysis_id: int,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> ReformulationResponse:
    session = session_for_request(request, response, db)
    analysis = get_analysis_for_session(db, analysis_id, session.id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Анализ не найден.")
    try:
        item = create_reformulation(db, analysis, GigaChatClient())
    except LLMError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except PersistenceError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    return ReformulationResponse(
        id=item.id,
        analysis_id=item.analysis_id,
        text=item.content,
        created_at=item.created_at,
    )


@router.get("/api/history", response_model=HistoryPage)
def history(
    request: Request,
    response: Response,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> HistoryPage:
    session = session_for_request(request, response, db)
    try:
        items, total = get_history(db, session.id, page, page_size)
    except SQLAlchemyError as error:
        logger.error("History query failed (%s).", type(error).__name__)
        raise HTTPException(status_code=503, detail="История временно недоступна.") from error
    return HistoryPage(
        items=[
            HistoryItem(
                id=item.id,
                created_at=item.created_at,
                preview=item.message.content[:120],
                emotion=EmotionResponse(
                    code=item.emotion.code,
                    label=item.emotion.label_ru,
                    color=item.emotion.color_hex,
                ),
                status=item.status,
            )
            for item in items
        ],
        page=page,
        page_size=page_size,
        total=total,
    )


@router.get("/api/history/{analysis_id}", response_model=AnalysisResponse)
def history_detail(
    analysis_id: int,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    session = session_for_request(request, response, db)
    analysis = get_analysis_for_session(db, analysis_id, session.id)
    if analysis is None:
        raise HTTPException(status_code=404, detail="Запись истории не найдена.")
    return _analysis_response(analysis)
