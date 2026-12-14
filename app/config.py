import os

from dotenv import load_dotenv


load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


class Settings:
    database_url = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://emotext:change-me@localhost:5432/emotext",
    )
    database_host = os.getenv("DB_HOST")
    postgres_db = os.getenv("POSTGRES_DB", "emotext")
    postgres_user = os.getenv("POSTGRES_USER", "emotext")
    postgres_password = os.getenv("POSTGRES_PASSWORD", "change-me")
    gigachat_credentials = os.getenv("GIGACHAT_CREDENTIALS", "")
    gigachat_scope = os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS")
    gigachat_model = os.getenv("GIGACHAT_MODEL", "GigaChat")
    gigachat_timeout_seconds = float(os.getenv("GIGACHAT_TIMEOUT_SECONDS", "15"))
    gigachat_ca_bundle = os.getenv("GIGACHAT_CA_BUNDLE")
    session_cookie_secure = _env_bool("SESSION_COOKIE_SECURE")
    max_message_length = int(os.getenv("MAX_MESSAGE_LENGTH", "5000"))
    max_reformulation_length = int(os.getenv("MAX_REFORMULATION_LENGTH", "2000"))


settings = Settings()
