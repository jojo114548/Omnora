
from flask import Blueprint, render_template, request, jsonify, redirect, url_for, current_app
from service.usuario_service import UsuarioService
from flask_jwt_extended import ( get_jwt_identity, jwt_required,get_jwt)
from service.ambientes_service import AmbientesService
from utils.upload_seguro import salvar_imagem, remover_imagem_antiga


ambientes_bp = Blueprint("ambientes", __name__)


@ambientes_bp.route('/ambientes')
@jwt_required()
def ambientes():
    try:
        logado = get_jwt()
        id_logado = get_jwt_identity()
        usuarios = UsuarioService.listar()
        ambientes = AmbientesService.listar()

        return render_template(
            'ambientes.html',
            ambientes=ambientes,
            id_logado=id_logado,
            logado=logado,
            usuarios=usuarios
        )

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@ambientes_bp.route('/ambientes/<id>', methods=['POST'])
@jwt_required()
def atualizar_ambiente(id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para atualizar este ambiente."}), 403

        ambiente_atual = AmbientesService.buscar_por_id(id)

        if not ambiente_atual:
            return jsonify({"erro": "Ambiente não encontrado"}), 404

        imagem = request.files.get("image")

        if imagem and imagem.filename:
            image_path = salvar_imagem(imagem)
            remover_imagem_antiga(ambiente_atual.get("image"))
        else:
            image_path = ambiente_atual.get("image")

        dados = {
            "id": id,
            "name": request.form.get("name"),
            "type": request.form.get("type") or "sala",
            "capacidade": request.form.get("capacidade"),
            "status": request.form.get("status") or "Disponivel",
            "descricao": request.form.get("descricao"),
            "localizacao": request.form.get("localizacao"),
            "area": request.form.get("area"),
            "image": image_path,
            "recursos": request.form.getlist("recursos[]")
        }

        AmbientesService.atualizar_ambiente(dados)

        return jsonify({"mensagem": "Ambiente atualizado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@ambientes_bp.route("/novo-ambiente", methods=['POST'])
@jwt_required()
def novo_ambiente():
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para cadastrar ambientes."}), 403

        imagem = request.files.get("image")
        image_path = None

        if imagem and imagem.filename != "":
            image_path = salvar_imagem(imagem)

        capacidade_raw = request.form.get("capacidade")

        try:
            capacidade = int(capacidade_raw)
        except (TypeError, ValueError):
            raise ValueError("Capacidade inválida")

        dados = {
            "name": request.form.get("name"),
            "type": request.form.get("type"),
            "capacidade": capacidade,
            "status": request.form.get("status", "Disponivel"),
            "descricao": request.form.get("descricao"),
            "localizacao": request.form.get("localizacao"),
            "area": request.form.get("area"),
            "image": image_path,
            "recursos": request.form.getlist("recursos[]")
        }

        AmbientesService.inserir_ambiente(dados)

        return jsonify({"mensagem": "Ambiente cadastrado com sucesso"}), 201

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@ambientes_bp.route("/ambientes/<id>/", methods=["DELETE"])
@jwt_required()
def deletar_ambiente(id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para deletar este ambiente."}), 403

        ambiente = AmbientesService.buscar_por_id(id)

        if not ambiente:
            return jsonify({"erro": "Ambiente não encontrado"}), 404

        AmbientesService.deletar_ambiente(id)

        remover_imagem_antiga(ambiente.get("image"))

        return jsonify({'mensagem': 'Ambiente excluído com sucesso'}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500
