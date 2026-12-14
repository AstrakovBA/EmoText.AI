from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """
    Базовый интерфейс для любой LLM.
    """

    @abstractmethod
    def generate(self, prompt: str) -> str:
        """
        Отправляет prompt в языковую модель
        и возвращает ответ в виде строки.
        """
        pass