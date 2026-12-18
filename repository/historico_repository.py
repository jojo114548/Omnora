import logging

from psycopg2.extras import RealDictCursor
from repository.database import get_connection

logger = logging.getLogger(__name__)


def _serializar_historico(registro):
    if not registro:
        return registro

    if registro.get("historico_date") is not None:
        # Mantém uma versão ISO separada, pra usar em inputs de data no JS (se precisar)
        registro["historico_date_iso"] = registro["historico_date"].isoformat()
        # Formata a versão exibida na tabela para o padrão brasileiro
        registro["historico_date"] = registro["historico_date"].strftime("%d/%m/%Y")

    if registro.get("start_time") is not None:
        registro["start_time"] = registro["start_time"].isoformat()

    if registro.get("end_time") is not None:
        registro["end_time"] = registro["end_time"].isoformat()

    return registro


def _serializar_historico_lista(registros):
    """Aplica _serializar_historico em uma lista de registros."""
    for registro in registros:
        _serializar_historico(registro)
    return registros


class HistoricoRepository:

    @staticmethod
    def listar_todos():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.historico he
                INNER JOIN omnora.users u ON he.user_id = u.id
                ORDER BY he.historico_date DESC, he.start_time DESC
            """)
            registros = cursor.fetchall()
            return _serializar_historico_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def buscar_por_id(historico_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email,
                    u.departamento
                FROM omnora.historico he
                INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.id = %s
            """, (historico_id,))
            registro = cursor.fetchone()
            return _serializar_historico(registro)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def inserir(dados):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO omnora.historico (
                    agendamento_id,
                    user_id,
                    type,
                    name,
                    historico_date,
                    start_time,
                    end_time,
                    purpose,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::omnora.status_historico)
                RETURNING id
            """, (
                dados["agendamento_id"],
                dados["user_id"],
                dados["type"],
                dados["name"],
                dados["historico_date"],
                dados["start_time"],
                dados["end_time"],
                dados.get("purpose"),
                dados["status"]
            ))
            historico_id = cursor.fetchone()[0]
            conn.commit()
            return historico_id
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_usuario(user_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status
                FROM omnora.historico he
                WHERE he.user_id = %s
                ORDER BY he.historico_date DESC, he.start_time DESC
            """, (user_id,))
            registros = cursor.fetchall()
            return _serializar_historico_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_tipo(tipo):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.historico he
             INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.type = %s
                ORDER BY he.historico_date DESC, he.start_time DESC
            """, (tipo,))
            registros = cursor.fetchall()
            return _serializar_historico_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_status(status):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.historico he
               INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.status = %s
                ORDER BY he.historico_date DESC, he.start_time DESC
            """, (status,))
            registros = cursor.fetchall()
            return _serializar_historico_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_periodo(data_inicio, data_fim):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.historico he
                INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.historico_date BETWEEN %s AND %s
                ORDER BY he.historico_date DESC, he.start_time DESC
            """, (data_inicio, data_fim))
            registros = cursor.fetchall()
            return _serializar_historico_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar_status(id, status):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.historico
                SET status = %s
                WHERE agendamento_id = %s
            """, (status, id))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar_status_por_id(historico_id, status):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.historico
                SET status = %s
                WHERE id = %s
            """, (status, historico_id))
            conn.commit()
            return cursor.rowcount
        except Exception:
            conn.rollback()
            raise
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def cancelar(historico_id, user_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.historico
                SET status = 'Cancelado'
                WHERE id = %s AND user_id = %s
            """, (historico_id, user_id))
            if cursor.rowcount == 0:
                raise ValueError("Registro não encontrado ou sem permissão")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deletar(historico_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM omnora.historico
                WHERE id = %s
            """, (historico_id,))
            if cursor.rowcount == 0:
                raise ValueError("Registro não encontrado")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()



    @staticmethod
    def cancelar_reserva(historico_id, user_id):
        """
        Cancela uma reserva de ambiente nas três tabelas:
        - historico
        - agendamentos
        - pendentes_ambientes

        Somente o proprietário pode cancelar.
        Todas as alterações são atômicas.
        """

        if not user_id:
            raise ValueError("Usuário não autenticado.")

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            # Localiza e bloqueia os registros relacionados.
            cursor.execute("""
                SELECT
                    he.id AS historico_id,
                    he.agendamento_id,
                    he.user_id,
                    he.status AS historico_status,

                    a.id AS agendamento_id_confirmacao,
                    a.ambiente_id,
                    a.status AS agendamento_status,

                    p.id AS pendente_id,
                    p.status AS pendente_status

                FROM omnora.historico he

                INNER JOIN omnora.agendamentos a
                    ON a.id = he.agendamento_id

                INNER JOIN omnora.pendentes_ambientes p
                    ON p.agendamento_id = a.id
                    AND p.user_id = he.user_id

                INNER JOIN omnora.ambientes amb
                    ON amb.id = a.ambiente_id

                WHERE he.id = %s

                FOR UPDATE OF he, a, p, amb
            """, (historico_id,))

            reserva = cursor.fetchone()

            if not reserva:
                raise ValueError(
                    "Histórico ou reserva relacionada não encontrada."
                )

            # Valida o proprietário diretamente no banco.
            if str(reserva["user_id"]) != str(user_id):
                raise PermissionError(
                    "Você não tem permissão para cancelar esta reserva."
                )

            status_historico = str(
                reserva["historico_status"]
            ).strip().lower()

            status_agendamento = str(
                reserva["agendamento_status"]
            ).strip().lower()

            status_pendente = str(
                reserva["pendente_status"]
            ).strip().lower()

            # Exige que os três registros estejam confirmados.
            if (
                status_historico != "confirmado"
                or status_agendamento != "confirmado"
                or status_pendente != "confirmado"
            ):
                raise ValueError(
                    "Somente reservas confirmadas podem ser canceladas."
                )

            # Atualiza o histórico.
            cursor.execute("""
                UPDATE omnora.historico
                SET status = 'Cancelado'::omnora.status_historico
                WHERE id = %s
                  AND user_id = %s
                  AND LOWER(status::text) = 'confirmado'
            """, (
                historico_id,
                user_id
            ))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Não foi possível atualizar o histórico."
                )

            # Atualiza o agendamento.
            cursor.execute("""
                UPDATE omnora.agendamentos
                SET status = 'cancelado'
                WHERE id = %s
                  AND LOWER(status) = 'confirmado'
            """, (
                reserva["agendamento_id"],
            ))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Não foi possível cancelar o agendamento."
                )

            # Atualiza a pendência.
            cursor.execute("""
                UPDATE omnora.pendentes_ambientes
                SET status = 'cancelado'
                WHERE id = %s
                  AND user_id = %s
                  AND LOWER(status) = 'confirmado'
            """, (
                reserva["pendente_id"],
                user_id
            ))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Não foi possível cancelar a pendência."
                )

            # Confirma as três alterações.
            conn.commit()

            return {
                "historico_id": historico_id,
                "agendamento_id": reserva["agendamento_id"],
                "pendente_id": reserva["pendente_id"],
                "status": "cancelado"
            }

        except Exception:
            conn.rollback()
            logger.exception(
                "Erro ao cancelar reserva de ambiente. Histórico: %s",
                historico_id
            )
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def contar_por_status(user_id=None):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            query = """
                SELECT status, COUNT(*) AS total
                FROM omnora.historico
            """
            params = []
            if user_id:
                query += " WHERE user_id = %s"
                params.append(user_id)
            query += " GROUP BY status"
            cursor.execute(query, tuple(params))
            return {r["status"]: r["total"] for r in cursor.fetchall()}
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def contar_por_tipo(user_id=None):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            query = """
                SELECT type, COUNT(*) AS total
                FROM omnora.historico
            """
            params = []
            if user_id:
                query += " WHERE user_id = %s"
                params.append(user_id)
            query += " GROUP BY type"
            cursor.execute(query, tuple(params))
            return {r["type"]: r["total"] for r in cursor.fetchall()}
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def buscar(termo):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.historico he
              INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.name ILIKE %s
                   OR u.name ILIKE %s
                   OR he.purpose ILIKE %s
                ORDER BY he.historico_date DESC, he.start_time DESC
            """, (f"%{termo}%", f"%{termo}%", f"%{termo}%"))
            registros = cursor.fetchall()
            return _serializar_historico_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def marcar_concluidos():
        """
        Marca agendamentos de ambientes concluídos automaticamente.

        ✅ CORRIGIDO: a versão anterior só checava `end_time < CURRENT_TIME`,
        sem considerar `start_time`. Isso fazia agendamentos que atravessam
        a meia-noite (ex: 23:00 às 01:00) serem marcados como "Concluído"
        horas ANTES de sequer começarem, já que `end_time` (01:00) é um
        valor de TIME menor que praticamente qualquer horário do dia.

        Também foi adicionada a condição para dias anteriores
        (`historico_date < CURRENT_DATE`), que estava ausente: sem ela,
        agendamentos de dias passados que não foram processados no dia
        certo ficavam presos em "Confirmado" para sempre.
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
              
        UPDATE omnora.historico
            SET status = 'Concluido'
            WHERE status = 'Confirmado'
              AND (
                    historico_date
                    + end_time
                    + CASE WHEN end_time < start_time
                           THEN INTERVAL '1 day'
                           ELSE INTERVAL '0'
                      END
                  ) <= (now() AT TIME ZONE 'America/Maceio')
                 
            """)
            conn.commit()
            return cursor.rowcount
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def buscar_proximos(minutos_antes=30, user_id=None):
        """
        Busca agendamentos de ambientes próximos do horário de início.

        Admin:
            user_id=None -> visualiza todos.

        Usuário comum:
            user_id informado -> visualiza somente os próprios.
        """
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            query = """
                SELECT
                    p.id AS pendente_id,
                    p.user_id,
                    a.id AS agendamento_id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    amb.name AS ambiente_nome
                FROM omnora.pendentes_ambientes p
                INNER JOIN omnora.agendamentos a
                    ON a.id = p.agendamento_id
                INNER JOIN omnora.ambientes amb
                    ON amb.id = a.ambiente_id
                WHERE p.status = 'confirmado'
                AND a.status = 'confirmado'
                AND (
                        (a.data + a.hora_inicio)
                        BETWEEN CURRENT_TIMESTAMP
                        AND CURRENT_TIMESTAMP + (%s * INTERVAL '1 minute')
                )
            """

            parametros = [minutos_antes]

            if user_id is not None:
                query += " AND p.user_id = %s"
                parametros.append(user_id)

            query += " ORDER BY a.data, a.hora_inicio"

            cursor.execute(query, parametros)

            registros = cursor.fetchall()

            for registro in registros:
                if registro.get("hora_inicio"):
                    registro["hora_inicio"] = registro["hora_inicio"].isoformat()

                if registro.get("hora_fim"):
                    registro["hora_fim"] = registro["hora_fim"].isoformat()

                if registro.get("data"):
                    registro["data"] = registro["data"].isoformat()

            return registros

        finally:
            cursor.close()
            conn.close()
    @staticmethod
    def atualizar(historico_id, dados):
        """
        Atualiza todos os campos editáveis de um registro de histórico (ambiente).
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.historico
                SET
                    type = %s,
                    name = %s,
                    historico_date = %s,
                    start_time = %s,
                    end_time = %s,
                    purpose = %s,
                    status = %s::omnora.status_historico
                WHERE id = %s
            """, (
                dados["type"],
                dados["name"],
                dados["historico_date"],
                dados["start_time"],
                dados["end_time"],
                dados.get("purpose"),
                dados["status"],
                historico_id
            ))
            if cursor.rowcount == 0:
                raise ValueError("Registro não encontrado")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()



    @staticmethod
    def buscar_por_agendamento(agendamento_id):
        """ Verifica se já existe histórico para um agendamento"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
           

            cursor.execute("""
            SELECT id, status, name
            FROM omnora.historico
            WHERE agendamento_id = %s
            ORDER BY id DESC
            LIMIT 1
        """, (agendamento_id,))

            resultado = cursor.fetchone()
            resultado = _serializar_historico(resultado)

            return resultado

        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def buscar_por_id_usuario(historico_id, user_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.user_id,
                    he.type,
                    he.name,
                    he.historico_date,
                    he.start_time,
                    he.end_time,
                    he.purpose,
                    he.status,
                    u.name AS usuario_nome,
                    u.email AS usuario_email,
                    u.departamento
                FROM omnora.historico he
                INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.id = %s
                AND he.user_id = %s
            """, (historico_id, user_id))

            registro = cursor.fetchone()
            return _serializar_historico(registro)

        finally:
            cursor.close()
            conn.close()