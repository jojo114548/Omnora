
function abrirEditarUsuarioADM(
    id,
    image,
    name,
    email,
    cpf,
    rg,
    dataNascimento,
    telefone,
    endereco,
    departamento,
    funcao,
    role,
    status
) {
    try {
        const modal = document.getElementById("edit-config-modal-ADM");

        if (!modal) {
            mostrarErro(
                "Erro",
                "Modal de edição administrativa não encontrado."
            );
            return;
        }

        const campos = {
            "edit-user-id-ADM": id,
            "edit-user-name-ADM": name,
            "edit-user-email-ADM": email,
            "edit-user-cpf-ADM": cpf,
            "edit-user-rg-ADM": rg,
            "edit-user-data-nascimento-ADM": dataNascimento,
            "edit-user-telefone-ADM": telefone,
            "edit-user-endereco-ADM": endereco,
            "edit-user-departamento-ADM": departamento,
            "edit-user-funcao-ADM": funcao,
            "edit-user-role-ADM": role,
            "edit-user-status-ADM": status
        };

        Object.entries(campos).forEach(([campoId, valor]) => {
            const campo = document.getElementById(campoId);

            if (campo) {
                campo.value = valor ?? "";
            }
        });

        const imagemFileInput = document.getElementById(
            "edit-image-atual-ADM"
        );

        if (imagemFileInput) {
            imagemFileInput.value = "";
        }

        const preview = document.getElementById(
            "edit-usuario-preview-imagem-ADM"
        );

        const imagemAtualInput = document.getElementById(
            "edit-usuario-image-atual-ADM"
        );

        if (image && image !== "None") {
            if (preview) {
                preview.src = image;
                preview.style.display = "block";
            }

            if (imagemAtualInput) {
                imagemAtualInput.value = image;
            }
        } else {
            if (preview) {
                preview.style.display = "none";
                preview.src = "";
            }

            if (imagemAtualInput) {
                imagemAtualInput.value = "";
            }
        }

        modal.style.display = "flex";

    } catch (erro) {
        console.error("Erro ao abrir edição administrativa:", erro);

        mostrarErro(
            "Erro",
            "Não foi possível abrir a edição do usuário."
        );
    }
}

function configurarFormularioUsuarioADM() {
    const form = document.getElementById("edit-config-form-ADM");

    if (!form) {
        console.warn("Formulário administrativo não encontrado.");
        return;
    }

    if (form.dataset.eventoConfigurado === "true") {
        return;
    }

    form.dataset.eventoConfigurado = "true";

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        if (!form.checkValidity()) {
            form.reportValidity();
            return;
        }

        const confirmado = await confirmarAcao({
            titulo: "Atualizar usuário",
            mensagem: "Deseja realmente salvar as alterações realizadas neste usuário?",
            textoConfirmar: "Salvar alterações",
            textoCancelar: "Cancelar"
        });

        if (!confirmado) return;

        const id = document.getElementById(
            "edit-user-id-ADM"
        )?.value;

        if (!id) {
            mostrarErro(
                "Erro",
                "ID do usuário não encontrado."
            );
            return;
        }

        const formData = new FormData();

        const campos = [
            ["name", "edit-user-name-ADM"],
            ["email", "edit-user-email-ADM"],
            ["cpf", "edit-user-cpf-ADM"],
            ["rg", "edit-user-rg-ADM"],
            ["data_nascimento", "edit-user-data-nascimento-ADM"],
            ["telefone", "edit-user-telefone-ADM"],
            ["endereco", "edit-user-endereco-ADM"],
            ["departamento", "edit-user-departamento-ADM"],
            ["funcao", "edit-user-funcao-ADM"],
            ["role", "edit-user-role-ADM"],
            ["status", "edit-user-status-ADM"]
        ];

        campos.forEach(([nome, idCampo]) => {
            const campo = document.getElementById(idCampo);

            if (campo) {
                formData.append(nome, campo.value);
            }
        });

        const imagemAtual = document.getElementById(
            "edit-usuario-image-atual-ADM"
        );

        if (imagemAtual) {
            formData.append("image_atual", imagemAtual.value);
        }

        const imagemInput = document.getElementById(
            "edit-image-atual-ADM"
        );

        if (imagemInput && imagemInput.files.length > 0) {
            formData.append("image", imagemInput.files[0]);
        }

        const btn = form.querySelector(".btn-primary");
        const textoOriginal = btn?.textContent || "Salvar";

        if (btn) {
            btn.disabled = true;
            btn.textContent = "Salvando...";
        }

        try {
            const resposta = await fetch(`/usuarios/${id}`, {
                method: "PUT",
                credentials: "same-origin",
                headers: {
                    "X-CSRF-TOKEN": obterCookie("csrf_access_token")
                },
                body: formData
            });

            const dados = await resposta.json();

            if (!resposta.ok) {
                throw new Error(
                    dados.erro ||
                    dados.mensagem ||
                    "Erro ao atualizar usuário."
                );
            }

            fecharEditarUsuarioADM();

            mostrarSucesso(
                "Sucesso",
                dados.mensagem || "Usuário atualizado com sucesso!"
            );

            setTimeout(() => {
                window.location.reload();
            }, 1000);

        } catch (erro) {
            console.error("Erro ao atualizar usuário:", erro);

            mostrarErro(
                "Erro ao atualizar usuário",
                erro.message || "Não foi possível atualizar o usuário."
            );

        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = textoOriginal;
            }
        }
    });
}

function fecharEditarUsuarioADM() {
    const modal = document.getElementById(
        "edit-config-modal-ADM"
    );

    if (modal) {
        modal.style.display = "none";
    }

    const preview = document.getElementById(
        "edit-usuario-preview-imagem-ADM"
    );

    if (preview) {
        preview.style.display = "none";
        preview.src = "";
    }

    const imagemInput = document.getElementById(
        "edit-image-atual-ADM"
    );

    if (imagemInput) {
        imagemInput.value = "";
    }
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        configurarFormularioUsuarioADM
    );
} else {
    configurarFormularioUsuarioADM();
}

