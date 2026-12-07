"""
Parte B — Modelos Declarativos ORM (SQLAlchemy 2.0 - Padrão Data Mapper)
Disciplina: DCT2201 - Banco de Dados (UFRN - 2026.2)
Tarefa 05 - Acesso a Dados: Driver Direto e Mapeamento Objeto-Relacional (ORM)
"""

from typing import Optional
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    """Classe base declarativa para o mapeamento objeto-relacional do SQLAlchemy 2.0."""
    pass


class Autor(Base):
    """Entidade Autor mapeada para a tabela 'autores' (lado 1 do relacionamento 1:N)."""

    __tablename__ = "autores"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nome: Mapped[str] = mapped_column(String(120), nullable=False)
    nacionalidade: Mapped[Optional[str]] = mapped_column(String(80), nullable=True)

    # Relacionamento bidirecional 1:N com Livro
    livros: Mapped[list["Livro"]] = relationship(
        back_populates="autor",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:
        return (
            f"Autor(id={self.id!r}, nome={self.nome!r}, "
            f"nacionalidade={self.nacionalidade!r})"
        )


class Livro(Base):
    """Entidade Livro mapeada para a tabela 'livros' (lado N do relacionamento 1:N)."""

    __tablename__ = "livros"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    titulo: Mapped[str] = mapped_column(String(180), nullable=False)
    ano: Mapped[int] = mapped_column(Integer, nullable=False)
    autor_id: Mapped[int] = mapped_column(
        ForeignKey("autores.id", ondelete="CASCADE"),
        nullable=False,
    )

    # Relacionamento N:1 apontando de volta para Autor
    autor: Mapped["Autor"] = relationship(back_populates="livros")

    def __repr__(self) -> str:
        return (
            f"Livro(id={self.id!r}, titulo={self.titulo!r}, "
            f"ano={self.ano!r}, autor_id={self.autor_id!r})"
        )
