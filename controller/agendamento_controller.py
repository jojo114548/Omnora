
from flask import Blueprint, request, jsonify
from service.usuario_service import UsuarioService
from flask_jwt_extended import (get_jwt_identity, jwt_required)
from service.pendente_service import PendenteService
from service.agendamentos_service import AgendamentosService
from repository.agendamentos_repository import AgendamentosRepository
from service.agendamentos_equipamentos_service import AgendamentoEquipamentoService


agendamento_bp = Blueprint("agendamento", __name__)


@agendamento_bp.route('/agendamentos', methods=['POST'])
@jwt_required()
def criar_agendamento():
    try:
        id_logado = get_jwt_identity()
        dados = request.get_json()

        ambiente_id = dados.get("ambiente_id")
        data = dados.get("data")
        hora_inicio = dados.get("hora_inicio")
        hora_fim = dados.get("hora_fim")

        conflito = AgendamentosRepository.existe_conflito(
            ambiente_id,
            data,
            hora_inicio,
            hora_fim
        )

        if conflito:
            return jsonify({
                "erro": "Já existe um agendamento para este ambiente nesse horário."
            }), 409

        agendamento_id = AgendamentosService.criar_agendamento({
            "ambiente_id": ambiente_id,
            "data": data,
            "hora_inicio": hora_inicio,
            "hora_fim": hora_fim,
            "finalidade": dados.get("finalidade"),
            "status": "pendente"
        })

        if not agendamento_id:
            return jsonify({"erro": "Erro ao criar agendamento"}), 500

        PendenteService.criar_pendente({
            "agendamento_id": agendamento_id,
            "user_id": id_logado,
            "status": "pendente"
        })

        return jsonify({
            "mensagem": "Agendamento enviado para aprovação"
        }), 201

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@agendamento_bp.route('/agendamentos_equipamentos', methods=['POST'])
@jwt_required()
def criar_agendamento_equipamentos():
    try:
        id_logado = get_jwt_identity()
        dados = request.get_json(silent=True)

        if not isinstance(dados, dict):
            return jsonify({
                "erro": "Dados da solicitação inválidos."
            }), 400

        if not dados.get("equipamento_id"):
            return jsonify({
                "erro": "Selecione um equipamento."
            }), 400

        if not dados.get("data") or not dados.get("finalidade"):
            return jsonify({
                "erro": "Data e finalidade são obrigatórias."
            }), 400

        dados_agendamento = {
            "equipamento_id": dados.get("equipamento_id"),
            "user_id": id_logado,
            "data": dados.get("data"),
            "hora_inicio": dados.get("hora_inicio"),
            "hora_fim": dados.get("hora_fim"),
            "finalidade": dados.get("finalidade"),
            "status": "pendente"
        }

        resultado = AgendamentoEquipamentoService.criar_agendamento(
            dados_agendamento
        )

        return jsonify({
            "mensagem": "Agendamento de equipamento enviado para aprovação.",
            "agendamento_id": resultado["agendamento_id"],
            "pendente_id": resultado["pendente_id"]
        }), 201

    except ValueError as e:
        mensagem = str(e)

        if "unidades disponíveis" in mensagem.lower():
            return jsonify({"erro": mensagem}), 409

        return jsonify({"erro": mensagem}), 400

    except Exception:
        from flask import current_app

        current_app.logger.exception(
            "Erro ao criar agendamento de equipamento."
        )

        return jsonify({
            "erro": "Erro interno ao criar agendamento."
        }), 500
