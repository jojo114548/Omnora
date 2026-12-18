
from flask import Blueprint, render_template, jsonify
from flask_jwt_extended import (get_jwt_identity, jwt_required, get_jwt)
from repository.historico_equipamento_repository import HistoricoEquipamentoRepository
from service.historico_equipamento_service import HistoricoEquipamentoService
from repository.historico_repository import HistoricoRepository
from service.historico_service import HistoricoService
from service.usuario_service import UsuarioService
from flask import request, current_app


historico_bp = Blueprint("historico", __name__)


@historico_bp.route('/historico')
@jwt_required()
def listar_historico():
    try:
        logado = get_jwt()
        id_logado = get_jwt_identity()

        HistoricoService.atualizar_concluidos()
        HistoricoEquipamentoService.atualizar_concluidos()

        if logado.get("role") == "admin":
            historico = HistoricoRepository.listar_todos()
            historico_equipamento = HistoricoEquipamentoRepository.listar()
            usuarios = UsuarioService.listar()
        else:
            historico = HistoricoRepository.listar_por_usuario(id_logado)
            historico_equipamento = (
                HistoricoEquipamentoRepository.listar_por_usuario(id_logado)
            )
            usuarios = []

        grupos_historico = HistoricoService.agrupar_historico_por_data(
            historico,
            historico_equipamento,
            id_logado
        )

        return render_template(
            'historico.html',
            historico=historico,
            grupos_historico=grupos_historico,
            historico_equip=historico_equipamento,
            id_logado=id_logado,
            logado=logado,
            usuarios=usuarios
        )

    except ValueError as e:
        current_app.logger.warning(
            "Erro de validação ao carregar histórico: %s", e
        )
        return jsonify({"erro": str(e)}), 400

    except Exception:
        current_app.logger.exception(
            "Erro interno ao carregar a página de histórico."
        )
        return jsonify({
            "erro": "Erro interno ao carregar o histórico."
        }), 500


@historico_bp.route('/historico/cancelar/<int:historico_id>', methods=['POST'])
@jwt_required()
def cancelar_historico(historico_id):
    try:
        user_id = get_jwt_identity()

        HistoricoService.cancelar_historico(historico_id, user_id)

        return jsonify({"mensagem": "Agendamento cancelado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route('/historico_equipamentos/cancelar/<int:historicoEquip_id>', methods=['POST'])
@jwt_required()
def cancelar_historico_equipamentos(historicoEquip_id):
    try:
        user_id = get_jwt_identity()

        HistoricoEquipamentoService.cancelar_historico(
            historicoEquip_id,
            user_id
        )

        return jsonify({"mensagem": "Agendamento cancelado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route('/historico_equipamentos/deletar/<int:historicoEquip_id>', methods=["DELETE"])
@jwt_required()
def deletar_historico_equipamentos(historicoEquip_id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para editar este usuário."}), 403

        HistoricoEquipamentoService.remover(historicoEquip_id)

        return jsonify({"mensagem": "Agendamento deletado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route('/historico/deletar/<int:historico_id>', methods=["DELETE"])
@jwt_required()
def deletar_historico(historico_id):
    try:
        logado = get_jwt()

        if logado["role"] != "admin":
            return jsonify({"erro": "Você não tem permissão para editar este usuário."}), 403

        HistoricoService.remover(historico_id)

        return jsonify({"mensagem": "Agendamento deletado com sucesso"}), 200

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route("/historico/proximos", methods=["GET"])
@jwt_required()
def historico_proximos():
    try:
        claims = get_jwt()
        user_id = get_jwt_identity()

        if claims.get("role") == "admin":
            registros = HistoricoRepository.buscar_proximos(
                minutos_antes=30
            )
        else:
            registros = HistoricoRepository.buscar_proximos(
                minutos_antes=30,
                user_id=user_id
            )

        return jsonify(registros), 200

    except Exception:
        current_app.logger.exception(
            "Erro ao buscar próximos agendamentos de ambientes"
        )
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route("/historico_equipamentos/proximos", methods=["GET"])
@jwt_required()
def historico_equipamentos_proximos():
    try:
        claims = get_jwt()
        user_id = get_jwt_identity()

        if claims.get("role") == "admin":
            registros = HistoricoEquipamentoRepository.buscar_proximos(
                minutos_antes=30
            )
        else:
            registros = HistoricoEquipamentoRepository.buscar_proximos(
                minutos_antes=30,
                user_id=user_id
            )

        return jsonify(registros), 200

    except Exception:
        current_app.logger.exception(
            "Erro ao buscar próximos agendamentos de equipamentos"
        )
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route('/historico/<int:historico_id>', methods=['GET'])
@jwt_required()
def obter_historico(historico_id):
    try:
        logado = get_jwt()
        user_id = get_jwt_identity()

        if logado.get("role") == "admin":
            historico = HistoricoRepository.buscar_por_id(historico_id)
        else:
            historico = HistoricoRepository.buscar_por_id_usuario(
                historico_id,
                user_id
            )

        if not historico:
            return jsonify({"erro": "Histórico não encontrado"}), 404

        return jsonify(historico), 200

    except Exception:
        current_app.logger.exception("Erro ao consultar histórico")
        return jsonify({"erro": "Erro interno no servidor"}), 500


@historico_bp.route(
    '/historico_equipamentos/<int:historicoEquip_id>',
    methods=['GET']
)
@jwt_required()
def obter_historico_equipamento(historicoEquip_id):
    try:
        logado = get_jwt()
        user_id = get_jwt_identity()

        if logado.get("role") == "admin":
            historico = HistoricoEquipamentoRepository.buscar_por_id(
                historicoEquip_id
            )
        else:
            historico = HistoricoEquipamentoRepository.buscar_por_id_usuario(
                historicoEquip_id,
                user_id
            )

        if not historico:
            return jsonify({"erro": "Histórico não encontrado"}), 404

        return jsonify(historico), 200

    except Exception:
        current_app.logger.exception(
            "Erro ao consultar histórico de equipamento"
        )
        return jsonify({"erro": "Erro interno no servidor"}), 500
