"""Entidade Autor: tabela `autor` e schemas de entrada/saída da API."""

from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.utils import utcnow

if TYPE_CHECKING:
    from app.models.livro import Livro


class AutorBase(SQLModel):
    nome: str = Field(
        min_length=1,
        max_length=120,
        index=True,
        description="Nome completo do autor.",
        schema_extra={"examples": ["Machado de Assis"]},
    )
    nacionalidade: str | None = Field(
        default=None,
        max_length=60,
        description="Nacionalidade do autor.",
        schema_extra={"examples": ["Brasileira"]},
    )
    data_nascimento: date | None = Field(
        default=None,
        description="Data de nascimento no formato AAAA-MM-DD.",
        schema_extra={"examples": ["1839-06-21"]},
    )


class Autor(AutorBase, table=True):
    """Tabela `autor` no MySQL."""

    id: int | None = Field(default=None, primary_key=True)
    criado_em: datetime = Field(default_factory=utcnow, nullable=False)
    atualizado_em: datetime = Field(
        default_factory=utcnow,
        nullable=False,
        sa_column_kwargs={"onupdate": utcnow},
    )

    livros: list["Livro"] = Relationship(back_populates="autor")


class AutorCreate(AutorBase):
    """Corpo para criar (POST) ou substituir (PUT) um autor."""


class AutorUpdate(SQLModel):
    """Corpo para atualização parcial (PATCH): todos os campos são opcionais."""

    nome: str | None = Field(default=None, min_length=1, max_length=120, schema_extra={"examples": ["Joaquim Maria Machado de Assis"]})
    nacionalidade: str | None = Field(default=None, max_length=60)
    data_nascimento: date | None = None


class AutorPublic(AutorBase):
    """Representação de um autor devolvida pela API."""

    id: int = Field(description="Identificador único do autor.", schema_extra={"examples": [1]})
    criado_em: datetime = Field(description="Data/hora (UTC) de criação do registro.")
    atualizado_em: datetime = Field(description="Data/hora (UTC) da última alteração.")
