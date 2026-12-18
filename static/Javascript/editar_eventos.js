

let templateEquipamentoItem = null;

document.addEventListener("DOMContentLoaded", () => {
    const containerInicial = document.getElementById(
        "edit-evento-equipamentos-container"
    );

    const itemInicial = containerInicial?.querySelector(
        ".equipamento-item"
    );

    if (itemInicial) {
        templateEquipamentoItem = itemInicial.cloneNode(true);
    }
});

function abrirModalEditarEvento(button) {
    try {
        const evento = JSON.parse(
            button.getAttribute("data-evento")
        );

        const modal = document.getElementById("modal-editar-evento");

        if (!modal) {
            mostrarErro(
                "Erro",
                "Modal de edição do evento não encontrado."
            );
            return;
        }

        const campos = {
            "edit-evento-id": evento.id,
            "edit-evento-titulo": evento.titulo,
            "edit-evento-data": evento.data_evento,
            "edit-evento-hora": evento.hora_evento,
            "edit-evento-tipo": evento.tipo,
            "edit-evento-localizacao": evento.localizacao,
            "edit-evento-descricao": evento.descricao,
            "edit-evento-capacidade": evento.capacidade,
            "edit-evento-instrutor": evento.instrutor
        };

        Object.entries(campos).forEach(([campoId, valor]) => {
            const campo = document.getElementById(campoId);

            if (campo) {
                campo.value = valor ?? "";
            }
        });

        modal.style.display = "flex";

        const ambienteSelect = document.getElementById(
            "edit-evento-ambiente-id"
        );

        if (ambienteSelect) {
            ambienteSelect.value = evento.ambiente_id || "";
            atualizarCapacidadeAmbienteEdit();
        }

        const preview = document.getElementById(
            "edit-evento-preview-imagem"
        );

        const imagemAtualInput = document.getElementById(
            "edit-evento-image-atual"
        );

        const imagemInput = document.getElementById(
            "edit-evento-imagem"
        );

        if (imagemInput) {
            imagemInput.value = "";
        }

        if (evento.image) {
            if (preview) {
                preview.src = evento.image;
                preview.style.display = "block";
            }

            if (imagemAtualInput) {
                imagemAtualInput.value = evento.image;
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

        const container = document.getElementById(
            "edit-evento-equipamentos-container"
        );

        if (container) {
            container.innerHTML = "";

            if (evento.equipamentos?.length > 0) {
                evento.equipamentos.forEach(equip => {
                    adicionarEquipamentoEdit(
                        equip.equipamento_id,
                        equip.quantidade
                    );
                });
            } else {
                adicionarEquipamentoEdit();
            }
        }

    } catch (erro) {
        console.error("Erro ao abrir edição do evento:", erro);

        mostrarErro(
            "Erro",
            "Não foi possível carregar os dados do evento."
        );
    }
}

function fecharModalEditarEvento() {
    const modal = document.getElementById("modal-editar-evento");

    if (modal) {
        modal.style.display = "none";
    }

    const preview = document.getElementById(
        "edit-evento-preview-imagem"
    );

    if (preview) {
        preview.style.display = "none";
        preview.src = "";
    }

    const imagemInput = document.getElementById(
        "edit-evento-imagem"
    );

    if (imagemInput) {
        imagemInput.value = "";
    }

    const imagemAtualInput = document.getElementById(
        "edit-evento-image-atual"
    );

    if (imagemAtualInput) {
        imagemAtualInput.value = "";
    }
}

function adicionarEquipamentoEdit(
    equipamentoIdSelecionado,
    quantidadeSelecionada
) {
    const container = document.getElementById(
        "edit-evento-equipamentos-container"
    );

    if (!container) return;

    const primeiroItem = container.querySelector(
        ".equipamento-item"
    ) || templateEquipamentoItem;

    if (!primeiroItem) return;

    const novoItem = primeiroItem.cloneNode(true);

    const select = novoItem.querySelector("select");
    const input = novoItem.querySelector("input");

    if (select) {
        select.value = equipamentoIdSelecionado || "";
    }

    if (input) {
        input.value = quantidadeSelecionada || "1";
    }

    const btnRemove = novoItem.querySelector(
        ".btn-remove-equipamento"
    );

    if (btnRemove) {
        btnRemove.style.display = "block";
    }

    container.appendChild(novoItem);

    atualizarBotoesRemoverEdit();
}

function removerEquipamentoEdit(button) {
    button.closest(".equipamento-item")?.remove();

    atualizarBotoesRemoverEdit();
}

function atualizarBotoesRemoverEdit() {
    const container = document.getElementById(
        "edit-evento-equipamentos-container"
    );

    if (!container) return;

    const items = container.querySelectorAll(
        ".equipamento-item"
    );

    items.forEach(item => {
        const btn = item.querySelector(
            ".btn-remove-equipamento"
        );

        if (btn) {
            btn.style.display = items.length > 1
                ? "block"
                : "none";
        }
    });
}

function atualizarCapacidadeAmbienteEdit() {
    const select = document.getElementById(
        "edit-evento-ambiente-id"
    );

    const infoDiv = document.getElementById(
        "edit-evento-ambiente-info"
    );

    const capacidadeInput = document.getElementById(
        "edit-evento-capacidade"
    );

    const hintDiv = document.getElementById(
        "edit-evento-capacidade-hint"
    );

    if (!select || !capacidadeInput) return;

    const option = select.options[select.selectedIndex];

    const capacidade = option?.getAttribute(
        "data-capacidade"
    );

    if (capacidade) {
        if (infoDiv) {
            infoDiv.textContent =
                `Capacidade máxima do ambiente: ${capacidade} pessoas`;
        }

        capacidadeInput.max = capacidade;

        if (hintDiv) {
            hintDiv.textContent =
                `Máximo permitido para este ambiente: ${capacidade}`;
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

function configurarFormularioEditarEvento() {
    const form = document.getElementById(
        "form-editar-evento"
    );

    if (!form) {
        console.warn("Formulário de edição do evento não encontrado.");
        return;
    }

    if (form.dataset.eventoConfigurado === "true") {
        return;
    }

    form.dataset.eventoConfigurado = "true";

    form.addEventListener("submit", async (e) => {
        e.preventDefault();

        if (!form.checkValidity()) {
            form.reportValidity();
            return;
        }

        const id = document.getElementById(
            "edit-evento-id"
        )?.value;

        if (!id) {
            mostrarErro(
                "Erro",
                "ID do evento não encontrado."
            );
            return;
        }

        const confirmado = await confirmarAcao({
            titulo: "Atualizar evento",
            mensagem: "Deseja realmente salvar as alterações deste evento?",
            textoConfirmar: "Salvar alterações",
            textoCancelar: "Cancelar"
        });

        if (!confirmado) return;

        const formData = new FormData(form);

        const equipamentos = formData.getAll("equipamentos[]");
        const quantidades = formData.getAll("quantidades[]");

        formData.delete("equipamentos[]");
        formData.delete("quantidades[]");

        equipamentos.forEach((equip, index) => {
            if (equip) {
                formData.append("equipamentos[]", equip);

                formData.append(
                    "quantidades[]",
                    quantidades[index] || "1"
                );
            }
        });

        const btn = form.querySelector(
            'button[type="submit"]'
        );

        const textoOriginal = btn?.textContent || "Salvar Alterações";

        if (btn) {
            btn.disabled = true;
            btn.textContent = "Salvando...";
        }

        try {
            const response = await fetch(
                `/eventos/${id}/atualizar`,
                {
                    method: "POST",
                    credentials: "same-origin",
                    headers: {
                        "X-CSRF-TOKEN": obterCookie("csrf_access_token")
                    },
                    body: formData
                }
            );

            const result = await response.json();

            if (!response.ok) {
                throw new Error(
                    result.erro ||
                    result.mensagem ||
                    "Erro ao atualizar evento."
                );
            }

            fecharModalEditarEvento();

            mostrarSucesso(
                "Evento atualizado",
                result.mensagem || "Evento atualizado com sucesso!"
            );

            setTimeout(() => {
                window.location.reload();
            }, 1000);

        } catch (error) {
            console.error("Erro ao atualizar evento:", error);

            mostrarErro(
                "Erro ao atualizar evento",
                error.message || "Não foi possível atualizar o evento."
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
        configurarFormularioEditarEvento
    );
} else {
    configurarFormularioEditarEvento();
}

