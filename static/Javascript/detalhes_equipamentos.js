

function abrirModalDetalhesEquipamento(btn) {
    try {
        const modal = document.getElementById(
            "modal-detalhes-equipamento"
        );

        if (!modal) {
            mostrarErro("Modal de detalhes do equipamento não encontrado.");
            return;
        }

        const card = btn?.closest(".card");

        if (!card) {
            mostrarErro("Não foi possível localizar os dados do equipamento.");
            return;
        }

        modal.style.display = "block";

        const getTextSafe = (selector, fallback = "-") => {
            const elemento = card.querySelector(selector);

            return elemento?.textContent.trim() || fallback;
        };

        const setTextSafe = (id, value, fallback = "-") => {
            const elemento = document.getElementById(id);

            if (elemento) {
                elemento.textContent = value || fallback;
            }
        };

        const imgCard = card.querySelector(".equipamentos-imagem");
        const imgModal = document.getElementById("md-equip-imagem");

        if (imgModal) {
            if (
                imgCard &&
                imgCard.src &&
                imgCard.src !== window.location.href &&
                !imgCard.src.includes("/None")
            ) {
                imgModal.src = imgCard.src;
                imgModal.style.display = "block";
            } else {
                imgModal.src = "";
                imgModal.style.display = "none";
            }
        }

        setTextSafe(
            "md-equip-nome",
            getTextSafe(".equipamento-nome", "Não informado")
        );

        setTextSafe(
            "md-equip-categoria",
            getTextSafe(".equipamento-categoria")
        );

        setTextSafe(
            "md-equip-status",
            getTextSafe(".equipamento-status")
        );

        setTextSafe(
            "md-equip-marca",
            getTextSafe(".equipamento-marca")
        );

        setTextSafe(
            "md-equip-modelo",
            getTextSafe(".equipamento-modelo")
        );

        setTextSafe(
            "md-equip-condicao",
            getTextSafe(".equipamento-condicao")
        );

        setTextSafe(
            "md-equip-descricao",
            getTextSafe(".equipamento-descricao", "Não informado"),
            "Não informado"
        );

        setTextSafe(
            "md-equip-quantidade",
            getTextSafe(".equipamento-quantidade", "0"),
            "0"
        );

        const recursosCard = card.querySelector(".recursos-equip ul");

        const lista = document.getElementById("md-equip-recursos");

        if (lista) {
            lista.innerHTML = "";

            if (recursosCard) {
                const itens = recursosCard.querySelectorAll("li");

                if (itens.length > 0) {
                    itens.forEach(li => {
                        const item = document.createElement("li");

                        item.textContent = li.textContent.trim();

                        lista.appendChild(item);
                    });
                } else {
                    const item = document.createElement("li");
                    item.textContent = "Não informado";
                    lista.appendChild(item);
                }

            } else {
                const item = document.createElement("li");
                item.textContent = "Não informado";
                lista.appendChild(item);
            }
        }

    } catch (error) {
        console.error(
            "Erro ao abrir detalhes do equipamento:",
            error
        );

        mostrarErro(
            "Não foi possível carregar os detalhes do equipamento."
        );
    }
}

function fecharModalDetalhesEquipamento() {
    const modal = document.getElementById(
        "modal-detalhes-equipamento"
    );

    if (modal) {
        modal.style.display = "none";
    }

    const imgModal = document.getElementById("md-equip-imagem");

    if (imgModal) {
        imgModal.src = "";
        imgModal.style.display = "none";
    }

    const lista = document.getElementById("md-equip-recursos");

    if (lista) {
        lista.innerHTML = "";
    }

    const campos = [
        "md-equip-nome",
        "md-equip-categoria",
        "md-equip-status",
        "md-equip-marca",
        "md-equip-modelo",
        "md-equip-condicao",
        "md-equip-descricao",
        "md-equip-quantidade"
    ];

    campos.forEach(id => {
        const elemento = document.getElementById(id);

        if (elemento) {
            elemento.textContent = "";
        }
    });
}

