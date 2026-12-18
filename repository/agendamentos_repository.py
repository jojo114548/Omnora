
from datetime import datetime, time
from psycopg2.extras import RealDictCursor

from repository.database import get_connection

class AgendamentosRepository:

    STATUS_VALIDOS = (
        "pendente",
        "confirmado",
        "rejeitado",
        "cancelado"
    )

    CAMPOS_PERMITIDOS = (
        "ambiente_id",
        "data",
        "hora_inicio",
        "hora_fim",
        "finalidade",
        "status"
    )

    # ==========================================================
    # VALIDAÇÕES E MÉTODOS AUXILIARES
    # ==========================================================

    @staticmethod
    def _normalizar_status(status):
        if status is None:
            raise ValueError("O status do agendamento é obrigatório")

        status = str(status).strip().lower()

        if status not in AgendamentosRepository.STATUS_VALIDOS:
            raise ValueError(
                f"Status inválido. Utilize: "
                f"{', '.join(AgendamentosRepository.STATUS_VALIDOS)}"
            )

        return status

    @staticmethod
    def _validar_intervalo(hora_inicio, hora_fim):
        """
        Valida o intervalo de horário.
        Aceita objetos time ou strings HH:MM / HH:MM:SS.
        """

        def converter_horario(valor):
            if isinstance(valor, time):
                return valor

            if isinstance(valor, str):
                for formato in ("%H:%M", "%H:%M:%S"):
                    try:
                        return datetime.strptime(
                            valor.strip(), formato
                        ).time()
                    except ValueError:
                        continue

            raise ValueError("Horário inválido")

        inicio = converter_horario(hora_inicio)
        fim = converter_horario(hora_fim)

        if inicio >= fim:
            raise ValueError(
                "O horário de término deve ser posterior ao horário de início"
            )

        return inicio, fim

    @staticmethod
    def _validar_campos_obrigatorios(agendamento):
        if not isinstance(agendamento, dict):
            raise ValueError("Dados do agendamento inválidos")

        campos_obrigatorios = (
            "ambiente_id",
            "data",
            "hora_inicio",
            "hora_fim"
        )

        for campo in campos_obrigatorios:
            if agendamento.get(campo) is None:
                raise ValueError(
                    f"Campo obrigatório ausente: {campo}"
                )

        try:
            ambiente_id = int(agendamento["ambiente_id"])
        except (TypeError, ValueError):
            raise ValueError("Identificador do ambiente inválido")

        if ambiente_id <= 0:
            raise ValueError("Identificador do ambiente inválido")

        inicio, fim = AgendamentosRepository._validar_intervalo(
            agendamento["hora_inicio"],
            agendamento["hora_fim"]
        )

        status = AgendamentosRepository._normalizar_status(
            agendamento.get("status", "pendente")
        )

        finalidade = agendamento.get("finalidade")

        if finalidade is not None:
            if not isinstance(finalidade, str):
                raise ValueError("Finalidade inválida")

            finalidade = finalidade.strip()

            if not finalidade:
                raise ValueError("Informe a finalidade do agendamento")

        return {
            "ambiente_id": ambiente_id,
            "data": agendamento["data"],
            "hora_inicio": inicio,
            "hora_fim": fim,
            "finalidade": finalidade,
            "status": status
        }

    @staticmethod
    def _existe_conflito_cursor(
        cursor,
        ambiente_id,
        data,
        hora_inicio,
        hora_fim,
        agendamento_id=None
    ):
        """
        Verifica conflito utilizando a conexão atual.

        A condição considera sobreposição real de horários.
        """

        query = """
            SELECT 1
            FROM omnora.agendamentos
            WHERE ambiente_id = %s
              AND data = %s
             AND COALESCE(status::TEXT, '') NOT IN (
                'rejeitado',
                'cancelado'
            )
              AND hora_inicio < %s
              AND hora_fim > %s
        """

        parametros = [
            ambiente_id,
            data,
            hora_fim,
            hora_inicio
        ]

        if agendamento_id is not None:
            query += " AND id <> %s"
            parametros.append(agendamento_id)

        query += " LIMIT 1"

        cursor.execute(query, parametros)

        return cursor.fetchone() is not None

    @staticmethod
    def _bloquear_ambientes(cursor, ambiente_ids):
        """
        Bloqueia as linhas dos ambientes em ordem crescente
        para reduzir condições de concorrência e deadlocks.
        """

        ids = sorted(set(ambiente_ids))

        for ambiente_id in ids:
            cursor.execute("""
                SELECT id
                FROM omnora.ambientes
                WHERE id = %s
                FOR UPDATE
            """, (ambiente_id,))

            if not cursor.fetchone():
                raise ValueError("Ambiente não encontrado")

    # ==========================================================
    # INSERIR
    # ==========================================================

    @staticmethod
    def inserir(agendamento):
        """
        Insere um novo agendamento de ambiente.

        O bloqueio do ambiente e a verificação de conflito
        acontecem na mesma transação do INSERT.
        """

        dados = AgendamentosRepository._validar_campos_obrigatorios(
            agendamento
        )

        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Impede inserções simultâneas conflitantes
            # quando todas utilizam este mesmo fluxo.
            AgendamentosRepository._bloquear_ambientes(
                cursor,
                [dados["ambiente_id"]]
            )

            conflito = AgendamentosRepository._existe_conflito_cursor(
                cursor,
                dados["ambiente_id"],
                dados["data"],
                dados["hora_inicio"],
                dados["hora_fim"]
            )

            if conflito:
                raise ValueError(
                    "Já existe um agendamento neste horário"
                )

            cursor.execute("""
                INSERT INTO omnora.agendamentos
                (
                    ambiente_id,
                    data,
                    hora_inicio,
                    hora_fim,
                    finalidade,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                dados["ambiente_id"],
                dados["data"],
                dados["hora_inicio"],
                dados["hora_fim"],
                dados["finalidade"],
                dados["status"]
            ))

            agendamento_id = cursor.fetchone()[0]

            conn.commit()

            return agendamento_id

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # VERIFICAR CONFLITO
    # ==========================================================

    @staticmethod
    def existe_conflito(
        ambiente_id,
        data,
        hora_inicio,
        hora_fim,
        agendamento_id=None
    ):
        """
        Consulta se existe conflito de horário.

        Método de consulta. Para inserir ou atualizar,
        utilize as operações transacionais do repository.
        """

        inicio, fim = AgendamentosRepository._validar_intervalo(
            hora_inicio,
            hora_fim
        )

        conn = get_connection()
        cursor = conn.cursor()

        try:
            return AgendamentosRepository._existe_conflito_cursor(
                cursor,
                ambiente_id,
                data,
                inicio,
                fim,
                agendamento_id
            )

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # LISTAR TODOS
    # ==========================================================

    @staticmethod
    def listar():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    a.id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    a.created_at,
                    a.updated_at,
                    amb.name AS ambiente_nome,
                    amb.type AS ambiente_tipo,
                    amb.localizacao,
                    amb.capacidade
                FROM omnora.agendamentos a
                INNER JOIN omnora.ambientes amb
                    ON a.ambiente_id = amb.id
                ORDER BY a.data DESC, a.hora_inicio ASC
            """)

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # LISTAR PENDENTES
    # ==========================================================

    @staticmethod
    def listar_pendentes():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    a.id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    a.created_at,
                    amb.name AS ambiente_nome,
                    amb.type AS ambiente_tipo,
                    amb.localizacao,
                    pa.user_id,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.agendamentos a
                INNER JOIN omnora.ambientes amb
                    ON a.ambiente_id = amb.id
                LEFT JOIN omnora.pendentes_ambientes pa
                    ON pa.agendamento_id = a.id
                LEFT JOIN omnora.users u
                    ON pa.user_id = u.id
                WHERE LOWER(a.status::TEXT) = 'pendente'
                ORDER BY a.created_at ASC
            """)

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # LISTAR CONFIRMADOS
    # ==========================================================

    @staticmethod
    def listar_confirmados():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    a.id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    a.created_at,
                    amb.name AS ambiente_nome,
                    amb.type AS ambiente_tipo,
                    amb.localizacao
                FROM omnora.agendamentos a
                INNER JOIN omnora.ambientes amb
                    ON a.ambiente_id = amb.id
                WHERE LOWER(a.status::TEXT) = 'confirmado'
                  AND a.data >= CURRENT_DATE
                ORDER BY a.data ASC, a.hora_inicio ASC
            """)

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # BUSCAR POR ID
    # ==========================================================

    @staticmethod
    def buscar_por_id(agendamento_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    a.id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    a.created_at,
                    a.updated_at,
                    amb.name AS ambiente_nome,
                    amb.type AS ambiente_tipo,
                    amb.localizacao,
                    amb.capacidade,
                    amb.image AS ambiente_image
                FROM omnora.agendamentos a
                INNER JOIN omnora.ambientes amb
                    ON a.ambiente_id = amb.id
                WHERE a.id = %s
            """, (agendamento_id,))

            return cursor.fetchone()

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # BUSCAR POR AMBIENTE
    # ==========================================================

    @staticmethod
    def buscar_por_ambiente(
        ambiente_id,
        data_inicio=None,
        data_fim=None
    ):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            query = """
                SELECT
                    id,
                    ambiente_id,
                    data,
                    hora_inicio,
                    hora_fim,
                    finalidade,
                    status,
                    created_at
                FROM omnora.agendamentos
                WHERE ambiente_id = %s
                  AND COALESCE(LOWER(a.status::TEXT), '') NOT IN (
                      'rejeitado',
                      'cancelado'
                  )
            """

            parametros = [ambiente_id]

            if data_inicio and data_fim:
                query += " AND data BETWEEN %s AND %s"
                parametros.extend([data_inicio, data_fim])

            query += " ORDER BY data, hora_inicio"

            cursor.execute(query, parametros)

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # BUSCAR POR DATA
    # ==========================================================

    @staticmethod
    def buscar_por_data(data):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    a.id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    amb.name AS ambiente_nome,
                    amb.type AS ambiente_tipo,
                    amb.localizacao
                FROM omnora.agendamentos a
                INNER JOIN omnora.ambientes amb
                    ON a.ambiente_id = amb.id
                WHERE a.data = %s
                  AND COALESCE(LOWER(a.status::TEXT), '') NOT IN (
                      'rejeitado',
                      'cancelado'
                  )
                ORDER BY a.hora_inicio
            """, (data,))

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # ATUALIZAR STATUS
    # ==========================================================

    @staticmethod
    def atualizar_status(agendamento_id, novo_status):
        status = AgendamentosRepository._normalizar_status(
            novo_status
        )

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE omnora.agendamentos
                SET status = %s,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
            """, (status, agendamento_id))

            if cursor.rowcount == 0:
                raise ValueError("Agendamento não encontrado")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # ATUALIZAR AGENDAMENTO
    # ==========================================================

    @staticmethod
    def atualizar(agendamento_id, agendamento):
        """
        Atualiza um agendamento existente.

        Permite atualizar finalidade/status isoladamente,
        sem exigir alteração de data ou horário.
        """

        if not isinstance(agendamento, dict):
            raise ValueError("Dados do agendamento inválidos")

        campos = []
        valores = []

        dados_permitidos = {
            campo: valor
            for campo, valor in agendamento.items()
            if campo in AgendamentosRepository.CAMPOS_PERMITIDOS
        }

        if not dados_permitidos:
            raise ValueError("Nenhum campo válido para atualizar")

        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Bloqueia o registro para impedir atualizações
            # concorrentes sobre o mesmo agendamento.
            cursor.execute("""
                SELECT
                    ambiente_id,
                    data,
                    hora_inicio,
                    hora_fim
                FROM omnora.agendamentos
                WHERE id = %s
                FOR UPDATE
            """, (agendamento_id,))

            atual = cursor.fetchone()

            if not atual:
                raise ValueError("Agendamento não encontrado")

            ambiente_atual, data_atual, inicio_atual, fim_atual = atual

            ambiente_id = dados_permitidos.get(
                "ambiente_id", ambiente_atual
            )

            try:
                ambiente_id = int(ambiente_id)
            except (TypeError, ValueError):
                raise ValueError("Identificador do ambiente inválido")

            if ambiente_id <= 0:
                raise ValueError("Identificador do ambiente inválido")

            data = dados_permitidos.get("data", data_atual)
            hora_inicio = dados_permitidos.get(
                "hora_inicio", inicio_atual
            )
            hora_fim = dados_permitidos.get(
                "hora_fim", fim_atual
            )

            inicio, fim = AgendamentosRepository._validar_intervalo(
                hora_inicio,
                hora_fim
            )

            # Se houver alteração de ambiente, bloqueia os dois
            # ambientes em ordem determinística.
            AgendamentosRepository._bloquear_ambientes(
                cursor,
                [ambiente_atual, ambiente_id]
            )

            alterou_reserva = any(
                campo in dados_permitidos
                for campo in (
                    "ambiente_id",
                    "data",
                    "hora_inicio",
                    "hora_fim"
                )
            )

            if alterou_reserva:
                conflito = AgendamentosRepository._existe_conflito_cursor(
                    cursor,
                    ambiente_id,
                    data,
                    inicio,
                    fim,
                    agendamento_id
                )

                if conflito:
                    raise ValueError(
                        "Conflito de horário com outro agendamento"
                    )

            for campo, valor in dados_permitidos.items():

                if campo == "ambiente_id":
                    valor = ambiente_id

                elif campo == "hora_inicio":
                    valor = inicio

                elif campo == "hora_fim":
                    valor = fim

                elif campo == "status":
                    valor = AgendamentosRepository._normalizar_status(
                        valor
                    )

                elif campo == "finalidade":
                    if not isinstance(valor, str) or not valor.strip():
                        raise ValueError("Finalidade inválida")

                    valor = valor.strip()

                campos.append(f"{campo} = %s")
                valores.append(valor)

            campos.append("updated_at = CURRENT_TIMESTAMP")
            valores.append(agendamento_id)

            query = f"""
                UPDATE omnora.agendamentos
                SET {', '.join(campos)}
                WHERE id = %s
            """

            cursor.execute(query, valores)

            conn.commit()

            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # DELETAR
    # ==========================================================

    @staticmethod
    def deletar(agendamento_id):
        """
        Deleta um agendamento.

        As pendências vinculadas devem ser removidas pela
        constraint ON DELETE CASCADE do PostgreSQL.
        """

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                DELETE FROM omnora.agendamentos
                WHERE id = %s
                RETURNING id
            """, (agendamento_id,))

            resultado = cursor.fetchone()

            if not resultado:
                raise ValueError("Agendamento não encontrado")

            conn.commit()

            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    # ==========================================================
    # AÇÕES DE STATUS
    # ==========================================================

    @staticmethod
    def confirmar(agendamento_id):
        AgendamentosRepository.atualizar_status(
            agendamento_id,
            "confirmado"
        )

    @staticmethod
    def rejeitar(agendamento_id):
        AgendamentosRepository.atualizar_status(
            agendamento_id,
            "rejeitado"
        )

    @staticmethod
    def cancelar(agendamento_id):
        AgendamentosRepository.atualizar_status(
            agendamento_id,
            "cancelado"
        )

    # ==========================================================
    # LISTAR POR PERÍODO
    # ==========================================================

    @staticmethod
    def listar_por_periodo(
        data_inicio,
        data_fim,
        status=None
    ):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            query = """
                SELECT
                    a.id,
                    a.ambiente_id,
                    a.data,
                    a.hora_inicio,
                    a.hora_fim,
                    a.finalidade,
                    a.status,
                    amb.name AS ambiente_nome,
                    amb.type AS ambiente_tipo
                FROM omnora.agendamentos a
                INNER JOIN omnora.ambientes amb
                    ON a.ambiente_id = amb.id
                WHERE a.data BETWEEN %s AND %s
            """

            parametros = [data_inicio, data_fim]

            if status:
                status = AgendamentosRepository._normalizar_status(
                    status
                )

                query += " AND LOWER(a.status::TEXT) = %s"
                parametros.append(status)

            query += " ORDER BY a.data, a.hora_inicio"

            cursor.execute(query, parametros)

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()