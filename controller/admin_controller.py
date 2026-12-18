
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from service.usuario_service import UsuarioService
from flask_jwt_extended import (
    create_access_token, set_access_cookies, get_jwt_identity, jwt_required, unset_jwt_cookies, get_jwt
)
from service.pendente_service import PendenteService
from service.pendente_equipamentos_service import PendenteServiceEquip
from service.ambientes_service import AmbientesService
from service.equipamento_service import EquipamentoService
from repository.eventos_repository import EventosRepository
from service.eventos_service import EventosService
from repository.historico_equipamento_repository import HistoricoEquipamentoRepository
from repository.historico_repository import HistoricoRepository
from service.historico_service import HistoricoService

painelAdm_bp = Blueprint("painelAdm", __name__)


@painelAdm_bp.route('/painelAdm')
@jwt_required()
def painelAdm():
    id_logado = get_jwt_identity()
    logado = get_jwt()

    if logado["role"] != "admin":
        return jsonify({"erro": "Você não tem permissão para deletar este usuário."}), 403

    usuarios = UsuarioService.listar()
    pendentes_ambientes = PendenteService.listar()
    pendentes_equipamentos = PendenteServiceEquip.listar()
    ambientes = AmbientesService.listar()
    equipamentos = EquipamentoService.listar()
    historico = HistoricoRepository.listar_todos()
    historico_equipamento = HistoricoEquipamentoRepository.listar()

    evento = EventosRepository.listar()
    for event in evento:
        event["inscrito"] = EventosRepository.usuario_ja_inscrito(
            event["id"],
            id_logado
        )

    grupos_pendentes = PendenteService.agrupar_pendentes_por_data(
        pendentes_ambientes, pendentes_equipamentos
    )
    grupos_historico = HistoricoService.agrupar_historico_por_data(
        historico, historico_equipamento, id_logado
    )
    grupos_eventos = EventosService.agrupar_eventos_por_data(evento)

    return render_template(
        'painelAdm.html',
        pendentes=pendentes_ambientes,
        pendentes_equipamentos=pendentes_equipamentos,
        id_logado=id_logado,
        logado=logado,
        usuarios=usuarios,
        ambientes=ambientes,
        equipamentos=equipamentos,
        evento=evento,
        historico=historico,
        historico_equip=historico_equipamento,
        grupos_pendentes=grupos_pendentes,
        grupos_historico=grupos_historico,
        grupos_eventos=grupos_eventos
    )
