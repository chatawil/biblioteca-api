"""Validação de atualizações parciais (PATCH)."""

from fastapi.exceptions import RequestValidationError
from pydantic import ValidationError
from sqlmodel import SQLModel


def mesclar_e_validar[T: SQLModel](schema: type[T], registro: SQLModel, alteracoes: SQLModel) -> T:
    """Aplica as alterações de um PATCH sobre o registro atual e revalida o resultado completo.

    Assim, um PATCH não consegue deixar o registro num estado inválido
    (por exemplo, enviando `"titulo": null` para um campo obrigatório).
    Erros viram uma resposta 422, no mesmo formato da validação do FastAPI.
    """
    atual = registro.model_dump(include=set(schema.model_fields))
    try:
        return schema.model_validate(atual | alteracoes.model_dump(exclude_unset=True))
    except ValidationError as erro:
        raise RequestValidationError(erro.errors(include_url=False, include_context=False)) from erro
