from psycopg2.extras import RealDictCursor
from repository.database import get_connection


class NotificacaoRepository:

    @staticmethod
    def criar(users_id, titulo, mensagem, tipo):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            sql = """
            INSERT INTO omnora.notificacoes (user_id, titulo, mensagem, tipo)
            VALUES (%s, %s, %s, %s)
            """
            cursor.execute(sql, (users_id, titulo, mensagem, tipo))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_nao_lidas(users_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            sql = """
            SELECT id, titulo, mensagem, tipo, data_criacao
            FROM omnora.notificacoes
            WHERE user_id = %s AND lida = FALSE
            ORDER BY data_criacao DESC
            """
            cursor.execute(sql, (users_id,))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def marcar_como_lida(notificacao_id, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            sql = """
                UPDATE omnora.notificacoes
                SET lida = TRUE
                WHERE id = %s
                AND user_id = %s
            """

            cursor.execute(sql, (notificacao_id, user_id))
            conn.commit()

            return cursor.rowcount > 0

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()
    @staticmethod
    def contar_nao_lidas(users_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            sql = """
            SELECT COUNT(*) FROM omnora.notificacoes
            WHERE user_id = %s AND lida = FALSE
            """
            cursor.execute(sql, (users_id,))
            return cursor.fetchone()[0]
        finally:
            cursor.close()
            conn.close()