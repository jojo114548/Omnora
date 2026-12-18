

import os

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address


REDIS_URL = os.getenv("REDIS_URL")

if os.getenv("FLASK_ENV") == "production" and not REDIS_URL:
    raise RuntimeError(
        "REDIS_URL não configurada. "
        "O rate limiter precisa de armazenamento compartilhado."
    )

limiter = Limiter(
    key_func=get_remote_address,
    storage_uri=REDIS_URL or "memory://",
    strategy="moving-window",
    key_prefix="omnora",
    headers_enabled=True
)

