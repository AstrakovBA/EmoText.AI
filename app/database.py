from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import Session, sessionmaker

from app.config import settings


database_url = (
    URL.create(
        "postgresql+psycopg",
        username=settings.postgres_user,
        password=settings.postgres_password,
        host=settings.database_host,
        port=5432,
        database=settings.postgres_db,
    )
    if settings.database_host
    else settings.database_url
)
engine = create_engine(
    database_url,
    connect_args={"connect_timeout": 5},
    pool_pre_ping=True,
    pool_timeout=5,
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
