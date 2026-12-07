# Tarefa 05 — Acesso a Dados: Driver Direto e Mapeamento Objeto-Relacional (ORM)

Repositório com a implementação prática da **Tarefa 05** da disciplina **DCT2201 — Banco de Dados (UFRN — 2026.2)**, ministrada pelo Prof. Taciano Silva.

O projeto compara duas abordagens de persistência relacional em Python utilizando o banco de dados `biblioteca` (relacionamento `1:N` entre `autores` e `livros`) no **MariaDB 11**:
- **Parte A — Acesso Direto (DB-API 2.0):** Conexão direta via `mysql-connector-python`, escrita manual de SQL parametrizado (`%s`) contra *SQL Injection*, controle explícito de transação (`commit`/`rollback`) e consulta com `INNER JOIN`.
- **Parte B — Mapeamento Objeto-Relacional (ORM):** Modelagem declarativa moderna com **SQLAlchemy 2.0** (padrão *Data Mapper* + *Unit of Work*), persistência por grafo de objetos, inspeção de SQL gerado (`echo=True`) e carregamento antecipado (*Eager Loading*) com `joinedload` para prevenção do problema de consultas `N+1`.

---

## Stack Tecnológica

- **Linguagem:** Python 3 (ambiente virtual `.venv`)
- **SGBD:** MariaDB 11 (Docker Compose)
- **Driver Direto (DB-API 2.0):** `mysql-connector-python`
- **Framework ORM:** `SQLAlchemy >= 2.0`
- **Configuração e Segredos:** `python-dotenv` (usuário dedicado `app_biblioteca`, sem uso de `root` na aplicação)

---

## Estrutura do Projeto

```text
dct2201-tarefa05-odbc-orm/
├── .env.example        # Modelo de variáveis de ambiente (versionado)
├── .gitignore          # Arquivos e diretórios ignorados pelo Git
├── README.md           # Documentação e guia de execução
├── acesso_direto.py    # Parte A: inserção parametrizada e INNER JOIN via DB-API 2.0
├── com_orm.py          # Parte B: persistência de objetos, echo=True e joinedload (Eager Loading)
├── docker-compose.yml  # Provisionamento do MariaDB 11 com healthcheck e init.sql
├── init.sql            # Esquema DDL do banco biblioteca (tabelas autores e livros)
├── models.py           # Parte B: mapeamento declarativo 1:N (Autor e Livro) no SQLAlchemy 2.0
└── requirements.txt    # Dependências Python do projeto
```

---

## Pré-requisitos

- **Docker** e **Docker Compose** instalados e em execução
- **Python 3.10+** com módulo `venv` disponível

---

## Passo a Passo de Execução

### 1. Configurar variáveis de ambiente

Copie o arquivo `.env.example` para `.env`:

```bash
cp .env.example .env
```

Credenciais padrão de desenvolvimento configuradas para o usuário dedicado `app_biblioteca`:

```dotenv
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=biblioteca
DB_USER=app_biblioteca
DB_PASS=biblio_dev_123
```

### 2. Subir o banco de dados MariaDB 11 via Docker

Inicie o contêiner em segundo plano:

```bash
docker compose up -d mariadb
```

Verifique se o serviço atingiu o estado `healthy` (o script `init.sql` e o usuário `app_biblioteca` são provisionados automaticamente na inicialização):

```bash
docker compose ps
```

### 3. Criar o ambiente virtual Python e instalar as dependências

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Executar a Parte A (Driver Direto — DB-API 2.0)

Insere o autor **Machado de Assis** e o livro **Dom Casmurro (1899)** via SQL parametrizado (`%s`) e lista os registros com `INNER JOIN`:

```bash
python acesso_direto.py
```

### 5. Executar a Parte B (Framework ORM — SQLAlchemy 2.0)

Insere a autora **Clarice Lispector** e o livro **A Hora da Estrela (1977)** como objetos vinculados em uma transação `Session`, exibindo todo o SQL gerado (`echo=True`) e executando a consulta com *Eager Loading* (`joinedload(Livro.autor)`):

```bash
python com_orm.py
```

---

## Comandos Úteis

- **Inspecionar tabelas diretamente no contêiner MariaDB:**
  ```bash
  docker exec -it biblioteca-mariadb mariadb -u app_biblioteca -pbiblio_dev_123 biblioteca -e "SELECT * FROM autores; SELECT * FROM livros;"
  ```
- **Parar o contêiner mantendo os dados:**
  ```bash
  docker compose stop
  ```
- **Remover o contêiner e zerar o volume de dados (reset completo):**
  ```bash
  docker compose down -v
  ```
