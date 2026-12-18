import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from repository.database import get_connection

logger = logging.getLogger(__name__)


def _serializar_historico_equipamento(registro):
    """
    Converte campos do tipo date/time/timestamp em string,
    pois psycopg2 retorna objetos date/time/datetime que não são
    serializáveis por json.dumps nem pelo filtro |tojson do Jinja.
    """
    if not registro:
        return registro

    if registro.get("data_equip") is not None:
        # Mantém uma versão ISO separada, pra usar em inputs de data no JS (se precisar)
        registro["data_equip_iso"] = registro["data_equip"].isoformat()
        # Formata a versão exibida na tabela para o padrão brasileiro
        registro["data_equip"] = registro["data_equip"].strftime("%d/%m/%Y")

    if registro.get("hora_inicio") is not None:
        registro["hora_inicio"] = registro["hora_inicio"].isoformat()  # ex: "14:30:00"

    if registro.get("hora_fim") is not None:
        registro["hora_fim"] = registro["hora_fim"].isoformat()

    if registro.get("criado_em") is not None:
        registro["criado_em"] = registro["criado_em"].isoformat()  # ex: "2026-07-22T14:30:00"

    return registro

def _serializar_historico_equipamento_lista(registros):
    """Aplica _serializar_historico_equipamento em uma lista de registros."""
    for registro in registros:
        _serializar_historico_equipamento(registro)
    return registros


class HistoricoEquipamentoRepository:

    @staticmethod
    def inserir(dados: dict):
        """
        ✅ CORRIGIDO: Insere registro no histórico de equipamentos
        """
        conn = get_connection()
        cursor = conn.cursor()

        try:
          

          
            campos_obrigatorios = [
                "agendamento_id", "equipamento_id", "user_id",
                "equipamento_nome", "data_equip", "hora_inicio",
                "hora_fim", "finalidade", "status"
            ]

            for campo in campos_obrigatorios:
                if campo not in dados:
                    raise ValueError(f"Campo obrigatório ausente: {campo}")
                if dados[campo] is None:
                    raise ValueError(f"Campo {campo} não pode ser NULL")

            # ✅ CORRIGIDO: Executar INSERT com VALUES e RETURNING
            cursor.execute("""
                INSERT INTO omnora.historico_equipamentos (
                    agendamento_id,
                    equipamento_id,
                    user_id,
                    equipamento_nome,
                    data_equip,
                    hora_inicio,
                    hora_fim,
                    finalidade,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::omnora.status_historico)
                RETURNING id
            """, (
                dados["agendamento_id"],
                dados["equipamento_id"],
                dados["user_id"],
                dados["equipamento_nome"],
                dados["data_equip"],
                dados["hora_inicio"],
                dados["hora_fim"],
                dados["finalidade"],
                dados["status"]
            ))

            historico_id = cursor.fetchone()[0]
            conn.commit()

           

            return historico_id

        except psycopg2.Error as e:
            conn.rollback()
            logger.error("Erro PostgreSQL ao inserir histórico. Código: %s | Mensagem: %s", e.pgcode, e.pgerror)
            raise

        except Exception as e:
            conn.rollback()
            logger.exception("Erro ao inserir histórico: %s", e)
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar():
        """Lista todos os equipamentos com suas especificações"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.equipamento_id,
                    he.user_id,
                    he.equipamento_nome,
                    he.data_equip,
                    he.hora_inicio,
                    he.hora_fim,
                    he.finalidade,
                    he.status,
                    he.criado_em,
                    u.name AS usuario_nome,
                    u.email AS usuario_email,
                    e.categoria,
                    e.marca,
                    e.modelo
                FROM omnora.historico_equipamentos he
                INNER JOIN omnora.users u ON he.user_id = u.id
                LEFT JOIN omnora.equipamentos e ON e.id = he.equipamento_id
                ORDER BY he.data_equip DESC, he.hora_inicio DESC
            """)

            registros = cursor.fetchall()
            return _serializar_historico_equipamento_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def buscar_por_id(historico_id):
        """Busca um histórico por ID"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
           

            cursor.execute("""
                SELECT
                    id,
                    agendamento_id,
                    equipamento_id,
                    user_id,
                    equipamento_nome,
                    data_equip,
                    hora_inicio,
                    hora_fim,
                    finalidade,
                    status,
                    criado_em
                FROM omnora.historico_equipamentos
                WHERE id = %s
            """, (historico_id,))

            resultado = cursor.fetchone()
            resultado = _serializar_historico_equipamento(resultado)

         

            return resultado

        except Exception as e:
            logger.exception("Erro ao buscar histórico: %s", e)
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_usuario(user_id):
        """Lista histórico de um usuário"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.*,
                    e.categoria,
                    e.marca,
                    e.modelo
                FROM omnora.historico_equipamentos he
                LEFT JOIN omnora.equipamentos e ON e.id = he.equipamento_id
                WHERE he.user_id = %s
                ORDER BY he.data_equip DESC, he.hora_inicio DESC
            """, (user_id,))
            registros = cursor.fetchall()
            return _serializar_historico_equipamento_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_equipamento(equipamento_id):
        """Lista histórico de um equipamento"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT
                    he.*,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.historico_equipamentos he
                INNER JOIN omnora.users u ON he.user_id = u.id
                WHERE he.equipamento_id = %s
                ORDER BY he.data_equip DESC, he.hora_inicio DESC
            """, (equipamento_id,))
            registros = cursor.fetchall()
            return _serializar_historico_equipamento_lista(registros)
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def marcar_concluidos():
        """
        Marca agendamentos concluídos automaticamente.

        ✅ CORRIGIDO: a versão anterior só checava `hora_fim <= CURRENT_TIME`,
        sem considerar `hora_inicio`. Isso fazia agendamentos que atravessam
        a meia-noite (ex: 23:00 às 01:00) serem marcados como "Concluído"
        horas ANTES de sequer começarem — já que `hora_fim` (01:00) é um
        valor de TIME menor que praticamente qualquer horário do dia.

        Também foi adicionada a condição para dias anteriores
        (`data_equip < CURRENT_DATE`), que estava ausente: sem ela,
        agendamentos de dias passados que não foram processados no dia
        certo (ex: servidor fora do ar) ficavam presos em "Confirmado"
        para sempre.
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
               UPDATE omnora.historico_equipamentos
            SET status = 'Concluido'
            WHERE status = 'Confirmado'
              AND (
                    data_equip
                    + hora_fim
                    + CASE WHEN hora_fim < hora_inicio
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
    def atualizar_status_por_id(historicoEquip_id, status):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE omnora.historico_equipamentos
                SET status = %s::omnora.status_historico
                WHERE id = %s
            """, (status, historicoEquip_id))

            if cursor.rowcount == 0:
                raise ValueError("Registro de histórico não encontrado.")

            conn.commit()

            return cursor.rowcount

        except Exception:
            conn.rollback()
            logger.exception(
                "Erro ao atualizar status do histórico de equipamento. ID: %s",
                historicoEquip_id
            )
            raise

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
                SELECT id, status, equipamento_nome, criado_em
                FROM omnora.historico_equipamentos
                WHERE agendamento_id = %s
                ORDER BY criado_em DESC
                LIMIT 1
            """, (agendamento_id,))

            resultado = cursor.fetchone()
            resultado = _serializar_historico_equipamento(resultado)

            return resultado

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deletar(historicoEquip_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM omnora.historico_equipamentos
                WHERE id = %s
            """, (historicoEquip_id,))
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
    def buscar_proximos(minutos_antes=30, user_id=None):
        """
        Busca agendamentos de equipamentos próximos do horário de início.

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
                    ae.id AS agendamento_id,
                    ae.equipamento_id,
                    ae.data,
                    ae.hora_inicio,
                    ae.hora_fim,
                    ae.finalidade,
                    ae.status,
                    e.name AS equipamento_nome
                FROM omnora.pendentes_equipamentos p
                INNER JOIN omnora.agendamentos_equipamentos ae
                    ON ae.id = p.agendamento_id
                INNER JOIN omnora.equipamentos e
                    ON e.id = ae.equipamento_id
                WHERE LOWER(p.status) = 'confirmado'
                AND LOWER(ae.status) = 'confirmado'
                AND (
                        (ae.data + ae.hora_inicio)
                        BETWEEN CURRENT_TIMESTAMP
                        AND CURRENT_TIMESTAMP + (%s * INTERVAL '1 minute')
                )
            """

            parametros = [minutos_antes]

            if user_id is not None:
                query += " AND p.user_id = %s"
                parametros.append(user_id)

            query += " ORDER BY ae.data, ae.hora_inicio"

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
        Atualiza todos os campos editáveis de um registro de histórico (equipamento).
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.historico_equipamentos
                SET
                    equipamento_nome = %s,
                    data_equip = %s,
                    hora_inicio = %s,
                    hora_fim = %s,
                    finalidade = %s,
                    status = %s::omnora.status_historico
                WHERE id = %s
            """, (
                dados["equipamento_nome"],
                dados["data_equip"],
                dados["hora_inicio"],
                dados["hora_fim"],
                dados["finalidade"],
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
    def buscar_por_id_usuario(historico_id, user_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    he.id,
                    he.agendamento_id,
                    he.equipamento_id,
                    he.user_id,
                    he.equipamento_nome,
                    he.data_equip,
                    he.hora_inicio,
                    he.hora_fim,
                    he.finalidade,
                    he.status,
                    he.criado_em
                FROM omnora.historico_equipamentos he
                WHERE he.id = %s
                AND he.user_id = %s
            """, (historico_id, user_id))

            registro = cursor.fetchone()
            return _serializar_historico_equipamento(registro)

        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def cancelar_reserva(historico_id, user_id):
        """
        Cancela uma reserva de equipamento e sincroniza:
        - historico_equipamentos
        - agendamentos_equipamentos
        - pendentes_equipamentos

        Somente o proprietário pode cancelar.
        Todas as alterações são executadas na mesma transação.
        """

        if not user_id:
            raise ValueError("Usuário não autenticado.")

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            # Busca e bloqueia os registros relacionados.
            # O bloqueio também inclui a linha do equipamento,
            # coordenando o cancelamento com operações de reserva.
            cursor.execute("""
                SELECT
                    he.id AS historico_id,
                    he.agendamento_id,
                    he.user_id,
                    he.status AS historico_status,

                    ae.id AS agendamento_id_confirmacao,
                    ae.status AS agendamento_status,

                    p.id AS pendente_id,
                    p.status AS pendente_status,

                    e.id AS equipamento_id

                FROM omnora.historico_equipamentos he

                INNER JOIN omnora.agendamentos_equipamentos ae
                    ON ae.id = he.agendamento_id

                INNER JOIN omnora.pendentes_equipamentos p
                    ON p.agendamento_id = ae.id
                    AND p.user_id = he.user_id

                INNER JOIN omnora.equipamentos e
                    ON e.id = ae.equipamento_id

                WHERE he.id = %s

                FOR UPDATE OF he, ae, p, e
            """, (historico_id,))

            reserva = cursor.fetchone()

            if not reserva:
                raise ValueError(
                    "Histórico ou reserva relacionada não encontrada."
                )

            # Validação de propriedade diretamente no banco.
            if str(reserva["user_id"]) != str(user_id):
                raise PermissionError(
                    "Você não tem permissão para cancelar esta reserva."
                )

            # Normaliza os status para comparação.
            status_historico = str(
                reserva["historico_status"]
            ).strip().lower()

            status_agendamento = str(
                reserva["agendamento_status"]
            ).strip().lower()

            status_pendente = str(
                reserva["pendente_status"]
            ).strip().lower()

            # Só permite cancelar reservas confirmadas.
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
                UPDATE omnora.historico_equipamentos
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
                UPDATE omnora.agendamentos_equipamentos
                SET status = 'cancelado'
                WHERE id = %s
                  AND user_id = %s
                  AND LOWER(status) = 'confirmado'
            """, (
                reserva["agendamento_id"],
                user_id
            ))

            if cursor.rowcount != 1:
                raise ValueError(
                    "Não foi possível cancelar o agendamento."
                )

            # Atualiza a pendência.
            cursor.execute("""
                UPDATE omnora.pendentes_equipamentos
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

            # Confirma as três alterações de uma só vez.
            conn.commit()

            logger.info(
                "Reserva de equipamento cancelada. "
                "Histórico: %s | Agendamento: %s | Usuário: %s",
                historico_id,
                reserva["agendamento_id"],
                user_id
            )

            return {
                "historico_id": historico_id,
                "agendamento_id": reserva["agendamento_id"],
                "pendente_id": reserva["pendente_id"],
                "status": "cancelado"
            }

        except Exception:
            conn.rollback()
            logger.exception(
                "Erro ao cancelar reserva de equipamento. "
                "Histórico: %s",
                historico_id
            )
            raise

        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def inserir_com_cursor(cursor, dados: dict):
        """
        Insere um histórico utilizando uma conexão e transação
        já abertas por outro Repository.

        Não executa commit, rollback ou fecha a conexão.
        """

        campos_obrigatorios = [
            "agendamento_id",
            "equipamento_id",
            "user_id",
            "equipamento_nome",
            "data_equip",
            "hora_inicio",
            "hora_fim",
            "finalidade",
            "status"
        ]

        if not isinstance(dados, dict):
            raise ValueError("Os dados do histórico devem ser um dicionário.")

        for campo in campos_obrigatorios:
            if campo not in dados or dados[campo] is None:
                raise ValueError(
                    f"Campo obrigatório ausente ou nulo: {campo}"
                )

        parametros = (
            dados["agendamento_id"],
            dados["equipamento_id"],
            dados["user_id"],
            dados["equipamento_nome"],
            dados["data_equip"],
            dados["hora_inicio"],
            dados["hora_fim"],
            dados["finalidade"],
            dados["status"]
        )

        cursor.execute("""
            INSERT INTO omnora.historico_equipamentos (
                agendamento_id,
                equipamento_id,
                user_id,
                equipamento_nome,
                data_equip,
                hora_inicio,
                hora_fim,
                finalidade,
                status
            )
            VALUES (
                %s, %s, %s, %s, %s, %s, %s, %s,
                %s::omnora.status_historico
            )
            RETURNING id
        """, parametros)

        resultado = cursor.fetchone()

        if not resultado:
            raise ValueError("Não foi possível registrar o histórico.")

        return resultado["id"]