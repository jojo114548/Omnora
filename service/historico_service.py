
from repository.historico_repository import HistoricoRepository
from datetime import datetime
from collections import defaultdict


class HistoricoService:

    @staticmethod
    def criar_historico(dados):
        obrigatorios = [
            "user_id", "type", "name",
            "historico_date", "start_time",
            "end_time", "purpose", "status"
        ]

        for campo in obrigatorios:
            if campo not in dados or dados[campo] is None:
                raise ValueError(f"Campo obrigatório ausente: {campo}")

        return HistoricoRepository.inserir(dados)

    @staticmethod
    def cancelar_historico(historico_id, user_id):
        if not user_id:
            raise ValueError("Usuário não autenticado.")

        return HistoricoRepository.cancelar_reserva(
            historico_id,
            user_id
        )

    @staticmethod
    def atualizar_concluidos():
        return HistoricoRepository.marcar_concluidos()

    @staticmethod
    def remover(historico_id):
        historico = HistoricoRepository.buscar_por_id(historico_id)

        if not historico:
            raise ValueError("Histórico não encontrado")

        HistoricoRepository.deletar(historico_id)

    @staticmethod
    def atualizar_historico(historico_id, dados):
        obrigatorios = [
            "type", "name", "historico_date",
            "start_time", "end_time", "status"
        ]

        for campo in obrigatorios:
            if campo not in dados or dados[campo] is None:
                raise ValueError(f"Campo obrigatório ausente: {campo}")

        historico = HistoricoRepository.buscar_por_id(historico_id)
        if not historico:
            raise ValueError("Histórico não encontrado")

        HistoricoRepository.atualizar(historico_id, dados)

    @staticmethod
    def agrupar_historico_por_data(
        historico_ambientes,
        historico_equip,
        id_logado
    ):
        itens_normalizados = []

        for h in historico_ambientes:
            user_id_historico = h.get("user_id")

            if user_id_historico is None:
                continue

            if str(user_id_historico) != str(id_logado):
                continue

            itens_normalizados.append({
                "id": h["id"],
                "tipo_origem": "ambiente",
                "nome": h["name"],
                "local": h.get("purpose", ""),
                "data": (
                    h.get("historico_date_iso")
                    or h["historico_date"]
                ),
                "hora_inicio": h["start_time"],
                "hora_fim": h["end_time"],
                "status": h["status"],
            })

        for h in historico_equip:
            user_id_historico = h.get("user_id")

            if user_id_historico is None:
                continue

            if str(user_id_historico) != str(id_logado):
                continue

            itens_normalizados.append({
                "id": h["id"],
                "tipo_origem": "equipamento",
                "nome": h["equipamento_nome"],
                "local": h.get("finalidade", ""),
                "data": (
                    h.get("data_equip_iso")
                    or h["data_equip"]
                ),
                "hora_inicio": h["hora_inicio"],
                "hora_fim": h["hora_fim"],
                "status": h["status"],
            })

        grupos = defaultdict(list)

        for item in itens_normalizados:
            data_val = item["data"]

            if isinstance(data_val, datetime):
                data_val = data_val.date()

            elif isinstance(data_val, str):
                data_val = datetime.strptime(
                    data_val[:10],
                    "%Y-%m-%d"
                ).date()

            grupos[data_val].append(item)

        meses_pt = [
            "", "janeiro", "fevereiro", "março", "abril",
            "maio", "junho", "julho", "agosto",
            "setembro", "outubro", "novembro", "dezembro"
        ]

        dias_semana_pt = [
            "Segunda-feira", "Terça-feira", "Quarta-feira",
            "Quinta-feira", "Sexta-feira", "Sábado",
            "Domingo"
        ]

        resultado = []

        for data_val in sorted(grupos.keys(), reverse=True):
            itens_do_dia = sorted(
                grupos[data_val],
                key=lambda x: str(x["hora_inicio"])
            )

            label_data = (
                f"{data_val.day} de {meses_pt[data_val.month]}"
            )

            label_dia_semana = dias_semana_pt[data_val.weekday()]

            resultado.append((
                data_val,
                label_data,
                label_dia_semana,
                itens_do_dia
            ))

        return resultado
