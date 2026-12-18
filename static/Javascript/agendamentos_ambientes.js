
function abrirModalAgendamento(id, nome) {
    const modal = document.getElementById("modal-agendamento");
    const ambienteInput = document.getElementById("agendamento-ambiente-id");
    const titulo = document.getElementById("titulo-modal");

    if (!modal || !ambienteInput) {
        mostrarErro("Não foi possível abrir o modal de agendamento.");
        return;
    }

    ambienteInput.value = id;

    if (titulo) {
        titulo.textContent = `Novo Agendamento - ${nome}`;
    }

    modal.style.display = "flex";
}

function fecharModalAgendamento() {
    const modal = document.getElementById("modal-agendamento");
    const form = document.getElementById("form-agendamento");

    if (modal) {
        modal.style.display = "none";
    }

    if (form) {
        form.reset();
    }
}

function configurarFormularioAgendamento() {
    const form = document.getElementById("form-agendamento");

    if (!form || form.dataset.listenerConfigurado === "true") {
        return;
    }

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const ambienteInput = document.getElementById(
            "agendamento-ambiente-id"
        );

        const dataInput = document.getElementById("ambiente-data");
        const horaInicioInput = document.getElementById("ambiente-hora_inicio");
        const horaFimInput = document.getElementById("ambiente-hora_fim");
        const finalidadeInput = document.getElementById("ambiente-finalidade");

        if (
            !ambienteInput ||
            !dataInput ||
            !horaInicioInput ||
            !horaFimInput ||
            !finalidadeInput
        ) {
            mostrarErro("Não foi possível localizar todos os campos do formulário.");
            return;
        }

        const ambiente_id = ambienteInput.value;
        const data = dataInput.value;
        const hora_inicio = horaInicioInput.value;
        const hora_fim = horaFimInput.value;
        const finalidade = finalidadeInput.value.trim();

        if (!ambiente_id) {
            mostrarErro("Ambiente não identificado.");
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
            mostrarErro(
                "O horário de término deve ser posterior ao horário de início."
            );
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
            mensagem: "Deseja realmente realizar este agendamento de ambiente?",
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
            ambiente_id: ambiente_id,
            data: data,
            hora_inicio: hora_inicio,
            hora_fim: hora_fim,
            finalidade: finalidade,
            status: "pendente"
        };

        const btn = form.querySelector(".btn-confirmar");

        const textoOriginal = btn
            ? btn.textContent
            : "Confirmar Agendamento";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Agendando...";
            }

            const response = await fetch("/agendamentos", {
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
                    res.message ||
                    res.mensagem ||
                    "Este horário já está reservado."
                );
            }

            if (!response.ok) {
                throw new Error(
                    res.message ||
                    res.mensagem ||
                    res.erro ||
                    "Erro ao realizar agendamento."
                );
            }

            mostrarSucesso(
                res.mensagem || "Agendamento realizado com sucesso!"
            );

            fecharModalAgendamento();

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao realizar agendamento:", error);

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
        configurarFormularioAgendamento
    );
} else {
    configurarFormularioAgendamento();
}
