
async function deletarAgendamento(id) {
    const confirmado = await confirmarAcao({
        titulo: "Excluir evento",
        mensagem: "Deseja realmente excluir este evento? Essa ação não poderá ser desfeita.",
        textoConfirmar: "Sim, excluir",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    try {
        const response = await fetch(`/eventos/${id}`, {
            method: "DELETE",
            credentials: "same-origin",
            headers: {
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.erro || "Erro ao excluir evento.");
        }

        mostrarSucesso(
            "Evento excluído",
            result.mensagem || "Evento excluído com sucesso."
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao excluir evento:", error);

        mostrarErro(
            "Erro ao excluir evento",
            error.message || "Não foi possível excluir o evento."
        );
    }
}

async function inscreverEvento(eventoId) {
    try {
        const response = await fetch(`/eventos/${eventoId}/inscrever`, {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
                "X-CSRF-TOKEN": obterCookie("csrf_access_token")
            }
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(
                result.erro || "Não foi possível concluir a inscrição."
            );
        }

        mostrarSucesso(
            "Inscrição realizada!",
            result.mensagem || "Você foi inscrito no evento com sucesso."
        );

        setTimeout(() => {
            location.reload();
        }, 1000);

    } catch (error) {
        console.error("Erro ao se inscrever no evento:", error);

        mostrarErro(
            "Erro na inscrição",
            error.message || "Não foi possível realizar sua inscrição."
        );
    }
}

function scrollCarousel(id, direction) {
    const track = document.getElementById(id);

    if (!track) return;

    const card = track.querySelector(".event-card");

    const cardWidth = card
        ? card.offsetWidth + 20
        : 320;

    track.scrollBy({
        left: direction * cardWidth,
        behavior: "smooth"
    });
}

