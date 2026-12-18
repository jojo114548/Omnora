from repository.agendamentos_equipamentos_repository import AgendamentoEquipamentoRepository


class AgendamentoEquipamentoService:

    @staticmethod
    def criar_agendamento(dados: dict):
       """
       Cria agendamento Equipamentos
        
       """
     
       return AgendamentoEquipamentoRepository.inserir_com_pendente(dados)

    