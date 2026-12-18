

function abrirModalEditar(button) {
    try {
        const ambiente = JSON.parse(
            button.getAttribute("data-ambiente")
        );

        const modal = document.getElementById("modal-editar");

        if (!modal) {
            mostrarErro(
                "Erro",
                "Modal de edição não encontrado."
            );
            return;
        }

        modal.style.display = "flex";

        document.getElementById("edit-id").value = ambiente.id || "";
        document.getElementById("edit-nome").value = ambiente.name || "";
        document.getElementById("edit-descricao").value = ambiente.descricao || "";
        document.getElementById("edit-capacidade").value = ambiente.capacidade ?? "";
        document.getElementById("edit-status").value = ambiente.status || "Disponivel";
        document.getElementById("edit-area").value = ambiente.area || "";
        document.getElementById("edit-localizacao").value = ambiente.localizacao || "";

        if (ambiente.type) {
            document.getElementById("edit-type").value = ambiente.type;
        }

        const preview = document.getElementById(
            "edit-ambiente-preview-imagem"
        );

        const imagemAtualInput = document.getElementById(
            "edit-ambiente-image-atual"
        );

        if (preview) {
            if (ambiente.image) {
                preview.src = ambiente.image;
                preview.style.display = "block";
            } else {
                preview.src = "";
                preview.style.display = "none";
            }
        }

        if (imagemAtualInput) {
            imagemAtualInput.value = ambiente.image || "";
        }

        const inputImagem = document.getElementById("edit-imagem");

        if (inputImagem) {
            inputImagem.value = "";
        }

        const container = document.getElementById(
            "edit-ambiente-recursos-container"
        );

        if (container) {
            container.innerHTML = "";

            if (
                Array.isArray(ambiente.recursos) &&
                ambiente.recursos.length > 0
            ) {
                ambiente.recursos.forEach(recurso => {
                    const input = document.createElement("input");

                    input.type = "text";
                    input.name = "recursos[]";
                    input.value = recurso || "";
                    input.placeholder = "Ex: Projetor";
                    input.style.marginBottom = "8px";
                    input.style.width = "100%";

                    container.appendChild(input);
                });
            } else {
                addrecursosEdit();
            }
        }

    } catch (error) {
        console.error("Erro ao abrir edição do ambiente:", error);

        mostrarErro(
            "Erro",
            "Não foi possível carregar os dados do ambiente."
        );
    }
}

function fecharModalEditar() {
    const modal = document.getElementById("modal-editar");

    if (modal) {
        modal.style.display = "none";
    }

    const preview = document.getElementById(
        "edit-ambiente-preview-imagem"
    );

    if (preview) {
        preview.style.display = "none";
        preview.src = "";
    }

    const inputImagem = document.getElementById("edit-imagem");

    if (inputImagem) {
        inputImagem.value = "";
    }

    const imagemAtualInput = document.getElementById(
        "edit-ambiente-image-atual"
    );

    if (imagemAtualInput) {
        imagemAtualInput.value = "";
    }
}

function addrecursosEdit() {
    const container = document.getElementById(
        "edit-ambiente-recursos-container"
    );

    if (!container) return;

    const input = document.createElement("input");

    input.type = "text";
    input.name = "recursos[]";
    input.placeholder = "Ex: Projetor";
    input.style.marginBottom = "8px";
    input.style.width = "100%";

    container.appendChild(input);
}

function configurarPreviewImagemAmbiente() {
    const inputImagem = document.getElementById("edit-imagem");

    const preview = document.getElementById(
        "edit-ambiente-preview-imagem"
    );

    if (!inputImagem || !preview) return;

    if (inputImagem.dataset.listenerConfigurado === "true") return;

    inputImagem.dataset.listenerConfigurado = "true";

    inputImagem.addEventListener("change", function () {
        const file = this.files[0];

        if (!file) return;

        if (!file.type.startsWith("image/")) {
            mostrarErro(
                "Arquivo inválido",
                "Selecione um arquivo de imagem válido."
            );

            this.value = "";
            return;
        }

        const reader = new FileReader();

        reader.onload = function (e) {
            preview.src = e.target.result;
            preview.style.display = "block";
        };

        reader.onerror = function () {
            mostrarErro(
                "Erro",
                "Não foi possível carregar a imagem."
            );
        };

        reader.readAsDataURL(file);
    });
}

function configurarFormularioEditarAmbiente() {
    const form = document.getElementById("form-editar-ambiente");

    if (!form || form.dataset.listenerConfigurado === "true") return;

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        if (!form.checkValidity()) {
            form.reportValidity();
            return;
        }

        const id = document.getElementById("edit-id")?.value;

        if (!id) {
            mostrarErro(
                "Erro",
                "ID do ambiente não encontrado."
            );
            return;
        }

        const confirmado = await confirmarAcao({
            titulo: "Atualizar ambiente",
            mensagem: "Deseja realmente salvar as alterações deste ambiente?",
            textoConfirmar: "Salvar alterações",
            textoCancelar: "Cancelar"
        });

        if (!confirmado) return;

        const csrfToken = obterCookie("csrf_access_token");

        if (!csrfToken) {
            mostrarErro(
                "Erro de segurança",
                "Token de segurança não encontrado. Atualize a página e tente novamente."
            );
            return;
        }

        const formData = new FormData(form);
        const btn = form.querySelector('button[type="submit"]');
        const textoOriginal = btn ? btn.textContent : "Salvar";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Salvando...";
            }

            const response = await fetch(`/ambientes/${id}`, {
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
                    "Erro ao atualizar ambiente."
                );
            }

            fecharModalEditar();

            mostrarSucesso(
                "Ambiente atualizado",
                data.mensagem || "Ambiente atualizado com sucesso!"
            );

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao atualizar ambiente:", error);

            mostrarErro(
                "Erro ao atualizar ambiente",
                error.message || "Não foi possível atualizar o ambiente."
            );

        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = textoOriginal;
            }
        }
    });
}

function inicializarEdicaoAmbiente() {
    configurarPreviewImagemAmbiente();
    configurarFormularioEditarAmbiente();
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        inicializarEdicaoAmbiente
    );
} else {
    inicializarEdicaoAmbiente();
}

