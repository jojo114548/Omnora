
from datetime import datetime, time

from psycopg2.extras import RealDictCursor

from repository.database import get_connection


class AgendamentoEquipamentoRepository:

    STATUS_VALIDOS = (
        "pendente",
        "confirmado",
        "rejeitado",
        "cancelado"
    )

    @staticmethod
    def _normalizar_status(status):
        status = str(status or "").strip().lower()

        if status not in AgendamentoEquipamentoRepository.STATUS_VALIDOS:
            raise ValueError("Status de agendamento inválido.")

        return status

    @staticmethod
    def _validar_intervalo(hora_inicio, hora_fim):
        """
        Valida e converte os horários para objetos time.
        """

        def converter(valor):
            if isinstance(valor, time):
                return valor

            if isinstance(valor, str):
                for formato in ("%H:%M", "%H:%M:%S"):
                    try:
                        return datetime.strptime(valor, formato).time()
                    except ValueError:
                        continue

            raise ValueError("Horário inválido. Utilize HH:MM.")

        inicio = converter(hora_inicio)
        fim = converter(hora_fim)

        if inicio >= fim:
            raise ValueError(
                "O horário de início deve ser anterior ao horário de término."
            )

        return inicio, fim

    @staticmethod
    def _validar_dados(agendamento):
        """
        Valida os campos obrigatórios do agendamento.
        """

        if not isinstance(agendamento, dict):
            raise ValueError("Dados do agendamento inválidos.")

        equipamento_id = agendamento.get("equipamento_id")
        user_id = agendamento.get("user_id")
        data = agendamento.get("data")
        finalidade = agendamento.get("finalidade")

        if not equipamento_id:
            raise ValueError("Equipamento não informado.")

        if not user_id:
            raise ValueError("Usuário não informado.")

        if not data:
            raise ValueError("Data não informada.")

        if not finalidade or not str(finalidade).strip():
            raise ValueError("A finalidade é obrigatória.")

        try:
            equipamento_id = int(equipamento_id)

            if equipamento_id <= 0:
                raise ValueError

        except (ValueError, TypeError):
            raise ValueError("ID do equipamento inválido.")

        hora_inicio, hora_fim = (
            AgendamentoEquipamentoRepository._validar_intervalo(
                agendamento.get("hora_inicio"),
                agendamento.get("hora_fim")
            )
        )

        status = AgendamentoEquipamentoRepository._normalizar_status(
            agendamento.get("status", "pendente")
        )

        return {
            "equipamento_id": equipamento_id,
            "user_id": user_id,
            "data": data,
            "hora_inicio": hora_inicio,
            "hora_fim": hora_fim,
            "finalidade": str(finalidade).strip(),
            "status": status
        }

    @staticmethod
    def _bloquear_equipamento(cursor, equipamento_id):
        """
        Bloqueia a linha do equipamento durante a operação.

        Isso evita que duas transações reservem simultaneamente
        a última unidade disponível.
        """

        cursor.execute("""
            SELECT id, quantidade_disponivel
            FROM omnora.equipamentos
            WHERE id = %s
            FOR UPDATE
        """, (equipamento_id,))

        equipamento = cursor.fetchone()

        if not equipamento:
            raise ValueError("Equipamento não encontrado.")

        quantidade = equipamento["quantidade_disponivel"]

        if quantidade is None or quantidade <= 0:
            raise ValueError(
                "Este equipamento não possui unidades disponíveis."
            )

        return quantidade

    @staticmethod
    def _contar_reservas_sobrepostas(
        cursor,
        equipamento_id,
        data,
        hora_inicio,
        hora_fim,
        agendamento_id=None
    ):
        """
        Conta as reservas que se sobrepõem ao período solicitado.

        Reservas rejeitadas e canceladas não ocupam unidades.
        """

        sql = """
            SELECT COUNT(*) AS total
            FROM omnora.agendamentos_equipamentos
            WHERE equipamento_id = %s
              AND data = %s
              AND LOWER(COALESCE(status, '')) NOT IN (
                  'rejeitado',
                  'cancelado'
              )
              AND hora_inicio < %s
              AND hora_fim > %s
        """

        parametros = [
            equipamento_id,
            data,
            hora_fim,
            hora_inicio
        ]

        if agendamento_id is not None:
            sql += " AND id <> %s"
            parametros.append(agendamento_id)

        cursor.execute(sql, tuple(parametros))

        resultado = cursor.fetchone()

        return resultado["total"]

    @staticmethod
    def _verificar_capacidade(
        cursor,
        equipamento_id,
        data,
        hora_inicio,
        hora_fim,
        quantidade_disponivel,
        agendamento_id=None
    ):
        """
        Verifica se ainda existe unidade disponível no horário.
        """

        reservas = (
            AgendamentoEquipamentoRepository
            ._contar_reservas_sobrepostas(
                cursor,
                equipamento_id,
                data,
                hora_inicio,
                hora_fim,
                agendamento_id
            )
        )

        if reservas >= quantidade_disponivel:
            raise ValueError(
                "Não há unidades disponíveis deste equipamento "
                "para o período solicitado."
            )

    @staticmethod
    def inserir(agendamento: dict):
        """
        Insere um novo agendamento de equipamento.

        A validação de estoque, o bloqueio do equipamento e a
        inserção acontecem na mesma transação.
        """

        dados = AgendamentoEquipamentoRepository._validar_dados(
            agendamento
        )

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            quantidade_disponivel = (
                AgendamentoEquipamentoRepository._bloquear_equipamento(
                    cursor,
                    dados["equipamento_id"]
                )
            )

            AgendamentoEquipamentoRepository._verificar_capacidade(
                cursor,
                dados["equipamento_id"],
                dados["data"],
                dados["hora_inicio"],
                dados["hora_fim"],
                quantidade_disponivel
            )

            cursor.execute("""
                INSERT INTO omnora.agendamentos_equipamentos
                (
                    equipamento_id,
                    user_id,
                    data,
                    hora_inicio,
                    hora_fim,
                    finalidade,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                dados["equipamento_id"],
                dados["user_id"],
                dados["data"],
                dados["hora_inicio"],
                dados["hora_fim"],
                dados["finalidade"],
                dados["status"]
            ))

            resultado = cursor.fetchone()
            agendamento_id = resultado["id"]

            conn.commit()

            return agendamento_id

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def existe_conflito(
        equipamento_id,
        data,
        hora_inicio,
        hora_fim,
        agendamento_id=None
    ):
        """
        Verifica se a capacidade do equipamento já está ocupada
        no período solicitado.

        Este método é apenas consultivo. A garantia contra
        concorrência acontece dentro de inserir().
        """

        hora_inicio, hora_fim = (
            AgendamentoEquipamentoRepository._validar_intervalo(
                hora_inicio,
                hora_fim
            )
        )

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT quantidade_disponivel
                FROM omnora.equipamentos
                WHERE id = %s
            """, (equipamento_id,))

            equipamento = cursor.fetchone()

            if not equipamento:
                raise ValueError("Equipamento não encontrado.")

            quantidade_disponivel = equipamento["quantidade_disponivel"]

            if quantidade_disponivel is None or quantidade_disponivel <= 0:
                return True

            reservas = (
                AgendamentoEquipamentoRepository
                ._contar_reservas_sobrepostas(
                    cursor,
                    equipamento_id,
                    data,
                    hora_inicio,
                    hora_fim,
                    agendamento_id
                )
            )

            return reservas >= quantidade_disponivel

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def buscar_por_id(agendamento_id):
        """Busca um agendamento de equipamento pelo ID."""

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    ae.*,
                    e.name AS equipamento_nome,
                    e.categoria,
                    e.marca,
                    e.modelo,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.agendamentos_equipamentos ae
                JOIN omnora.equipamentos e
                    ON e.id = ae.equipamento_id
                JOIN omnora.users u
                    ON u.id = ae.user_id
                WHERE ae.id = %s
            """, (agendamento_id,))

            return cursor.fetchone()

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_equipamento(equipamento_id):
        """Lista os agendamentos de um equipamento."""

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    ae.*,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.agendamentos_equipamentos ae
                JOIN omnora.users u
                    ON u.id = ae.user_id
                WHERE ae.equipamento_id = %s
                ORDER BY ae.data DESC, ae.hora_inicio DESC
            """, (equipamento_id,))

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_usuario(user_id):
        """Lista os agendamentos realizados por um usuário."""

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    ae.*,
                    e.name AS equipamento_nome,
                    e.categoria,
                    e.marca
                FROM omnora.agendamentos_equipamentos ae
                JOIN omnora.equipamentos e
                    ON e.id = ae.equipamento_id
                WHERE ae.user_id = %s
                ORDER BY ae.data DESC, ae.hora_inicio DESC
            """, (user_id,))

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_todos():
        """Lista todos os agendamentos de equipamentos."""

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    ae.*,
                    e.name AS equipamento_nome,
                    e.categoria,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.agendamentos_equipamentos ae
                JOIN omnora.equipamentos e
                    ON e.id = ae.equipamento_id
                JOIN omnora.users u
                    ON u.id = ae.user_id
                ORDER BY ae.data DESC, ae.hora_inicio DESC
            """)

            return cursor.fetchall()

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar_status(agendamento_id, status):
        """Atualiza o status do agendamento."""

        status = AgendamentoEquipamentoRepository._normalizar_status(
            status
        )

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                UPDATE omnora.agendamentos_equipamentos
                SET status = %s
                WHERE id = %s
            """, (status, agendamento_id))

            if cursor.rowcount == 0:
                raise ValueError("Agendamento não encontrado.")

            conn.commit()

            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deletar(agendamento_id):
        """Deleta um agendamento de equipamento."""

        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                DELETE FROM omnora.agendamentos_equipamentos
                WHERE id = %s
                RETURNING id
            """, (agendamento_id,))

            resultado = cursor.fetchone()

            if not resultado:
                raise ValueError("Agendamento não encontrado.")

            conn.commit()

            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def inserir_com_pendente(agendamento: dict):
        """
        Cria o agendamento e sua pendência na mesma transação.

        Se qualquer INSERT falhar, ambos serão desfeitos.
        """

        dados = AgendamentoEquipamentoRepository._validar_dados(
            agendamento
        )

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            # 1. Bloqueia o equipamento para evitar concorrência no estoque.
            quantidade_disponivel = (
                AgendamentoEquipamentoRepository._bloquear_equipamento(
                    cursor,
                    dados["equipamento_id"]
                )
            )

            # 2. Verifica a quantidade de reservas simultâneas.
            AgendamentoEquipamentoRepository._verificar_capacidade(
                cursor,
                dados["equipamento_id"],
                dados["data"],
                dados["hora_inicio"],
                dados["hora_fim"],
                quantidade_disponivel
            )

            # 3. Insere o agendamento.
            cursor.execute("""
                INSERT INTO omnora.agendamentos_equipamentos (
                    equipamento_id,
                    user_id,
                    data,
                    hora_inicio,
                    hora_fim,
                    finalidade,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                dados["equipamento_id"],
                dados["user_id"],
                dados["data"],
                dados["hora_inicio"],
                dados["hora_fim"],
                dados["finalidade"],
                dados["status"]
            ))

            agendamento_id = cursor.fetchone()["id"]

            # 4. Insere a pendência usando a MESMA conexão.
            cursor.execute("""
                INSERT INTO omnora.pendentes_equipamentos (
                    agendamento_id,
                    user_id,
                    status
                )
                VALUES (%s, %s, %s)
                RETURNING id
            """, (
                agendamento_id,
                dados["user_id"],
                dados["status"]
            ))

            pendente_id = cursor.fetchone()["id"]

            # 5. Confirma as duas operações juntas.
            conn.commit()

            return {
                "agendamento_id": agendamento_id,
                "pendente_id": pendente_id
            }

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()