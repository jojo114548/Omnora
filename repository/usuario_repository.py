
from psycopg2.extras import RealDictCursor
from repository.database import get_connection


class UsuarioRepository:

    @staticmethod
    def listar():
        """Lista os usuários sem retornar suas senhas."""
        conn = get_connection()

        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT
                        id, name, email, cpf, rg, data_nascimento,
                        telefone, endereco, departamento, funcao,
                        role, image, status, created_at
                    FROM omnora.users
                    ORDER BY name
                """)

                return cursor.fetchall()

        finally:
            conn.close()

    @staticmethod
    def buscar_por_id(user_id):
        """
        Busca um usuário pelo ID.

        Atenção: contém o hash da senha para compatibilidade
        com os serviços de autenticação e alteração de senha.
        Nunca retorne esse resultado diretamente pela API.
        """
        conn = get_connection()

        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT
                        id, name, email, senha,
                        cpf, rg, data_nascimento,
                        telefone, endereco, departamento, funcao,
                        role, image, status, created_at, updated_at
                    FROM omnora.users
                    WHERE id = %s
                """, (user_id,))

                return cursor.fetchone()

        finally:
            conn.close()

    @staticmethod
    def buscar_por_email(email):
        """Busca usuário pelo e-mail para autenticação."""
        conn = get_connection()

        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT
                        id, name, email, senha,
                        cpf, rg, data_nascimento,
                        telefone, endereco, departamento, funcao,
                        role, image, status, created_at, updated_at
                    FROM omnora.users
                    WHERE LOWER(email) = LOWER(%s)
                    LIMIT 1
                """, (email,))

                return cursor.fetchone()

        finally:
            conn.close()

    @staticmethod
    def adicionar(usuario):
        """Cadastra um novo usuário."""
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO omnora.users (
                        id, name, email, cpf, rg, data_nascimento,
                        telefone, endereco, departamento, funcao,
                        role, image, status, senha
                    )
                    VALUES (
                        %s, %s, %s, %s, %s, %s, %s,
                        %s, %s, %s, %s, %s, %s, %s
                    )
                """, (
                    usuario.id,
                    usuario.name,
                    usuario.email,
                    usuario.cpf,
                    usuario.rg,
                    usuario.data_nascimento,
                    usuario.telefone,
                    usuario.endereco,
                    usuario.departamento,
                    usuario.funcao,
                    usuario.role,
                    usuario.image,
                    usuario.status,
                    usuario.senha
                ))

            conn.commit()
            return usuario.id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def atualizar(usuario_id, dados):
        """
        Atualiza somente os campos informados e permitidos.
        Os valores são parametrizados e os nomes das colunas
        são protegidos por uma lista de permissões.
        """

        colunas_permitidas = {
            "name",
            "email",
            "cpf",
            "rg",
            "data_nascimento",
            "telefone",
            "endereco",
            "departamento",
            "funcao",
            "role",
            "status",
            "image"
        }

        campos = {
            chave: valor
            for chave, valor in dados.items()
            if chave in colunas_permitidas
        }

        if not campos:
            raise ValueError("Nenhum campo válido para atualização.")

        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                set_clause = ", ".join(
                    f"{campo} = %s" for campo in campos
                )

                valores = list(campos.values())

                cursor.execute(f"""
                    UPDATE omnora.users
                    SET {set_clause},
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                """, valores + [usuario_id])

                if cursor.rowcount == 0:
                    raise ValueError("Usuário não encontrado.")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def deletar(usuario_id):
        """
        Exclui um usuário.

        A exclusão depende das constraints de chave estrangeira
        configuradas no banco de dados.
        """
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    DELETE FROM omnora.users
                    WHERE id = %s
                """, (usuario_id,))

                if cursor.rowcount == 0:
                    raise ValueError("Usuário não encontrado.")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def atualizar_senha(usuario_id, senha_hash):
        """Atualiza o hash da senha de um usuário."""
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    UPDATE omnora.users
                    SET senha = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE id = %s
                """, (senha_hash, usuario_id))

                if cursor.rowcount == 0:
                    raise ValueError("Usuário não encontrado.")

            conn.commit()

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()

    @staticmethod
    def email_em_uso(email, usuario_id):
        """Verifica se outro usuário já utiliza o e-mail."""
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT 1
                    FROM omnora.users
                    WHERE LOWER(email) = LOWER(%s)
                      AND id <> %s
                    LIMIT 1
                """, (email, usuario_id))

                return cursor.fetchone() is not None

        finally:
            conn.close()

    
    @staticmethod
    def cpf_em_uso(cpf, excluir_id=None):
        conn = get_connection()

        try:
            with conn.cursor() as cursor:
                query = """
                    SELECT EXISTS (
                        SELECT 1
                        FROM omnora.users
                        WHERE regexp_replace(cpf, '[^0-9]', '', 'g') = %s
                """

                parametros = [cpf]

                if excluir_id is not None:
                    query += " AND id <> %s"
                    parametros.append(excluir_id)

                query += ")"

                cursor.execute(query, parametros)
                resultado = cursor.fetchone()

                return resultado[0]

        finally:
            conn.close()

