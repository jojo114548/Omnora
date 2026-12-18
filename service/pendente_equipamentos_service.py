
from repository.pendente_equipamento_repository import (
    PendenteEquipamentoRepository
)
from service.historico_equipamento_service import (
    HistoricoEquipamentoService
)

from repository.agendamentos_equipamentos_repository import AgendamentoEquipamentoRepository
from repository.historico_equipamento_repository import HistoricoEquipamentoRepository


class PendenteServiceEquip:

    @staticmethod
    def criar_pendente(dados):
        if not dados:
            raise ValueError("Dados do pendente não informados")

        if not dados.get("user_id"):
            raise ValueError("Usuário não informado para criação de pendente")

        try:
            return PendenteEquipamentoRepository.inserir(dados)

        except Exception as e:
            if "uq_pendente_agendamento" in str(e):
                return None
            raise

    @staticmethod
    def listar():
        return PendenteEquipamentoRepository.listar()

    @staticmethod
    def atualizar_status(pendente_id, status):
        status_normalizado = (
            status.strip().lower() if isinstance(status, str) else ""
        )

        status_validos = (
            "pendente",
            "confirmado",
            "rejeitado",
            "cancelado"
        )

        if status_normalizado not in status_validos:
            raise ValueError("Status inválido.")

        pendente = PendenteEquipamentoRepository.buscar_por_id(
            pendente_id
        )

        if not pendente:
            raise ValueError("Pendente não encontrado.")

        status_atual = (
            str(pendente.get("status") or "").strip().lower()
        )

        if status_atual != "pendente":
            raise ValueError(
                "Esta solicitação já foi decidida anteriormente."
            )

        status_historico = {
            "confirmado": "Confirmado",
            "rejeitado": "Rejeitado",
            "cancelado": "Cancelado"
        }

        dados_historico = None

        if status_normalizado in status_historico:
            dados_historico = {
                "agendamento_id": pendente["agendamento_id"],
                "equipamento_id": pendente["equipamento_id"],
                "user_id": pendente["user_id"],
                "equipamento_nome": pendente["equipamento_nome"],
                "data_equip": pendente.get(
                    "data_iso", pendente["data"]
                ),
                "hora_inicio": pendente["hora_inicio"],
                "hora_fim": pendente["hora_fim"],
                "finalidade": pendente["finalidade"],
                "status": status_historico[status_normalizado]
            }

        PendenteEquipamentoRepository.atualizar_status(
            pendente_id,
            status_normalizado,
            dados_historico
        )

        return {
            **pendente,
            "status": status_normalizado
        }
