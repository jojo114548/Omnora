
import re
import bcrypt

from datetime import datetime

from repository.usuario_repository import UsuarioRepository
from model.usuarios import Usuario
from utils.validacoes import normalizar_cpf


class UsuarioService:

    @staticmethod
    def validar_email(email):
        if not email or not isinstance(email, str):
            return False

        email = email.strip()

        if len(email) > 254:
            return False

        padrao = (
            r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
            r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
            r"[A-Za-z]{2,63}$"
        )

        return bool(re.fullmatch(padrao, email))

    @staticmethod
    def validar_senha(senha):

        if not isinstance(senha, str) or not senha:
            raise ValueError("A senha é obrigatória.")

        if len(senha) < 8:
            raise ValueError(
                "A senha deve conter no mínimo 8 caracteres."
            )

        if len(senha.encode("utf-8")) > 72:
            raise ValueError(
                "A senha não pode ultrapassar 72 bytes."
            )

        if not re.search(r"[A-Za-z]", senha):
            raise ValueError(
                "A senha deve conter pelo menos uma letra."
            )

        if not re.search(r"\d", senha):
            raise ValueError(
                "A senha deve conter pelo menos um número."
            )

        if not re.search(r"[^A-Za-z0-9]", senha):
            raise ValueError(
                "A senha deve conter pelo menos um caractere especial."
            )

        return True

    @staticmethod
    def validar_cpf_unico(cpf, usuario_id=None):
        cpf = normalizar_cpf(cpf)

        if UsuarioRepository.cpf_em_uso(cpf, usuario_id):
            raise ValueError("Este CPF já está cadastrado.")

        return cpf

    @staticmethod
    def listar():
        return UsuarioRepository.listar()

    @staticmethod
    def cadastrar(dados):

        if not isinstance(dados, dict):
            raise ValueError("Dados do usuário inválidos.")

        dados = dados.copy()

        campos_obrigatorios = [
            "name",
            "email",
            "senha",
            "cpf",
            "data_nascimento"
        ]

        for campo in campos_obrigatorios:
            if not dados.get(campo):
                raise ValueError(
                    f"Campo obrigatório ausente: {campo}"
                )

        if not isinstance(dados["name"], str):
            raise ValueError("Nome inválido.")

        dados["name"] = dados["name"].strip()

        if not dados["name"]:
            raise ValueError("O nome é obrigatório.")

        if len(dados["name"]) > 150:
            raise ValueError("Nome muito longo.")

        if not isinstance(dados["email"], str):
            raise ValueError("Endereço de e-mail inválido.")

        dados["email"] = dados["email"].strip().lower()

        if not UsuarioService.validar_email(dados["email"]):
            raise ValueError("Endereço de e-mail inválido.")

        if UsuarioRepository.buscar_por_email(dados["email"]):
            raise ValueError("Este e-mail já está cadastrado.")

        cpf = UsuarioService.validar_cpf_unico(
            dados.get("cpf")
        )

        dados["cpf"] = cpf

        data = dados.get("data_nascimento")

        if isinstance(data, str):
            try:
                dados["data_nascimento"] = datetime.strptime(
                    data, "%Y-%m-%d"
                ).date()

            except ValueError:
                raise ValueError("Data de nascimento inválida.")

        elif not isinstance(data, datetime) and not hasattr(data, "year"):
            raise ValueError("Data de nascimento inválida.")

        UsuarioService.validar_senha(dados["senha"])

        dados["senha"] = bcrypt.hashpw(
            dados["senha"].encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        dados["role"] = "user"
        dados["status"] = "ativo"

        opcionais = [
            "rg",
            "telefone",
            "endereco",
            "departamento",
            "funcao",
            "image"
        ]

        for campo in opcionais:
            dados.setdefault(campo, None)

        usuario = Usuario(**dados)

        UsuarioRepository.adicionar(usuario)

        return {
            "id": usuario.id,
            "name": usuario.name,
            "email": usuario.email
        }

    @staticmethod
    def atualizar(
        usuario_id,
        dados,
        pode_alterar_permissoes=False
    ):

        if not usuario_id:
            raise ValueError("ID do usuário é obrigatório.")

        if not isinstance(dados, dict):
            raise ValueError("Dados de atualização inválidos.")

        usuario_atual = UsuarioRepository.buscar_por_id(usuario_id)

        if not usuario_atual:
            raise ValueError("Usuário não encontrado.")

        dados = dados.copy()

        campos_permitidos = {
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

        campos_invalidos = set(dados.keys()) - campos_permitidos

        if campos_invalidos:
            raise ValueError(
                "Existem campos inválidos na atualização."
            )

        if not pode_alterar_permissoes:
            if {"role", "status"}.intersection(dados):
                raise ValueError(
                    "Somente administradores podem alterar role e status."
                )

        if "name" in dados:

            if not isinstance(dados["name"], str):
                raise ValueError("Nome inválido.")

            dados["name"] = dados["name"].strip()

            if not dados["name"]:
                raise ValueError("O nome é obrigatório.")

            if len(dados["name"]) > 150:
                raise ValueError("Nome muito longo.")

        if "email" in dados:

            if not isinstance(dados["email"], str):
                raise ValueError("Endereço de e-mail inválido.")

            email = dados["email"].strip().lower()

            if not UsuarioService.validar_email(email):
                raise ValueError("Endereço de e-mail inválido.")

            if UsuarioRepository.email_em_uso(email, usuario_id):
                raise ValueError("Este e-mail já está cadastrado.")

            dados["email"] = email

        if "cpf" in dados:

            cpf = UsuarioService.validar_cpf_unico(
                dados["cpf"],
                usuario_id=usuario_id
            )

            dados["cpf"] = cpf

        if "data_nascimento" in dados:

            data = dados["data_nascimento"]

            if isinstance(data, str):

                try:
                    dados["data_nascimento"] = datetime.strptime(
                        data, "%Y-%m-%d"
                    ).date()

                except ValueError:
                    raise ValueError("Data de nascimento inválida.")

            elif data is None:
                raise ValueError(
                    "A data de nascimento é obrigatória."
                )

        if "rg" in dados and dados["rg"] is not None:

            if not isinstance(dados["rg"], str):
                dados["rg"] = str(dados["rg"])

            dados["rg"] = dados["rg"].strip()

            if len(dados["rg"]) > 20:
                raise ValueError("RG muito longo.")

        if "telefone" in dados and dados["telefone"] is not None:

            if not isinstance(dados["telefone"], str):
                raise ValueError("Telefone inválido.")

            dados["telefone"] = dados["telefone"].strip()

            if len(dados["telefone"]) > 20:
                raise ValueError("Telefone muito longo.")

        if "role" in dados:

            if dados["role"] not in ["admin", "user"]:
                raise ValueError("Nível de acesso inválido.")

        if "status" in dados:

            if dados["status"] not in ["ativo", "inativo"]:
                raise ValueError("Status inválido.")

        if dados.get("image") is None:
            dados.pop("image", None)

        if not dados:
            raise ValueError(
                "Nenhum dado foi informado para atualização."
            )

        UsuarioRepository.atualizar(usuario_id, dados)

        return True

    @staticmethod
    def deletar(usuario_id):

        if not usuario_id:
            raise ValueError("ID do usuário é obrigatório.")

        usuario = UsuarioRepository.buscar_por_id(usuario_id)

        if not usuario:
            raise ValueError("Usuário não encontrado.")

        UsuarioRepository.deletar(usuario_id)

        return True

    @staticmethod
    def autenticar(email, senha):

        if not email or not senha:
            return None

        email = email.strip().lower()

        usuario = UsuarioRepository.buscar_por_email(email)

        if not usuario:
            return None

        if usuario.get("status") != "ativo":
            return None

        senha_hash = usuario.get("senha")

        if (
            not senha_hash
            or not isinstance(senha_hash, str)
            or not senha_hash.startswith("$2")
        ):
            return None

        try:

            if bcrypt.checkpw(
                senha.encode("utf-8"),
                senha_hash.encode("utf-8")
            ):
                return usuario

        except (ValueError, TypeError):
            return None

        return None

    @staticmethod
    def alterar_senha(usuario_id, senha_atual, senha_nova):

        if not usuario_id or not senha_atual or not senha_nova:
            raise ValueError("Todos os campos são obrigatórios.")

        usuario = UsuarioRepository.buscar_por_id(usuario_id)

        if not usuario:
            raise ValueError("Usuário não encontrado.")

        senha_hash_atual = usuario.get("senha")

        if not senha_hash_atual:
            raise ValueError(
                "Não foi possível validar a senha atual."
            )

        try:

            senha_correta = bcrypt.checkpw(
                senha_atual.encode("utf-8"),
                senha_hash_atual.encode("utf-8")
            )

        except (ValueError, TypeError):
            raise ValueError("Hash de senha inválido.")

        if not senha_correta:
            raise ValueError("Senha atual incorreta.")

        if senha_atual == senha_nova:
            raise ValueError(
                "A nova senha deve ser diferente da senha atual."
            )

        UsuarioService.validar_senha(senha_nova)

        senha_hash = bcrypt.hashpw(
            senha_nova.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        UsuarioRepository.atualizar_senha(
            usuario_id,
            senha_hash
        )

        return True

    @staticmethod
    def resetar_senha_padrao(usuario_id):

        if not usuario_id:
            raise ValueError("Usuário é obrigatório.")

        usuario = UsuarioRepository.buscar_por_id(usuario_id)

        if not usuario:
            raise ValueError("Usuário não encontrado.")

        cpf = usuario.get("cpf")

        if not cpf or len(cpf) < 4:
            raise ValueError("CPF inválido para gerar senha padrão.")

        ultimos_4 = cpf[-4:]

        senha_padrao = f"User#{ultimos_4}"

        senha_hash = bcrypt.hashpw(
            senha_padrao.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        UsuarioRepository.atualizar_senha(
            usuario_id,
            senha_hash
        )

        return True
