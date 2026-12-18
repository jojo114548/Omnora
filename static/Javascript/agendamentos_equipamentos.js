
function abrirModalAgendamentoEquipamento(id, nome) {
    const modal = document.getElementById("modal-equipamento");
    const equipamentoInput = document.getElementById("equipamento_id");
    const titulo = document.getElementById("titulo-modal-equip");

    if (!modal || !equipamentoInput) {
        mostrarErro("Não foi possível abrir o modal de agendamento.");
        return;
    }

    equipamentoInput.value = id;

    if (titulo) {
        titulo.textContent = `Novo Agendamento - ${nome}`;
    }

    modal.style.display = "flex";
}

function fecharModalAgendamentoEquipamento() {
    const modal = document.getElementById("modal-equipamento");
    const form = document.getElementById("form-agendamento-equipamento");

    if (modal) {
        modal.style.display = "none";
    }

    if (form) {
        form.reset();
    }
}

function configurarFormularioAgendamentoEquipamento() {
    const form = document.getElementById(
        "form-agendamento-equipamento"
    );

    if (!form || form.dataset.listenerConfigurado === "true") {
        return;
    }

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const equipamentoId = document.getElementById("equipamento_id");
        const dataInput = document.getElementById("equipamento-data_equip");
        const horaInicioInput = document.getElementById("equipamento-hora_inicio");
        const horaFimInput = document.getElementById("equipamento-hora_fim");
        const finalidadeInput = document.getElementById("equipamento-finalidade");

        if (
            !equipamentoId ||
            !dataInput ||
            !horaInicioInput ||
            !horaFimInput ||
            !finalidadeInput
        ) {
            mostrarErro("Não foi possível localizar todos os campos do formulário.");
            return;
        }

        const equipamento_id = equipamentoId.value;
        const data = dataInput.value;
        const hora_inicio = horaInicioInput.value;
        const hora_fim = horaFimInput.value;
        const finalidade = finalidadeInput.value.trim();

        if (!equipamento_id) {
            mostrarErro("Selecione um equipamento.");
            return;
        }

        if (!data) {
            mostrarErro("Informe a data do agendamento.");
            dataInput.focus();
            return;
        }

        if (!hora_inicio || !hora_fim) {
            mostrarErro("Informe o horário de início e término.");
            return;
        }

        if (hora_inicio >= hora_fim) {
            mostrarErro("O horário de término deve ser posterior ao horário de início.");
            horaFimInput.focus();
            return;
        }

        if (!finalidade) {
            mostrarErro("Informe a finalidade do agendamento.");
            finalidadeInput.focus();
            return;
        }

        const confirmado = await confirmarAcao({
            titulo: "Confirmar agendamento",
            mensagem: "Deseja realmente realizar este agendamento de equipamento?",
            textoConfirmar: "Confirmar agendamento",
            textoCancelar: "Cancelar"
        });

        if (!confirmado) return;

        const csrfToken = obterCookie("csrf_access_token");

        if (!csrfToken) {
            mostrarErro(
                "Token de segurança não encontrado. Atualize a página e tente novamente."
            );
            return;
        }

        const dados = {
            equipamento_id: equipamento_id,
            data: data,
            hora_inicio: hora_inicio,
            hora_fim: hora_fim,
            finalidade: finalidade,
            status: "pendente"
        };

        const btn = form.querySelector(".btn-confirmar");
        const textoOriginal = btn
            ? btn.textContent
            : "Confirmar";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Agendando...";
            }

            const response = await fetch("/agendamentos_equipamentos", {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRF-TOKEN": csrfToken
                },
                body: JSON.stringify(dados)
            });

            const res = await response.json();

            if (response.status === 409) {
                throw new Error(
                    res.erro ||
                    res.mensagem ||
                    "Este equipamento já possui um agendamento neste horário."
                );
            }

            if (!response.ok) {
                throw new Error(
                    res.erro ||
                    res.mensagem ||
                    "Não foi possível realizar o agendamento."
                );
            }

            mostrarSucesso(
                res.mensagem || "Agendamento realizado com sucesso!"
            );

            fecharModalAgendamentoEquipamento();

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao agendar equipamento:", error);

            mostrarErro(
                error.message || "Erro de conexão ao realizar agendamento."
            );

        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = textoOriginal;
            }
        }
    });
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        configurarFormularioAgendamentoEquipamento
    );
} else {
    configurarFormularioAgendamentoEquipamento();
}
