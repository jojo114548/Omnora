

import logging
import os
import psycopg2

logger = logging.getLogger(__name__)


def get_connection():
    """
    Abre e retorna uma nova conexão com o PostgreSQL, usando a
    variável de ambiente DATABASE_URL.

    Levanta RuntimeError se DATABASE_URL não estiver configurada,
    ou propaga a exceção original do psycopg2 em caso de falha
    de conexão (credenciais erradas, banco fora do ar, etc.).
    """
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL não encontrada no .env")

    logger.debug("Tentando conectar ao banco...")

    try:
        conn = psycopg2.connect(db_url)
    except Exception:
        # exc_info=True inclui o stack trace completo no log,
        # essencial pra diagnosticar problemas de conexão em produção
        logger.error("Erro ao conectar ao banco", exc_info=True)
        raise

    logger.debug("Conexão com o banco estabelecida com sucesso")
    return conn