"""Rotas de CRUD da entidade Autor."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query, Request, Response, status
from sqlmodel import col, func, select

from app.database import SessionDep
from app.dependencies import AutorDep, PaginacaoDep
from app.models import Autor, AutorCreate, AutorPublic, AutorUpdate, Livro, LivroPublic
from app.models.erro import resposta_erro
from app.validacao import mesclar_e_validar

router = APIRouter(prefix="/autores", tags=["Autores"])

ERRO_404 = {404: resposta_erro("Autor não encontrado.", "Autor 42 não encontrado.")}


@router.post(
    "",
    status_code=status.HTTP_201_CREATED,
    summary="Cadastrar autor",
    response_description="O autor criado. O header `Location` aponta para o novo recurso.",
)
def criar_autor(dados: AutorCreate, session: SessionDep, request: Request, response: Response) -> AutorPublic:
    """Cadastra um novo autor na biblioteca."""
    autor = Autor.model_validate(dados)
    session.add(autor)
    session.commit()
    session.refresh(autor)
    response.headers["Location"] = str(request.url_for("obter_autor", autor_id=autor.id))
    return autor


@router.get(
    "",
    summary="Listar autores",
    response_description="Lista paginada de autores. O total de registros vem no header `X-Total-Count`.",
)
def listar_autores(
    session: SessionDep,
    paginacao: PaginacaoDep,
    response: Response,
    nome: Annotated[str | None, Query(max_length=120, description="Filtra autores cujo nome contém este texto.", examples=["Machado"])] = None,
    nacionalidade: Annotated[str | None, Query(max_length=60, description="Filtra pela nacionalidade exata.", examples=["Brasileira"])] = None,
) -> list[AutorPublic]:
    """Lista os autores cadastrados, com filtros opcionais por nome e nacionalidade."""
    filtros = []
    if nome:
        filtros.append(col(Autor.nome).contains(nome))
    if nacionalidade:
        filtros.append(Autor.nacionalidade == nacionalidade)

    total = session.exec(select(func.count()).select_from(Autor).where(*filtros)).one()
    response.headers["X-Total-Count"] = str(total)

    query = select(Autor).where(*filtros).order_by(Autor.id).offset(paginacao.offset).limit(paginacao.limit)
    return session.exec(query).all()


@router.get("/{autor_id}", summary="Buscar autor por id", responses=ERRO_404)
def obter_autor(autor: AutorDep) -> AutorPublic:
    """Retorna os dados de um autor específico."""
    return autor


@router.get(
    "/{autor_id}/livros",
    summary="Listar livros de um autor",
    responses=ERRO_404,
)
def listar_livros_do_autor(autor: AutorDep, session: SessionDep, paginacao: PaginacaoDep, response: Response) -> list[LivroPublic]:
    """Lista os livros escritos por um autor (sub-recurso `/autores/{id}/livros`)."""
    total = session.exec(select(func.count()).select_from(Livro).where(Livro.autor_id == autor.id)).one()
    response.headers["X-Total-Count"] = str(total)

    query = select(Livro).where(Livro.autor_id == autor.id).order_by(Livro.id).offset(paginacao.offset).limit(paginacao.limit)
    return session.exec(query).all()


@router.put("/{autor_id}", summary="Substituir autor", responses=ERRO_404)
def substituir_autor(autor: AutorDep, dados: AutorCreate, session: SessionDep) -> AutorPublic:
    """Substitui **todos** os dados do autor. Campos opcionais omitidos voltam a ser nulos."""
    autor.sqlmodel_update(dados.model_dump())
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


@router.patch("/{autor_id}", summary="Atualizar autor parcialmente", responses=ERRO_404)
def atualizar_autor(autor: AutorDep, dados: AutorUpdate, session: SessionDep) -> AutorPublic:
    """Altera apenas os campos enviados no corpo da requisição."""
    validado = mesclar_e_validar(AutorCreate, autor, dados)
    autor.sqlmodel_update(validado.model_dump())
    session.add(autor)
    session.commit()
    session.refresh(autor)
    return autor


@router.delete(
    "/{autor_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Remover autor",
    responses=ERRO_404
    | {409: resposta_erro("O autor possui livros cadastrados.", "O autor 1 possui 3 livro(s) cadastrado(s); remova-os antes.")},
)
def remover_autor(autor: AutorDep, session: SessionDep) -> None:
    """Remove um autor. Só é permitido se ele não tiver livros cadastrados."""
    qtd_livros = session.exec(select(func.count()).select_from(Livro).where(Livro.autor_id == autor.id)).one()
    if qtd_livros:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            f"O autor {autor.id} possui {qtd_livros} livro(s) cadastrado(s); remova-os antes.",
        )
    session.delete(autor)
    session.commit()
