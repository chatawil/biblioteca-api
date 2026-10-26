"""Entidade Livro: tabela `livro` e schemas de entrada/saída da API."""

from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

from app.models.utils import utcnow

if TYPE_CHECKING:
    from app.models.autor import Autor, AutorPublic

ISBN_PATTERN = r"^(\d{9}[\dX]|\d{13})$"


class Genero(str, Enum):
    """Gêneros literários aceitos (coluna ENUM no MySQL)."""

    romance = "romance"
    ficcao = "ficcao"
    fantasia = "fantasia"
    misterio = "misterio"
    biografia = "biografia"
    poesia = "poesia"
    tecnico = "tecnico"
    outro = "outro"


class LivroBase(SQLModel):
    titulo: str = Field(
        min_length=1,
        max_length=200,
        index=True,
        description="Título do livro.",
        schema_extra={"examples": ["Dom Casmurro"]},
    )
    isbn: str = Field(
        max_length=13,
        unique=True,
        description="ISBN-10 ou ISBN-13, somente dígitos (o ISBN-10 pode terminar em X). Deve ser único.",
        schema_extra={"pattern": ISBN_PATTERN, "examples": ["9788535910663"]},
    )
    genero: Genero = Field(
        default=Genero.outro,
        description="Gênero literário.",
        schema_extra={"examples": ["romance"]},
    )
    ano_publicacao: int = Field(
        ge=1450,
        le=2100,
        description="Ano da primeira publicação.",
        schema_extra={"examples": [1899]},
    )
    paginas: int = Field(gt=0, description="Número de páginas.", schema_extra={"examples": [256]})
    preco: Decimal = Field(
        ge=0,
        max_digits=8,
        decimal_places=2,
        description="Preço de venda em reais (até 2 casas decimais).",
        schema_extra={"examples": ["39.90"]},
    )
    disponivel: bool = Field(
        default=True,
        description="Indica se o livro está disponível no acervo.",
        schema_extra={"examples": [True]},
    )


class Livro(LivroBase, table=True):
    """Tabela `livro` no MySQL."""

    id: int | None = Field(default=None, primary_key=True)
    autor_id: int = Field(foreign_key="autor.id", ondelete="RESTRICT", index=True)
    criado_em: datetime = Field(default_factory=utcnow, nullable=False)
    atualizado_em: datetime = Field(
        default_factory=utcnow,
        nullable=False,
        sa_column_kwargs={"onupdate": utcnow},
    )

    autor: "Autor" = Relationship(back_populates="livros")


class LivroCreate(LivroBase):
    """Corpo para criar (POST) ou substituir (PUT) um livro."""

    autor_id: int = Field(description="Id do autor do livro (deve existir).", schema_extra={"examples": [1]})


class LivroUpdate(SQLModel):
    """Corpo para atualização parcial (PATCH): todos os campos são opcionais."""

    titulo: str | None = Field(default=None, min_length=1, max_length=200)
    isbn: str | None = Field(default=None, max_length=13, schema_extra={"pattern": ISBN_PATTERN})
    genero: Genero | None = None
    ano_publicacao: int | None = Field(default=None, ge=1450, le=2100)
    paginas: int | None = Field(default=None, gt=0)
    preco: Decimal | None = Field(default=None, ge=0, max_digits=8, decimal_places=2, schema_extra={"examples": ["29.90"]})
    disponivel: bool | None = Field(default=None, schema_extra={"examples": [False]})
    autor_id: int | None = None


class LivroPublic(LivroBase):
    """Representação de um livro devolvida pela API."""

    id: int = Field(description="Identificador único do livro.", schema_extra={"examples": [1]})
    autor_id: int = Field(description="Id do autor do livro.", schema_extra={"examples": [1]})
    criado_em: datetime = Field(description="Data/hora (UTC) de criação do registro.")
    atualizado_em: datetime = Field(description="Data/hora (UTC) da última alteração.")


class LivroPublicComAutor(LivroPublic):
    """Livro com os dados do autor embutidos."""

    autor: "AutorPublic"
