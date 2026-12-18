
from repository.equipamento_repository import EquipamentoRepository
from service.notificacao_service import NotificacaoService
from model.equipamentos import Equipamento


class EquipamentoService:

    @staticmethod
    def listar():
        equipamentos = EquipamentoRepository.listar()

        for eq in equipamentos:
            if eq.get("especificacoes"):
                eq["especificacoes"] = eq["especificacoes"].split(" | ")
            else:
                eq["especificacoes"] = []

        return equipamentos

    @staticmethod
    def inserir_equipamento(dados):
        qtd = dados.get("quantidade_disponivel")

        if qtd is None or qtd == "":
            raise ValueError("Quantidade disponível é obrigatória")

        dados["quantidade_disponivel"] = int(qtd)

        equipamento_id = EquipamentoRepository.inserir_equipamento(dados)

        especificacoes = dados.get("especificacoes", [])

        if especificacoes:
            EquipamentoRepository.inserir_especificacoes(
                equipamento_id,
                especificacoes
            )

        return equipamento_id

    @staticmethod
    def deletar_equipamento(equipamento_id):
        EquipamentoRepository.deletar_equipamento(equipamento_id)

    @staticmethod
    def atualizar_equipamento(dados):
        if "quantidade_disponivel" not in dados:
            raise ValueError("Quantidade disponível é obrigatória")

        dados["quantidade_disponivel"] = int(dados["quantidade_disponivel"])

        if dados["quantidade_disponivel"] <= 0:
            dados["status"] = "ocupado"
        else:
            dados["status"] = dados.get("status") or "Disponivel"

        equipamento = Equipamento(**dados)

        EquipamentoRepository.atualizar_equipamento(equipamento)

    @staticmethod
    def buscar_por_id(equipamento_id):
        return EquipamentoRepository.buscar_por_id(equipamento_id)
