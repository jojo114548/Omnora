

function Cadastrar() {
    const modal = document.getElementById("cadastrar-user-modal");

    if (!modal) {
        mostrarErro("Modal de cadastro não encontrado.");
        return;
    }

    modal.style.display = "flex";
}

function FecharCadastrar() {
    const modal = document.getElementById("cadastrar-user-modal");

    if (modal) {
        modal.style.display = "none";
    }
}

function configurarFormularioCadastrarUsuario() {
    const form = document.getElementById("cadastrar-user-Adm");

    if (!form || form.dataset.listenerConfigurado === "true") {
        return;
    }

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        const btn = form.querySelector(".btn-primary");

        const textoOriginal = btn
            ? btn.textContent
            : "Cadastrar";

        const csrfToken = obterCookie("csrf_access_token");

        if (!csrfToken) {
            mostrarErro(
                "Token de segurança não encontrado. Atualize a página e tente novamente."
            );
            return;
        }

        const formData = new FormData(form);

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Cadastrando...";
            }

            const response = await fetch("/novo-usuario", {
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
                    "Erro ao cadastrar usuário."
                );
            }

            FecharCadastrar();

            form.reset();

            mostrarSucesso(
                data.mensagem || "Usuário cadastrado com sucesso!"
            );

            setTimeout(() => {
                window.location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao cadastrar usuário:", error);

            mostrarErro(
                error.message || "Erro ao cadastrar usuário."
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
        configurarFormularioCadastrarUsuario
    );
} else {
    configurarFormularioCadastrarUsuario();
}

