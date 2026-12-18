function switchTab(tabName) {
            document.querySelectorAll('.tab-item').forEach(tab => {
                tab.classList.remove('active');
                tab.setAttribute('aria-selected', 'false');
            });

            document.querySelectorAll('.tab-content').forEach(content => {
                content.classList.remove('active');
            });

            const aba = document.querySelector(`[data-tab="${tabName}"]`);
            aba.classList.add('active');
            aba.setAttribute('aria-selected', 'true');

            document.getElementById(`tab-${tabName}`).classList.add('active');


        }
function atualizarStatusAmbiente(pendenteId, status) {
    fetch(`/pendentes/${pendenteId}/status`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ status })
    })
    .then(r => {
        if (!r.ok) throw new Error("Erro ao atualizar ambiente.");
        return r.json();
    })
    .then(data => {
        mostrarSucesso(
            "Sucesso",
            data.mensagem || "Status do ambiente atualizado."
        );

        setTimeout(() => location.reload(), 1000);
    })
    .catch(erro => {
        mostrarErro("Erro", erro.message);
    });
}


function atualizarStatusEquipamento(pendenteId, status) {
    fetch(`/pendentes-equipamentos/${pendenteId}/status`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ status })
    })
    .then(r => {
        if (!r.ok) throw new Error("Erro ao atualizar equipamento.");
        return r.json();
    })
    .then(data => {
        mostrarSucesso(
            "Sucesso",
            data.mensagem || "Status do equipamento atualizado."
        );

        setTimeout(() => location.reload(), 1000);
    })
    .catch(erro => {
        mostrarErro("Erro", erro.message);
    });
}



async function deletarUsuario(id) {

    const confirmado = await confirmarAcao({
        titulo: "Excluir usuário",
        mensagem: "Tem certeza de que deseja excluir este usuário? Essa ação não poderá ser desfeita.",
        textoConfirmar: "Sim, excluir",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    fetch(`/usuarios/${id}`, {
        method: "DELETE"
    })
    .then(res => {
        if (!res.ok) throw new Error("Erro ao excluir usuário.");
        return res.json();
    })
    .then(data => {
        mostrarSucesso(
            "Sucesso",
            data.mensagem || "Usuário excluído com sucesso."
        );

        setTimeout(() => location.reload(), 1000);
    })
    .catch(err => {
        mostrarErro("Erro", err.message || "Não foi possível excluir.");
    });
}



async function resetarSenhaPadrao(usuarioId) {

    const confirmado = await confirmarAcao({
        titulo: "Resetar senha",
        mensagem: "Deseja realmente resetar a senha deste usuário?",
        textoConfirmar: "Sim, resetar",
        textoCancelar: "Cancelar"
    });

    if (!confirmado) return;

    fetch(`/usuarios/${usuarioId}/resetar-senha`, {
        method: "POST"
    })
    .then(res => {
        if (!res.ok) throw new Error("Erro ao resetar senha.");
        return res.json();
    })
    .then(data => {
        mostrarSucesso(
            "Sucesso",
            data.mensagem || "Senha redefinida com sucesso."
        );
    })
    .catch(err => {
        mostrarErro("Erro", err.message || "Não foi possível resetar a senha.");
    });
}
