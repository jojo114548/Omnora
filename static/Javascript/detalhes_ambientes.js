

function abrirModalDetalhesAmbiente(btn) {
    try {
        const modal = document.getElementById(
            "modal-detalhes-ambiente"
        );

        if (!modal) {
            mostrarErro("Modal de detalhes do ambiente não encontrado.");
            return;
        }

        const card = btn?.closest(".card");

        if (!card) {
            mostrarErro("Não foi possível localizar os dados do ambiente.");
            return;
        }

        modal.style.display = "block";

        const setTextSafe = (id, value, fallback = "Não informado") => {
            const elemento = document.getElementById(id);

            if (elemento) {
                elemento.textContent = value || fallback;
            }
        };

        const imgModal = document.getElementById("md-ambiente-imagem");
        const img = card.querySelector(".ambiente-imagem");

        if (imgModal) {
            if (
                img &&
                img.src &&
                img.src !== window.location.href &&
                !img.src.includes("/None")
            ) {
                imgModal.src = img.src;
                imgModal.style.display = "block";
            } else {
                imgModal.src = "";
                imgModal.style.display = "none";
            }
        }

        setTextSafe(
            "md-ambiente-nome",
            card.dataset.ambienteNome
        );

        setTextSafe(
            "md-ambiente-descricao",
            card.dataset.ambienteDescricao,
            "Sem descrição disponível"
        );

        setTextSafe(
            "md-ambiente-status",
            card.dataset.ambienteStatus,
            "—"
        );

        setTextSafe(
            "md-ambiente-capacidade",
            card.dataset.ambienteCapacidade
                ? `${card.dataset.ambienteCapacidade} pessoas`
                : "—",
            "—"
        );

        setTextSafe(
            "md-ambiente-localizacao",
            card.dataset.ambienteLocalizacao
        );

        const lista = document.getElementById(
            "md-ambiente-recursos"
        );

        if (lista) {
            lista.innerHTML = "";

            const recursos = card.dataset.ambienteRecursos;

            if (recursos && recursos.trim()) {
                recursos.split("|").forEach(recurso => {
                    const valor = recurso.trim();

                    if (!valor) return;

                    const li = document.createElement("li");
                    li.textContent = valor;

                    lista.appendChild(li);
                });

                if (lista.children.length === 0) {
                    const li = document.createElement("li");
                    li.textContent = "Não informado";
                    lista.appendChild(li);
                }

            } else {
                const li = document.createElement("li");
                li.textContent = "Não informado";
                lista.appendChild(li);
            }
        }

    } catch (error) {
        console.error(
            "Erro ao abrir detalhes do ambiente:",
            error
        );

        mostrarErro(
            "Não foi possível carregar os detalhes do ambiente."
        );
    }
}

function fecharModalDetalhesAmbiente() {
    const modal = document.getElementById(
        "modal-detalhes-ambiente"
    );

    if (modal) {
        modal.style.display = "none";
    }

    const imgModal = document.getElementById(
        "md-ambiente-imagem"
    );

    if (imgModal) {
        imgModal.src = "";
        imgModal.style.display = "none";
    }

    const lista = document.getElementById(
        "md-ambiente-recursos"
    );

    if (lista) {
        lista.innerHTML = "";
    }

    const campos = [
        "md-ambiente-nome",
        "md-ambiente-descricao",
        "md-ambiente-status",
        "md-ambiente-capacidade",
        "md-ambiente-localizacao"
    ];

    campos.forEach(id => {
        const elemento = document.getElementById(id);

        if (elemento) {
            elemento.textContent = "";
        }
    });
}

