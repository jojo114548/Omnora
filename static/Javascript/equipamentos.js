

async function excluirEquipamento(id) {
    const confirmado = await confirmarAcao({
        titulo: "Excluir equipamento",
        mensagem: "Tem certeza de que deseja excluir este equipamento? Essa ação poderá afetar os agendamentos relacionados.",
        textoConfirmar: "Sim, excluir",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    try {
        const response = await fetch(`/equipamentos/${id}`, {
            method: "DELETE",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.erro || "Erro ao excluir equipamento."
            );
        }

        mostrarSucesso(
            "Equipamento excluído",
            data.mensagem || "Equipamento excluído com sucesso!"
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao excluir equipamento:", error);

        mostrarErro(
            "Erro ao excluir equipamento",
            error.message || "Não foi possível excluir o equipamento."
        );
    }
}

