

function modalConfig(event) {
    if (event) event.preventDefault();

    const modal = document.querySelector(".modal-configuracao");

    if (!modal) {
        mostrarErro("Modal de configurações não encontrado.");
        return;
    }

    modal.style.display = "flex";

    // Abre a aba Perfil por padrão
    switchTab("perfil");
}


function FecharConfig() {
    const modal = document.querySelector(".modal-configuracao");

    if (modal) {
        modal.style.display = "none";
    }
}

function switchTab(tabName) {
    if (!tabName) return;

    const aba = document.querySelector(
        `[data-tab="${tabName}"]`
    );

    const conteudo = document.getElementById(`tab-${tabName}`);

    if (!aba || !conteudo) {
        mostrarErro("Não foi possível abrir esta seção.");
        return;
    }

    document.querySelectorAll(".tab-item").forEach(tab => {
        tab.classList.remove("active");
    });

    document.querySelectorAll(".tab-content").forEach(content => {
        content.classList.remove("active");
    });

    aba.classList.add("active");
    conteudo.classList.add("active");
}

async function alterarSenha(event) {
    if (event) event.preventDefault();

    const form = document.getElementById("form-alterar-senha");

    if (!form) {
        mostrarErro("Formulário de alteração de senha não encontrado.");
        return;
    }

    const usuarioId = form.getAttribute("data-user-id");

    if (!usuarioId) {
        mostrarErro("Não foi possível identificar o usuário.");
        return;
    }

    const senhaAtual = document.getElementById("senha-atual")?.value.trim();
    const senhaNova = document.getElementById("senha-nova")?.value.trim();
    const confirmar = document.getElementById("confirmar-senha")?.value.trim();

    if (!senhaAtual || !senhaNova || !confirmar) {
        mostrarErro("Preencha todos os campos.");
        return;
    }

    if (senhaNova !== confirmar) {
        mostrarErro("As senhas não coincidem.");
        return;
    }

    if (senhaAtual === senhaNova) {
        mostrarErro("A nova senha não pode ser igual à senha atual.");
        return;
    }

    if (senhaNova.length < 6) {
        mostrarErro("A senha deve ter no mínimo 6 caracteres.");
        return;
    }

    const csrfToken = obterCookie("csrf_access_token");

    if (!csrfToken) {
        mostrarErro("Token de segurança não encontrado. Atualize a página e tente novamente.");
        return;
    }

    const btn = form.querySelector('button[type="submit"]');
    const textoOriginal = btn ? btn.textContent : "Alterar senha";

    try {
        if (btn) {
            btn.disabled = true;
            btn.textContent = "Alterando...";
        }

        const response = await fetch(`/usuarios/${usuarioId}/senha`, {
            method: "PUT",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-TOKEN": csrfToken
            },
            body: JSON.stringify({
                senha_atual: senhaAtual,
                senha_nova: senhaNova
            })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.erro ||
                data.mensagem ||
                "Erro ao alterar senha."
            );
        }

        if (data.erro) {
            throw new Error(data.erro);
        }

        mostrarSucesso(
            data.mensagem || "Senha alterada com sucesso!"
        );

        document.getElementById("senha-atual").value = "";
        document.getElementById("senha-nova").value = "";
        document.getElementById("confirmar-senha").value = "";

        perfil();

    } catch (error) {
        console.error("Erro ao alterar senha:", error);

        mostrarErro(
            error.message || "Erro ao alterar senha."
        );

    } finally {
        if (btn) {
            btn.disabled = false;
            btn.textContent = textoOriginal;
        }
    }
}

async function excluirUsuario(id) {
    if (!id) {
        mostrarErro("ID do usuário não encontrado.");
        return;
    }

    const confirmado = await confirmarAcao({
        titulo: "Excluir minha conta",
        mensagem: "Tem certeza que deseja excluir sua conta? Essa ação é irreversível.",
        textoConfirmar: "Sim, excluir minha conta",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    const csrfToken = obterCookie("csrf_access_token");

    if (!csrfToken) {
        mostrarErro("Token de segurança não encontrado. Atualize a página e tente novamente.");
        return;
    }

    try {
        const response = await fetch(`/usuarios/${id}`, {
            method: "DELETE",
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
                "Não foi possível excluir sua conta."
            );
        }

        mostrarSucesso(
            data.mensagem || "Conta excluída com sucesso!"
        );

        setTimeout(() => {
            window.location.href = "/login";
        }, 1200);

    } catch (error) {
        console.error("Erro ao excluir conta:", error);

        mostrarErro(
            error.message || "Erro ao excluir conta."
        );
    }
}

