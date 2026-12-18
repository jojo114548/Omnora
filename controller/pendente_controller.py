

from flask import Blueprint, jsonify, request, current_app
from flask_jwt_extended import jwt_required, get_jwt, get_jwt_identity

from service.pendente_service import PendenteService
from service.pendente_equipamentos_service import PendenteServiceEquip
from repository.pendente_equipamento_repository import PendenteEquipamentoRepository
from repository.pendente_repository import PendenteRepository


pendente_bp = Blueprint("pendente", __name__)


def _erro_interno(contexto):
    current_app.logger.exception("Erro em %s", contexto)
    return jsonify({"erro": "Erro interno no servidor"}), 500


def _exigir_admin():
    claims = get_jwt()
    role = claims.get("role")

    if role != "admin":
        return jsonify({
            "erro": "Acesso negado. Somente administradores podem realizar esta operação."
        }), 403

    return None


@pendente_bp.route('/pendentes/<int:pendente_id>/status', methods=['POST'])
@jwt_required()
def atualizar_status_pendente(pendente_id):
    acesso_negado = _exigir_admin()

    if acesso_negado:
        return acesso_negado

    try:
        dados = request.get_json(silent=True) or {}
        status = dados.get("status")

        resultado = PendenteService.atualizar_status(pendente_id, status)

        return jsonify({
            "mensagem": "Status atualizado com sucesso",
            "status": resultado["status"]
        }), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception:
        return _erro_interno(
            f"atualizar_status_pendente({pendente_id})"
        )


@pendente_bp.route('/pendentes-equipamentos/<int:pendente_id>/status', methods=['PUT'])
@jwt_required()
def atualizar_status_pendente_equipamento(pendente_id):
    acesso_negado = _exigir_admin()

    if acesso_negado:
        return acesso_negado

    try:
        dados = request.get_json(silent=True) or {}
        status = dados.get("status")

        PendenteServiceEquip.atualizar_status(pendente_id, status)

        return jsonify({
            "mensagem": "Status do equipamento atualizado com sucesso"
        }), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception:
        return _erro_interno(
            f"atualizar_status_pendente_equipamento({pendente_id})"
        )


@pendente_bp.route('/pendentes/finalizados', methods=['GET'])
@jwt_required()
def listar_pendentes_finalizados():
    try:
        id_logado = get_jwt_identity()

        resultado = PendenteRepository.listar_finalizados_por_usuario(
            id_logado
        )

        return jsonify(resultado), 200

    except Exception:
        return _erro_interno("listar_pendentes_finalizados")


@pendente_bp.route('/pendentes-equipamentos/finalizados', methods=['GET'])
@jwt_required()
def listar_pendentes_equipamentos_finalizados():
    try:
        id_logado = get_jwt_identity()

        resultado = PendenteEquipamentoRepository.listar_finalizados_por_usuario(
            id_logado
        )

        return jsonify(resultado), 200

    except Exception:
        return _erro_interno(
            "listar_pendentes_equipamentos_finalizados"
        )

