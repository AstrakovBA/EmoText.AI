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
