
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from service.usuario_service import UsuarioService
from flask_jwt_extended import (
    create_access_token, set_access_cookies, get_jwt_identity, jwt_required, unset_jwt_cookies, get_jwt
)
from service.ambientes_service import AmbientesService
from service.equipamento_service import EquipamentoService
from utils.upload_seguro import salvar_imagem, remover_imagem_antiga


equipamento_bp = Blueprint("equipamento", __name__)


@equipamento_bp.route('/equipamentos')
@jwt_required()
def equipamentos():
    try:
        logado = get_jwt()
        id_logado = get_jwt_identity()

        usuarios = UsuarioService.listar()
        equipamentos = EquipamentoService.listar()

        return render_template(
            'equipamentos.html',
            equipamentos=equipamentos,
            id_logado=id_logado,
            logado=logado,
            usuarios=usuarios
        )

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@equipamento_bp.route('/equipamento', methods=['POST'])
@jwt_required()
def cadastrar_equipamento():
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para cadastrar equipamentos."}), 403

        imagem = request.files.get("image")
        image_path = None

        if imagem and imagem.filename:
            image_path = salvar_imagem(imagem)

        quantidade_raw = request.form.get("quantidade_disponivel")

        try:
            quantidade = int(quantidade_raw)
        except (TypeError, ValueError):
            raise ValueError("Quantidade disponível inválida")

        dados = {
            "name": request.form.get("name"),
            "categoria": request.form.get("categoria"),
            "status": request.form.get("status") or "Disponivel",
            "descricao": request.form.get("descricao"),
            "marca": request.form.get("marca"),
            "modelo": request.form.get("modelo"),
            "condicao": request.form.get("condicao"),
            "quantidade_disponivel": quantidade,
            "image": image_path,
            "especificacoes": request.form.getlist("especificacoes[]")
        }

        EquipamentoService.inserir_equipamento(dados)

        return jsonify({"mensagem": "Equipamento cadastrado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@equipamento_bp.route('/editar-equipamento/<id>', methods=['POST'])
@jwt_required()
def editar_equipamento(id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para editar este equipamento."}), 403

        equipamento_atual = EquipamentoService.buscar_por_id(id)

        if not equipamento_atual:
            return jsonify({"erro": "Equipamento não encontrado"}), 404

        imagem = request.files.get("image")

        if imagem and imagem.filename:
            image_path = salvar_imagem(imagem)
            remover_imagem_antiga(equipamento_atual.get("image"))
        else:
            image_path = equipamento_atual.get("image")

        qtd = request.form.get("quantidade_disponivel")

        if qtd is None or qtd == "":
            return jsonify({"erro": "Quantidade disponível é obrigatória"}), 400

        try:
            quantidade = int(qtd)
        except ValueError:
            return jsonify({"erro": "Quantidade disponível inválida"}), 400

        status = request.form.get("status")

        if quantidade <= 0:
            status = "ocupado"
        elif not status:
            status = "disponivel"

        dados = {
            "id": id,
            "name": request.form.get("name"),
            "categoria": request.form.get("categoria"),
            "status": status,
            "descricao": request.form.get("descricao"),
            "marca": request.form.get("marca"),
            "modelo": request.form.get("modelo"),
            "condicao": request.form.get("condicao"),
            "quantidade_disponivel": quantidade,
            "image": image_path,
            "especificacoes": request.form.getlist("especificacoes[]")
        }

        EquipamentoService.atualizar_equipamento(dados)

        return jsonify({"mensagem": "Equipamento atualizado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@equipamento_bp.route("/equipamentos/<id>", methods=["DELETE"])
@jwt_required()
def deletar_equipamento(id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para deletar este equipamento."}), 403

        equipamento = EquipamentoService.buscar_por_id(id)

        if not equipamento:
            return jsonify({"erro": "Equipamento não encontrado"}), 404

        EquipamentoService.deletar_equipamento(id)

        remover_imagem_antiga(equipamento.get("image"))

        return jsonify({'mensagem': 'Equipamento excluído com sucesso'}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@equipamento_bp.route("/novo-equipamento", methods=["GET", "POST"])
@jwt_required()
def novo_equipamento():
    try:
        if request.method == "GET":
            return render_template("novo_equipamento.html")

        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para cadastrar equipamentos."}), 403

        imagem = request.files.get("image")
        image_path = None

        if imagem and imagem.filename:
            image_path = salvar_imagem(imagem)

        quantidade_raw = request.form.get("quantidade", 0)

        try:
            quantidade = int(quantidade_raw)
        except (TypeError, ValueError):
            raise ValueError("Quantidade inválida")

        dados = {
            "name": request.form.get("name"),
            "categoria": request.form.get("categoria"),
            "status": request.form.get("status") or "Disponivel",
            "descricao": request.form.get("descricao"),
            "marca": request.form.get("marca"),
            "modelo": request.form.get("modelo"),
            "condicao": request.form.get("condicao"),
            "quantidade_disponivel": quantidade,
            "image": image_path,
            "especificacoes": request.form.getlist("especificacoes[]")
        }

        if not dados["name"] or not dados["categoria"]:
            return jsonify({"erro": "Nome e categoria são obrigatórios"}), 400

        EquipamentoService.inserir_equipamento(dados)

        return jsonify({"mensagem": "Equipamento cadastrado com sucesso"}), 201

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500
