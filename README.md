<<<<<<< HEAD
# Omnora

Sistema web para gestão de ambientes, equipamentos, eventos e agendamentos.

O **Omnora** foi desenvolvido com Python e Flask para centralizar o cadastro e a administração de recursos compartilhados. A aplicação permite que usuários solicitem agendamentos de ambientes e equipamentos, consultem eventos e acompanhem suas solicitações. Administradores gerenciam usuários, recursos e aprovações.


## Funcionalidades

- Autenticação de usuários com JWT armazenado em cookies.
- Controle de acesso por perfil (`admin` e `user`) e situação do usuário.
- Cadastro e gerenciamento de ambientes.
- Cadastro e gerenciamento de equipamentos e especificações.
- Solicitação e aprovação de agendamentos de ambientes e equipamentos.
- Cadastro de eventos, associação de recursos e inscrições.
- Histórico de utilização.
- Notificações.
- Upload e validação de imagens.

## Capturas de tela

### Login
![Tela de login](docs/screenshots/login.png)

### Início (administrador)
![Início do administrador](docs/screenshots/perfil-admin.png)

### Início (usuário)
![Início do usuário](docs/screenshots/perfil-user.png)

### Ambientes
![Ambientes](docs/screenshots/ambientes.png)

![Detalhes do ambiente](docs/screenshots/detalhes.png)

![Agendamento de ambiente](docs/screenshots/agendamento.png)

### Equipamentos
![Equipamentos](docs/screenshots/equipamentos.png)

### Eventos
![Eventos](docs/screenshots/eventos.jpeg)

![Cadastro de evento](docs/screenshots/cadastrarEvento.png)

### Histórico de agendamentos
![Histórico](docs/screenshots/historico.png)

### Configurações da conta
![Alterar senha](docs/screenshots/alterar-senha.jpeg)

![Deletar conta](docs/screenshots/deletar-conta.jpeg)

### Painel administrativo
![Painel administrativo](docs/screenshots/painelAdmin.png)

![Perfil do usuário](docs/screenshots/configuracoes.png)

## Tecnologias

| Camada | Tecnologias |
|---|---|
| Backend | Python, Flask |
| Persistência | PostgreSQL, Psycopg2 |
| Autenticação | Flask-JWT-Extended, Bcrypt |
| Segurança e limites | Proteção CSRF de cookies JWT, Flask-Limiter |
| Cache/armazenamento do limitador | Redis em produção; memória no desenvolvimento |
| Frontend | HTML5, CSS3, JavaScript, Jinja |
| Imagens | Pillow |
| Configuração | python-dotenv |

## Organização do projeto

```text
Omnora/
├── controller/          # Blueprints e rotas HTTP
├── model/               # Modelos/objetos da aplicação
├── repository/          # Consultas e persistência PostgreSQL
├── service/             # Regras de negócio
├── utils/               # Validações e upload seguro
├── templates/           # Páginas Jinja e modais
├── static/
│   ├── Css/
│   ├── Javascript/
│   ├── assets/           # Imagens fixas do sistema (logo, avatar padrão)
│   └── imgs/             # Diretório de uploads (não versionado)
├── docs/
│   └── screenshots/      # Capturas de tela usadas no README
├── databases/
│   └── Omnora.sql        # Estrutura inicial, sem registros de usuários
├── app.py               # Inicialização Flask
├── extensions.py        # Extensões Flask
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Requisitos

- Python 3.10 ou superior.
- PostgreSQL.
- Git.
- Redis para execução em produção, conforme a configuração do Flask-Limiter.

## Instalação local

### 1. Clonar o repositório

Substitua `SEU-USUARIO` pelo nome da conta ou organização que hospeda o repositório:

```bash
git clone https://github.com/SEU-USUARIO/Omnora.git
cd Omnora
```

### 2. Criar e ativar um ambiente virtual

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Windows (Prompt de Comando):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar dependências

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Criar o banco PostgreSQL

Crie um banco vazio, por exemplo `omnora`, no PostgreSQL. Pelo terminal, usando um usuário com permissão para criar bancos:

```bash
createdb -U SEU_USUARIO omnora
```

O arquivo `databases/Omnora.sql` cria o schema `omnora`, as tabelas, os tipos, os índices, as funções e os triggers necessários.

Execute o script no banco recém-criado:

```bash
psql -v ON_ERROR_STOP=1 -U SEU_USUARIO -d omnora -f databases/Omnora.sql
```

Se estiver usando pgAdmin, abra o banco `omnora`, abra a ferramenta Query Tool, carregue `databases/Omnora.sql` e execute o script.

O script é destinado a um banco vazio. Ele não insere usuários, senhas, ambientes, equipamentos, eventos ou outros dados de demonstração. A extensão PostgreSQL `btree_gist` é habilitada pelo próprio script; o usuário do banco precisa ter permissão para criá-la, ou ela deve ser habilitada previamente por um administrador.

### 5. Configurar as variáveis de ambiente

Copie `.env.example` para um arquivo chamado `.env` na raiz do projeto.

Windows:

```powershell
Copy-Item .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Edite `.env` e configure, no mínimo:

```dotenv
FLASK_ENV=development

FLASK_SECRET_KEY=COLOQUE_UMA_CHAVE_FORTE
JWT_SECRET_KEY=COLOQUE_OUTRA_CHAVE_FORTE

DATABASE_URL=postgresql://SEU_USUARIO:SUA_SENHA@localhost:5432/omnora

REDIS_URL=
LOG_LEVEL=INFO
PROXY_FIX_X_FOR=1
```

Gere chaves fortes e exclusivas para o seu ambiente. Não reutilize os exemplos, não envie o `.env` ao Git e não publique credenciais.

Para gerar valores aleatórios de chave com Python:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Execute o comando duas vezes: uma saída para `FLASK_SECRET_KEY` e outra para `JWT_SECRET_KEY`.

No desenvolvimento, `REDIS_URL` pode ficar vazia porque a configuração utiliza armazenamento em memória. Em produção, o projeto exige uma URL Redis válida para o Flask-Limiter.

Se a senha do PostgreSQL contiver caracteres especiais, codifique-os corretamente na URL de conexão.

### 6. Criar o primeiro administrador

O sistema não cria automaticamente um administrador padrão e não há credenciais administrativas predefinidas no repositório. A rota de criação de usuários é protegida para uso administrativo; portanto, a primeira conta administrativa precisa ser provisionada pelo responsável pelo banco.

Crie um hash bcrypt para uma senha forte usando o ambiente virtual:

```bash
python -c "import bcrypt; print(bcrypt.hashpw(input('Senha inicial: ').encode(), bcrypt.gensalt()).decode())"
```

Copie o hash gerado e insira o primeiro administrador no banco. Gere também um UUID (por exemplo, com `python -c "import uuid; print(uuid.uuid4())"`) e substitua os valores de exemplo:

```sql
INSERT INTO omnora.users
    (id, name, email, cpf, role, status, senha)
VALUES
    (
        'COLOQUE-UM-UUID-VALIDO',
        'Administrador',
        'admin@exemplo.local',
        '00000000000',
        'admin',
        'ativo',
        'COLE_AQUI_O_HASH_BCRYPT'
    );
```

Use um e-mail e CPF fictícios apenas no ambiente local. A senha não deve ser armazenada em texto puro; utilize somente o hash bcrypt gerado. Após criar a conta, faça login pela interface da aplicação.

### 7. Iniciar a aplicação

Com o ambiente virtual ativado e o arquivo `.env` configurado:

```bash
python app.py
```

Acesse:

```text
http://127.0.0.1:5000
```

A aplicação utiliza `FLASK_ENV=development` para habilitar o modo de desenvolvimento. Não utilize o servidor embutido do Flask como servidor de produção.

## Configurações de produção

- Defina `FLASK_ENV=production`.
- Configure `FLASK_SECRET_KEY` e `JWT_SECRET_KEY` fortes e exclusivas.
- Utilize HTTPS, pois os cookies JWT passam a exigir conexão segura fora do modo `development`.
- Configure `REDIS_URL`; o projeto interrompe a inicialização em produção se ela estiver ausente.
- Configure `DATABASE_URL` para o PostgreSQL de produção.
- Ajuste `PROXY_FIX_X_FOR` somente de acordo com a quantidade de proxies confiáveis existentes na infraestrutura.
- Utilize um servidor WSGI adequado e configure o proxy reverso de acordo com o provedor de hospedagem.




=======
# Omnora
>>>>>>> b6b6de70f1349d0d258c492ab39349c4cbfeadae
