
function abrirModalAmbiente() {
    const modal = document.getElementById("add-ambiente-modal");

    if (!modal) {
        mostrarErro("Modal de cadastro de ambiente não encontrado.");
        return;
    }

    modal.style.display = "flex";
}

function fecharModalAmbiente() {
    const modal = document.getElementById("add-ambiente-modal");

    if (modal) {
        modal.style.display = "none";
    }
}

function addrecursos() {
    const container = document.getElementById("especificacoes-container");

    if (!container) {
        mostrarErro("Container de recursos não encontrado.");
        return;
    }

    const input = document.createElement("input");

    input.type = "text";
    input.name = "recursos[]";
    input.placeholder = "Ex: Projetor";
    input.style.marginBottom = "8px";
    input.style.width = "100%";

    container.appendChild(input);
}

function configurarFormularioCadastroAmbiente() {
    const form = document.getElementById("add-ambiente-form");

    if (!form || form.dataset.listenerConfigurado === "true") {
        return;
    }

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const nome = document.getElementById("ambiente-name");
        const tipo = document.getElementById("ambiente-type");
        const capacidadeInput = document.getElementById("ambiente-capacidade");

        if (!nome || !tipo || !capacidadeInput) {
            mostrarErro("Não foi possível localizar os campos do formulário.");
            return;
        }

        if (!nome.value.trim()) {
            mostrarErro("Informe o nome do ambiente.");
            nome.focus();
            return;
        }

        if (!tipo.value) {
            mostrarErro("Selecione o tipo do ambiente.");
            tipo.focus();
            return;
        }

        const capacidade = Number(capacidadeInput.value);

        if (
            capacidadeInput.value.trim() === "" ||
            !Number.isInteger(capacidade) ||
            capacidade <= 0
        ) {
            mostrarErro("Informe uma capacidade válida.");
            capacidadeInput.focus();
            return;
        }

        const confirmado = await confirmarAcao({
            titulo: "Cadastrar ambiente",
            mensagem: "Deseja realmente cadastrar este ambiente?",
            textoConfirmar: "Cadastrar ambiente",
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

        const formData = new FormData();

        formData.append("name", nome.value.trim());
        formData.append("type", tipo.value);
        formData.append(
            "descricao",
            document.getElementById("ambiente-descricao")?.value.trim() || ""
        );
        formData.append("capacidade", capacidade);
        formData.append(
            "status",
            document.getElementById("ambiente-status")?.value || ""
        );
        formData.append(
            "area",
            document.getElementById("ambiente-area")?.value.trim() || ""
        );
        formData.append(
            "localizacao",
            document.getElementById("ambiente-localizacao")?.value.trim() || ""
        );

        const imagemInput = document.getElementById("ambiente-image");
        const imagem = imagemInput?.files?.[0];

        if (imagem) {
            formData.append("image", imagem);
        }

        document.querySelectorAll(
            '#especificacoes-container input[name="recursos[]"]'
        ).forEach(input => {
            const recurso = input.value.trim();

            if (recurso) {
                formData.append("recursos[]", recurso);
            }
        });

        const btn = form.querySelector(".btn-primary");
        const textoOriginal = btn
            ? btn.textContent
            : "Salvar Ambiente";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Cadastrando...";
            }

            const response = await fetch("/novo-ambiente", {
                method: "POST",
                body: formData,
                credentials: "same-origin",
                headers: {
                    "X-CSRF-TOKEN": csrfToken
                }
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.erro ||
                    data.mensagem ||
                    "Erro ao cadastrar ambiente."
                );
            }

            fecharModalAmbiente();

            form.reset();

            const container = document.getElementById(
                "especificacoes-container"
            );

            if (container) {
                container.innerHTML = "";
            }

            mostrarSucesso(
                data.mensagem || "Ambiente cadastrado com sucesso!"
            );

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao cadastrar ambiente:", error);

            mostrarErro(
                error.message || "Erro ao cadastrar ambiente."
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
        configurarFormularioCadastroAmbiente
    );
} else {
    configurarFormularioCadastroAmbiente();
}
