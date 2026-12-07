"""
Parte B — Persistência e Consulta com Framework ORM (SQLAlchemy 2.0)
Disciplina: DCT2201 - Banco de Dados (UFRN - 2026.2)
Tarefa 05 - Acesso a Dados: Driver Direto e Mapeamento Objeto-Relacional (ORM)
"""

import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.engine import URL, Engine
from sqlalchemy.orm import Session, joinedload

from models import Autor, Livro


def criar_engine_banco() -> Engine:
    """Configura a Engine do SQLAlchemy 2.0 com echo=True para inspeção do SQL gerado."""
    load_dotenv()

    usuario = os.getenv("DB_USER", "")
    if not usuario or usuario.lower() == "root":
        raise ValueError(
            "Erro de segurança: configure um usuário dedicado (ex.: app_biblioteca) "
            "em DB_USER no arquivo .env. O uso de 'root' não é permitido na aplicação."
        )

    url_conexao = URL.create(
        drivername="mariadb+mysqlconnector",
        username=usuario,
        password=os.getenv("DB_PASS", ""),
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "biblioteca"),
    )

    # echo=True exibe no terminal todas as instruções SQL geradas pelo ORM
    return create_engine(url_conexao, echo=True)


def executar_com_orm() -> None:
    """Insere objetos relacionados via Unit of Work (Session) e consulta com Eager Loading (joinedload)."""
    engine = criar_engine_banco()

    print("=== [Parte B] Persistindo entidades vinculadas via SQLAlchemy 2.0 (Session) ===")
    with Session(engine) as session:
        with session.begin():
            # Criação em memória do grafo de objetos (Autor -> Livro)
            autora = Autor(
                nome="Clarice Lispector",
                nacionalidade="Brasileira",
                livros=[
                    Livro(titulo="A Hora da Estrela", ano=1977),
                ],
            )
            session.add(autora)
        # Ao sair do bloco session.begin(), o flush + COMMIT ocorrem automaticamente

    print("\n=== [Parte B] Consultando livros com Eager Loading (joinedload) ===")
    with Session(engine) as session:
        stmt = (
            select(Livro)
            .options(joinedload(Livro.autor))
            .order_by(Livro.id.asc())
        )
        livros = session.scalars(stmt).all()

        print("\n=== Livros Cadastrados (ORM + Eager Loading — Sem Consultas N+1 no Loop) ===")
        print(f"{'ID':<4} | {'Título':<28} | {'Ano':<6} | {'Autor'}")
        print("-" * 68)
        for livro in livros:
            # livro.autor já foi carregado em memória pelo JOIN único acima!
            print(f"{livro.id:<4} | {livro.titulo:<28} | {livro.ano:<6} | {livro.autor.nome}")
        print("-" * 68)
        print(f"Total de objetos hidratados: {len(livros)}")

    engine.dispose()


if __name__ == "__main__":
    executar_com_orm()
