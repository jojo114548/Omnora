
async function excluirAmbiente(id) {

    if (!id) {
        mostrarErro("Identificador do ambiente inválido.");
        return;
    }

    const confirmado = await confirmarAcao({
        titulo: "Excluir ambiente",
        mensagem: "Deseja realmente excluir este ambiente? Essa ação não poderá ser desfeita.",
        textoConfirmar: "Excluir ambiente",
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

    try {
        const response = await fetch(`/ambientes/${encodeURIComponent(id)}/`, {
            method: "DELETE",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": csrfToken,
                "X-Requested-With": "XMLHttpRequest"
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.erro ||
                data.mensagem ||
                "Não foi possível excluir o ambiente."
            );
        }

        mostrarSucesso(
            data.mensagem || "Ambiente excluído com sucesso!"
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao excluir ambiente:", error);

        mostrarErro(
            error.message || "Erro ao excluir ambiente."
        );
    }
}
