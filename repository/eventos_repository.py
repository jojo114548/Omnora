from psycopg2.extras import RealDictCursor
from repository.database import get_connection

from psycopg2.errors import UniqueViolation


MESES_ABREV_PT = {
    1: "JAN", 2: "FEV", 3: "MAR", 4: "ABR",
    5: "MAI", 6: "JUN", 7: "JUL", 8: "AGO",
    9: "SET", 10: "OUT", 11: "NOV", 12: "DEZ"
}

class EventosRepository:

    @staticmethod
    def listar():
         
        EventosRepository.atualizar_eventos_vencidos()  # ← conclui os vencidos antes de listar

        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT 
                    e.id,
                    e.titulo,
                    e.data_evento,
                    e.hora_evento,
                    e.localizacao,
                    e.descricao,
                    e.participantes,
                    e.capacidade,
                    e.instrutor,
                    e.tipo,
                    e.image,
                    e.ambiente_id,
                    e.created_at,
                      e.status,
                    a.name AS ambiente_nome,
                    a.capacidade AS ambiente_capacidade,
                    a.type AS ambiente_tipo
                FROM omnora.eventos e
                LEFT JOIN omnora.ambientes a ON e.ambiente_id = a.id
                ORDER BY e.data_evento DESC, e.hora_evento DESC
            """)

            eventos = cursor.fetchall()

            # Converte campos do tipo time (ex: hora_evento) para string,
                        # e monta o badge de data (dia + mês abreviado)
            for evento in eventos:
                if evento.get("hora_evento") is not None:
                    evento["hora_evento"] = evento["hora_evento"].isoformat()
                if evento.get("data_evento") is not None:
                    data_obj = evento["data_evento"]  # ainda é um date aqui
                    evento["data_evento_iso"] = data_obj.isoformat()  # ex: "2026-07-22"
                    evento["data_evento_dia"] = f"{data_obj.day:02d}"
                    evento["data_evento_mes"] = MESES_ABREV_PT[data_obj.month]
                    evento["data_evento"] = data_obj.strftime("%d/%m/%Y")  # formato de exibição pt-BR

            return eventos
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def buscar_por_id(id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT 
                    e.id,
                    e.titulo,
                    e.data_evento,
                    e.hora_evento,
                    e.localizacao,
                    e.descricao,
                    e.participantes,
                    e.capacidade,
                    e.instrutor,
                    e.tipo,
                    e.image,
                    e.ambiente_id,
                    e.created_at,
                      e.status,
                    a.name AS ambiente_nome,
                    a.capacidade AS ambiente_capacidade,
                    a.type AS ambiente_tipo,
                    a.localizacao AS ambiente_localizacao
                FROM omnora.eventos e
                LEFT JOIN omnora.ambientes a ON e.ambiente_id = a.id
                WHERE e.id = %s
            """, (id,))
            evento = cursor.fetchone()

            # Converte campos do tipo time (ex: hora_evento) para string,
            if evento:
                if evento.get("hora_evento") is not None:
                    evento["hora_evento"] = evento["hora_evento"].isoformat()
                if evento.get("data_evento") is not None:
                    evento["data_evento"] = evento["data_evento"].isoformat()

            return evento
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def inserir(dados):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO omnora.eventos
                (titulo, data_evento, hora_evento, localizacao, descricao,
                 participantes, capacidade, instrutor, tipo, image, ambiente_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING id
            """, (
                dados["titulo"],
                dados["data_evento"],
                dados["hora_evento"],
                dados["localizacao"],
                dados.get("descricao"),
                dados.get("participantes", 0),
                dados["capacidade"],
                dados.get("instrutor"),
                dados["tipo"],
                dados.get("image"),
                dados.get("ambiente_id")
            ))

            evento_id = cursor.fetchone()[0]
            conn.commit()
            return evento_id

        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar(id, dados):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Bloqueia o registro do evento durante a atualização.
            cursor.execute("""
                SELECT participantes, capacidade
                FROM omnora.eventos
                WHERE id = %s
                FOR UPDATE
            """, (id,))

            evento = cursor.fetchone()

            if not evento:
                raise ValueError("Evento não encontrado")

            participantes, capacidade_atual = evento

            try:
                nova_capacidade = int(dados["capacidade"])
            except (TypeError, ValueError):
                raise ValueError("A capacidade deve ser um número inteiro")

            if nova_capacidade <= 0:
                raise ValueError("A capacidade deve ser maior que zero")

            # Consulta a quantidade real de inscrições.
            cursor.execute("""
                SELECT COUNT(*)
                FROM omnora.inscricoes_eventos
                WHERE evento_id = %s
            """, (id,))

            total_inscritos = cursor.fetchone()[0]

            # Considera também o contador atual para evitar
            # reduzir a capacidade abaixo dos participantes registrados.
            total_participantes = max(participantes, total_inscritos)

            if nova_capacidade < total_participantes:
                raise ValueError(
                    f"A capacidade não pode ser menor que o número "
                    f"de participantes ({total_participantes})."
                )

            cursor.execute("""
                UPDATE omnora.eventos
                SET titulo = %s,
                    data_evento = %s,
                    hora_evento = %s,
                    localizacao = %s,
                    descricao = %s,
                    capacidade = %s,
                    instrutor = %s,
                    tipo = %s,
                    image = %s,
                    ambiente_id = %s
                WHERE id = %s
            """, (
                dados["titulo"],
                dados["data_evento"],
                dados["hora_evento"],
                dados["localizacao"],
                dados.get("descricao"),
                nova_capacidade,
                dados.get("instrutor"),
                dados["tipo"],
                dados.get("image"),
                dados.get("ambiente_id"),
                id
            ))

            conn.commit()
            return True

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()
    @staticmethod
    def deletar(id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM omnora.eventos WHERE id = %s", (id,))
            if cursor.rowcount == 0:
                raise ValueError("Evento não encontrado")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def usuario_ja_inscrito(evento_id, user_id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT id
                FROM omnora.inscricoes_eventos
                WHERE evento_id = %s AND user_id = %s
            """, (evento_id, user_id))
            return cursor.fetchone() is not None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def registrar_inscricao(evento_id, user_id):
        conn = get_connection()
        cursor = conn.cursor()

        try:
            # Bloqueia o evento durante a operação.
            # Outras inscrições ou alterações de capacidade
            # para esse evento terão que aguardar.
            cursor.execute("""
                SELECT participantes, capacidade
                FROM omnora.eventos
                WHERE id = %s
                FOR UPDATE
            """, (evento_id,))

            evento = cursor.fetchone()

            if not evento:
                raise ValueError("Evento não encontrado")

            participantes, capacidade = evento

            # Verifica se o usuário já está inscrito.
            cursor.execute("""
                SELECT 1
                FROM omnora.inscricoes_eventos
                WHERE evento_id = %s AND user_id = %s
                LIMIT 1
            """, (evento_id, user_id))

            if cursor.fetchone():
                raise ValueError("Usuário já inscrito neste evento")

            # Verifica a capacidade dentro da transação.
            if participantes >= capacidade:
                raise ValueError("Evento lotado")

            # Registra a inscrição.
            cursor.execute("""
                INSERT INTO omnora.inscricoes_eventos
                    (evento_id, user_id)
                VALUES (%s, %s)
            """, (evento_id, user_id))

            # Atualiza o contador na mesma transação.
            cursor.execute("""
                UPDATE omnora.eventos
                SET participantes = participantes + 1
                WHERE id = %s
            """, (evento_id,))

            conn.commit()
            return True

        except UniqueViolation:
            conn.rollback()
            raise ValueError("Usuário já inscrito neste evento")

        except Exception:
            conn.rollback()
            raise

        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def cancelar_inscricao(evento_id, user_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                DELETE FROM omnora.inscricoes_eventos
                WHERE evento_id = %s AND user_id = %s
            """, (evento_id, user_id))

            if cursor.rowcount == 0:
                raise ValueError("Inscrição não encontrada")

            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def incrementar_participantes(evento_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.eventos
                SET participantes = participantes + 1
                WHERE id = %s
            """, (evento_id,))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def decrementar_participantes(evento_id):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.eventos
                SET participantes = GREATEST(participantes - 1, 0)
                WHERE id = %s
            """, (evento_id,))
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_proximos():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT 
                    e.id,
                    e.titulo,
                    e.data_evento,
                    e.hora_evento,
                    e.localizacao,
                    e.descricao,
                    e.participantes,
                    e.capacidade,
                    e.instrutor,
                    e.tipo,
                    e.image,
                    a.name AS ambiente_nome,
                    a.capacidade AS ambiente_capacidade
                FROM omnora.eventos e
                LEFT JOIN omnora.ambientes a ON e.ambiente_id = a.id
                WHERE e.data_evento >= CURRENT_DATE
                ORDER BY e.data_evento ASC, e.hora_evento ASC
            """)
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_disponiveis():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        try:
            cursor.execute("""
                SELECT 
                    e.id,
                    e.titulo,
                    e.data_evento,
                    e.hora_evento,
                    e.localizacao,
                    e.descricao,
                    e.participantes,
                    e.capacidade,
                    e.instrutor,
                    e.tipo,
                    e.image,
                    a.name AS ambiente_nome,
                    (e.capacidade - e.participantes) AS vagas_disponiveis
                FROM omnora.eventos e
                LEFT JOIN omnora.ambientes a ON e.ambiente_id = a.id
                WHERE e.participantes < e.capacidade
                  AND e.data_evento >= CURRENT_DATE
                ORDER BY e.data_evento ASC, e.hora_evento ASC
            """)
            return cursor.fetchall()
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
                    e.id,
                    e.titulo,
                    e.data_evento,
                    e.hora_evento,
                    e.localizacao,
                    e.descricao,
                    e.participantes,
                    e.capacidade,
                    e.instrutor,
                    e.tipo,
                    e.image,
                    a.name AS ambiente_nome
                FROM omnora.eventos e
                LEFT JOIN omnora.ambientes a ON e.ambiente_id = a.id
                WHERE e.titulo ILIKE %s
                   OR e.descricao ILIKE %s
                   OR e.instrutor ILIKE %s
                ORDER BY e.data_evento DESC
            """, (f"%{termo}%", f"%{termo}%", f"%{termo}%"))
            return cursor.fetchall()
        finally:
            cursor.close()
            conn.close()


    @staticmethod
    def atualizar_eventos_vencidos():
        """
        Marca como 'Concluido' todo evento com status 'Ativo' cuja data
        já passou. Roda automaticamente sempre que os eventos são listados.
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.eventos
                SET status = 'Concluido'
                WHERE status = 'Ativo'
                AND data_evento < CURRENT_DATE
            """)
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar_status(id, status):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE omnora.eventos SET status = %s WHERE id = %s
            """, (status, id))
            if cursor.rowcount == 0:
                raise ValueError("Evento não encontrado")
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()