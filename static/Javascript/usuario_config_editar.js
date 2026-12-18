

function abrirModalUsuario() {
    const modal = document.getElementById("modalUsuarioConfig");

    if (modal) {
        modal.style.display = "flex";
    } else {
        console.error("Modal de configuração do usuário não encontrado.");
        mostrarErro("Erro", "Não foi possível abrir as configurações da conta.");
    }
}

function fecharModalUsuario() {
    const modal = document.getElementById("modalUsuarioConfig");

    if (modal) {
        modal.style.display = "none";
    }
}

window.abrirEditarUsuario = function (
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
    funcao
) {
    try {
        const modal = document.getElementById("edit-config-modal");

        if (!modal) {
            console.error("Modal edit-config-modal não encontrado.");
            mostrarErro("Erro", "Não foi possível abrir a edição do perfil.");
            return;
        }

        fecharModalUsuario();

        const campos = {
            "edit-user-id": id,
            "edit-user-name": name,
            "edit-user-email": email,
            "edit-user-cpf": cpf,
            "edit-user-rg": rg,
            "edit-user-telefone": telefone,
            "edit-user-endereco": endereco,
            "edit-user-departamento": departamento,
            "edit-user-funcao": funcao
        };

        Object.entries(campos).forEach(([campoId, valor]) => {
            const campo = document.getElementById(campoId);

            if (campo) {
                campo.value = valor ?? "";
            } else {
                console.warn("Campo não encontrado:", campoId);
            }
        });

        const campoData = document.getElementById(
            "edit-user-data-nascimento"
        );

        if (campoData) {
            let data = dataNascimento ?? "";

            if (data && data !== "None") {
                if (data.includes("/")) {
                    const partes = data.split("/");

                    if (partes.length === 3) {
                        data = `${partes[2]}-${partes[1]}-${partes[0]}`;
                    }
                } else {
                    data = data.substring(0, 10);
                }
            } else {
                data = "";
            }

            campoData.value = data;
        }

        const imagemFileInput = document.getElementById(
            "edit-image-atual"
        );

        if (imagemFileInput) {
            imagemFileInput.value = "";
        }

        const preview = document.getElementById(
            "edit-usuario-preview-imagem"
        );

        const imagemAtualInput = document.getElementById(
            "edit-usuario-image-atual"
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
                preview.src = "";
                preview.style.display = "none";
            }

            if (imagemAtualInput) {
                imagemAtualInput.value = "";
            }
        }

        modal.style.display = "flex";

        

    } catch (erro) {
        console.error("Erro ao abrir modal de edição:", erro);
        mostrarErro("Erro", "Não foi possível abrir a edição do perfil.");
    }
};

function configurarFormularioUsuario() {
    const form = document.getElementById("edit-config-form");

    if (!form) {
        console.warn("Formulário de edição não encontrado.");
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

        const id = document.getElementById("edit-user-id")?.value;

        if (!id) {
            mostrarErro("Erro", "ID do usuário não encontrado.");
            return;
        }

        const formData = new FormData();

        const campos = [
            ["name", "edit-user-name"],
            ["email", "edit-user-email"],
            ["cpf", "edit-user-cpf"],
            ["rg", "edit-user-rg"],
            ["data_nascimento", "edit-user-data-nascimento"],
            ["telefone", "edit-user-telefone"],
            ["endereco", "edit-user-endereco"],
            ["departamento", "edit-user-departamento"],
            ["funcao", "edit-user-funcao"]
        ];

        campos.forEach(([nome, idCampo]) => {
            const campo = document.getElementById(idCampo);

            if (campo) {
                formData.append(nome, campo.value);
            }
        });

        const imagemAtual = document.getElementById(
            "edit-usuario-image-atual"
        );

        if (imagemAtual) {
            formData.append("image_atual", imagemAtual.value);
        }

        const imagemInput = document.getElementById("edit-image-atual");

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

            fecharEditarUsuario();

            mostrarSucesso(
                "Sucesso",
                dados.mensagem || "Perfil atualizado com sucesso!"
            );

            setTimeout(() => {
                window.location.reload();
            }, 1000);

        } catch (erro) {
            console.error("Erro ao atualizar usuário:", erro);

            mostrarErro(
                "Erro ao atualizar perfil",
                erro.message || "Erro ao atualizar usuário."
            );

        } finally {
            if (btn) {
                btn.disabled = false;
                btn.textContent = textoOriginal;
            }
        }
    });
}

function fecharEditarUsuario() {
    const modal = document.getElementById("edit-config-modal");

    if (modal) {
        modal.style.display = "none";
    }

    const preview = document.getElementById(
        "edit-usuario-preview-imagem"
    );

    if (preview) {
        preview.style.display = "none";
        preview.src = "";
    }

    const imagemInput = document.getElementById("edit-image-atual");

    if (imagemInput) {
        imagemInput.value = "";
    }

    const form = document.getElementById("edit-config-form");

    if (form) {
        const feedback = form.querySelector(".eq-upload");

        if (feedback) {
            feedback.classList.remove("has-file", "is-dragover");

            const nomeArquivo = feedback.querySelector(
                ".eq-upload__filename"
            );

            if (nomeArquivo) {
                nomeArquivo.textContent = "";
            }
        }
    }
}

if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        configurarFormularioUsuario
    );
} else {
    configurarFormularioUsuario();
}

