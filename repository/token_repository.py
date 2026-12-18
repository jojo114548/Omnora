
from repository.database import get_connection


class TokenRepository:

    @staticmethod
    def token_revogado(jti, user_id, role):
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        EXISTS (
                            SELECT 1
                            FROM omnora.token_blocklist
                            WHERE jti = %s
                        )
                        OR NOT EXISTS (
                            SELECT 1
                            FROM omnora.users
                            WHERE id = %s
                              AND LOWER(status::text) = 'ativo'
                              AND LOWER(role::text) = LOWER(%s)
                        ) AS bloqueado
                """, (jti, user_id, role))

                resultado = cursor.fetchone()
                return resultado[0]

        finally:
            conn.close()

    @staticmethod
    def revogar_token(jti, expira_em):
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                   INSERT INTO omnora.token_blocklist (
                        jti,
                        expira_em
                    )
                    VALUES (%s, %s)
                    ON CONFLICT (jti) DO NOTHING
                """, (jti, expira_em))

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
