
from repository.pendente_repository import PendenteRepository
from service.historico_service import HistoricoService
from repository.agendamentos_repository import AgendamentosRepository
from repository.historico_repository import HistoricoRepository
from datetime import datetime
from collections import defaultdict


STATUS_VALIDOS = ("pendente", "confirmado", "rejeitado", "cancelado")
STATUS_FINAIS = ("confirmado", "rejeitado", "cancelado")

STATUS_HISTORICO = {
    "confirmado": "Confirmado",
    "rejeitado": "Rejeitado",
    "cancelado": "Cancelado",
}


class PendenteService:

    @staticmethod
    def criar_pendente(dados):
        if not dados:
            raise ValueError("Dados do pendente não informados")

        if not dados.get("user_id"):
            raise ValueError("Usuário não informado para criação de pendente")

        dados = {
            **dados,
            "status": (dados.get("status") or "pendente").strip().lower()
        }

        try:
            return PendenteRepository.inserir(dados)

        except Exception as e:
            if "uq_pendente_agendamento" in str(e):
                return None
            raise

    @staticmethod
    def listar():
        return PendenteRepository.listar()

    @staticmethod
    def atualizar_status(pendente_id, status):
        status_norm = (status or "").strip().lower()

        if status_norm not in STATUS_VALIDOS:
            raise ValueError(
                f"Status inválido: '{status}'. Use um de: {', '.join(STATUS_VALIDOS)}"
            )

        pendente = PendenteRepository.buscar_por_id(pendente_id)
        if not pendente:
            raise ValueError("Pendente não encontrado")

        if (pendente.get("status") or "").lower() != "pendente":
            raise ValueError("Este pendente já foi decidido")

        if status_norm == "confirmado":
            conflito = AgendamentosRepository.existe_conflito(
                ambiente_id=pendente["ambiente_id"],
                data=pendente["data_iso"],
                hora_inicio=pendente["hora_inicio"],
                hora_fim=pendente["hora_fim"],
                agendamento_id=pendente["agendamento_id"],
            )

            if conflito:
                raise ValueError(
                    "Conflito de horário: o ambiente já está reservado nesse período."
                )

        PendenteRepository.atualizar_status(pendente_id, status_norm)

        if status_norm in STATUS_FINAIS:
            ja_existe = HistoricoRepository.buscar_por_agendamento(
                pendente["agendamento_id"]
            )

            if not ja_existe:
                HistoricoService.criar_historico({
                    "agendamento_id": pendente["agendamento_id"],
                    "user_id": pendente["user_id"],
                    "type": "Ambientes",
                    "name": pendente["ambiente_nome"],
                    "historico_date": pendente["data_iso"],
                    "start_time": pendente["hora_inicio"],
                    "end_time": pendente["hora_fim"],
                    "purpose": pendente.get("finalidade") or "",
                    "status": STATUS_HISTORICO[status_norm],
                })

        return {**pendente, "status": status_norm}

    @staticmethod
    def agrupar_pendentes_por_data(pendentes_ambientes, pendentes_equipamentos):
        itens_normalizados = []

        for p in pendentes_ambientes:
            if (p.get("status") or "").lower() != "pendente":
                continue

            itens_normalizados.append({
                "id": p["pendente_id"],
                "tipo_origem": "ambiente",
                "titulo": p.get("ambiente_nome", "Ambiente"),
                "solicitante": p.get("usuario_nome", ""),
                "local": p.get("finalidade", ""),
                "data": p.get("data_iso") or p.get("data"),
                "hora_inicio": p["hora_inicio"],
                "hora_fim": p["hora_fim"],
                "status": p["status"],
            })

        for p in pendentes_equipamentos:
            if (p.get("status") or "").lower() != "pendente":
                continue

            itens_normalizados.append({
                "id": p["pendente_id"],
                "tipo_origem": "equipamento",
                "titulo": p.get("equipamento_nome", "Equipamento"),
                "solicitante": p.get("usuario_nome", ""),
                "local": p.get("finalidade", ""),
                "data": p.get("data_iso") or p.get("data"),
                "hora_inicio": p["hora_inicio"],
                "hora_fim": p["hora_fim"],
                "status": p["status"],
            })

        grupos = defaultdict(list)

        for item in itens_normalizados:
            data_val = item["data"]

            if isinstance(data_val, str):
                data_val = datetime.strptime(data_val, "%Y-%m-%d").date()

            grupos[data_val].append(item)

        meses_pt = [
            "", "janeiro", "fevereiro", "março", "abril", "maio", "junho",
            "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
        ]

        dias_semana_pt = [
            "Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira",
            "Sexta-feira", "Sábado", "Domingo",
        ]

        resultado = []

        for data_val in sorted(grupos.keys()):
            itens_do_dia = sorted(
                grupos[data_val],
                key=lambda x: x["hora_inicio"]
            )

            label_data = f"{data_val.day} de {meses_pt[data_val.month]}"
            label_dia_semana = dias_semana_pt[data_val.weekday()]

            resultado.append((
                data_val,
                label_data,
                label_dia_semana,
                itens_do_dia
            ))

        return resultado
