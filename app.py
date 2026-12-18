# Importa a função para carregar variáveis de ambiente do arquivo .env
from dotenv import load_dotenv
# Carrega as variáveis de ambiente ANTES de qualquer outra importação

load_dotenv()  

from extensions import limiter
import os
import logging
logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
from werkzeug.middleware.proxy_fix import ProxyFix
from flask import Flask, request, redirect, url_for, jsonify
from flask_jwt_extended import JWTManager
from service.usuario_service import UsuarioService
from flask import jsonify
from controller.usuario_controller import usuario_bp              
from controller.pendente_controller import pendente_bp           
from controller.notificacao_controller import notificacao_bp      
from controller.historico_controller import historico_bp        
from controller.evento_controller import eventos_bp              
from controller.equipamento_controller import equipamento_bp      
from controller.ambiente_controller import ambientes_bp           
from controller.agendamento_controller import agendamento_bp      
from controller.admin_controller import painelAdm_bp              
from controller.login_controller import login_bp                 
from controller.config_controller import config_bp              
from flask_jwt_extended import JWTManager
from repository.token_repository import TokenRepository
from repository.usuario_repository import UsuarioRepository




app = Flask(__name__)


# Configura o proxy FORA do bloco __main__, para valer também quando o app
# for servido pelo gunicorn (que importa "app:app" e não executa o __main__).
if os.getenv("FLASK_ENV") == "production":
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_for=int(os.getenv("PROXY_FIX_X_FOR", "1")),
        x_proto=1
    )


#  chave secreta do Flask agora vem do .env, nunca hardcoded.

app.secret_key = os.getenv("FLASK_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError(
        "FLASK_SECRET_KEY não encontrada no .env. "
        "Defina uma chave secreta forte antes de subir a aplicação."
    )


# Configurações para autenticação baseada em JWT via cookies



app.config["JWT_SECRET_KEY"] = os.getenv("JWT_SECRET_KEY")
if not app.config["JWT_SECRET_KEY"]:
    raise RuntimeError(
        "JWT_SECRET_KEY não encontrada no .env. "
        "Defina uma chave secreta forte antes de subir a aplicação."
    )

# Define que o token será armazenado em COOKIES 
app.config["JWT_TOKEN_LOCATION"] = ["cookies"]

# Define o caminho onde o cookie JWT é válido (raiz = toda aplicação)
app.config["JWT_ACCESS_COOKIE_PATH"] = "/"


# Em desenvolvimento (.env local): FLASK_ENV=development → cookie sem exigir HTTPS.
# Em produção: FLASK_ENV=production (ou omitir a variável) → cookie exige HTTPS,
# impedindo que o token JWT trafegue em texto puro numa rede não criptografada.
app.config["JWT_COOKIE_SECURE"] = os.getenv("FLASK_ENV") != "development"

#o Flask-JWT-Extended passa a exigir um token CSRF adicional
app.config["JWT_COOKIE_CSRF_PROTECT"] = True

app.config["MAX_CONTENT_LENGTH"] = 6 * 1024 * 1024

@app.errorhandler(413)
def arquivo_muito_grande(error):
    return {
        "erro": "O arquivo enviado ultrapassa o limite permitido."
    }, 413



jwt = JWTManager(app)



# Funções que definem o comportamento quando há problemas com o token JWT

@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    """
    Callback executado quando o token JWT está EXPIRADO.
    
    """
    # Verifica se a requisição foi feita via AJAX (JavaScript)
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        # Retorna resposta JSON para requisições AJAX
        return jsonify({"msg": "Token expirado"}), 401

    # Para requisições normais, redireciona para a página de login
    return redirect(url_for("login.home"))

@jwt.invalid_token_loader
def invalid_token_callback(error):
    """
    Callback executado quando o token JWT é INVÁLIDO.

    """
    # Redireciona para a página de login
    return redirect(url_for("login.home"))

@jwt.token_in_blocklist_loader
def verificar_token_revogado(jwt_header, jwt_payload):
    return TokenRepository.token_revogado(
        jwt_payload["jti"],
        jwt_payload["sub"],
        jwt_payload.get("role")
    )


@jwt.unauthorized_loader
def missing_token_callback(error):
    """
    Callback executado quando o token JWT está AUSENTE.
 
    """
    # Redireciona para a página de login
    return redirect(url_for("login.home"))

@app.errorhandler(429)
def limite_tentativas_excedido(e):
    return jsonify({
        "erro": "Muitas tentativas de acesso. Aguarde um minuto antes de tentar novamente."
    }), 429

app.register_blueprint(login_bp)          
app.register_blueprint(usuario_bp)     
app.register_blueprint(pendente_bp)       
app.register_blueprint(notificacao_bp)   
app.register_blueprint(historico_bp)     
app.register_blueprint(eventos_bp)       
app.register_blueprint(equipamento_bp)    
app.register_blueprint(ambientes_bp)      
app.register_blueprint(agendamento_bp)   
app.register_blueprint(painelAdm_bp)     
app.register_blueprint(config_bp)         


# Inicializa o Flask-Limiter após registrar os blueprints
limiter.init_app(app)


# Uso LOCAL apenas (python app.py). Em produção no Render, o servidor é o
# gunicorn: gunicorn app:app --bind 0.0.0.0:$PORT
if __name__ == '__main__':
    app.run(
        host=os.getenv("FLASK_HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_ENV") == "development"
    )
