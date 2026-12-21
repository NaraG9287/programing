"""Flask 애플리케이션을 생성합니다."""

import os
import secrets

from dotenv import load_dotenv
from flask import Flask


def create_app():
    # 프로젝트 폴더의 .env를 읽습니다. 이미 설정된 환경 변수는 덮어쓰지 않습니다.
    load_dotenv()
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=os.getenv("SECRET_KEY") or secrets.token_hex(32),
        MAX_CONTENT_LENGTH=4096,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )

    from .routes.shop import shop

    app.register_blueprint(shop)
    return app
