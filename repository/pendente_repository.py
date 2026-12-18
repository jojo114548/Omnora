from psycopg2.extras import RealDictCursor
from repository.database import get_connection

STATUS_VALIDOS = ("pendente", "confirmado", "rejeitado", "cancelado")


def _serializar_pendente_ambiente(registro):
    """
    Converte campos date/time em string, pois psycopg2 retorna objetos
    date/time que não são serializáveis por json.dumps nem pelo |tojson do Jinja.
    """
    if not registro:
        return registro

    if registro.get("data") is not None and not isinstance(registro["data"], str):
        # Versão ISO separada, usada em inputs de data/JS e no service
        registro["data_iso"] = registro["data"].isoformat()
        # Versão exibida na tabela no padrão brasileiro
        registro["data"] = registro["data"].strftime("%d/%m/%Y")

    if registro.get("hora_inicio") is not None and not isinstance(registro["hora_inicio"], str):
        registro["hora_inicio"] = registro["hora_inicio"].isoformat()  # ex: "14:30:00"

    if registro.get("hora_fim") is not None and not isinstance(registro["hora_fim"], str):
        registro["hora_fim"] = registro["hora_fim"].isoformat()

    return registro


def _serializar_pendente_ambiente_lista(registros):
    """Aplica _serializar_pendente_ambiente em uma lista de registros."""
    for registro in registros:
        _serializar_pendente_ambiente(registro)
    return registros


class PendenteRepository:

    @staticmethod
    def inserir(dados):
        status = (dados.get("status") or "pendente").strip().lower()

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                INSERT INTO omnora.pendentes_ambientes
                    (agendamento_id, user_id, status)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (
                dados["agendamento_id"],
                dados["user_id"],
                status,
            ))

            pendente_id = cursor.fetchone()["id"]
            conn.commit()

            return {
                "id": pendente_id,
                "agendamento_id": dados["agendamento_id"],
                "user_id": dados["user_id"],
                "status": status,
            }

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def buscar_por_id(pendente_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    p.id AS pendente_id,
                    p.status,
                    p.user_id,

                    a.id AS agendamento_id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,

                    amb.name AS ambiente_nome
                FROM omnora.pendentes_ambientes p
                JOIN omnora.agendamentos a ON a.id = p.agendamento_id
                JOIN omnora.ambientes amb ON amb.id = a.ambiente_id
                WHERE p.id = %s
            """, (pendente_id,))

            result = cursor.fetchone()
            return _serializar_pendente_ambiente(result)

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    p.id AS pendente_id,
                    p.agendamento_id,
                    p.user_id,
                    p.status,

                    amb.id AS ambiente_id,
                    amb.name AS ambiente_nome,

                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,

                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.pendentes_ambientes p
                JOIN omnora.agendamentos a ON a.id = p.agendamento_id
                JOIN omnora.ambientes amb ON amb.id = a.ambiente_id
                JOIN omnora.users u ON u.id = p.user_id
                WHERE p.status = 'pendente'
                ORDER BY a.data DESC, a.hora_inicio DESC
            """)

            result = cursor.fetchall()
            return _serializar_pendente_ambiente_lista(result)

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar_status(pendente_id, status):
        """
        Atualiza o status do pendente e do agendamento vinculado,
        na mesma transação (ou os dois mudam, ou nenhum).
        """
        # Enum omnora.status_agendamento: sempre minúsculo
        status_normalizado = status.strip().lower() if status else status

        if status_normalizado not in STATUS_VALIDOS:
            raise ValueError(
                f"Status inválido: '{status}'. Use um de: {', '.join(STATUS_VALIDOS)}"
            )

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT agendamento_id
                FROM omnora.pendentes_ambientes
                WHERE id = %s
            """, (pendente_id,))
            result = cursor.fetchone()
            if not result:
                raise ValueError(f"Pendente {pendente_id} não encontrado")
            agendamento_id = result[0]

            cursor.execute(
                "UPDATE omnora.pendentes_ambientes SET status = %s WHERE id = %s",
                (status_normalizado, pendente_id),
            )
            cursor.execute(
                "UPDATE omnora.agendamentos SET status = %s WHERE id = %s",
                (status_normalizado, agendamento_id),
            )

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_finalizados_por_usuario(user_id):
        """Lista pendentes de ambiente já decididos (confirmado/rejeitado) do usuário."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    p.id AS pendente_id,
                    p.status,
                    amb.name AS ambiente_nome,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim
                FROM omnora.pendentes_ambientes p
                JOIN omnora.agendamentos a ON a.id = p.agendamento_id
                JOIN omnora.ambientes amb ON amb.id = a.ambiente_id
                WHERE p.user_id = %s
                 AND LOWER(p.status) IN ('confirmado', 'rejeitado')
                ORDER BY p.id DESC
                LIMIT 20
            """, (user_id,))

            registros = cursor.fetchall()
            return _serializar_pendente_ambiente_lista(registros)

        finally:
            cursor.close()
            conn.close()