
from repository.historico_equipamento_repository import (
    HistoricoEquipamentoRepository
)
from datetime import datetime
from collections import defaultdict


class HistoricoEquipamentoService:

    @staticmethod
    def criar_historico(dados):
        if not isinstance(dados, dict):
            raise ValueError("Dados do histórico inválidos.")

        obrigatorios = [
            "agendamento_id",
            "equipamento_id",
            "user_id",
            "equipamento_nome",
            "data_equip",
            "hora_inicio",
            "hora_fim",
            "finalidade",
            "status"
        ]

        for campo in obrigatorios:
            if campo not in dados or dados[campo] is None:
                raise ValueError(
                    f"Campo obrigatório ausente: {campo}"
                )

        return HistoricoEquipamentoRepository.inserir(dados)

    @staticmethod
    def cancelar_historico(historicoEquip_id, user_id):
        if not user_id:
            raise ValueError("Usuário não autenticado.")

        return HistoricoEquipamentoRepository.cancelar_reserva(
            historicoEquip_id,
            user_id
        )

    @staticmethod
    def atualizar_concluidos():
        return HistoricoEquipamentoRepository.marcar_concluidos()

    @staticmethod
    def remover(historicoEquip_id):
        historico = HistoricoEquipamentoRepository.buscar_por_id(historicoEquip_id)

        if not historico:
            raise ValueError("Histórico não encontrado")

        HistoricoEquipamentoRepository.deletar(historicoEquip_id)

    @staticmethod
    def atualizar_historico(historico_id, dados):
        obrigatorios = [
            "equipamento_nome", "data_equip",
            "hora_inicio", "hora_fim", "finalidade", "status"
        ]

        for campo in obrigatorios:
            if campo not in dados or dados[campo] is None:
                raise ValueError(f"Campo obrigatório ausente: {campo}")

        historico = HistoricoEquipamentoRepository.buscar_por_id(historico_id)
        if not historico:
            raise ValueError("Histórico não encontrado")

        HistoricoEquipamentoRepository.atualizar(historico_id, dados)
