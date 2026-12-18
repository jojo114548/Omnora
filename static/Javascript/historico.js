
async function cancelarHistorico(id) {
    const confirmado = await confirmarAcao({
        titulo: "Cancelar agendamento",
        mensagem: "Deseja realmente cancelar este agendamento?",
        textoConfirmar: "Sim, cancelar",
        textoCancelar: "Voltar"
    });

    if (!confirmado) return;

    try {
        const res = await fetch(`/historico/cancelar/${id}`, {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.erro || "Erro ao cancelar agendamento.");
        }

        mostrarSucesso(
            "Agendamento cancelado",
            data.mensagem || "Agendamento cancelado com sucesso."
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (erro) {
        console.error("Erro ao cancelar agendamento:", erro);

        mostrarErro(
            "Erro ao cancelar agendamento",
            erro.message || "Não foi possível cancelar o agendamento."
        );
    }
}

async function cancelarHistoricoEquip(id) {
    const confirmado = await confirmarAcao({
        titulo: "Cancelar equipamento",
        mensagem: "Deseja realmente cancelar este agendamento de equipamento?",
        textoConfirmar: "Sim, cancelar",
        textoCancelar: "Voltar"
    });

    if (!confirmado) return;

    try {
        const res = await fetch(`/historico_equipamentos/cancelar/${id}`, {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.erro || "Erro ao cancelar equipamento.");
        }

        mostrarSucesso(
            "Agendamento cancelado",
            data.mensagem || "Equipamento cancelado com sucesso."
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (erro) {
        console.error("Erro ao cancelar equipamento:", erro);

        mostrarErro(
            "Erro ao cancelar equipamento",
            erro.message || "Não foi possível cancelar o equipamento."
        );
    }
}

function toggleAcoes(event, btn) {
    event.stopPropagation();

    const dropdown = btn.nextElementSibling;

    if (!dropdown) return;

    const jaAberto = dropdown.classList.contains("active");

    document.querySelectorAll(".opcoes-td.active").forEach(el => {
        el.classList.remove("active");
    });

    if (!jaAberto) {
        dropdown.classList.add("active");
    }
}

document.addEventListener("click", () => {
    document.querySelectorAll(".opcoes-td.active").forEach(el => {
        el.classList.remove("active");
    });
});

async function deletarHistorico(id) {
    const confirmado = await confirmarAcao({
        titulo: "Excluir histórico",
        mensagem: "Deseja realmente excluir este registro de agendamento? Essa ação não poderá ser desfeita.",
        textoConfirmar: "Sim, excluir",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    try {
        const response = await fetch(`/historico/deletar/${id}`, {
            method: "DELETE",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.erro || "Erro ao excluir histórico.");
        }

        mostrarSucesso(
            "Histórico excluído",
            result.mensagem || "Agendamento excluído com sucesso."
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao excluir histórico:", error);

        mostrarErro(
            "Erro ao excluir histórico",
            error.message || "Não foi possível excluir o histórico."
        );
    }
}

async function deletarHistoricoEquip(id) {
    const confirmado = await confirmarAcao({
        titulo: "Excluir histórico",
        mensagem: "Deseja realmente excluir este registro de equipamento? Essa ação não poderá ser desfeita.",
        textoConfirmar: "Sim, excluir",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    try {
        const response = await fetch(
            `/historico_equipamentos/deletar/${id}`,
            {
                method: "DELETE",
                credentials: "same-origin",
                headers: {
                    "X-CSRF-TOKEN": obterCookie("csrf_access_token")
                }
            }
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.erro || "Erro ao excluir histórico.");
        }

        mostrarSucesso(
            "Histórico excluído",
            result.mensagem || "Agendamento de equipamento excluído com sucesso."
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao excluir histórico de equipamento:", error);

        mostrarErro(
            "Erro ao excluir histórico",
            error.message || "Não foi possível excluir o histórico de equipamento."
        );
    }
}

