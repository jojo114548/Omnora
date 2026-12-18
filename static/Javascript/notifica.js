function mostrarSucesso(titulo, mensagem) {
  const overlay = document.getElementById('successModalOverlay');
  const titleEl = document.getElementById('successModalTitle');
  const textEl = document.getElementById('successModalText');
  const dismissBtn = document.getElementById('successModalDismiss');

  if (!overlay) return;

  titleEl.textContent = titulo;
  textEl.textContent = mensagem;
  overlay.classList.add('active');

  function fechar() {
    overlay.classList.remove('active');
    dismissBtn.removeEventListener('click', fechar);
    overlay.removeEventListener('click', fecharPorFora);
  }

  function fecharPorFora(e) {
    if (e.target === overlay) fechar();
  }

  dismissBtn.addEventListener('click', fechar);
  overlay.addEventListener('click', fecharPorFora);
}


function mostrarErro(titulo, mensagem) {
  const overlay = document.getElementById('errorModalOverlay');
  const titleEl = document.getElementById('errorModalTitle');
  const textEl = document.getElementById('errorModalText');
  const dismissBtn = document.getElementById('errorModalDismiss');

  if (!overlay) return;

  titleEl.textContent = titulo;
  textEl.textContent = mensagem;
  overlay.classList.add('active');

  function fechar() {
    overlay.classList.remove('active');
    dismissBtn.removeEventListener('click', fechar);
    overlay.removeEventListener('click', fecharPorFora);
  }

  function fecharPorFora(e) {
    if (e.target === overlay) fechar();
  }

  dismissBtn.addEventListener('click', fechar);
  overlay.addEventListener('click', fecharPorFora);
}
function mostrarAlertaAgendamento(nome, hora_inicio, tipo = 'ambiente') {
  const overlay = document.getElementById('alertaAgendamentoOverlay');
  const tituloEl = document.getElementById('alertaAgendamentoTitulo');
  const mensagemEl = document.getElementById('alertaAgendamentoMensagem');
  const btnOk = document.getElementById('alertaAgendamentoOk');

  if (!overlay) return;

  const rotulo = tipo === 'equipamento' ? 'equipamento' : 'ambiente';
  tituloEl.textContent = 'Agendamento próximo';
  mensagemEl.textContent = `Seu agendamento de ${rotulo} "${nome}" começa às ${hora_inicio}.`;

  overlay.classList.add('active');

  function fechar() {
    overlay.classList.remove('active');
    btnOk.removeEventListener('click', fechar);
  }

  btnOk.addEventListener('click', fechar);
}
async function verificarAgendamentosProximos() {
  try {
    const [respAmbiente, respEquip] = await Promise.all([
      fetch('/historico/proximos', {method: 'GET'}),
      fetch('/historico_equipamentos/proximos', { method: 'GET'} )
    ]);

    if (!respAmbiente.ok || !respEquip.ok) {
      throw new Error('Falha ao buscar agendamentos próximos');
    }

    const ambientes = await respAmbiente.json();
    const equipamentos = await respEquip.json();

    ambientes.forEach(ag => {
      const chave = `alerta-agendamento-ambiente-${ag.id}`;
      if (sessionStorage.getItem(chave)) return;
      mostrarAlertaAgendamento(ag.ambiente_nome, ag.hora_inicio, 'ambiente');
      sessionStorage.setItem(chave, '1');
    });

    equipamentos.forEach(ag => {
      const chave = `alerta-agendamento-equipamento-${ag.equipamento_id}-${ag.hora_inicio}`;
      if (sessionStorage.getItem(chave)) return;
      mostrarAlertaAgendamento(ag.equipamento_nome, ag.hora_inicio, 'equipamento');
      sessionStorage.setItem(chave, '1');
    });

  } catch (e) {
    console.error('Erro ao verificar agendamentos próximos:', e);
  }
}

verificarAgendamentosProximos();
setInterval(verificarAgendamentosProximos, 5 * 60 * 1000);



function confirmarAcao({
    titulo = "Confirmar ação",
    mensagem = "Deseja realmente continuar?",
    textoConfirmar = "Confirmar",
    textoCancelar = "Cancelar"
} = {}) {

    return new Promise((resolve) => {

        const modal = document.getElementById("modalConfirmacao");
        const tituloElemento = document.getElementById("confirmacaoTitulo");
        const mensagemElemento = document.getElementById("confirmacaoMensagem");
        const btnCancelar = document.getElementById("confirmacaoCancelar");
        const btnConfirmar = document.getElementById("confirmacaoConfirmar");

        if (!modal || !tituloElemento || !mensagemElemento ||
            !btnCancelar || !btnConfirmar) {
            console.error("Modal de confirmação não encontrado.");
            resolve(false);
            return;
        }

        tituloElemento.textContent = titulo;
        mensagemElemento.textContent = mensagem;
        btnConfirmar.textContent = textoConfirmar;
        btnCancelar.textContent = textoCancelar;

        modal.classList.add("ativo");
        document.body.style.overflow = "hidden";

        btnConfirmar.focus();

        function finalizar(resultado) {
            modal.classList.remove("ativo");
            document.body.style.overflow = "";

            btnConfirmar.removeEventListener("click", confirmar);
            btnCancelar.removeEventListener("click", cancelar);
            document.removeEventListener("keydown", teclaEsc);

            resolve(resultado);
        }

        function confirmar() {
            finalizar(true);
        }

        function cancelar() {
            finalizar(false);
        }

        function teclaEsc(evento) {
            if (evento.key === "Escape") {
                cancelar();
            }
        }

        btnConfirmar.addEventListener("click", confirmar);
        btnCancelar.addEventListener("click", cancelar);
        document.addEventListener("keydown", teclaEsc);
    });
}
