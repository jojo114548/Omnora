

import re

from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import get_jwt_identity, jwt_required

from service.usuario_service import UsuarioService
from utils.upload_seguro import salvar_imagem, remover_imagem_antiga
from repository.usuario_repository import UsuarioRepository


usuario_bp = Blueprint("usuario", __name__)


def validar_email(email):
    if not isinstance(email, str):
        return False

    email = email.strip()

    if not email or len(email) > 254:
        return False

    padrao = (
        r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
        r"(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
        r"[A-Za-z]{2,63}$"
    )

    return bool(re.fullmatch(padrao, email))


def validar_senha(senha):
    if not isinstance(senha, str) or len(senha) < 8:
        return False, "A senha deve conter no mínimo 8 caracteres."

    if len(senha.encode("utf-8")) > 72:
        return False, "A senha não pode ultrapassar 72 bytes."

    if not re.search(r"[A-Za-z]", senha):
        return False, "A senha deve conter pelo menos uma letra."

    if not re.search(r"\d", senha):
        return False, "A senha deve conter pelo menos um número."

    if not re.search(r"[^A-Za-z0-9]", senha):
        return False, "A senha deve conter pelo menos um caractere especial."

    return True, None


def validar_cpf(cpf):
    if not isinstance(cpf, str):
        return False

    cpf = cpf.strip()

    return cpf.isdigit() and len(cpf) == 11


def usuario_e_admin():
    id_logado = get_jwt_identity()

    usuario = UsuarioRepository.buscar_por_id(id_logado)

    if not usuario:
        return False

    return str(usuario.get("role", "")).lower() == "admin"


def erro_interno(mensagem):
    current_app.logger.exception(mensagem)

    return jsonify({
        "erro": "Erro interno no servidor."
    }), 500


@usuario_bp.route("/usuarios/<id>", methods=["PUT"])
@jwt_required()
def editar_usuario(id):
    imagem_nova = None

    try:
        id_logado = get_jwt_identity()
        admin = usuario_e_admin()

        if str(id) != str(id_logado) and not admin:
            return jsonify({
                "erro": "Você não tem permissão para editar este usuário."
            }), 403

        usuario_atual = UsuarioRepository.buscar_por_id(id)

        if not usuario_atual:
            return jsonify({
                "erro": "Usuário não encontrado."
            }), 404

        campos_restritos = {"role", "status"}

        if not admin and campos_restritos.intersection(request.form.keys()):
            return jsonify({
                "erro": "Somente administradores podem alterar o nível de acesso e o status."
            }), 403

        name = request.form.get("name", usuario_atual.get("name"))

        if not isinstance(name, str) or not name.strip():
            return jsonify({
                "erro": "O nome é obrigatório."
            }), 400

        name = name.strip()

        if len(name) > 150:
            return jsonify({
                "erro": "O nome deve ter no máximo 150 caracteres."
            }), 400

        email = request.form.get("email", usuario_atual.get("email"))

        if not validar_email(email):
            return jsonify({
                "erro": "Informe um endereço de e-mail válido."
            }), 400

        email = email.strip().lower()

        cpf = request.form.get("cpf", usuario_atual.get("cpf"))

        if cpf and not validar_cpf(cpf):
            return jsonify({
                "erro": "CPF inválido. Informe 11 dígitos numéricos."
            }), 400

        role = usuario_atual.get("role")
        status = usuario_atual.get("status")

        if admin:

            if "role" in request.form:
                role = request.form.get("role")

                if role not in ["admin", "user"]:
                    return jsonify({
                        "erro": "Nível de acesso inválido."
                    }), 400

            if "status" in request.form:
                status = request.form.get("status")

                if status not in ["ativo", "inativo"]:
                    return jsonify({
                        "erro": "Status inválido."
                    }), 400

        data_nascimento = request.form.get(
            "data_nascimento",
            usuario_atual.get("data_nascimento")
        )

        campos_opcionais = {
            "rg": usuario_atual.get("rg"),
            "telefone": usuario_atual.get("telefone"),
            "endereco": usuario_atual.get("endereco"),
            "departamento": usuario_atual.get("departamento"),
            "funcao": usuario_atual.get("funcao")
        }

        for campo in campos_opcionais:
            if campo in request.form:
                campos_opcionais[campo] = request.form.get(campo)

        imagem = request.files.get("image")
        imagem_antiga = usuario_atual.get("image")
        image_path = imagem_antiga

        if imagem and imagem.filename:
            imagem_nova = salvar_imagem(imagem)
            image_path = imagem_nova

        dados = {
            "name": name,
            "email": email,
            "cpf": cpf,
            "rg": campos_opcionais["rg"],
            "data_nascimento": data_nascimento,
            "telefone": campos_opcionais["telefone"],
            "endereco": campos_opcionais["endereco"],
            "departamento": campos_opcionais["departamento"],
            "funcao": campos_opcionais["funcao"],
            "image": image_path
        }

        if admin:
            dados["role"] = role
            dados["status"] = status

        UsuarioService.atualizar(
            id,
            dados,
            pode_alterar_permissoes=admin
        )

        if imagem_nova and imagem_antiga:
            try:
                remover_imagem_antiga(imagem_antiga)
            except Exception:
                current_app.logger.exception(
                    "Não foi possível remover a imagem antiga."
                )

        return jsonify({
            "mensagem": "Usuário atualizado com sucesso."
        }), 200

    except ValueError as e:

        if imagem_nova:
            try:
                remover_imagem_antiga(imagem_nova)
            except Exception:
                current_app.logger.exception(
                    "Erro ao remover imagem após falha na atualização."
                )

        return jsonify({
            "erro": str(e)
        }), 400

    except Exception:

        if imagem_nova:
            try:
                remover_imagem_antiga(imagem_nova)
            except Exception:
                current_app.logger.exception(
                    "Erro ao remover imagem após falha."
                )

        return erro_interno("Erro ao editar usuário.")


@usuario_bp.route("/usuarios/<id>/senha", methods=["PUT"])
@jwt_required()
def alterar_senha(id):
    try:
        id_logado = get_jwt_identity()
        admin = usuario_e_admin()

        if str(id) != str(id_logado) and not admin:
            return jsonify({
                "erro": "Você não tem permissão para alterar esta senha."
            }), 403

        usuario = UsuarioRepository.buscar_por_id(id)

        if not usuario:
            return jsonify({
                "erro": "Usuário não encontrado."
            }), 404

        dados = request.get_json(silent=True)

        if not isinstance(dados, dict):
            return jsonify({
                "erro": "Informe os dados da alteração de senha."
            }), 400

        senha_atual = dados.get("senha_atual")
        senha_nova = dados.get("senha_nova")

        if not isinstance(senha_atual, str) or not senha_atual:
            return jsonify({
                "erro": "Informe a senha atual."
            }), 400

        if not isinstance(senha_nova, str) or not senha_nova:
            return jsonify({
                "erro": "Informe a nova senha."
            }), 400

        if senha_atual == senha_nova:
            return jsonify({
                "erro": "A nova senha deve ser diferente da senha atual."
            }), 400

        valida, mensagem = validar_senha(senha_nova)

        if not valida:
            return jsonify({
                "erro": mensagem
            }), 400

        UsuarioService.alterar_senha(
            id,
            senha_atual,
            senha_nova
        )

        return jsonify({
            "mensagem": "Senha alterada com sucesso."
        }), 200

    except ValueError as e:
        return jsonify({
            "erro": str(e)
        }), 400

    except Exception:
        return erro_interno("Erro ao alterar senha.")


@usuario_bp.route(
    "/usuarios/<id>/resetar-senha",
    methods=["POST"]
)
@jwt_required()
def resetar_senha(id):
    try:
        if not usuario_e_admin():
            return jsonify({
                "erro": "Somente administradores podem resetar senhas."
            }), 403

        usuario = UsuarioRepository.buscar_por_id(id)

        if not usuario:
            return jsonify({
                "erro": "Usuário não encontrado."
            }), 404

        UsuarioService.resetar_senha_padrao(id)

        return jsonify({
            "mensagem": "Senha resetada com sucesso."
        }), 200

    except ValueError as e:
        return jsonify({
            "erro": str(e)
        }), 400

    except Exception:
        return erro_interno("Erro ao resetar senha do usuário.")


@usuario_bp.route("/usuarios/<id>", methods=["DELETE"])
@jwt_required()
def deletar_usuario(id):
    try:
        id_logado = get_jwt_identity()

        if not usuario_e_admin():
            return jsonify({
                "erro": "Somente administradores podem excluir usuários."
            }), 403

        if str(id) == str(id_logado):
            return jsonify({
                "erro": "Você não pode excluir sua própria conta."
            }), 403

        usuario = UsuarioRepository.buscar_por_id(id)

        if not usuario:
            return jsonify({
                "erro": "Usuário não encontrado."
            }), 404

        UsuarioService.deletar(id)

        if usuario.get("image"):
            try:
                remover_imagem_antiga(usuario["image"])
            except Exception:
                current_app.logger.exception(
                    "Não foi possível remover a imagem do usuário excluído."
                )

        return jsonify({
            "mensagem": "Usuário removido com sucesso."
        }), 200

    except ValueError as e:
        return jsonify({
            "erro": str(e)
        }), 400

    except Exception:
        return erro_interno("Erro ao excluir usuário.")


@usuario_bp.route("/novo-usuario", methods=["POST"])
@jwt_required()
def novo_usuario():
    imagem_nova = None

    try:
        if not usuario_e_admin():
            return jsonify({
                "erro": "Você não tem permissão para cadastrar usuários."
            }), 403

        imagem = request.files.get("image")
        image_path = None

        if imagem and imagem.filename:
            imagem_nova = salvar_imagem(imagem)
            image_path = imagem_nova

        dados = {
            "name": request.form.get("name"),
            "email": request.form.get("email"),
            "cpf": request.form.get("cpf"),
            "rg": request.form.get("rg"),
            "data_nascimento": request.form.get("data_nascimento"),
            "telefone": request.form.get("telefone"),
            "endereco": request.form.get("endereco"),
            "departamento": request.form.get("departamento"),
            "funcao": request.form.get("funcao"),
            "role": request.form.get("role"),
            "status": request.form.get("status"),
            "senha": request.form.get("senha"),
            "image": image_path
        }

        if not isinstance(dados["name"], str) or not dados["name"].strip():
            return jsonify({
                "erro": "O nome é obrigatório."
            }), 400

        dados["name"] = dados["name"].strip()

        if len(dados["name"]) > 150:
            return jsonify({
                "erro": "O nome deve ter no máximo 150 caracteres."
            }), 400

        if not validar_email(dados["email"]):
            return jsonify({
                "erro": "Informe um endereço de e-mail válido."
            }), 400

        dados["email"] = dados["email"].strip().lower()

        if not validar_cpf(dados["cpf"]):
            return jsonify({
                "erro": "CPF inválido. Informe 11 dígitos numéricos."
            }), 400

        dados["cpf"] = dados["cpf"].strip()

        valida, mensagem = validar_senha(dados["senha"])

        if not valida:
            return jsonify({
                "erro": mensagem
            }), 400

        if dados["role"] not in ["admin", "user"]:
            return jsonify({
                "erro": "Nível de acesso inválido."
            }), 400

        if dados["status"] not in ["ativo", "inativo"]:
            return jsonify({
                "erro": "Status inválido."
            }), 400

        resultado = UsuarioService.cadastrar(dados)

        return jsonify({
            "mensagem": "Usuário cadastrado com sucesso.",
            "usuario": resultado
        }), 201

    except ValueError as e:

        if imagem_nova:
            try:
                remover_imagem_antiga(imagem_nova)
            except Exception:
                current_app.logger.exception(
                    "Erro ao remover imagem após falha no cadastro."
                )

        return jsonify({
            "erro": str(e)
        }), 400

    except Exception:

        if imagem_nova:
            try:
                remover_imagem_antiga(imagem_nova)
            except Exception:
                current_app.logger.exception(
                    "Erro ao remover imagem após falha no cadastro."
                )

        return erro_interno("Erro ao cadastrar usuário.")

