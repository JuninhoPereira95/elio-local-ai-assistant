
import sqlite3
from pathlib import Path
from datetime import datetime
import json

# Define o caminho da pasta do banco de dados
PASTA_BANCO = Path(__file__).parent / "banco_dados"

# Cria a pasta caso ela ainda não exista
PASTA_BANCO.mkdir(exist_ok=True)

# Define o caminho do arquivo SQLite
CAMINHO_BANCO = PASTA_BANCO / "elio.db"


# Cria as tabelas do banco de dados
def inicializar_banco():

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Cria as tabelas caso ainda não existam
    with conexao:

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS conversas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                data_criacao TEXT NOT NULL
            )
        """)

        conexao.execute("""
            CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversa_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                conteudo TEXT NOT NULL,
                fontes TEXT,
                data_criacao TEXT NOT NULL,

                FOREIGN KEY (conversa_id)
                    REFERENCES conversas (id)
                    ON DELETE CASCADE
            )
        """)

    # Fecha a conexão
    conexao.close()


# Cria uma nova conversa no banco de dados
def criar_conversa(titulo="Nova conversa"):

    # Obtém a data e hora atual
    data_criacao = datetime.now().isoformat(timespec="seconds")

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Insere a nova conversa
    with conexao:

        cursor = conexao.execute(
            """
            INSERT INTO conversas (titulo, data_criacao)
            VALUES (?, ?)
            """,
            (titulo, data_criacao)
        )

        # Obtém o ID da conversa criada
        conversa_id = cursor.lastrowid

    # Fecha a conexão
    conexao.close()

    # Retorna o ID da conversa
    return conversa_id


# Salva uma mensagem vinculada a uma conversa
def salvar_mensagem(conversa_id, role, conteudo, fontes=None):

    # Obtém a data e hora atual
    data_criacao = datetime.now().isoformat(timespec="seconds")

    # Converte as fontes para JSON, caso existam
    fontes_json = json.dumps(fontes, ensure_ascii=False) if fontes else None

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Insere a mensagem
    with conexao:

        conexao.execute(
            """
            INSERT INTO mensagens (
                conversa_id,
                role,
                conteudo,
                fontes,
                data_criacao
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                conversa_id,
                role,
                conteudo,
                fontes_json,
                data_criacao
            )
        )

    # Fecha a conexão
    conexao.close()


# Recupera as mensagens de uma conversa
def carregar_mensagens(conversa_id):

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Consulta as mensagens da conversa em ordem de criação
    cursor = conexao.execute(
        """
        SELECT role, conteudo, fontes
        FROM mensagens
        WHERE conversa_id = ?
        ORDER BY id ASC
        """,
        (conversa_id,)
    )

    # Obtém todas as mensagens
    registros = cursor.fetchall()

    # Fecha a conexão
    conexao.close()

    # Organiza as mensagens no formato utilizado pelo Elio
    historico = []

    for role, conteudo, fontes_json in registros:

        mensagem = {
            "role": role,
            "content": conteudo
        }

        # Recupera as fontes, caso existam
        if fontes_json:
            mensagem["fontes"] = json.loads(fontes_json)

        historico.append(mensagem)

    # Retorna o histórico da conversa
    return historico


# Lista as conversas mais recentes
def listar_conversas(limite=20):

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Consulta as conversas mais recentes
    cursor = conexao.execute(
        """
        SELECT id, titulo, data_criacao
        FROM conversas
        ORDER BY id DESC
        LIMIT ?
        """,
        (limite,)
    )

    # Obtém os registros
    conversas = cursor.fetchall()

    # Fecha a conexão
    conexao.close()

    # Retorna a lista de conversas
    return conversas


# Atualiza o título de uma conversa
def atualizar_titulo(conversa_id, titulo):

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Atualiza o título da conversa
    with conexao:

        conexao.execute(
            """
            UPDATE conversas
            SET titulo = ?
            WHERE id = ?
            """,
            (titulo, conversa_id)
        )

    # Fecha a conexão
    conexao.close()


# Exclui uma conversa do banco de dados
def excluir_conversa(conversa_id):

    # Abre a conexão com o banco
    conexao = sqlite3.connect(CAMINHO_BANCO)

    # Habilita a exclusão em cascata das mensagens
    conexao.execute("PRAGMA foreign_keys = ON")

    # Exclui a conversa
    with conexao:

        conexao.execute(
            """
            DELETE FROM conversas
            WHERE id = ?
            """,
            (conversa_id,)
        )

    # Fecha a conexão
    conexao.close()
