// ===============================
// Abrir modal
// ===============================
function abrirModalEquipamento() {
    const modal = document.getElementById("modalEquipamento");

    if (!modal) {
        mostrarErro("Modal de cadastro de equipamento não encontrado.");
        return;
    }

    modal.style.display = "flex";
}


// ===============================
// Fechar modal
// ===============================
function fecharModalEquipamento() {
    const modal = document.getElementById("modalEquipamento");

    if (modal) {
        modal.style.display = "none";
    }
}


// ===============================
// Adicionar especificação
// ===============================
function addEspecificacao() {
    const container = document.getElementById(
        "especificacoes-equipamento-container"
    );

    if (!container) {
        mostrarErro("Container de especificações não encontrado.");
        return;
    }

    const input = document.createElement("input");

    input.type = "text";
    input.name = "especificacao[]";
    input.placeholder = "Ex: HDMI";

    container.appendChild(input);
}


// ===============================
// Configurar formulário
// ===============================
function configurarFormularioCadastroEquipamento() {
    const form = document.getElementById(
        "form-cadastro-equipamento"
    );

    if (!form || form.dataset.listenerConfigurado === "true") {
        return;
    }

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        const quantidadeInput = document.getElementById(
            "quantidade_disponivel"
        );

        if (!quantidadeInput) {
            mostrarErro("Campo de quantidade não encontrado.");
            return;
        }

        // ===============================
        // Validar quantidade
        // ===============================
        const quantidade = Number(quantidadeInput.value);

        if (
            quantidadeInput.value.trim() === "" ||
            !Number.isInteger(quantidade) ||
            quantidade < 0
        ) {
            mostrarErro("Informe uma quantidade disponível válida.");
            quantidadeInput.focus();
            return;
        }

        // ===============================
        // Validar CSRF
        // ===============================
        const csrfToken = obterCookie("csrf_access_token");

        if (!csrfToken) {
            mostrarErro(
                "Token de segurança não encontrado. Atualize a página e tente novamente."
            );
            return;
        }

        const formData = new FormData(form);

        formData.set("quantidade_disponivel", quantidade);

        const btn = form.querySelector(".btn-primary");
        const textoOriginal = btn ? btn.textContent : "Cadastrar";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Cadastrando...";
            }

            const response = await fetch("/equipamento", {
                method: "POST",
                body: formData,
                credentials: "same-origin",
                headers: {
                    "X-CSRF-TOKEN": csrfToken
                }
            });

            // A rota original retornava texto.
            const resposta = await response.text();

            if (!response.ok) {
                let mensagem = "Erro ao cadastrar equipamento.";

                try {
                    const data = JSON.parse(resposta);
                    mensagem = data.erro || data.mensagem || mensagem;
                } catch (_) {
                    if (resposta) {
                        mensagem = resposta;
                    }
                }

                throw new Error(mensagem);
            }

            // ===============================
            // Sucesso
            // ===============================
            fecharModalEquipamento();

            form.reset();

            const container = document.getElementById(
                "especificacoes-equipamento-container"
            );

            if (container) {
                container.innerHTML = "";
            }

            mostrarSucesso(
                "Equipamento cadastrado com sucesso!"
            );

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao cadastrar equipamento:", error);

            mostrarErro(
                error.message || "Erro ao cadastrar equipamento."
            );

        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = textoOriginal;
            }
        }
    });
}


// ===============================
// Inicialização
// ===============================
if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        configurarFormularioCadastroEquipamento
    );
} else {
    configurarFormularioCadastroEquipamento();
}