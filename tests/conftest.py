"""Fixtures dos testes.

Os testes rodam num SQLite em memória (não precisam do MySQL), substituindo a
dependência `get_session` da aplicação. O TestClient é usado sem `with` para
não disparar o `lifespan`, que tentaria conectar no MySQL.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.database import get_session
from app.main import app


@pytest.fixture
def session():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)

    # O SQLite só respeita chaves estrangeiras com esse PRAGMA ligado.
    @event.listens_for(engine, "connect")
    def _fk_on(dbapi_conn, _):
        dbapi_conn.execute("PRAGMA foreign_keys=ON")

    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        yield session
    engine.dispose()


@pytest.fixture
def client(session):
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def autor(client):
    resp = client.post(
        "/autores",
        json={"nome": "Machado de Assis", "nacionalidade": "Brasileira", "data_nascimento": "1839-06-21"},
    )
    return resp.json()


@pytest.fixture
def livro_payload(autor):
    return {
        "titulo": "Dom Casmurro",
        "isbn": "9788535910663",
        "genero": "romance",
        "ano_publicacao": 1899,
        "paginas": 256,
        "preco": "39.90",
        "autor_id": autor["id"],
    }


@pytest.fixture
def livro(client, livro_payload):
    return client.post("/livros", json=livro_payload).json()
