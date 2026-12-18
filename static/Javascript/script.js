

async function excluirUsuario(cpf, id) {
    const confirmado = await confirmarAcao({
        titulo: "Excluir usuário",
        mensagem: `Tem certeza que deseja excluir o usuário com CPF: ${cpf}? Essa ação não poderá ser desfeita.`,
        textoConfirmar: "Sim, excluir",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    try {
        const response = await fetch(`/usuarios/${id}`, {
            method: "DELETE",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.erro || "Erro ao excluir usuário.");
        }

        mostrarSucesso(
            "Sucesso",
            data.mensagem || "Usuário excluído com sucesso."
        );

        if (data.mensagem?.toLowerCase().includes("deslogado")) {
            setTimeout(() => {
                window.location.href = "/login";
            }, 1000);
        } else {
            setTimeout(() => {
                window.location.reload();
            }, 1000);
        }

    } catch (error) {
        console.error("Erro na requisição:", error);

        mostrarErro(
            "Erro ao excluir usuário",
            error.message || "Não foi possível excluir o usuário."
        );
    }
}

function preencherFormulario(button) {
    try {
        const container = document.querySelector(".container");

        if (!container) {
            mostrarErro(
                "Erro",
                "Formulário de usuário não encontrado."
            );
            return;
        }

        const usuario = JSON.parse(
            button.getAttribute("data-usuario")
        );

        container.style.display = "grid";

        document.getElementById("id").value = usuario.id ?? "";
        document.getElementById("nome").value = usuario.nome ?? "";
        document.getElementById("email").value = usuario.email ?? "";
        document.getElementById("idade").value = usuario.idade ?? "";
        document.getElementById("cpf").value = usuario.cpf ?? "";
        document.getElementById("perfil").value = usuario.perfil ?? "";

        const campoSenha = document.getElementById("senha");

        if (campoSenha) {
            campoSenha.value = "";
        }

    } catch (error) {
        console.error("Erro ao preencher formulário:", error);

        mostrarErro(
            "Erro",
            "Não foi possível carregar os dados do usuário."
        );
    }
}

const formularioUsuario = document.getElementById(
    "form-atualizar-usuario"
);

if (formularioUsuario) {
    formularioUsuario.addEventListener("submit", atualizarUsuario);
}

async function atualizarUsuario(event) {
    event.preventDefault();

    if (!formularioUsuario) return;

    if (!formularioUsuario.checkValidity()) {
        formularioUsuario.reportValidity();
        return;
    }

    const confirmado = await confirmarAcao({
        titulo: "Atualizar usuário",
        mensagem: "Tem certeza de que deseja alterar os dados deste usuário?",
        textoConfirmar: "Salvar alterações",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    const id = document.getElementById("id")?.value;

    if (!id) {
        mostrarErro("Erro", "ID do usuário não encontrado.");
        return;
    }

    const dadosUsuario = {
        nome: document.getElementById("nome").value,
        cpf: document.getElementById("cpf").value,
        email: document.getElementById("email").value,
        idade: document.getElementById("idade").value,
        perfil: document.getElementById("perfil").value
    };

    const campoSenha = document.getElementById("senha");

    if (campoSenha && campoSenha.value.trim() !== "") {
        dadosUsuario.senha = campoSenha.value;
    }

    const botao = formularioUsuario.querySelector(
        'button[type="submit"]'
    );

    const textoOriginal = botao?.textContent || "Salvar";

    if (botao) {
        botao.disabled = true;
        botao.textContent = "Salvando...";
    }

    try {
        const response = await fetch(`/usuarios/${id}`, {
            method: "PUT",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            },
            body: JSON.stringify(dadosUsuario)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.erro || "Erro ao atualizar usuário.");
        }

        mostrarSucesso(
            "Sucesso",
            data.mensagem || "Usuário atualizado com sucesso."
        );

        setTimeout(() => {
            window.location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao atualizar:", error);

        mostrarErro(
            "Erro ao atualizar usuário",
            error.message || "Não foi possível atualizar o usuário."
        );

    } finally {
        if (botao) {
            botao.disabled = false;
            botao.textContent = textoOriginal;
        }
    }
}

