function togglePasswordVisibility() {
            const passwordInput = document.getElementById('pass');
            const toggleBtn = document.querySelector('.toggle-password');
            const visible = passwordInput.type === 'password';

            passwordInput.type = visible ? 'text' : 'password';
            toggleBtn.classList.toggle('is-visible', visible);
            toggleBtn.setAttribute('aria-pressed', String(visible));
            toggleBtn.setAttribute('aria-label', visible ? 'Ocultar senha' : 'Mostrar senha');
        }

        document.getElementById('loginForm').addEventListener('submit', async function (e) {
            e.preventDefault();

            const form = e.target;
            const errorBox = document.getElementById('formError');
            const btn = form.querySelector('.btn-primary');
            const label = btn.querySelector('.btn-label');

            function resetButton() {
                btn.disabled = false;
                btn.classList.remove('is-loading');
                btn.removeAttribute('aria-busy');
                label.textContent = 'Entrar';
            }

            errorBox.style.display = 'none';
            btn.disabled = true;
            btn.classList.add('is-loading');
            btn.setAttribute('aria-busy', 'true');
            label.textContent = 'Entrando...';

            try {
                const response = await fetch('/login', {
                    method: 'POST',
                    body: new FormData(form)
                });

                const data = await response.json();

                if (!response.ok) {
                    errorBox.textContent = data.erro || 'Não foi possível entrar.';
                    errorBox.style.display = 'block';
                    resetButton();
                    return;
                }

                // sucesso: redireciona pra rota que o backend indicou
                window.location.href = data.redirect;

            } catch (err) {
                errorBox.textContent = 'Erro de conexão. Tente novamente.';
                errorBox.style.display = 'block';
                resetButton();
            }
        });