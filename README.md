# 📚 Biblioteca API

Microsserviço **RESTful** para gerenciar o acervo de uma biblioteca — **autores** e os **livros** que eles escreveram.
Desenvolvido para o Projeto SQL da disciplina **Megadados** (Insper) com **FastAPI**, **SQLModel** (ORM sobre SQLAlchemy) e **MySQL**.

> 🎥 **Vídeo de demonstração:** _[link](https://youtu.be/_lg_XvPjfEE)_

---

## ✨ Funcionalidades

**Autores**
- Cadastrar, consultar, substituir (PUT), atualizar parcialmente (PATCH) e remover autores.
- Listagem paginada com filtros por nome (busca parcial) e nacionalidade.
- Listar os livros de um autor (`GET /autores/{id}/livros`).
- Um autor **não pode ser removido** enquanto tiver livros cadastrados (`409 Conflict`).

**Livros**
- Cadastrar, consultar, substituir (PUT), atualizar parcialmente (PATCH) e remover livros.
- Listagem paginada com filtros combináveis: título, gênero, disponibilidade, autor e intervalo de anos.
- A consulta de um livro por id já traz os dados do autor embutidos.
- ISBN validado (ISBN-10 ou ISBN-13) e **único** no acervo (`409 Conflict` se repetido).
- O `autor_id` informado precisa existir (`422 Unprocessable Content` caso contrário).

**Comportamento REST**
- Recursos identificados pela URI (`/autores`, `/livros/{id}`) e ações pelos verbos HTTP.
- `201 Created` + header `Location` na criação; `204 No Content` na remoção; `404`, `409` e `422` nos erros.
- Listagens informam o total de registros no header `X-Total-Count`.
- Todas as respostas trazem `Cache-Control` (`no-cache` para GET, `no-store` para as demais).
- PATCH revalida o registro completo: não é possível, por exemplo, enviar `"titulo": null`.

## 🗄️ Modelo relacional

```mermaid
erDiagram
    AUTOR ||--o{ LIVRO : escreve

    AUTOR {
        INT id PK "AUTO_INCREMENT"
        VARCHAR(120) nome "NOT NULL, indexado"
        VARCHAR(60) nacionalidade "NULL"
        DATE data_nascimento "NULL"
        DATETIME criado_em "NOT NULL (UTC)"
        DATETIME atualizado_em "NOT NULL (UTC)"
    }

    LIVRO {
        INT id PK "AUTO_INCREMENT"
        VARCHAR(200) titulo "NOT NULL, indexado"
        VARCHAR(13) isbn UK "NOT NULL"
        ENUM genero "romance, ficcao, fantasia, misterio, biografia, poesia, tecnico, outro"
        INT ano_publicacao "NOT NULL (1450 a 2100)"
        INT paginas "NOT NULL (> 0)"
        DECIMAL preco "(8,2) NOT NULL (>= 0)"
        BOOL disponivel "NOT NULL, padrão true"
        INT autor_id FK "NOT NULL, ON DELETE RESTRICT"
        DATETIME criado_em "NOT NULL (UTC)"
        DATETIME atualizado_em "NOT NULL (UTC)"
    }
```

- **Relacionamento 1:N** — um autor escreve vários livros; cada livro tem exatamente um autor (`livro.autor_id → autor.id`).
- **Tipos usados:** inteiro, string (`VARCHAR`), data (`DATE`), data e hora (`DATETIME`), decimal (`DECIMAL`), booleano e enumeração (`ENUM`).
- Dinheiro é guardado como `DECIMAL(8,2)` (e não `FLOAT`) para não haver erro de arredondamento; na API ele é trafegado como string (`"39.90"`) pelo mesmo motivo.
- As tabelas são criadas automaticamente pelo ORM (`SQLModel.metadata.create_all`) ao iniciar a API.

## 🧱 Estrutura do projeto

```
projeto_sql/
├── app/
│   ├── main.py            # Criação do app FastAPI, metadados da documentação, middleware
│   ├── config.py          # Configurações lidas do .env (pydantic-settings)
│   ├── database.py        # Engine do SQLAlchemy, criação do schema, sessão por requisição
│   ├── dependencies.py    # Dependências reutilizáveis (buscar-ou-404, paginação)
│   ├── validacao.py       # Validação de atualizações parciais (PATCH)
│   ├── seed.py            # Script para popular o banco com dados de exemplo
│   ├── models/
│   │   ├── autor.py       # Tabela Autor + schemas AutorCreate/AutorUpdate/AutorPublic
│   │   ├── livro.py       # Tabela Livro + enum Genero + schemas
│   │   ├── erro.py        # Schema das respostas de erro
│   │   └── utils.py
│   └── routers/
│       ├── autores.py     # Rotas /autores
│       └── livros.py      # Rotas /livros
├── tests/                 # Testes automatizados (pytest)
├── .env.example           # Modelo das variáveis de ambiente
├── requirements.txt
└── README.md
```

Cada entidade segue o padrão do SQLModel de separar a **tabela** (`Autor`) dos **schemas da API**:
`AutorCreate` (entrada do POST/PUT), `AutorUpdate` (entrada do PATCH, tudo opcional) e `AutorPublic` (saída).
Assim o cliente nunca consegue definir `id` ou datas de auditoria, e a resposta tem um formato estável.

## 🚀 Como rodar

### Pré-requisitos
- Python 3.12+
- Um servidor MySQL 8 acessível (local ou remoto)

### Passo a passo

```bash
# 1. Clonar e entrar na pasta
git clone <url-do-repositorio>
cd projeto_sql

# 2. Criar e ativar o ambiente virtual
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # Linux/macOS

# 3. Instalar as dependências
pip install -r requirements.txt

# 4. Configurar as credenciais do banco
copy .env.example .env          # Windows  (cp .env.example .env no Linux/macOS)
# edite o .env com usuário, senha, host e nome do banco

# 5. (Opcional) Popular o banco com dados de exemplo
python -m app.seed

# 6. Subir a API
uvicorn app.main:app --reload
```

O database (`DB_NAME`, padrão `biblioteca`) e as tabelas são criados automaticamente na inicialização, caso não existam.

A API fica em **http://127.0.0.1:8000** e a documentação interativa em:
- Swagger UI: **http://127.0.0.1:8000/docs**
- ReDoc: **http://127.0.0.1:8000/redoc**

### Variáveis de ambiente (`.env`)

| Variável      | Descrição                                  | Padrão       |
|---------------|--------------------------------------------|--------------|
| `DB_HOST`     | Host do MySQL                              | `localhost`  |
| `DB_PORT`     | Porta do MySQL                             | `3306`       |
| `DB_USER`     | Usuário                                    | `root`       |
| `DB_PASSWORD` | Senha                                      | _(vazio)_    |
| `DB_NAME`     | Nome do database                           | `biblioteca` |
| `DB_ECHO`     | `true` para logar o SQL gerado pelo ORM    | `false`      |

O `.env` está no `.gitignore` — **nenhuma credencial é commitada**. A senha é carregada como `SecretStr`, então não aparece em logs nem em `repr`.

## 🔌 Endpoints

| Método   | Rota                        | Descrição                                   | Sucesso |
|----------|-----------------------------|---------------------------------------------|---------|
| `POST`   | `/autores`                  | Cadastra um autor                           | 201     |
| `GET`    | `/autores`                  | Lista autores (filtros: `nome`, `nacionalidade`; `offset`, `limit`) | 200 |
| `GET`    | `/autores/{autor_id}`       | Busca um autor                              | 200     |
| `GET`    | `/autores/{autor_id}/livros`| Lista os livros de um autor                 | 200     |
| `PUT`    | `/autores/{autor_id}`       | Substitui todos os dados do autor           | 200     |
| `PATCH`  | `/autores/{autor_id}`       | Atualiza parte dos dados do autor           | 200     |
| `DELETE` | `/autores/{autor_id}`       | Remove o autor (se não tiver livros)        | 204     |
| `POST`   | `/livros`                   | Cadastra um livro                           | 201     |
| `GET`    | `/livros`                   | Lista livros (filtros: `titulo`, `genero`, `disponivel`, `autor_id`, `ano_min`, `ano_max`; `offset`, `limit`) | 200 |
| `GET`    | `/livros/{livro_id}`        | Busca um livro (com o autor embutido)       | 200     |
| `PUT`    | `/livros/{livro_id}`        | Substitui todos os dados do livro           | 200     |
| `PATCH`  | `/livros/{livro_id}`        | Atualiza parte dos dados do livro           | 200     |
| `DELETE` | `/livros/{livro_id}`        | Remove o livro                              | 204     |

### Exemplos

```bash
# Criar um autor
curl -X POST http://127.0.0.1:8000/autores \
  -H "Content-Type: application/json" \
  -d '{"nome": "Machado de Assis", "nacionalidade": "Brasileira", "data_nascimento": "1839-06-21"}'

# Criar um livro desse autor
curl -X POST http://127.0.0.1:8000/livros \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Dom Casmurro", "isbn": "9788535910663", "genero": "romance",
       "ano_publicacao": 1899, "paginas": 256, "preco": "39.90", "autor_id": 1}'

# Romances disponíveis publicados entre 1850 e 1950
curl "http://127.0.0.1:8000/livros?genero=romance&disponivel=true&ano_min=1850&ano_max=1950"

# Marcar o livro como indisponível
curl -X PATCH http://127.0.0.1:8000/livros/1 \
  -H "Content-Type: application/json" -d '{"disponivel": false}'
```

Erros seguem o formato `{"detail": "..."}`:

```json
{ "detail": "Já existe um livro com o ISBN 9788535910663." }
```

## 🧪 Testes

```bash
pytest
```

Os testes (`tests/`) cobrem o CRUD das duas entidades, filtros, paginação, validações e códigos de erro.
Eles usam um SQLite em memória no lugar do MySQL (via `app.dependency_overrides`), então rodam sem precisar de um servidor de banco.

## 🤖 Uso de IA

Conforme permitido no enunciado, este projeto foi desenvolvido com o auxílio do **Claude Code** (Anthropic, modelo Claude Opus 5.5), um assistente de programação que roda no terminal.

Como foi utilizado:
- **Geração de código:** a partir do enunciado do projeto, o assistente propôs o tema (biblioteca com autores e livros), a modelagem das tabelas e auxiliou na estrutura do projeto, os testes e este README.
- **Testes e depuração:** o assistente executou a API contra o MySQL local e rodou os testes automatizados para validar o comportamento. Durante esse processo foram corrigidos, por exemplo, a exigência de `datetime` com timezone da versão atual do SQLModel e a validação do padrão do ISBN.

