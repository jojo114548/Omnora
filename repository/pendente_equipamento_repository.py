from psycopg2.extras import RealDictCursor
from repository.database import get_connection


def _serializar_pendente(registro):
    """
    Converte campos do tipo date/time/timestamp em string,
    pois psycopg2 retorna objetos date/time/datetime que não são
    serializáveis por json.dumps nem pelo filtro |tojson do Jinja.
    """
    if not registro:
        return registro

    if registro.get("data") is not None:
        # Mantém uma versão ISO separada, pra usar em inputs de data no JS (se precisar)
        registro["data_iso"] = registro["data"].isoformat()
        # Formata a versão exibida na tabela para o padrão brasileiro
        registro["data"] = registro["data"].strftime("%d/%m/%Y")

    if registro.get("hora_inicio") is not None:
        registro["hora_inicio"] = registro["hora_inicio"].isoformat()  # ex: "14:30:00"

    if registro.get("hora_fim") is not None:
        registro["hora_fim"] = registro["hora_fim"].isoformat()

    if registro.get("created_at") is not None:
        registro["created_at"] = registro["created_at"].isoformat()  # ex: "2026-07-22T14:30:00"

    return registro


def _serializar_pendente_lista(registros):
    """Aplica _serializar_pendente em uma lista de registros."""
    for registro in registros:
        _serializar_pendente(registro)
    return registros


class PendenteEquipamentoRepository:

    @staticmethod
    def inserir(dados):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                INSERT INTO omnora.pendentes_equipamentos
                    (agendamento_id, user_id, status)
                VALUES (%s, %s, %s)
                RETURNING id
            """, (
                dados["agendamento_id"],
                dados["user_id"],
                dados["status"]
            ))

            pendente_id = cursor.fetchone()["id"]

            status = (dados.get("status") or "pendente").strip().lower()

            if status not in (
                "pendente",
                "confirmado",
                "rejeitado",
                "cancelado"
            ):
                raise ValueError("Status inválido.")
            conn.commit()

            return {
                "pendente_id": pendente_id,
                "agendamento_id": dados["agendamento_id"],
                "user_id": dados["user_id"],
                "status": dados["status"]
            }

        except Exception as e:
            conn.rollback()
            raise e

        finally:
            cursor.close()
            conn.close()

    
    @staticmethod
    def atualizar_status(pendente_id, status, dados_historico=None):
        """
        Atualiza a pendência e o agendamento na mesma transação.

        Ao ativar uma reserva, verifica novamente a quantidade
        disponível do equipamento.
        """

        status_normalizado = (
            status.strip().lower() if isinstance(status, str) else ""
        )

        status_validos = (
            "pendente",
            "confirmado",
            "rejeitado",
            "cancelado"
        )

        if status_normalizado not in status_validos:
            raise ValueError("Status inválido.")

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            # Busca e bloqueia os registros relacionados.
            cursor.execute("""
                SELECT
                    p.agendamento_id,
                    p.status AS status_pendente,
                    ae.equipamento_id,
                    ae.data,
                    ae.hora_inicio,
                    ae.hora_fim,
                    e.quantidade_disponivel
                FROM omnora.pendentes_equipamentos p
                JOIN omnora.agendamentos_equipamentos ae
                    ON ae.id = p.agendamento_id
                JOIN omnora.equipamentos e
                    ON e.id = ae.equipamento_id
                WHERE p.id = %s
                FOR UPDATE OF p, ae, e
            """, (pendente_id,))

            pendente = cursor.fetchone()

            if not pendente:
                raise ValueError("Pendente não encontrado.")

            status_atual = (
                str(pendente["status_pendente"] or "").strip().lower()
            )

            if status_atual != "pendente":
                raise ValueError(
                    "Esta solicitação já foi decidida anteriormente."
                )

            # Reservas pendentes e confirmadas ocupam estoque.
            if status_normalizado in ("pendente", "confirmado"):

                quantidade_disponivel = (
                    pendente["quantidade_disponivel"]
                )

                if quantidade_disponivel is None or quantidade_disponivel <= 0:
                    raise ValueError(
                        "Este equipamento não possui unidades disponíveis."
                    )

                # Conta somente outras reservas que ocupam o estoque.
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM omnora.agendamentos_equipamentos
                    WHERE equipamento_id = %s
                    AND data = %s
                    AND id <> %s
                    AND LOWER(COALESCE(status, '')) IN (
                        'pendente',
                        'confirmado'
                    )
                    AND hora_inicio < %s
                    AND hora_fim > %s
                """, (
                    pendente["equipamento_id"],
                    pendente["data"],
                    pendente["agendamento_id"],
                    pendente["hora_fim"],
                    pendente["hora_inicio"]
                ))

                total_reservas = cursor.fetchone()["total"]

                if total_reservas >= quantidade_disponivel:
                    raise ValueError(
                        "Não há unidades disponíveis deste equipamento "
                        "para o período solicitado."
                    )

            # Atualiza a pendência.
            cursor.execute("""
                UPDATE omnora.pendentes_equipamentos
                SET status = %s
                WHERE id = %s
            """, (status_normalizado, pendente_id))

            # Atualiza o agendamento.
            cursor.execute("""
                UPDATE omnora.agendamentos_equipamentos
                SET status = %s
                WHERE id = %s
            """, (
                status_normalizado,
                pendente["agendamento_id"]
            ))

            # Insere o histórico dentro da mesma transação, se solicitado.
            if dados_historico is not None:
                from repository.historico_equipamento_repository import (
                    HistoricoEquipamentoRepository
                )

                HistoricoEquipamentoRepository.inserir_com_cursor(
                    cursor,
                    dados_historico
                )

            conn.commit()

            return True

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
                    p.agendamento_id,
                    p.user_id,
                    p.status,

                    ae.equipamento_id,
                    ae.data,
                    ae.hora_inicio,
                    ae.hora_fim,
                    ae.finalidade,

                    e.name AS equipamento_nome,
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.pendentes_equipamentos p
                JOIN omnora.agendamentos_equipamentos ae 
                    ON ae.id = p.agendamento_id
                JOIN omnora.equipamentos e 
                    ON e.id = ae.equipamento_id
                JOIN omnora.users u
                    ON u.id = p.user_id
                WHERE p.id = %s
            """, (pendente_id,))

            resultado = cursor.fetchone()
            return _serializar_pendente(resultado)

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
                    p.created_at,

                    ae.equipamento_id,
                    ae.data,
                    ae.hora_inicio,
                    ae.hora_fim,
                    ae.finalidade,

                    e.name AS equipamento_nome,
                    e.categoria,
                    e.marca,
                    e.modelo,
                    
                    u.name AS usuario_nome,
                    u.email AS usuario_email
                FROM omnora.pendentes_equipamentos p
                JOIN omnora.agendamentos_equipamentos ae 
                    ON ae.id = p.agendamento_id
                JOIN omnora.equipamentos e 
                    ON e.id = ae.equipamento_id
                JOIN omnora.users u
                    ON u.id = p.user_id
                WHERE p.status = 'pendente'  -- ✅ Só mostra pendentes ativos
                ORDER BY ae.data DESC, ae.hora_inicio DESC
            """)

            registros = cursor.fetchall()
            return _serializar_pendente_lista(registros)

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_por_usuario(user_id):
        """Lista pendentes de um usuário específico"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    p.id AS pendente_id,
                    p.agendamento_id,
                    p.status,
                    p.created_at,

                    ae.data,
                    ae.hora_inicio,
                    ae.hora_fim,
                    ae.finalidade,

                    e.name AS equipamento_nome,
                    e.categoria
                FROM omnora.pendentes_equipamentos p
                JOIN omnora.agendamentos_equipamentos ae 
                    ON ae.id = p.agendamento_id
                JOIN omnora.equipamentos e 
                    ON e.id = ae.equipamento_id
                WHERE p.user_id = %s
                ORDER BY ae.data DESC, ae.hora_inicio DESC
            """, (user_id,))

            registros = cursor.fetchall()
            return _serializar_pendente_lista(registros)

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deletar(pendente_id):
        """Remove um pendente (cascata para agendamento)"""
        conn = get_connection()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                DELETE FROM omnora.pendentes_equipamentos
                WHERE id = %s
            """, (pendente_id,))

            if cursor.rowcount == 0:
                raise ValueError("Pendente não encontrado")

            conn.commit()

        except Exception as e:
            conn.rollback()
            raise e

        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def listar_finalizados_por_usuario(user_id):
        """Lista pendentes de equipamento já decididos (Confirmado/Rejeitado) do usuário."""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        try:
            cursor.execute("""
                SELECT
                    p.id AS pendente_id,
                    p.status,
                    e.name AS equipamento_nome,
                    ae.data,
                    ae.hora_inicio,
                    ae.hora_fim
                FROM omnora.pendentes_equipamentos p
                JOIN omnora.agendamentos_equipamentos ae ON ae.id = p.agendamento_id
                JOIN omnora.equipamentos e ON e.id = ae.equipamento_id
                WHERE p.user_id = %s
                AND LOWER(p.status) IN ('confirmado', 'rejeitado')
                ORDER BY p.id DESC
                LIMIT 20
            """, (user_id,))

            registros = cursor.fetchall()
            return _serializar_pendente_lista(registros)

        finally:
            cursor.close()
            conn.close()