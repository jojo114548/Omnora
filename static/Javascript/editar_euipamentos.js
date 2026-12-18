

function abrirModalEditarEquipamento(button) {
    try {
        const equipamento = JSON.parse(
            button.getAttribute("data-equipamento")
        );

        const modal = document.getElementById("modalEditarEquipamento");

        if (!modal) {
            mostrarErro(
                "Erro",
                "Modal de edição não encontrado."
            );
            return;
        }

        modal.style.display = "flex";

        document.getElementById("edit_id").value = equipamento.id || "";
        document.getElementById("edit_name").value = equipamento.name || "";
        document.getElementById("edit_categoria").value = equipamento.categoria || "";
        document.getElementById("edit_status").value = equipamento.status || "Disponivel";
        document.getElementById("edit_marca").value = equipamento.marca || "";
        document.getElementById("edit_modelo").value = equipamento.modelo || "";
        document.getElementById("edit_condicao").value = equipamento.condicao || "";
        document.getElementById("edit_descricao").value = equipamento.descricao || "";
        document.getElementById("edit_quantidade_disponivel").value =
            equipamento.quantidade_disponivel ?? 0;

        const preview = document.getElementById(
            "edit-equipamento-preview-imagem"
        );

        const imagemAtualInput = document.getElementById(
            "edit-equipamento-image-atual"
        );

        if (preview) {
            if (equipamento.image) {
                preview.src = equipamento.image;
                preview.style.display = "block";
            } else {
                preview.src = "";
                preview.style.display = "none";
            }
        }

        if (imagemAtualInput) {
            imagemAtualInput.value = equipamento.image || "";
        }

        const inputImagem = document.getElementById("edit_imagem");

        if (inputImagem) {
            inputImagem.value = "";
        }

        const container = document.getElementById(
            "edit-especificacoes-container"
        );

        if (container) {
            container.innerHTML = "";

            if (
                Array.isArray(equipamento.especificacoes) &&
                equipamento.especificacoes.length > 0
            ) {
                equipamento.especificacoes.forEach(especificacao => {
                    const input = document.createElement("input");

                    input.type = "text";
                    input.name = "especificacoes[]";
                    input.value = especificacao || "";
                    input.placeholder = "Ex: USB-C";
                    input.style.marginBottom = "8px";
                    input.style.width = "100%";

                    container.appendChild(input);
                });
            } else {
                addEditEspecificacao();
            }
        }

    } catch (error) {
        console.error("Erro ao abrir edição do equipamento:", error);

        mostrarErro(
            "Erro",
            "Não foi possível carregar os dados do equipamento."
        );
    }
}

function fecharModalEditarEquipamento() {
    const modal = document.getElementById("modalEditarEquipamento");

    if (modal) {
        modal.style.display = "none";
    }

    const preview = document.getElementById(
        "edit-equipamento-preview-imagem"
    );

    if (preview) {
        preview.style.display = "none";
        preview.src = "";
    }

    const inputImagem = document.getElementById("edit_imagem");

    if (inputImagem) {
        inputImagem.value = "";
    }

    const imagemAtualInput = document.getElementById(
        "edit-equipamento-image-atual"
    );

    if (imagemAtualInput) {
        imagemAtualInput.value = "";
    }
}

function addEditEspecificacao() {
    const container = document.getElementById(
        "edit-especificacoes-container"
    );

    if (!container) return;

    const input = document.createElement("input");

    input.type = "text";
    input.name = "especificacoes[]";
    input.placeholder = "Ex: USB-C";
    input.style.marginBottom = "8px";
    input.style.width = "100%";

    container.appendChild(input);
}

function configurarPreviewImagemEquipamento() {
    const inputImagem = document.getElementById("edit_imagem");

    const preview = document.getElementById(
        "edit-equipamento-preview-imagem"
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

function configurarFormularioEditarEquipamento() {
    const form = document.getElementById("form-editar-equipamento");

    if (!form || form.dataset.listenerConfigurado === "true") return;

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        if (!form.checkValidity()) {
            form.reportValidity();
            return;
        }

        const id = document.getElementById("edit_id")?.value;

        if (!id) {
            mostrarErro(
                "Erro",
                "ID do equipamento não encontrado."
            );
            return;
        }

        const btn = form.querySelector(".btn-salvar");

        const confirmado = await confirmarAcao({
            titulo: "Atualizar equipamento",
            mensagem: "Deseja realmente salvar as alterações deste equipamento?",
            textoConfirmar: "Salvar alterações",
            textoCancelar: "Cancelar"
        });

        if (!confirmado) return;

        const formData = new FormData(form);

        const csrfToken = obterCookie("csrf_access_token");

        if (!csrfToken) {
            mostrarErro(
                "Erro de segurança",
                "Token de segurança não encontrado. Atualize a página e tente novamente."
            );
            return;
        }

        const textoOriginal = btn ? btn.textContent : "Salvar";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Salvando...";
            }

            const response = await fetch(`/editar-equipamento/${id}`, {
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
                    "Erro ao atualizar equipamento."
                );
            }

            fecharModalEditarEquipamento();

            mostrarSucesso(
                "Equipamento atualizado",
                data.mensagem || "Equipamento atualizado com sucesso!"
            );

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao atualizar equipamento:", error);

            mostrarErro(
                "Erro ao atualizar equipamento",
                error.message || "Não foi possível atualizar o equipamento."
            );

        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = textoOriginal;
            }
        }
    });
}

function inicializarEdicaoEquipamento() {
    configurarPreviewImagemEquipamento();
    configurarFormularioEditarEquipamento();
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        inicializarEdicaoEquipamento
    );
} else {
    inicializarEdicaoEquipamento();
}

