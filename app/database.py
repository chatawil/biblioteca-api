"""Engine do SQLAlchemy, criação do schema e dependência de sessão do FastAPI."""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends
from sqlalchemy import text
from sqlmodel import Session, SQLModel, create_engine

from app.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url(),
    echo=settings.db_echo,
    pool_pre_ping=True,  # evita erros com conexões derrubadas pelo MySQL
)


def create_database_if_missing() -> None:
    """Cria o database no servidor MySQL caso ele ainda não exista."""
    server_engine = create_engine(settings.database_url(with_database=False))
    with server_engine.connect() as conn:
        conn.execute(
            text(
                f"CREATE DATABASE IF NOT EXISTS `{settings.db_name}` "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            )
        )
    server_engine.dispose()


def init_db() -> None:
    """Garante que o database e as tabelas existam."""
    # Importa os modelos para registrá-los no metadata antes do create_all.
    from app import models  # noqa: F401

    create_database_if_missing()
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]
