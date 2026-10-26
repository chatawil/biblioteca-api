"""Dependências reutilizáveis entre as rotas."""

from typing import Annotated

from fastapi import Depends, HTTPException, Path, Query, status

from app.database import SessionDep
from app.models import Autor, Livro


def get_autor_or_404(
    session: SessionDep,
    autor_id: Annotated[int, Path(description="Id do autor.", ge=1, examples=[1])],
) -> Autor:
    autor = session.get(Autor, autor_id)
    if autor is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Autor {autor_id} não encontrado.")
    return autor


def get_livro_or_404(
    session: SessionDep,
    livro_id: Annotated[int, Path(description="Id do livro.", ge=1, examples=[1])],
) -> Livro:
    livro = session.get(Livro, livro_id)
    if livro is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"Livro {livro_id} não encontrado.")
    return livro


class Paginacao:
    """Parâmetros de paginação (`offset`/`limit`) comuns às listagens."""

    def __init__(
        self,
        offset: Annotated[int, Query(ge=0, description="Quantos registros pular.", examples=[0])] = 0,
        limit: Annotated[int, Query(ge=1, le=100, description="Máximo de registros devolvidos (1 a 100).", examples=[20])] = 20,
    ):
        self.offset = offset
        self.limit = limit


AutorDep = Annotated[Autor, Depends(get_autor_or_404)]
LivroDep = Annotated[Livro, Depends(get_livro_or_404)]
PaginacaoDep = Annotated[Paginacao, Depends()]
