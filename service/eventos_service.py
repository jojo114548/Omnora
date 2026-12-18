
from repository.eventos_repository import EventosRepository
from repository.recursosEventos_repository import RecursosRepository
from service.notificacao_service import NotificacaoService
from datetime import datetime


class EventosService:

    @staticmethod
    def listar():
        eventos = EventosRepository.listar()

        for evento in eventos:
            equipamentos = RecursosRepository.listar_equipamentos_evento(evento["id"])
            evento["equipamentos"] = equipamentos

        return eventos

    @staticmethod
    def criar(dados, equipamentos=None):
        campos_obrigatorios = [
            "titulo", "data_evento", "hora_evento",
            "ambiente_id", "capacidade", "instrutor", "tipo"
        ]

        for campo in campos_obrigatorios:
            if not dados.get(campo):
                raise ValueError(f"Campo obrigatório ausente: {campo}")

        capacidade = int(dados.get("capacidade"))
        participantes = int(dados.get("participantes", 0))

        if capacidade <= 0:
            raise ValueError("Capacidade deve ser maior que zero")

        if participantes > capacidade:
            raise ValueError("Participantes não podem exceder a capacidade")

        ambiente = RecursosRepository.buscar_ambiente_por_id(dados["ambiente_id"])
        if not ambiente:
            raise ValueError("Ambiente não encontrado")

        if not RecursosRepository.verificar_disponibilidade_ambiente(
            dados["ambiente_id"],
            dados["data_evento"],
            dados["hora_evento"]
        ):
            raise ValueError("Ambiente já está reservado para este horário")

        if capacidade > ambiente["capacidade"]:
            raise ValueError(
                f"Capacidade do evento ({capacidade}) excede a capacidade do ambiente ({ambiente['capacidade']})"
            )

        if equipamentos:
            for equip in equipamentos:
                equipamento = RecursosRepository.buscar_equipamento_por_id(equip["equipamento_id"])

                if not equipamento:
                    raise ValueError(f"Equipamento ID {equip['equipamento_id']} não encontrado")

                if not RecursosRepository.verificar_disponibilidade_equipamento(
                    equip["equipamento_id"],
                    equip["quantidade"],
                    dados["data_evento"],
                    dados["hora_evento"]
                ):
                    raise ValueError(
                        f"Equipamento '{equipamento['name']}' não disponível na quantidade solicitada"
                    )

        evento_id = EventosRepository.inserir(dados)

        if equipamentos:
            RecursosRepository.adicionar_equipamentos_evento(evento_id, equipamentos)

        return evento_id

    @staticmethod
    def remover(id):
        evento = EventosRepository.buscar_por_id(id)

        if not evento:
            raise ValueError("Agendamento não encontrado")

        EventosRepository.deletar(id)

    @staticmethod
    def inscrever(evento_id, user_id):
        return EventosRepository.registrar_inscricao(evento_id, user_id)

    @staticmethod
    def buscar_detalhes(evento_id):
        evento = EventosRepository.buscar_por_id(evento_id)

        if evento:
            evento["equipamentos"] = RecursosRepository.listar_equipamentos_evento(evento_id)

        return evento

    @staticmethod
    def atualizar(evento_id, dados, equipamentos=None):
        evento_existente = EventosRepository.buscar_por_id(evento_id)
        if not evento_existente:
            raise ValueError("Evento não encontrado")

        campos_obrigatorios = [
            "titulo", "data_evento", "hora_evento",
            "ambiente_id", "instrutor", "tipo"
        ]

        for campo in campos_obrigatorios:
            if not dados.get(campo):
                raise ValueError(f"Campo obrigatório ausente: {campo}")

        ambiente = RecursosRepository.buscar_ambiente_por_id(
            dados["ambiente_id"]
        )

        if not ambiente:
            raise ValueError("Ambiente não encontrado")

        try:
            capacidade = int(dados.get("capacidade"))
        except (TypeError, ValueError):
            raise ValueError("A capacidade deve ser um número inteiro")

        if capacidade <= 0:
            raise ValueError("A capacidade deve ser maior que zero")

        dados["capacidade"] = capacidade

        if capacidade > ambiente["capacidade"]:
            raise ValueError(
                f"A capacidade do evento ({capacidade}) não pode "
                f"exceder a capacidade do ambiente "
                f"({ambiente['capacidade']})."
            )

        if not RecursosRepository.verificar_disponibilidade_ambiente(
            dados["ambiente_id"],
            dados["data_evento"],
            dados["hora_evento"],
            ignorar_evento_id=evento_id
        ):
            raise ValueError("Ambiente já está reservado para este horário")

        if equipamentos:
            for equip in equipamentos:
                equipamento = RecursosRepository.buscar_equipamento_por_id(equip["equipamento_id"])

                if not equipamento:
                    raise ValueError(f"Equipamento ID {equip['equipamento_id']} não encontrado")

                if not RecursosRepository.verificar_disponibilidade_equipamento(
                    equip["equipamento_id"],
                    equip["quantidade"],
                    dados["data_evento"],
                    dados["hora_evento"],
                    ignorar_evento_id=evento_id
                ):
                    raise ValueError(
                        f"Equipamento '{equipamento['name']}' não disponível na quantidade solicitada"
                    )

        EventosRepository.atualizar(evento_id, dados)

        if equipamentos is not None:
            RecursosRepository.atualizar_equipamentos_evento(evento_id, equipamentos)

    @staticmethod
    def agrupar_eventos_por_data(eventos):
        dias_semana = [
            "Segunda-feira", "Terça-feira", "Quarta-feira",
            "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"
        ]

        meses = [
            "janeiro", "fevereiro", "março", "abril", "maio", "junho",
            "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"
        ]

        def parse_data(data_str):
            if hasattr(data_str, "year"):
                return data_str.date() if isinstance(data_str, datetime) else data_str

            try:
                return datetime.strptime(str(data_str), "%Y-%m-%d").date()
            except (ValueError, TypeError):
                try:
                    return datetime.strptime(str(data_str), "%d/%m/%Y").date()
                except (ValueError, TypeError):
                    return None

        grupos = {}

        for evento in eventos:
            data_obj = parse_data(evento.get("data_evento"))
            if not data_obj:
                continue

            grupos.setdefault(data_obj, []).append(evento)

        resultado = []
        hoje = datetime.now().date()

        for data_obj, itens in grupos.items():
            diferenca_dias = (data_obj - hoje).days

            if diferenca_dias == 0:
                label_data = "Hoje"
            elif diferenca_dias == 1:
                label_data = "Amanhã"
            elif diferenca_dias == -1:
                label_data = "Ontem"
            else:
                label_data = f"{data_obj.day:02d} de {meses[data_obj.month - 1]} de {data_obj.year}"

            label_dia_semana = dias_semana[data_obj.weekday()]
            itens_ordenados = sorted(itens, key=lambda e: e.get("hora_evento", ""))

            resultado.append((data_obj, label_data, label_dia_semana, itens_ordenados))

        resultado.sort(key=lambda grupo: grupo[0])
        return resultado
