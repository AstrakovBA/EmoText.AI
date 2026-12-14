from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

from app.config import (
    GIGACHAT_CREDENTIALS,
    GIGACHAT_SCOPE,
    GIGACHAT_MODEL
)

from app.llm.base import LLMProvider


class GigaChatProvider(LLMProvider):
    """
    Провайдер для работы с GigaChat.
    """

    def __init__(self):

        if not GIGACHAT_CREDENTIALS:
            raise ValueError(
                "Не задан GIGACHAT_CREDENTIALS в .env"
            )

        self.client = GigaChat(
    credentials=GIGACHAT_CREDENTIALS,
    scope=GIGACHAT_SCOPE,
    model=GIGACHAT_MODEL,
    base_url="https://api.giga.chat/v1",
    verify_ssl_certs=False,
    timeout=180
)

    def generate(self, prompt: str) -> str:

        chat = Chat(
            model=GIGACHAT_MODEL,
            messages=[
                Messages(
                    role=MessagesRole.USER,
                    content=prompt
                )
            ]
        )

        response = self.client.chat(chat)

        return response.choices[0].message.content