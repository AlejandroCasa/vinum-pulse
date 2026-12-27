"""Database configuration, SQLAlchemy engine, and session management."""

from collections.abc import Generator
from typing import Any, Literal

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool


class Settings(BaseSettings):
    """Application settings loaded from environment variables and optional .env."""

    model_config = SettingsConfigDict(
        env_prefix="VINUM_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./vinum_pulse.db"
    db_path: str | None = None
    gastronomy_pg_url: str | None = None
    mise_en_place_base_url: str = "http://127.0.0.1:8001"
    larder_ledger_base_url: str = "http://127.0.0.1:8002"
    rate_limit_enabled: bool = True
    rate_limit_capacity: int = 60
    rate_limit_refill_per_sec: float = 1.0
    max_body_bytes: int = 32768
    max_label_upload_bytes: int = 5 * 1024 * 1024
    vision_provider: Literal["ollama", "stub"] = "ollama"
    ollama_base_url: str = "http://127.0.0.1:11434"
    ollama_vision_model: str = "qwen2.5vl:7b"
    ollama_timeout_seconds: float = 30.0
    ollama_allowed_hosts: str = ""

    @field_validator("gastronomy_pg_url", "db_path", mode="before")
    @classmethod
    def _empty_string_to_none(cls, value: Any) -> Any:
        """Treat blank env strings as unset for optional backends."""
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @property
    def effective_database_url(self) -> str:
        """Resolve SQLite URL from VINUM_DB_PATH when explicitly configured."""
        if self.db_path:
            return f"sqlite:///{self.db_path}"
        return self.database_url


class Base(DeclarativeBase):
    """Base declarative class for SQLAlchemy ORM models."""


def create_db_engine(database_url: str) -> Engine:
    """Create a SQLAlchemy engine configured for SQLite or relational backends."""
    kwargs: dict[str, Any] = {}
    if database_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
        if ":memory:" in database_url:
            kwargs["poolclass"] = StaticPool
    return create_engine(database_url, **kwargs)


settings = Settings()
engine = create_db_engine(settings.effective_database_url)
SessionLocal = sessionmaker(
    bind=engine, autoflush=False, expire_on_commit=False, class_=Session
)


def get_db() -> Generator[Session, None, None]:
    """Provide a transactional database session scope for FastAPI dependencies."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
