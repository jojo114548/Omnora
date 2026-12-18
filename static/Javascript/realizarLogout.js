
function obterCookie(nome) {
    const cookies = document.cookie.split(";");

    for (let cookie of cookies) {
        cookie = cookie.trim();

        if (cookie.startsWith(nome + "=")) {
            return decodeURIComponent(
                cookie.substring(nome.length + 1)
            );
        }
    }

    return null;
}

async function realizarLogout() {
    const confirmado = await confirmarAcao({
        titulo: "Encerrar sessão",
        mensagem: "Tem certeza de que deseja sair da sua conta?",
        textoConfirmar: "Sim, sair",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    try {
        const csrfToken = obterCookie("csrf_access_token");

        if (!csrfToken) {
            mostrarErro("Não foi possível validar a segurança da sessão. Atualize a página e tente novamente.");
            return;
        }

        const resposta = await fetch("/logout", {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": csrfToken,
                "X-Requested-With": "XMLHttpRequest"
            }
        });

        if (!resposta.ok) {
            throw new Error("Não foi possível encerrar a sessão.");
        }

        window.location.href = "/";

    } catch (erro) {
        console.error("Erro ao realizar logout:", erro);

        mostrarErro(
            erro.message || "Ocorreu um erro ao tentar sair da conta."
        );
    }
}
