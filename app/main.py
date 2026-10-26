"""Ponto de entrada da Biblioteca API."""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse

from app.database import init_db
from app.routers import autores, livros

DESCRICAO = """
API REST para gerenciar o acervo de uma **biblioteca**: autores e os livros que eles escreveram.

Construída com **FastAPI** + **SQLModel** (ORM sobre SQLAlchemy) e persistida em **MySQL**.

## Recursos

* **Autores** — cadastro, consulta (com filtros e paginação), atualização total (PUT) ou parcial (PATCH)
  e remoção. Um autor só pode ser removido se não tiver livros.
* **Livros** — mesmo CRUD completo, com ISBN único, gênero, preço, ano de publicação e disponibilidade.
  Cada livro pertence a um autor (relacionamento 1:N).

## Convenções

* Criação devolve **201** e o header `Location` com a URL do novo recurso.
* Remoção devolve **204** sem corpo.
* Listagens aceitam `offset`/`limit` e informam o total no header `X-Total-Count`.
* Erros usam o formato `{"detail": "..."}` com o código HTTP adequado (404, 409, 422).
"""

TAGS = [
    {"name": "Autores", "description": "Operações sobre os autores do acervo."},
    {"name": "Livros", "description": "Operações sobre os livros do acervo."},
]


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Biblioteca API",
    summary="Microsserviço RESTful de autores e livros com FastAPI, SQLModel e MySQL.",
    description=DESCRICAO,
    version="1.0.0",
    openapi_tags=TAGS,
    lifespan=lifespan,
)


@app.middleware("http")
async def cache_control(request: Request, call_next):
    """Informa a cacheabilidade das respostas (restrição *cacheable* do REST).

    Os dados mudam a qualquer momento, então GETs podem ser guardados em cache
    mas devem ser revalidados; as demais respostas não devem ser guardadas.
    """
    response = await call_next(request)
    if "cache-control" not in response.headers:
        response.headers["Cache-Control"] = "no-cache" if request.method == "GET" else "no-store"
    return response


app.include_router(autores.router)
app.include_router(livros.router)


@app.get("/", include_in_schema=False)
def raiz() -> RedirectResponse:
    return RedirectResponse(url="/docs")
