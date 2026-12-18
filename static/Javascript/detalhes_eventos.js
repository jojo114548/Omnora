

function abrirModalDetalhes(btn) {
    try {
        const modal = document.getElementById("modaldetalhes");

        if (!modal) {
            mostrarErro("Modal de detalhes não encontrado.");
            return;
        }

        const card = btn?.closest(".event-card") ||
                     btn?.closest("tr.event-card");

        if (!card) {
            mostrarErro("Não foi possível localizar os dados do evento.");
            return;
        }

        modal.classList.add("active");

        const setTextSafe = (id, value) => {
            const el = document.getElementById(id);

            if (el) {
                el.textContent = value || "Não informado";
                return true;
            }

            console.warn(`Elemento não encontrado: ${id}`);
            return false;
        };

        const getTextSafe = (selector) => {
            try {
                const el = card.querySelector(selector);
                return el ? el.textContent.trim() : "";
            } catch (error) {
                console.warn(`Erro ao buscar ${selector}:`, error);
                return "";
            }
        };

        const titulo = getTextSafe(".event-titulo");
        const data = getTextSafe(".event-data");
        const hora = getTextSafe(".event-hora");
        const local = getTextSafe(".event-local");
        const descricao = getTextSafe(".event-desc");
        const instrutor = getTextSafe(".event-instrutor");
        const ambiente = getTextSafe(".event-ambiente");

        setTextSafe("md-titulo", titulo || "Sem título");
        setTextSafe("md-tipo", "Evento");
        setTextSafe("md-data", data || "Data não disponível");
        setTextSafe("md-hora", hora || "Horário não disponível");
        setTextSafe(
            "md-local",
            local || ambiente || "Local não disponível"
        );
        setTextSafe(
            "md-descricao",
            descricao || "Sem descrição disponível"
        );
        setTextSafe("md-instrutor", instrutor || "Não informado");
        setTextSafe(
            "md-ambiente",
            ambiente || local || "Não informado"
        );

        const imgCard = card.querySelector(".eventos-imagem");
        const imgModal = document.getElementById("md-image");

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

        const capacidadeEl = card.querySelector(".event-capacidade");

        const participantes = Math.max(
            0,
            parseInt(capacidadeEl?.dataset?.participantes || "0", 10) || 0
        );

        const maxCapacidade = Math.max(
            0,
            parseInt(capacidadeEl?.dataset?.capacidade || "0", 10) || 0
        );

        const vagasRestantes = Math.max(
            0,
            maxCapacidade - participantes
        );

        setTextSafe(
            "md-capacidade",
            `${participantes}/${maxCapacidade} participantes`
        );

        setTextSafe(
            "md-vagas",
            vagasRestantes > 0 ? String(vagasRestantes) : "Esgotado"
        );

        const actions = document.getElementById("md-actions");

        if (!actions) {
            console.warn("Elemento md-actions não encontrado.");
            return;
        }

        const eventId = card.dataset?.eventId || "";
        const inscrito = card.dataset?.inscrito === "true";

        actions.innerHTML = "";

        if (inscrito) {
            actions.innerHTML = `
                <button
                    type="button"
                    class="btn-reserve btn-inscrito"
                    disabled
                    style="
                        background: #3b82f6;
                        color: #dbeafe;
                        padding: 10px 20px;
                        border: none;
                        border-radius: 8px;
                        cursor: not-allowed;
                    "
                >
                    ✓ Você está inscrito
                </button>
            `;

        } else if (participantes >= maxCapacidade) {
            actions.innerHTML = `
                <button
                    type="button"
                    class="btn-reserve btn-lotado"
                    disabled
                    style="
                        background: #dbeafe;
                        color: #991b1b;
                        padding: 10px 20px;
                        border: none;
                        border-radius: 8px;
                        cursor: not-allowed;
                    "
                >
                    Evento Lotado
                </button>
            `;

        } else if (!eventId) {
            mostrarErro("Não foi possível identificar o evento.");

        } else {
            const botao = document.createElement("button");

            botao.type = "button";
            botao.className = "btn-reserve";
            botao.textContent = "Inscrever-se no Evento";

            botao.style.cssText = `
                background: #3b82f6;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-weight: 600;
            `;

            botao.addEventListener("click", function () {
                inscreverEvento(eventId);
            });

            actions.appendChild(botao);
        }

    } catch (error) {
        console.error("Erro ao abrir detalhes do evento:", error);

        mostrarErro("Não foi possível carregar os detalhes do evento.");
    }
}

function fecharModalDetalhes() {
    const modal = document.getElementById("modaldetalhes");

    if (modal) {
        modal.classList.remove("active");
    }

    const imgModal = document.getElementById("md-image");

    if (imgModal) {
        imgModal.src = "";
        imgModal.style.display = "none";
    }

    const actions = document.getElementById("md-actions");

    if (actions) {
        actions.innerHTML = "";
    }
}
