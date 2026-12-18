

import os
import uuid
import warnings

from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.utils import secure_filename


EXTENSOES_PERMITIDAS = {
    "png": "PNG",
    "jpg": "JPEG",
    "jpeg": "JPEG",
    "webp": "WEBP"
}

TAMANHO_MAXIMO_IMAGEM = 5 * 1024 * 1024

LARGURA_MAXIMA = 6000
ALTURA_MAXIMA = 6000
PIXELS_MAXIMOS = 25_000_000

BASE_DIR = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..")
)

PASTA_IMAGENS = os.path.join(
    BASE_DIR,
    "static",
    "imgs"
)


def extensao_permitida(filename):
    if not isinstance(filename, str) or not filename:
        return False

    if "." not in filename:
        return False

    extensao = filename.rsplit(".", 1)[1].lower()

    return extensao in EXTENSOES_PERMITIDAS


def validar_imagem(imagem):
    if imagem is None or not imagem.filename:
        raise ValueError("Nenhum arquivo de imagem foi enviado.")

    if not extensao_permitida(imagem.filename):
        raise ValueError(
            "Formato não permitido. Utilize PNG, JPG, JPEG ou WEBP."
        )

    extensao = imagem.filename.rsplit(".", 1)[1].lower()
    formato_esperado = EXTENSOES_PERMITIDAS[extensao]

    imagem.stream.seek(0, os.SEEK_END)
    tamanho = imagem.stream.tell()
    imagem.stream.seek(0)

    if tamanho == 0:
        raise ValueError("O arquivo enviado está vazio.")

    if tamanho > TAMANHO_MAXIMO_IMAGEM:
        raise ValueError("A imagem ultrapassa o limite de 5 MB.")

    try:
        with warnings.catch_warnings():
            warnings.simplefilter(
                "error",
                Image.DecompressionBombWarning
            )

            imagem.stream.seek(0)

            with Image.open(imagem.stream) as img:

                if img.format != formato_esperado:
                    raise ValueError(
                        "O conteúdo do arquivo não corresponde à extensão."
                    )

                if getattr(img, "n_frames", 1) != 1:
                    raise ValueError(
                        "Imagens animadas não são permitidas."
                    )

                largura, altura = img.size

                if largura <= 0 or altura <= 0:
                    raise ValueError("Dimensões de imagem inválidas.")

                if (
                    largura > LARGURA_MAXIMA
                    or altura > ALTURA_MAXIMA
                    or largura * altura > PIXELS_MAXIMOS
                ):
                    raise ValueError(
                        "As dimensões da imagem ultrapassam o limite permitido."
                    )

                img.verify()

            imagem.stream.seek(0)

            with Image.open(imagem.stream) as img:
                img.load()

    except ValueError:
        raise

    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning
    ):
        raise ValueError(
            "O arquivo enviado não é uma imagem válida ou está corrompido."
        )

    except Exception:
        raise ValueError("Não foi possível validar a imagem.")

    finally:
        imagem.stream.seek(0)


def salvar_imagem(imagem):
    validar_imagem(imagem)

    extensao = imagem.filename.rsplit(".", 1)[1].lower()
    formato = EXTENSOES_PERMITIDAS[extensao]

    os.makedirs(PASTA_IMAGENS, exist_ok=True)

    nome_arquivo = f"{uuid.uuid4().hex}.{extensao}"

    caminho = os.path.join(
        PASTA_IMAGENS,
        nome_arquivo
    )

    try:
        imagem.stream.seek(0)

        with Image.open(imagem.stream) as img:
            img.load()

            img = ImageOps.exif_transpose(img)

            possui_transparencia = (
                "A" in img.getbands()
                or "transparency" in img.info
            )

            if formato == "JPEG":
                img = img.convert("RGB")

            elif possui_transparencia:
                img = img.convert("RGBA")

            else:
                img = img.convert("RGB")

            if formato == "JPEG":
                img.save(
                    caminho,
                    format="JPEG",
                    quality=85,
                    optimize=True
                )

            elif formato == "WEBP":
                img.save(
                    caminho,
                    format="WEBP",
                    quality=85,
                    method=6
                )

            else:
                img.save(
                    caminho,
                    format="PNG",
                    optimize=True
                )

        return f"/static/imgs/{nome_arquivo}"

    except Exception:
        if os.path.isfile(caminho):
            try:
                os.remove(caminho)
            except OSError:
                pass

        raise ValueError("Não foi possível salvar a imagem.")

    finally:
        imagem.stream.seek(0)


def remover_imagem_antiga(caminho_imagem):
    if not caminho_imagem:
        return

    try:
        caminho_relativo = caminho_imagem.replace("\\", "/").lstrip("/")

        if not caminho_relativo.startswith("static/imgs/"):
            return

        caminho_absoluto = os.path.realpath(
            os.path.join(BASE_DIR, caminho_relativo)
        )

        pasta_segura = os.path.realpath(PASTA_IMAGENS)

        if os.path.commonpath(
            [pasta_segura, caminho_absoluto]
        ) != pasta_segura:
            return

        if os.path.isfile(caminho_absoluto):
            os.remove(caminho_absoluto)

    except (OSError, ValueError, TypeError):
        pass

