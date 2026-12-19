# Omnora

Sistema web para gerenciamento de ambientes, equipamentos, eventos e agendamentos, desenvolvido com Python e Flask.

O **Omnora** tem como objetivo centralizar a gestão de recursos compartilhados, permitindo que usuários solicitem agendamentos, consultem eventos e acompanhem suas solicitações. A aplicação também disponibiliza recursos administrativos para gerenciamento de usuários, ambientes, equipamentos e aprovações.

O projeto foi desenvolvido com foco em organização de código, separação de responsabilidades, segurança e construção de uma aplicação web funcional.

---

## Índice

- [Funcionalidades](#funcionalidades)
- [Capturas de tela](#capturas-de-tela)
- [Tecnologias utilizadas](#tecnologias-utilizadas)
- [Arquitetura e organização do projeto](#arquitetura-e-organização-do-projeto)
- [Requisitos](#requisitos)
- [Instalação e configuração](#instalação-e-configuração)
- [Execução local](#execução-local)
- [Configurações de produção](#configurações-de-produção)
- [Segurança](#segurança)
- [Considerações finais](#considerações-finais)

## Funcionalidades

### Autenticação e usuários
- Cadastro e autenticação de usuários.
- Autenticação utilizando JWT armazenado em cookies.
- Controle de acesso por perfil (`admin` e `user`).
- Gerenciamento da situação dos usuários.
- Configurações de conta e alteração de senha.

### Gerenciamento de ambientes
- Cadastro, consulta e gerenciamento de ambientes.
- Visualização de detalhes dos ambientes.
- Controle da disponibilidade dos espaços.
- Solicitação de agendamentos.
- Aprovação e gerenciamento de solicitações.

### Gerenciamento de equipamentos
- Cadastro e gerenciamento de equipamentos.
- Consulta de especificações e disponibilidade.
- Controle da quantidade disponível.
- Solicitação e aprovação de agendamentos de equipamentos.

### Eventos
- Cadastro e gerenciamento de eventos.
- Associação de ambientes e recursos aos eventos.
- Consulta de eventos disponíveis.
- Gerenciamento de inscrições.

### Histórico e notificações
- Registro do histórico de utilização.
- Acompanhamento das solicitações.
- Notificações relacionadas às operações do sistema.

### Administração
- Painel administrativo.
- Gerenciamento de usuários.
- Gerenciamento de ambientes e equipamentos.
- Gerenciamento de eventos.
- Aprovação e acompanhamento de solicitações.

### Upload de imagens
- Envio de imagens para utilização no sistema.
- Validação de formatos e tamanho dos arquivos.

## Capturas de tela

As imagens abaixo apresentam algumas das interfaces do sistema.

### Autenticação

![Tela de login](docs/screenshots/login.png)

### Página inicial

**Perfil administrador**

![Início do administrador](docs/screenshots/perfil-admin.png)

**Perfil usuário**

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

![Configurações do usuário](docs/screenshots/configuracoes.png)

## Tecnologias utilizadas

| Categoria | Tecnologias |
|---|---|
| Linguagem | Python |
| Backend | Flask |
| Banco de dados | PostgreSQL |
| Conexão com banco | Psycopg2 |
| Autenticação | Flask-JWT-Extended |
| Criptografia de senhas | Bcrypt |
| Proteção CSRF | Flask-JWT-Extended |
| Controle de requisições | Flask-Limiter |
| Armazenamento do limitador | Redis em produção e memória em desenvolvimento |
| Frontend | HTML5, CSS3 e JavaScript |
| Templates | Jinja2 |
| Manipulação de imagens | Pillow |
| Variáveis de ambiente | python-dotenv |

## Arquitetura e organização do projeto

O projeto utiliza uma organização em camadas, separando as responsabilidades da aplicação para facilitar a manutenção, reutilização e evolução do código.

- **Controller:** recebe as requisições HTTP, organiza as respostas e conecta as demais camadas.
- **Service:** concentra as regras de negócio e validações relacionadas às operações.
- **Repository:** realiza as operações de acesso e persistência dos dados no PostgreSQL.
- **Model:** organiza as estruturas e representações dos dados utilizados pela aplicação.
- **Utils:** reúne funções auxiliares, validações e recursos reutilizáveis.

### Estrutura de diretórios

```text
Omnora/
├── controller/           # Blueprints e rotas HTTP
├── model/                # Modelos e estruturas da aplicação
├── repository/           # Consultas e persistência no PostgreSQL
├── service/              # Regras de negócio
├── utils/                # Funções auxiliares e validações
├── templates/            # Páginas HTML renderizadas com Jinja2
├── static/
│   ├── Css/              # Arquivos CSS
│   ├── Javascript/       # Arquivos JavaScript
│   ├── assets/           # Imagens e recursos estáticos
│   └── imgs/             # Diretório de imagens enviadas
├── docs/
│   └── screenshots/      # Capturas de tela do projeto
├── databases/
│   └── Omnora.sql        # Script de criação do banco de dados
├── app.py                # Inicialização da aplicação Flask
├── extensions.py         # Configuração das extensões
├── requirements.txt      # Dependências do projeto
├── .env.example          # Exemplo de variáveis de ambiente
├── .gitignore
└── README.md
```

## Requisitos

Antes de iniciar, certifique-se de possuir:

- Python 3.10 ou superior.
- PostgreSQL.
- Git.
- Redis para execução em produção, conforme a configuração do Flask-Limiter.

## Instalação e configuração

### 1. Clonar o repositório

```bash
git clone https://github.com/jojo114548/Omnora.git
cd Omnora
```

### 2. Criar e ativar o ambiente virtual

**Windows — PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows — Prompt de Comando**

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

**Linux/macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

Atualize o instalador de pacotes e instale as dependências do projeto:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurar o banco de dados PostgreSQL

Crie um banco de dados vazio com o nome `omnora`.

Pelo terminal, utilizando um usuário com permissão para criar bancos:

```bash
createdb -U SEU_USUARIO omnora
```

O arquivo `databases/Omnora.sql` contém o script responsável pela criação do schema `omnora`, tabelas, tipos, índices, funções e triggers necessários para a aplicação.

Execute o script:

```bash
psql -v ON_ERROR_STOP=1 -U SEU_USUARIO -d omnora -f databases/Omnora.sql
```

**Utilizando o pgAdmin:**

1. Abra o pgAdmin.
2. Acesse o banco de dados `omnora`.
3. Abra a ferramenta Query Tool.
4. Carregue o arquivo `databases/Omnora.sql`.
5. Execute o script.

**Observações:**

- O script foi preparado para execução em um banco vazio.
- O arquivo SQL não insere usuários, senhas ou dados de demonstração.
- A extensão PostgreSQL `btree_gist` é habilitada pelo próprio script.
- O usuário do banco precisa ter permissão para habilitar essa extensão. Caso não tenha, solicite a habilitação a um administrador do PostgreSQL.

### 5. Configurar as variáveis de ambiente

Na raiz do projeto, crie o arquivo `.env` a partir do modelo `.env.example`.

**Windows — PowerShell**

```powershell
Copy-Item .env.example .env
```

**Linux/macOS**

```bash
cp .env.example .env
```

Abra o arquivo `.env` e configure as variáveis:

```dotenv
FLASK_ENV=development

FLASK_SECRET_KEY=COLOQUE_UMA_CHAVE_FORTE
JWT_SECRET_KEY=COLOQUE_OUTRA_CHAVE_FORTE

DATABASE_URL=postgresql://SEU_USUARIO:SUA_SENHA@localhost:5432/omnora

REDIS_URL=

LOG_LEVEL=INFO
PROXY_FIX_X_FOR=1
```

**Descrição das variáveis:**

| Variável | Finalidade |
|---|---|
| `FLASK_ENV` | Define o ambiente utilizado pela aplicação. |
| `FLASK_SECRET_KEY` | Chave secreta utilizada pelo Flask. |
| `JWT_SECRET_KEY` | Chave utilizada para assinatura dos tokens JWT. |
| `DATABASE_URL` | URL de conexão com o PostgreSQL. |
| `REDIS_URL` | URL de conexão com o Redis. |
| `LOG_LEVEL` | Define o nível de registro dos logs. |
| `PROXY_FIX_X_FOR` | Configuração relacionada à quantidade de proxies confiáveis. |

**Geração das chaves secretas**

Para gerar uma chave segura, execute:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Execute o comando duas vezes, utilizando uma chave para `FLASK_SECRET_KEY` e outra para `JWT_SECRET_KEY`.

Não utilize as chaves de exemplo em ambientes reais e nunca compartilhe o conteúdo do arquivo `.env`.

**Configuração do Redis**

Durante o desenvolvimento local, `REDIS_URL` pode permanecer vazia, pois o projeto utiliza armazenamento em memória para o Flask-Limiter nesse ambiente.

Em produção, é necessário configurar uma URL Redis válida, pois a aplicação exige esse serviço para o armazenamento do limitador de requisições.

**Atenção:** caso a senha do PostgreSQL possua caracteres especiais, eles devem ser codificados corretamente na URL de conexão.

### 6. Criar o primeiro administrador

O sistema não cria automaticamente um administrador padrão. Portanto, a primeira conta administrativa precisa ser cadastrada diretamente no banco de dados pelo responsável pela instalação.

Primeiro, gere um hash bcrypt para a senha inicial:

```bash
python -c "import bcrypt; print(bcrypt.hashpw(input('Senha inicial: ').encode(), bcrypt.gensalt()).decode())"
```

Em seguida, gere um UUID:

```bash
python -c "import uuid; print(uuid.uuid4())"
```

Com os valores gerados, execute o comando SQL abaixo, substituindo os dados de exemplo:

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

**Importante:**

- Substitua o UUID pelo valor gerado.
- Utilize o hash bcrypt gerado no passo anterior.
- Não armazene senhas em texto puro.
- Utilize dados fictícios somente em ambiente local.
- Altere o e-mail e os dados de exemplo conforme necessário.

Após o cadastro, acesse a aplicação e realize o login com as credenciais definidas.

## Execução local

Com o ambiente virtual ativado, o PostgreSQL configurado e o arquivo `.env` preenchido, execute:

```bash
python app.py
```

Acesse a aplicação pelo navegador:

```text
http://127.0.0.1:5000
```

Para execução local, utilize:

```dotenv
FLASK_ENV=development
```

O projeto utiliza essa variável para definir o comportamento de desenvolvimento, inclusive a configuração de segurança dos cookies JWT.

## Configurações de produção

Para executar a aplicação em um ambiente de produção, algumas configurações adicionais são necessárias.

- Defina `FLASK_ENV=production`.
- Configure chaves fortes e exclusivas para `FLASK_SECRET_KEY` e `JWT_SECRET_KEY`.
- Configure `DATABASE_URL` com os dados do PostgreSQL de produção.
- Configure `REDIS_URL` com uma conexão Redis válida.
- Utilize HTTPS para proteger a comunicação e os cookies de autenticação.
- Configure corretamente o proxy reverso e a infraestrutura de hospedagem.
- Utilize um servidor WSGI apropriado para executar a aplicação.

**Atenção à implantação:** o `requirements.txt` atual não inclui Gunicorn, e a configuração de `ProxyFix` existente em `app.py` está dentro do bloco de execução direta. Portanto, antes de utilizar `gunicorn app:app` ou depender dessa configuração atrás de um proxy, ajuste o código e as dependências para que o middleware seja aplicado também na inicialização WSGI.

Não utilize o servidor de desenvolvimento do Flask como servidor de produção.

## Segurança

O Omnora incorpora mecanismos de segurança para proteger a aplicação e os dados dos usuários:

- Autenticação baseada em JWT armazenado em cookies.
- Proteção CSRF nas operações autenticadas por cookies.
- Criptografia de senhas utilizando Bcrypt.
- Controle de acesso baseado em perfis de usuário.
- Verificação da situação da conta.
- Controle de requisições com Flask-Limiter.
- Armazenamento Redis para o limitador em produção.
- Validação de imagens enviadas para a aplicação.
- Configuração de chaves secretas por variáveis de ambiente.
- Uso de `.gitignore` para evitar o versionamento de arquivos locais e credenciais.

## Considerações finais

O **Omnora** é um projeto de desenvolvimento web que reúne conceitos de programação backend, integração com banco de dados relacional, autenticação, segurança, organização em camadas e construção de interfaces web.

O desenvolvimento permitiu aplicar conhecimentos de Python, Flask, PostgreSQL, JavaScript, HTML, CSS e arquitetura de aplicações, além de trabalhar com recursos comuns em sistemas de gerenciamento.

Deploy: https://omnorasistema.onrender.com/

Para testar : 
UsuarioAdmin :teste@omnora.com
senha :Admin@123
UsuarioVisitante :visitante@gmail.com
senha:User#7735
