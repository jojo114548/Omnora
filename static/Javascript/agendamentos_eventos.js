
function abrirModal() {
    const modal = document.getElementById("modalAgendamento");

    if (modal) {
        modal.style.display = "flex";
    }
}

function fecharModal() {
    const modal = document.getElementById("modalAgendamento");
    const form = document.getElementById("formEvento");
    const container = document.getElementById("equipamentos-container");

    if (modal) {
        modal.style.display = "none";
    }

    if (form) {
        form.reset();
    }

    if (container) {
        const items = container.querySelectorAll(".equipamento-item");

        items.forEach((item, index) => {
            if (index > 0) {
                item.remove();
            }
        });

        atualizarBotoesRemover();
    }

    atualizarCapacidadeAmbiente();
}

function adicionarEquipamento() {
    const container = document.getElementById("equipamentos-container");

    if (!container) {
        mostrarErro("Container de equipamentos não encontrado.");
        return;
    }

    const primeiroItem = container.querySelector(".equipamento-item");

    if (!primeiroItem) {
        mostrarErro("Não foi possível adicionar um equipamento.");
        return;
    }

    const novoItem = primeiroItem.cloneNode(true);

    const select = novoItem.querySelector('select[name="equipamentos[]"]');
    const input = novoItem.querySelector('input[name="quantidades[]"]');
    const btnRemove = novoItem.querySelector(".btn-remove-equipamento");

    if (select) {
        select.value = "";
    }

    if (input) {
        input.value = "1";
    }

    if (btnRemove) {
        btnRemove.style.display = "block";
    }

    container.appendChild(novoItem);

    atualizarBotoesRemover();
}

function removerEquipamento(button) {
    const item = button?.closest(".equipamento-item");

    if (item) {
        item.remove();
    }

    atualizarBotoesRemover();
}

function atualizarBotoesRemover() {
    const container = document.getElementById("equipamentos-container");

    if (!container) return;

    const items = container.querySelectorAll(".equipamento-item");

    items.forEach(item => {
        const btn = item.querySelector(".btn-remove-equipamento");

        if (btn) {
            btn.style.display = items.length > 1 ? "block" : "none";
        }
    });
}

function atualizarCapacidadeAmbiente() {
    const select = document.getElementById("ambiente_id");
    const infoDiv = document.getElementById("ambiente-info");
    const capacidadeInput = document.getElementById("capacidade");
    const hintDiv = document.getElementById("capacidade-hint");

    if (!select || !capacidadeInput) return;

    const option = select.options[select.selectedIndex];
    const capacidade = option?.getAttribute("data-capacidade");

    if (capacidade && Number(capacidade) > 0) {
        if (infoDiv) {
            infoDiv.textContent =
                `Capacidade máxima do ambiente: ${capacidade} pessoas`;
        }

        capacidadeInput.max = capacidade;

        if (hintDiv) {
            hintDiv.textContent =
                `Máximo permitido para este ambiente: ${capacidade}`;
        }

        const valorAtual = Number(capacidadeInput.value);

        if (valorAtual > Number(capacidade)) {
            capacidadeInput.value = capacidade;
        }

    } else {
        if (infoDiv) {
            infoDiv.textContent = "";
        }

        capacidadeInput.removeAttribute("max");

        if (hintDiv) {
            hintDiv.textContent = "";
        }
    }
}

async function verificarDisponibilidade() {
    const ambiente_id = document.getElementById("ambiente_id")?.value;
    const data_evento = document.getElementById("data_evento")?.value;
    const hora_evento = document.getElementById("hora_evento")?.value;

    if (!ambiente_id || !data_evento || !hora_evento) {
        mostrarErro(
            "Preencha o ambiente, a data e o horário para verificar a disponibilidade."
        );
        return;
    }

    const csrfToken = obterCookie("csrf_access_token");

    if (!csrfToken) {
        mostrarErro(
            "Token de segurança não encontrado. Atualize a página e tente novamente."
        );
        return;
    }

    const equipamentos = [];

    const equipSelects = document.querySelectorAll(
        'select[name="equipamentos[]"]'
    );

    const quantInputs = document.querySelectorAll(
        'input[name="quantidades[]"]'
    );

    for (let index = 0; index < equipSelects.length; index++) {
        const select = equipSelects[index];

        if (!select.value) continue;

        const quantidade = Number(quantInputs[index]?.value || 1);

        if (!Number.isInteger(quantidade) || quantidade <= 0) {
            mostrarErro("Informe uma quantidade válida para os equipamentos.");
            quantInputs[index]?.focus();
            return;
        }

        equipamentos.push({
            equipamento_id: parseInt(select.value, 10),
            quantidade: quantidade
        });
    }

    try {
        const response = await fetch("/api/verificar-disponibilidade", {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-TOKEN": csrfToken
            },
            body: JSON.stringify({
                ambiente_id,
                data_evento,
                hora_evento,
                equipamentos
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.erro ||
                result.mensagem ||
                "Não foi possível verificar a disponibilidade."
            );
        }

        if (
            result.ambiente_disponivel &&
            result.equipamentos_disponiveis
        ) {
            mostrarSucesso("Todos os recursos estão disponíveis!");

        } else {
            mostrarErro(
                result.mensagem || "Existem recursos indisponíveis."
            );
        }

    } catch (error) {
        console.error("Erro ao verificar disponibilidade:", error);

        mostrarErro(
            error.message || "Erro ao verificar disponibilidade."
        );
    }
}

function configurarFormularioEvento() {
    const form = document.getElementById("formEvento");

    if (!form || form.dataset.listenerConfigurado === "true") {
        return;
    }

    form.dataset.listenerConfigurado = "true";

    form.addEventListener("submit", async function (event) {
        event.preventDefault();

        const ambiente = document.getElementById("ambiente_id");
        const dataEvento = document.getElementById("data_evento");
        const horaEvento = document.getElementById("hora_evento");
        const capacidadeInput = document.getElementById("capacidade");

        if (
            !ambiente?.value ||
            !dataEvento?.value ||
            !horaEvento?.value
        ) {
            mostrarErro(
                "Preencha o ambiente, a data e o horário do evento."
            );
            return;
        }

        if (
            capacidadeInput &&
            capacidadeInput.value.trim() !== ""
        ) {
            const capacidade = Number(capacidadeInput.value);
            const capacidadeMaxima = Number(capacidadeInput.max);

            if (!Number.isInteger(capacidade) || capacidade <= 0) {
                mostrarErro("Informe uma capacidade válida.");
                capacidadeInput.focus();
                return;
            }

            if (
                capacidadeInput.max &&
                capacidade > capacidadeMaxima
            ) {
                mostrarErro(
                    `A capacidade não pode ultrapassar ${capacidadeMaxima} pessoas.`
                );
                capacidadeInput.focus();
                return;
            }
        }

        const confirmado = await confirmarAcao({
            titulo: "Cadastrar evento",
            mensagem: "Deseja realmente cadastrar este evento?",
            textoConfirmar: "Cadastrar evento",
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

        const formData = new FormData(form);

        const equipamentos = formData.getAll("equipamentos[]");
        const quantidades = formData.getAll("quantidades[]");

        formData.delete("equipamentos[]");
        formData.delete("quantidades[]");

        for (let index = 0; index < equipamentos.length; index++) {
            const equipamento = equipamentos[index];

            if (!equipamento) continue;

            const quantidade = Number(quantidades[index] || 1);

            if (!Number.isInteger(quantidade) || quantidade <= 0) {
                mostrarErro(
                    "Informe uma quantidade válida para cada equipamento."
                );
                return;
            }

            formData.append("equipamentos[]", equipamento);
            formData.append("quantidades[]", quantidade);
        }

        const btn = form.querySelector(".btn-primary");

        const textoOriginal = btn
            ? btn.textContent
            : "Cadastrar evento";

        try {
            if (btn) {
                btn.disabled = true;
                btn.textContent = "Cadastrando...";
            }

            const response = await fetch("/eventos", {
                method: "POST",
                body: formData,
                credentials: "same-origin",
                headers: {
                    "X-CSRF-TOKEN": csrfToken
                }
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.erro ||
                    result.mensagem ||
                    "Erro ao criar evento."
                );
            }

            mostrarSucesso(
                result.mensagem || "Evento criado com sucesso!"
            );

            fecharModal();

            setTimeout(() => {
                location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao criar evento:", error);

            mostrarErro(
                error.message || "Erro ao criar evento."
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
        configurarFormularioEvento
    );
} else {
    configurarFormularioEvento();
}
