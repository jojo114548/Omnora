
from flask import Blueprint, render_template, request, jsonify
from service.usuario_service import UsuarioService
from repository.eventos_repository import EventosRepository
from repository.recursosEventos_repository import RecursosRepository
from service.eventos_service import EventosService
from flask_jwt_extended import (get_jwt_identity, jwt_required, get_jwt)
from service.notificacao_service import NotificacaoService
from utils.upload_seguro import salvar_imagem, remover_imagem_antiga


eventos_bp = Blueprint("eventos", __name__)


@eventos_bp.route('/eventos')
@jwt_required()
def eventos():
    try:
        logado = get_jwt()
        id_logado = get_jwt_identity()

        evento = EventosRepository.listar()

        for event in evento:
            event["inscrito"] = EventosRepository.usuario_ja_inscrito(
                event["id"], id_logado
            )
            event["dados_edicao"] = {
                **event,
                "data_evento": event["data_evento_iso"]
            }

        usuarios = UsuarioService.listar()
        ambientes = RecursosRepository.listar_ambientes()
        equipamentos = RecursosRepository.listar_equipamentos()

        return render_template(
            "eventos.html",
            evento=evento,
            id_logado=id_logado,
            logado=logado,
            usuarios=usuarios,
            ambientes=ambientes,
            equipamentos=equipamentos
        )

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@eventos_bp.route("/eventos", methods=["POST"])
@jwt_required()
def criar_evento():
    id_logado = get_jwt_identity()

    try:
        imagem = request.files.get("image")
        image_path = None

        if imagem and imagem.filename:
            image_path = salvar_imagem(imagem)

        dados = {
            "titulo": request.form.get("titulo"),
            "data_evento": request.form.get("data_evento"),
            "hora_evento": request.form.get("hora_evento"),
            "ambiente_id": request.form.get("ambiente_id"),
            "localizacao": request.form.get("localizacao"),
            "descricao": request.form.get("descricao"),
            "participantes": request.form.get("participantes", 0),
            "capacidade": request.form.get("capacidade"),
            "instrutor": request.form.get("instrutor"),
            "tipo": request.form.get("tipo"),
            "image": image_path
        }

        equipamentos_ids = request.form.getlist("equipamentos[]")
        quantidades = request.form.getlist("quantidades[]")

        equipamentos = []

        if equipamentos_ids:
            for i, equip_id in enumerate(equipamentos_ids):
                if equip_id:
                    equipamentos.append({
                        "equipamento_id": int(equip_id),
                        "quantidade": int(quantidades[i]) if i < len(quantidades) else 1
                    })

        evento_id = EventosService.criar(dados, equipamentos)

        NotificacaoService.criar_notificacao(
            user_id=id_logado,
            titulo="O evento foi criado",
            mensagem=f"O evento foi  '{dados['titulo']}' criado",
            tipo="aviso"
        )

        return jsonify({
            "mensagem": "Evento criado com sucesso",
            "evento_id": evento_id
        }), 201

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@eventos_bp.route("/eventos/<id>", methods=["DELETE"])
@jwt_required()
def deletar_evento(id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para excluir este evento."}), 403

        evento = EventosService.buscar_detalhes(id)

        EventosService.remover(id)

        if evento:
            remover_imagem_antiga(evento.get("image"))

        return jsonify({"mensagem": "Evento excluído"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@eventos_bp.route("/eventos/<evento_id>/inscrever", methods=["POST"])
@jwt_required()
def inscrever_evento(evento_id):
    id_logado = get_jwt_identity()

    try:
        EventosService.inscrever(evento_id, id_logado)

        return jsonify({"mensagem": "Inscrição realizada"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@eventos_bp.route("/eventos/<evento_id>/detalhes", methods=["GET"])
@jwt_required()
def detalhes_evento(evento_id):
    try:
        evento = EventosService.buscar_detalhes(evento_id)

        if not evento:
            return jsonify({"erro": "Evento não encontrado"}), 404

        return jsonify(evento), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@eventos_bp.route("/eventos/<id>/atualizar", methods=["POST"])
@jwt_required()
def atualizar_evento(id):
    nova_imagem = None

    try:
        logado = get_jwt()

        if logado.get("role") != "admin":
            return jsonify({
                "erro": "Apenas administradores podem editar eventos."
            }), 403

        evento_atual = EventosService.buscar_detalhes(id)

        if not evento_atual:
            return jsonify({"erro": "Evento não encontrado"}), 404

        imagem = request.files.get("image")

        if imagem and imagem.filename:
            nova_imagem = salvar_imagem(imagem)
            image_path = nova_imagem
        else:
            image_path = evento_atual.get("image")

        dados = {
            "titulo": request.form.get("titulo"),
            "data_evento": request.form.get("data_evento"),
            "hora_evento": request.form.get("hora_evento"),
            "ambiente_id": request.form.get("ambiente_id"),
            "localizacao": request.form.get("localizacao"),
            "descricao": request.form.get("descricao"),
            "capacidade": request.form.get("capacidade"),
            "instrutor": request.form.get("instrutor"),
            "tipo": request.form.get("tipo"),
            "image": image_path
        }

        equipamentos_ids = request.form.getlist("equipamentos[]")
        quantidades = request.form.getlist("quantidades[]")

        equipamentos = []

        for i, equip_id in enumerate(equipamentos_ids):
            if equip_id:
                equipamentos.append({
                    "equipamento_id": int(equip_id),
                    "quantidade": (
                        int(quantidades[i])
                        if i < len(quantidades) and quantidades[i]
                        else 1
                    )
                })

        EventosService.atualizar(id, dados, equipamentos)

        if nova_imagem:
            try:
                remover_imagem_antiga(evento_atual.get("image"))
            except Exception:
                pass

        return jsonify({
            "mensagem": "Evento atualizado com sucesso"
        }), 200

    except ValueError as e:
        if nova_imagem:
            remover_imagem_antiga(nova_imagem)

        return jsonify({"erro": str(e)}), 400

    except Exception:
        if nova_imagem:
            remover_imagem_antiga(nova_imagem)

        return jsonify({
            "erro": "Erro interno no servidor"
        }), 500
