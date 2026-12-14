import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.routes import get_db
from app.emotions import EMOTIONS
from app.llm.gigachat import AnalysisData
from app.main import app
from app.models import Base, Emotion


class FakeGigaChat:
    model_name = "test-model"

    def analyze(self, text: str):
        return (
            AnalysisData(
                emotion_code="not-in-the-dictionary",
                intensity=0.7,
                confidence=0.9,
                rationale="Фраза звучит напряжённо.",
                assistant_response="Попробуйте спокойно обозначить, что именно вас беспокоит.",
            ),
            {"emotion_code": "not-in-the-dictionary"},
            12,
        )

    def reformulate(self, text: str, emotion_label: str):
        return "Пожалуйста, давайте обсудим это спокойно.", 8


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    test_session = sessionmaker(bind=engine, expire_on_commit=False)
    with test_session() as db:
        db.add_all(
            [
                Emotion(
                    code=item.code,
                    label_ru=item.label_ru,
                    label_en=item.label_en,
                    color_hex=item.color,
                    sort_order=item.sort_order,
                    is_active=True,
                    description=item.description,
                )
                for item in EMOTIONS
            ]
        )
        db.commit()

    def override_get_db():
        with test_session() as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr("app.api.routes.GigaChatClient", FakeGigaChat)
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()


def test_analyze_history_and_reformulate_use_emotion_dictionary(client):
    analyzed = client.post("/api/analyze", json={"text": "Я устал от этого спора."})

    assert analyzed.status_code == 200
    result = analyzed.json()
    assert result["emotion"]["code"] == "neutral"
    assert result["emotion"]["label"] == "Нейтральность"
    assert result["message"] == "Я устал от этого спора."

    history = client.get("/api/history")
    assert history.status_code == 200
    assert history.json()["total"] == 1
    assert history.json()["items"][0]["id"] == result["id"]
    assert history.json()["items"][0]["status"] == "fallback"

    reformulated = client.post(f"/api/analyses/{result['id']}/reformulate")
    assert reformulated.status_code == 200
    assert reformulated.json()["text"] == "Пожалуйста, давайте обсудим это спокойно."

    detail = client.get(f"/api/history/{result['id']}")
    assert detail.status_code == 200
    assert detail.json()["reformulation"] == reformulated.json()["text"]


def test_history_entry_is_private_to_its_browser_session(client):
    created = client.post("/api/analyze", json={"text": "Моё личное сообщение."})
    analysis_id = created.json()["id"]
    with TestClient(app) as isolated_client:
        assert isolated_client.get(f"/api/history/{analysis_id}").status_code == 404
        assert isolated_client.get("/api/history").json()["total"] == 0


def test_homepage_static_assets_and_database_health_are_available(client):
    homepage = client.get("/")
    assert homepage.status_code == 200
    assert "Emotext.AI" in homepage.text
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/health").json() == {"status": "ok"}
