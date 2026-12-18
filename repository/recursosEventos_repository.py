from psycopg2.extras import RealDictCursor
from repository.database import get_connection


class RecursosRepository:
    
    # ========== AMBIENTES ==========
    
    @staticmethod
    def listar_ambientes():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute("""
            SELECT * FROM omnora.ambientes 
            WHERE status = 'Disponivel' 
            ORDER BY name
        """)
        ambientes = cursor.fetchall()
        cursor.close()
        conn.close()
        return ambientes
    
    @staticmethod
    def buscar_ambiente_por_id(id):
        """Busca um ambiente específico por ID"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(
            "SELECT * FROM omnora.ambientes WHERE id = %s",
            (id,)
        )
        ambiente = cursor.fetchone()
        cursor.close()
        conn.close()
        return ambiente
    
    @staticmethod
    def verificar_disponibilidade_ambiente(ambiente_id, data_evento, hora_evento, ignorar_evento_id=None):
        """Verifica se o ambiente está disponível na data/hora especificada.
        
        Se ignorar_evento_id for informado, exclui esse evento da checagem de conflito
        (usado ao editar um evento, para não considerá-lo conflitante consigo mesmo).
        """
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        query = """
            SELECT COUNT(*) AS total 
            FROM omnora.eventos 
            WHERE ambiente_id = %s 
            AND data_evento = %s 
            AND hora_evento = %s
        """
        params = [ambiente_id, data_evento, hora_evento]

        if ignorar_evento_id is not None:
            query += " AND id != %s"
            params.append(ignorar_evento_id)

        cursor.execute(query, tuple(params))

        result = cursor.fetchone()
        cursor.close()
        conn.close()

        return result["total"] == 0
    
    # ========== EQUIPAMENTOS ==========
    
    @staticmethod
    def listar_equipamentos():
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute("""
            SELECT * FROM omnora.equipamentos 
            WHERE status = 'Disponivel' 
            ORDER BY name
        """)
        equipamentos = cursor.fetchall()
        cursor.close()
        conn.close()
        return equipamentos
    
    @staticmethod
    def buscar_equipamento_por_id(id):
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        cursor.execute(
            "SELECT * FROM omnora.equipamentos WHERE id = %s",
            (id,)
        )
        equipamento = cursor.fetchone()
        cursor.close()
        conn.close()
        return equipamento
        
    @staticmethod
    def verificar_disponibilidade_equipamento(equipamento_id, quantidade, data_evento, hora_evento, ignorar_evento_id=None):
        """Verifica se há equipamentos suficientes disponíveis.
        
        Se ignorar_evento_id for informado, exclui as reservas desse evento da soma
        de equipamentos já reservados (usado ao editar um evento).
        """
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)

        # Busca a quantidade disponível
        cursor.execute("""
            SELECT quantidade_disponivel 
            FROM omnora.equipamentos 
            WHERE id = %s
        """, (equipamento_id,))

        equipamento = cursor.fetchone()

        if not equipamento:
            cursor.close()
            conn.close()
            return False

        # Verifica quanto já está reservado para o mesmo horário
        query = """
            SELECT COALESCE(SUM(ee.quantidade), 0) AS reservado
            FROM omnora.eventos_equipamentos ee
            JOIN omnora.eventos e ON ee.evento_id = e.id
            WHERE ee.equipamento_id = %s
            AND e.data_evento = %s
            AND e.hora_evento = %s
        """
        params = [equipamento_id, data_evento, hora_evento]

        if ignorar_evento_id is not None:
            query += " AND e.id != %s"
            params.append(ignorar_evento_id)

        cursor.execute(query, tuple(params))

        result = cursor.fetchone()
        cursor.close()
        conn.close()

        disponivel = equipamento["quantidade_disponivel"] - result["reservado"]
        return disponivel >= quantidade
            
  
    
    @staticmethod
    def adicionar_equipamentos_evento(evento_id, equipamentos):
        """Adiciona equipamentos a um evento
        equipamentos: lista de dicts com {equipamento_id, quantidade}
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        for equip in equipamentos:
            cursor.execute("""
                INSERT INTO omnora.eventos_equipamentos 
                (evento_id, equipamento_id, quantidade)
                VALUES (%s, %s, %s)
            """, (
                evento_id,
                equip["equipamento_id"],
                equip["quantidade"]
            ))
        
        conn.commit()
        cursor.close()
        conn.close()
    
    @staticmethod
    def listar_equipamentos_evento(evento_id):
        """Lista todos os equipamentos de um evento"""
        conn = get_connection()
        cursor = conn.cursor(cursor_factory=RealDictCursor)
        
        cursor.execute("""
            SELECT 
                ee.id,
                ee.quantidade,
                e.id AS equipamento_id,
                e.name,
                e.descricao
            FROM omnora.eventos_equipamentos ee
            JOIN omnora.equipamentos e ON ee.equipamento_id = e.id
            WHERE ee.evento_id = %s
        """, (evento_id,))
        
        equipamentos = cursor.fetchall()
        cursor.close()
        conn.close()
        return equipamentos


    @staticmethod
    def remover_equipamentos_evento(evento_id):
        """Remove todos os equipamentos de um evento"""
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            DELETE FROM omnora.eventos_equipamentos 
            WHERE evento_id = %s
        """, (evento_id,))
        
        conn.commit()
        cursor.close()
        conn.close()

    @staticmethod
    def atualizar_equipamentos_evento(evento_id, equipamentos):
        """Atualiza os equipamentos vinculados a um evento.
        
        Remove todos os vínculos antigos e insere os novos.
        equipamentos: lista de dicts com {equipamento_id, quantidade}
        """
        conn = get_connection()
        cursor = conn.cursor()
        try:
            # Remove vínculos antigos
            cursor.execute("""
                DELETE FROM omnora.eventos_equipamentos
                WHERE evento_id = %s
            """, (evento_id,))

            # Insere os novos vínculos
            for equip in equipamentos:
                cursor.execute("""
                    INSERT INTO omnora.eventos_equipamentos
                    (evento_id, equipamento_id, quantidade)
                    VALUES (%s, %s, %s)
                """, (
                    evento_id,
                    equip["equipamento_id"],
                    equip["quantidade"]
                ))

            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()