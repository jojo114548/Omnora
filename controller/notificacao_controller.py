

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    jwt_required,
    get_jwt_identity,
    get_jwt
)

from service.notificacao_service import NotificacaoService


notificacao_bp = Blueprint("notificacao", __name__)


@notificacao_bp.route("/notificacoes/<usuario_id>", methods=["GET"])
@jwt_required()
def listar_notificacoes(usuario_id):
    try:
        usuario_logado = str(get_jwt_identity())

        if str(usuario_id) != usuario_logado:
            return jsonify({
                "erro": "Você não tem permissão para acessar essas notificações."
            }), 403

        notificacoes = NotificacaoService.listar_nao_lidas(
            usuario_logado
        )

        return jsonify(notificacoes), 200

    except Exception:
        return jsonify({
            "erro": "Erro interno no servidor."
        }), 500


@notificacao_bp.route("/notificacoes", methods=["POST"])
@jwt_required()
def criar_notificacao():
    try:
        dados = request.get_json(silent=True) or {}

        claims = get_jwt()

        if claims.get("role") != "admin":
            return jsonify({
                "erro": "Apenas administradores podem criar notificações."
            }), 403

        NotificacaoService.criar_notificacao(
            user_id=dados.get("user_id"),
            titulo=dados.get("titulo"),
            mensagem=dados.get("mensagem"),
            tipo=dados.get("tipo", "info")
        )

        return jsonify({
            "mensagem": "Notificação criada."
        }), 201

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception:
        return jsonify({
            "erro": "Erro interno no servidor."
        }), 500


@notificacao_bp.route("/notificacoes/<id>/lida", methods=["PUT"])
@jwt_required()
def marcar_lida(id):
    try:
        usuario_logado = str(get_jwt_identity())

        sucesso = NotificacaoService.marcar_lida(
            id,
            usuario_logado
        )

        if not sucesso:
            return jsonify({
                "erro": "Notificação não encontrada."
            }), 404

        return jsonify({
            "mensagem": "Notificação marcada como lida."
        }), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception:
        return jsonify({
            "erro": "Erro interno no servidor."
        }), 500

