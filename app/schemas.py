from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.config import settings


class AnalyzeRequest(BaseModel):
    text: str = Field(min_length=1, max_length=settings.max_message_length)

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Введите текст для анализа.")
        return value


class EmotionResponse(BaseModel):
    code: str
    label: str
    color: str


class AnalysisResponse(BaseModel):
    id: int
    message: str
    emotion: EmotionResponse
    intensity: float
    confidence: float
    rationale: str
    assistant_response: str
    created_at: datetime
    reformulation: str | None = None


class HistoryItem(BaseModel):
    id: int
    created_at: datetime
    preview: str
    emotion: EmotionResponse
    status: str


class HistoryPage(BaseModel):
    items: list[HistoryItem]
    page: int
    page_size: int
    total: int


class ReformulationResponse(BaseModel):
    id: int
    analysis_id: int
    text: str
    created_at: datetime
