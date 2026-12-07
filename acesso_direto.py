"""
Parte A — Acesso Direto ao SGBD via Driver Relacional (DB-API 2.0)
Disciplina: DCT2201 - Banco de Dados (UFRN - 2026.2)
Tarefa 05 - Acesso a Dados: Driver Direto e Mapeamento Objeto-Relacional (ORM)
"""

import os
import sys
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv


def obter_configuracao_banco() -> dict:
    """Carrega e valida as credenciais do banco a partir do arquivo .env."""
    load_dotenv()

    usuario = os.getenv("DB_USER", "")
    if not usuario or usuario.lower() == "root":
        raise ValueError(
            "Erro de segurança: configure um usuário dedicado (ex.: app_biblioteca) "
            "em DB_USER no arquivo .env. O uso de 'root' não é permitido na aplicação."
        )

    return {
        "host": os.getenv("DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "database": os.getenv("DB_NAME", "biblioteca"),
        "user": usuario,
        "password": os.getenv("DB_PASS", ""),
    }


def executar_acesso_direto() -> None:
    """Conecta ao MariaDB via driver direto, insere registros com SQL parametrizado e consulta com INNER JOIN."""
    config = obter_configuracao_banco()
    conn = None
    cursor = None

    try:
        print("=== [Parte A] Conectando ao MariaDB via mysql-connector-python (DB-API 2.0) ===")
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()

        # 1. Inserção parametrizada do autor (prevenção contra SQL Injection)
        sql_inserir_autor = (
            "INSERT INTO autores (nome, nacionalidade) VALUES (%s, %s)"
        )
        dados_autor = ("Machado de Assis", "Brasileira")
        cursor.execute(sql_inserir_autor, dados_autor)
        autor_id = cursor.lastrowid

        # 2. Inserção parametrizada do livro vinculado pela chave estrangeira autor_id
        sql_inserir_livro = (
            "INSERT INTO livros (titulo, ano, autor_id) VALUES (%s, %s, %s)"
        )
        dados_livro = ("Dom Casmurro", 1899, autor_id)
        cursor.execute(sql_inserir_livro, dados_livro)
        livro_id = cursor.lastrowid

        # Confirma a transação atômica (autor + livro)
        conn.commit()
        print(
            f"[OK] Transação confirmada! Autor inserido (ID={autor_id}) "
            f"e Livro inserido (ID={livro_id}).\n"
        )

        # 3. Consulta relacional com INNER JOIN
        sql_consulta_join = """
            SELECT
                l.id,
                l.titulo,
                l.ano,
                a.nome AS autor_nome
            FROM livros AS l
            INNER JOIN autores AS a
                ON l.autor_id = a.id
            ORDER BY l.id ASC
        """
        cursor.execute(sql_consulta_join)
        registros = cursor.fetchall()

        print("=== Livros Cadastrados (Consulta Direta com INNER JOIN) ===")
        print(f"{'ID':<4} | {'Título':<28} | {'Ano':<6} | {'Autor'}")
        print("-" * 68)
        for reg_id, titulo, ano, autor_nome in registros:
            print(f"{reg_id:<4} | {titulo:<28} | {ano:<6} | {autor_nome}")
        print("-" * 68)
        print(f"Total de registros retornados: {len(registros)}")

    except Error as erro_db:
        if conn is not None and conn.is_connected():
            conn.rollback()
            print("[ROLLBACK] Transação desfeita devido a erro no banco de dados.", file=sys.stderr)
        print(f"[ERRO SGBD] Falha na operação com MariaDB: {erro_db}", file=sys.stderr)
        sys.exit(1)

    except Exception as erro_geral:
        if conn is not None and conn.is_connected():
            conn.rollback()
        print(f"[ERRO] {erro_geral}", file=sys.stderr)
        sys.exit(1)

    finally:
        if cursor is not None:
            cursor.close()
        if conn is not None and conn.is_connected():
            conn.close()
            print("\n=== Conexão encerrada com segurança (bloco finally). ===")


if __name__ == "__main__":
    executar_acesso_direto()
