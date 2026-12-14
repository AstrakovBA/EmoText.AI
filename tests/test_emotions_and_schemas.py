from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.emotions import EMOTIONS, normalize_emotion
from app.llm.gigachat import GigaChatClient
from app.schemas import AnalyzeRequest


def test_unknown_emotion_uses_neutral_dictionary_entry() -> None:
    assert normalize_emotion("invented-emotion").code == "neutral"


def test_analysis_request_rejects_blank_message() -> None:
    with pytest.raises(ValidationError):
        AnalyzeRequest(text="   ")


def test_gigachat_json_parser_accepts_fenced_json() -> None:
    result = GigaChatClient._parse_json('```json\n{"emotion_code":"joy"}\n```')
    assert result == {"emotion_code": "joy"}


def test_emotion_colors_meet_wcag_aa_for_white_text_background() -> None:
    def luminance(color: str) -> float:
        channels = [int(color[index:index + 2], 16) / 255 for index in (1, 3, 5)]
        linear = [
            value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
            for value in channels
        ]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    ratios = [
        1.05 / (luminance(emotion.color) + 0.05)
        for emotion in EMOTIONS
    ]
    assert min(ratios) >= 4.5


def test_gigachat_client_accepts_custom_ca_bundle_without_disabling_tls(monkeypatch) -> None:
    captured = {}

    class FakeClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)

        def chat(self, request):
            message = SimpleNamespace(content="ok")
            return SimpleNamespace(choices=[SimpleNamespace(message=message)])

    monkeypatch.setattr("app.llm.gigachat.GigaChat", FakeClient)
    monkeypatch.setattr(
        "app.llm.gigachat.settings",
        SimpleNamespace(
            gigachat_credentials="test-credentials",
            gigachat_scope="test-scope",
            gigachat_model="test-model",
            gigachat_timeout_seconds=15,
            gigachat_ca_bundle="/certs/gigachat-ca.pem",
        ),
    )

    assert GigaChatClient._chat([]) == "ok"
    assert captured["ca_bundle_file"] == "/certs/gigachat-ca.pem"
    assert captured["verify_ssl_certs"] is True
