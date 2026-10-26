def test_criar_livro(client, livro_payload):
    resp = client.post("/livros", json=livro_payload)

    assert resp.status_code == 201
    corpo = resp.json()
    assert corpo["titulo"] == "Dom Casmurro"
    assert corpo["preco"] == "39.90"
    assert corpo["disponivel"] is True
    assert resp.headers["location"].endswith(f"/livros/{corpo['id']}")
    assert resp.headers["cache-control"] == "no-store"


def test_criar_livro_com_autor_inexistente(client, livro_payload):
    resp = client.post("/livros", json=livro_payload | {"autor_id": 999})

    assert resp.status_code == 422
    assert resp.json() == {"detail": "Autor 999 não existe; informe um autor_id válido."}


def test_criar_livro_com_isbn_duplicado(client, livro, livro_payload):
    resp = client.post("/livros", json=livro_payload | {"titulo": "Outro"})

    assert resp.status_code == 409


def test_criar_livro_invalido(client, livro_payload):
    invalidos = [
        {"isbn": "123"},
        {"isbn": "97885359106AB"},
        {"preco": "-1"},
        {"preco": "10.999"},
        {"paginas": 0},
        {"ano_publicacao": 3000},
        {"genero": "terror cósmico"},
        {"titulo": ""},
    ]
    for campo in invalidos:
        assert client.post("/livros", json=livro_payload | campo).status_code == 422, campo


def test_obter_livro_inclui_autor(client, livro, autor):
    resp = client.get(f"/livros/{livro['id']}")

    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["autor"]["id"] == autor["id"]
    assert corpo["autor"]["nome"] == autor["nome"]


def test_obter_livro_inexistente(client):
    assert client.get("/livros/999").status_code == 404


def test_listar_livros_com_filtros(client, autor, livro_payload):
    livros = [
        {"titulo": "Dom Casmurro", "isbn": "9788535910663", "genero": "romance", "ano_publicacao": 1899},
        {"titulo": "Memórias Póstumas de Brás Cubas", "isbn": "9788535910664", "genero": "romance", "ano_publicacao": 1881},
        {"titulo": "O Alienista", "isbn": "9788535910665", "genero": "ficcao", "ano_publicacao": 1882, "disponivel": False},
    ]
    for dados in livros:
        assert client.post("/livros", json=livro_payload | dados).status_code == 201

    def titulos(**params):
        return [l["titulo"] for l in client.get("/livros", params=params).json()]

    assert len(titulos()) == 3
    assert titulos(genero="ficcao") == ["O Alienista"]
    assert titulos(disponivel=False) == ["O Alienista"]
    assert titulos(titulo="Casmurro") == ["Dom Casmurro"]
    assert titulos(ano_min=1882, ano_max=1899) == ["Dom Casmurro", "O Alienista"]
    assert titulos(autor_id=autor["id"], limit=1) == ["Dom Casmurro"]
    assert client.get("/livros", params={"genero": "romance"}).headers["x-total-count"] == "2"


def test_substituir_livro(client, livro, livro_payload):
    resp = client.put(f"/livros/{livro['id']}", json=livro_payload | {"titulo": "Dom Casmurro (ed. crítica)", "preco": "59.00"})

    assert resp.status_code == 200
    assert resp.json()["titulo"] == "Dom Casmurro (ed. crítica)"
    assert resp.json()["preco"] == "59.00"


def test_substituir_livro_mantendo_o_proprio_isbn(client, livro, livro_payload):
    assert client.put(f"/livros/{livro['id']}", json=livro_payload).status_code == 200


def test_atualizar_livro_parcialmente(client, livro):
    resp = client.patch(f"/livros/{livro['id']}", json={"disponivel": False, "preco": "29.90"})

    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["disponivel"] is False
    assert corpo["preco"] == "29.90"
    assert corpo["titulo"] == livro["titulo"]


def test_patch_livro_validacoes(client, livro, livro_payload):
    outro = client.post("/livros", json=livro_payload | {"isbn": "0000000000"}).json()

    assert client.patch(f"/livros/{livro['id']}", json={"titulo": None}).status_code == 422
    assert client.patch(f"/livros/{livro['id']}", json={"autor_id": 999}).status_code == 422
    assert client.patch(f"/livros/{livro['id']}", json={"isbn": outro["isbn"]}).status_code == 409
    assert client.patch("/livros/999", json={"disponivel": False}).status_code == 404


def test_remover_livro(client, livro):
    assert client.delete(f"/livros/{livro['id']}").status_code == 204
    assert client.get(f"/livros/{livro['id']}").status_code == 404
    assert client.delete(f"/livros/{livro['id']}").status_code == 404
