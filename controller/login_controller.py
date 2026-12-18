

from extensions import limiter
from flask import Blueprint, render_template, request, jsonify, redirect, url_for
from service.usuario_service import UsuarioService
from flask_jwt_extended import (
    create_access_token, set_access_cookies, get_jwt_identity, jwt_required, unset_jwt_cookies, get_jwt
)
from datetime import datetime, timedelta, timezone
from repository.eventos_repository import EventosRepository
from service.ambientes_service import AmbientesService
from service.equipamento_service import EquipamentoService
from repository.token_repository import TokenRepository
from flask import current_app
from flask_limiter.util import get_remote_address
import hashlib

login_bp = Blueprint("login", __name__)


def chave_por_conta():
    dados = request.get_json(silent=True) or {}

    email = (
        request.form.get("email")
        or dados.get("email")
        or ""
    )

    email = email.strip().lower()

    if not email:
        return "login:sem-conta"

    identificador = hashlib.sha256(
        email.encode("utf-8")
    ).hexdigest()

    return f"login:conta:{identificador}"


@login_bp.route("/")
def home():
    try:
        return render_template("login.html")

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@login_bp.route("/login", methods=["GET", "POST"])
@limiter.limit("5 per minute", key_func=get_remote_address)
@limiter.limit("10 per 15 minutes", key_func=chave_por_conta)
def login_post():
    email = request.form.get("email")
    senha = request.form.get("senha")

    usuario = UsuarioService.autenticar(email, senha)

    if not usuario:
        return jsonify({"erro": "Email ou senha inválidos"}), 401

    access_token = create_access_token(
        identity=usuario["id"],
        additional_claims={
            "nome": usuario["name"],
            "email": usuario["email"],
            "role": usuario["role"],
            "image": usuario["image"],
            "status": usuario["status"]
        },
        expires_delta=timedelta(hours=1)
    )

    response = jsonify({"sucesso": True, "redirect": url_for("login.index")})
    set_access_cookies(response, access_token)

    return response


@login_bp.route('/index')
@jwt_required()
def index():
    try:
        logado = get_jwt()

        id_logado = get_jwt_identity()

        ambientes = AmbientesService.listar()
        equipamentos = EquipamentoService.listar()
        usuarios = UsuarioService.listar()
        evento = EventosRepository.listar()

        for event in evento:
            event["inscrito"] = EventosRepository.usuario_ja_inscrito(
                event["id"],
                id_logado
            )

        return render_template('logado.html',
            ambientes=ambientes,
            equipamentos=equipamentos,
            evento=evento,
            usuarios=usuarios,
            id_logado=id_logado,
            logado=logado)

    except ValueError as e:
        return jsonify({"erro": str(e)}), 400

    except Exception as e:
        return jsonify({"erro": "Erro interno no servidor"}), 500


@login_bp.route("/logout", methods=["POST"])
@jwt_required()
def logout():
    try:
        token = get_jwt()

        jti = token["jti"]
        expira_em = datetime.fromtimestamp(
            token["exp"],
            tz=timezone.utc
        )

        TokenRepository.revogar_token(jti, expira_em)

        response = redirect(url_for("login.home"))
        unset_jwt_cookies(response)

        return response

    except Exception:
        current_app.logger.exception("Erro ao realizar logout.")
        return jsonify({
            "erro": "Erro interno ao realizar logout."
        }), 500
