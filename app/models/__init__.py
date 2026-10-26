from app.models.autor import Autor, AutorCreate, AutorPublic, AutorUpdate
from app.models.livro import (
    Genero,
    Livro,
    LivroCreate,
    LivroPublic,
    LivroPublicComAutor,
    LivroUpdate,
)

# Resolve a referência adiada "AutorPublic" dentro de LivroPublicComAutor.
LivroPublicComAutor.model_rebuild()

__all__ = [
    "Autor",
    "AutorCreate",
    "AutorPublic",
    "AutorUpdate",
    "Genero",
    "Livro",
    "LivroCreate",
    "LivroPublic",
    "LivroPublicComAutor",
    "LivroUpdate",
]
