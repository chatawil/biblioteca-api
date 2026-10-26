from sqlmodel import SQLModel


class Erro(SQLModel):
    """Formato das respostas de erro da API."""

    detail: str


def resposta_erro(descricao: str, exemplo: str) -> dict:
    """Gera a entrada de `responses` de uma rota para a documentação do OpenAPI."""
    return {"model": Erro, "description": descricao, "content": {"application/json": {"example": {"detail": exemplo}}}}
