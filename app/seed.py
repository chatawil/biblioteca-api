"""Popula o banco com alguns autores e livros de exemplo.

Uso:  python -m app.seed
Só insere dados se a tabela de autores estiver vazia.
"""

from datetime import date
from decimal import Decimal

from sqlmodel import Session, select

from app.database import engine, init_db
from app.models import Autor, Genero, Livro

DADOS = [
    (
        Autor(nome="Machado de Assis", nacionalidade="Brasileira", data_nascimento=date(1839, 6, 21)),
        [
            ("Dom Casmurro", "9788535910663", Genero.romance, 1899, 256, "39.90"),
            ("Memórias Póstumas de Brás Cubas", "9788535911664", Genero.romance, 1881, 368, "44.90"),
            ("O Alienista", "9788508133730", Genero.ficcao, 1882, 96, "19.90"),
        ],
    ),
    (
        Autor(nome="Clarice Lispector", nacionalidade="Brasileira", data_nascimento=date(1920, 12, 10)),
        [
            ("A Hora da Estrela", "9788532508126", Genero.romance, 1977, 88, "34.90"),
            ("Laços de Família", "9788532511010", Genero.ficcao, 1960, 160, "42.00"),
        ],
    ),
    (
        Autor(nome="J. R. R. Tolkien", nacionalidade="Britânica", data_nascimento=date(1892, 1, 3)),
        [
            ("O Hobbit", "9788595084742", Genero.fantasia, 1937, 336, "54.90"),
        ],
    ),
    (
        Autor(nome="Agatha Christie", nacionalidade="Britânica", data_nascimento=date(1890, 9, 15)),
        [
            ("Assassinato no Expresso do Oriente", "9788595086784", Genero.misterio, 1934, 240, "39.90"),
        ],
    ),
]


def main() -> None:
    init_db()
    with Session(engine) as session:
        if session.exec(select(Autor)).first() is not None:
            print("O banco já possui dados; nada foi inserido.")
            return

        for autor, livros in DADOS:
            autor.livros = [
                Livro(titulo=t, isbn=isbn, genero=g, ano_publicacao=ano, paginas=pag, preco=Decimal(preco))
                for t, isbn, g, ano, pag, preco in livros
            ]
            session.add(autor)
        session.commit()
        print(f"Inseridos {len(DADOS)} autores e {sum(len(l) for _, l in DADOS)} livros.")


if __name__ == "__main__":
    main()
