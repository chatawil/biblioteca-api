def test_criar_autor(client):
    resp = client.post("/autores", json={"nome": "Clarice Lispector", "data_nascimento": "1920-12-10"})

    assert resp.status_code == 201
    corpo = resp.json()
    assert corpo["id"] >= 1
    assert corpo["nome"] == "Clarice Lispector"
    assert corpo["nacionalidade"] is None
    assert resp.headers["location"].endswith(f"/autores/{corpo['id']}")


def test_criar_autor_invalido(client):
    assert client.post("/autores", json={"nome": ""}).status_code == 422
    assert client.post("/autores", json={"nome": "X", "data_nascimento": "ontem"}).status_code == 422
    assert client.post("/autores", json={}).status_code == 422


def test_obter_autor(client, autor):
    resp = client.get(f"/autores/{autor['id']}")

    assert resp.status_code == 200
    assert resp.json() == autor
    assert resp.headers["cache-control"] == "no-cache"


def test_obter_autor_inexistente(client):
    resp = client.get("/autores/999")

    assert resp.status_code == 404
    assert resp.json() == {"detail": "Autor 999 não encontrado."}


def test_listar_autores_com_filtro_e_paginacao(client):
    for nome in ["Machado de Assis", "Clarice Lispector", "Jorge Amado"]:
        client.post("/autores", json={"nome": nome, "nacionalidade": "Brasileira"})
    client.post("/autores", json={"nome": "José Saramago", "nacionalidade": "Portuguesa"})

    todos = client.get("/autores")
    assert todos.status_code == 200
    assert len(todos.json()) == 4
    assert todos.headers["x-total-count"] == "4"

    pagina = client.get("/autores", params={"limit": 2, "offset": 2})
    assert [a["nome"] for a in pagina.json()] == ["Jorge Amado", "José Saramago"]

    assert [a["nome"] for a in client.get("/autores", params={"nome": "Lispector"}).json()] == ["Clarice Lispector"]
    portugueses = client.get("/autores", params={"nacionalidade": "Portuguesa"})
    assert portugueses.headers["x-total-count"] == "1"

    assert client.get("/autores", params={"limit": 0}).status_code == 422


def test_substituir_autor(client, autor):
    resp = client.put(f"/autores/{autor['id']}", json={"nome": "Joaquim Maria Machado de Assis"})

    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["nome"] == "Joaquim Maria Machado de Assis"
    # PUT substitui o recurso inteiro: campos omitidos voltam a ser nulos.
    assert corpo["nacionalidade"] is None
    assert corpo["data_nascimento"] is None


def test_atualizar_autor_parcialmente(client, autor):
    resp = client.patch(f"/autores/{autor['id']}", json={"nacionalidade": "Brasileiro"})

    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["nacionalidade"] == "Brasileiro"
    assert corpo["nome"] == autor["nome"]
    assert corpo["data_nascimento"] == autor["data_nascimento"]


def test_patch_nao_aceita_nulo_em_campo_obrigatorio(client, autor):
    resp = client.patch(f"/autores/{autor['id']}", json={"nome": None})

    assert resp.status_code == 422
    assert client.get(f"/autores/{autor['id']}").json()["nome"] == autor["nome"]


def test_remover_autor(client, autor):
    resp = client.delete(f"/autores/{autor['id']}")

    assert resp.status_code == 204
    assert resp.content == b""
    assert client.get(f"/autores/{autor['id']}").status_code == 404
    assert client.delete(f"/autores/{autor['id']}").status_code == 404


def test_nao_remove_autor_com_livros(client, autor, livro):
    resp = client.delete(f"/autores/{autor['id']}")

    assert resp.status_code == 409
    assert client.get(f"/autores/{autor['id']}").status_code == 200


def test_listar_livros_do_autor(client, autor, livro):
    outro = client.post("/autores", json={"nome": "Outro"}).json()

    resp = client.get(f"/autores/{autor['id']}/livros")
    assert resp.status_code == 200
    assert [l["id"] for l in resp.json()] == [livro["id"]]

    assert client.get(f"/autores/{outro['id']}/livros").json() == []
    assert client.get("/autores/999/livros").status_code == 404
