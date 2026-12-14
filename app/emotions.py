from dataclasses import dataclass


@dataclass(frozen=True)
class EmotionDefinition:
    code: str
    label_ru: str
    label_en: str
    color: str
    sort_order: int
    description: str


EMOTIONS = (
    EmotionDefinition("neutral", "Нейтральность", "Neutral", "#64748B", 1, "Спокойное состояние"),
    EmotionDefinition("joy", "Радость", "Joy", "#15803D", 2, "Положительные эмоции"),
    EmotionDefinition("sadness", "Грусть", "Sadness", "#2563EB", 3, "Печаль или подавленность"),
    EmotionDefinition("anger", "Злость", "Anger", "#DC2626", 4, "Раздражение или гнев"),
    EmotionDefinition("anxiety", "Тревога", "Anxiety", "#B45309", 5, "Беспокойство или напряжение"),
    EmotionDefinition("fear", "Страх", "Fear", "#7C3AED", 6, "Опасение или испуг"),
    EmotionDefinition("surprise", "Удивление", "Surprise", "#0E7490", 7, "Неожиданная реакция"),
    EmotionDefinition("disgust", "Отвращение", "Disgust", "#4D7C0F", 8, "Неприязнь или отторжение"),
)

EMOTION_BY_CODE = {emotion.code: emotion for emotion in EMOTIONS}


def normalize_emotion(code: str) -> EmotionDefinition:
    return EMOTION_BY_CODE.get(code.strip().lower(), EMOTION_BY_CODE["neutral"])
