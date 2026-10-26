"""Rotas de CRUD da entidade Livro."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response, status
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, col, func, select

from app.database import SessionDep
from app.dependencies import LivroDep, PaginacaoDep
from app.models import Autor, Genero, Livro, LivroCreate, LivroPublic, LivroPublicComAutor, LivroUpdate
from app.models.erro import resposta_erro
from app.validacao import mesclar_e_validar

router = APIRouter(prefix="/livros", tags=["Livros"])

ERRO_404 = {404: resposta_erro("Livro não encontrado.", "Livro 42 não encontrado.")}
ERRO_409 = {409: resposta_erro("Já existe um livro com o ISBN informado.", "Já existe um livro com o ISBN 9788535910663.")}
ERRO_422_AUTOR = {
    422: resposta_erro(
        "Corpo inválido ou `autor_id` inexistente.",
        "Autor 42 não existe; informe um autor_id válido.",
    )
}


def _validar_regras(session: Session, dados: LivroCreate, livro_id: int | None = None) -> None:
    """Regras que dependem do banco: autor deve existir e ISBN deve ser único."""
    if session.get(Autor, dados.autor_id) is None:
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            f"Autor {dados.autor_id} não existe; informe um autor_id válido.",
        )
    duplicado = session.exec(select(Livro.id).where(Livro.isbn == dados.isbn, Livro.id != livro_id)).first()
    if duplicado is not None:
        raise HTTPException(status.HTTP_409_CONFLICT, f"Já existe um livro com o ISBN {dados.isbn}.")


def _salvar(session: Session, livro: Livro) -> Livro:
    session.add(livro)
    try:
        session.commit()
    except IntegrityError:
        # Corrida entre a verificação de ISBN e o INSERT/UPDATE.
        session.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, f"Já existe um livro com o ISBN {livro.isbn}.")
    session.refresh(livro)
    return livro


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar livro",
    response_description="O livro criado. O header `Location` aponta para o novo recurso.",
    responses=ERRO_409 | ERRO_422_AUTOR,
)
def criar_livro(dados: LivroCreate, session: SessionDep, request: Request, response: Response) -> LivroPublic:
    """Cadastra um novo livro, vinculado a um autor já existente."""
    _validar_regras(session, dados)
    livro = _salvar(session, Livro.model_validate(dados))
    response.headers["Location"] = str(request.url_for("obter_livro", livro_id=livro.id))
    return livro


@router.get(
    "",
    summary="Listar livros",
    response_description="Lista paginada de livros. O total de registros vem no header `X-Total-Count`.",
)
def listar_livros(
    session: SessionDep,
    paginacao: PaginacaoDep,
    response: Response,
    titulo: Annotated[str | None, Query(max_length=200, description="Filtra livros cujo título contém este texto.", examples=["Casmurro"])] = None,
    genero: Annotated[Genero | None, Query(description="Filtra pelo gênero.")] = None,
    disponivel: Annotated[bool | None, Query(description="Filtra pela disponibilidade.")] = None,
    autor_id: Annotated[int | None, Query(ge=1, description="Filtra pelos livros de um autor.")] = None,
    ano_min: Annotated[int | None, Query(description="Ano de publicação mínimo (inclusive).", examples=[1850])] = None,
    ano_max: Annotated[int | None, Query(description="Ano de publicação máximo (inclusive).", examples=[1950])] = None,
) -> list[LivroPublic]:
    """Lista os livros do acervo, com filtros opcionais combináveis."""
    filtros = []
    if titulo:
        filtros.append(col(Livro.titulo).contains(titulo))
    if genero is not None:
        filtros.append(Livro.genero == genero)
    if disponivel is not None:
        filtros.append(Livro.disponivel == disponivel)
    if autor_id is not None:
        filtros.append(Livro.autor_id == autor_id)
    if ano_min is not None:
        filtros.append(Livro.ano_publicacao >= ano_min)
    if ano_max is not None:
        filtros.append(Livro.ano_publicacao <= ano_max)

    total = session.exec(select(func.count()).select_from(Livro).where(*filtros)).one()
    response.headers["X-Total-Count"] = str(total)

    query = select(Livro).where(*filtros).order_by(Livro.id).offset(paginacao.offset).limit(paginacao.limit)
    return session.exec(query).all()


@router.get("/{livro_id}", summary="Buscar livro por id", responses=ERRO_404)
def obter_livro(livro: LivroDep) -> LivroPublicComAutor:
    """Retorna os dados de um livro, incluindo os dados do seu autor."""
    return livro


@router.put("/{livro_id}", summary="Substituir livro", responses=ERRO_404 | ERRO_409 | ERRO_422_AUTOR)
def substituir_livro(livro: LivroDep, dados: LivroCreate, session: SessionDep) -> LivroPublic:
    """Substitui **todos** os dados do livro. Campos omitidos voltam ao valor padrão."""
    _validar_regras(session, dados, livro.id)
    livro.sqlmodel_update(dados.model_dump())
    return _salvar(session, livro)


@router.patch("/{livro_id}", summary="Atualizar livro parcialmente", responses=ERRO_404 | ERRO_409 | ERRO_422_AUTOR)
def atualizar_livro(livro: LivroDep, dados: LivroUpdate, session: SessionDep) -> LivroPublic:
    """Altera apenas os campos enviados (ex.: marcar como indisponível ou mudar o preço)."""
    validado = mesclar_e_validar(LivroCreate, livro, dados)
    _validar_regras(session, validado, livro.id)
    livro.sqlmodel_update(validado.model_dump())
    return _salvar(session, livro)


@router.delete(
    "/{livro_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Remover livro",
    responses=ERRO_404,
)
def remover_livro(livro: LivroDep, session: SessionDep) -> None:
    """Remove um livro do acervo."""
    session.delete(livro)
    session.commit()
