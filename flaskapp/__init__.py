import secrets

from flask import Flask

from .api import api
from .config import BASE
from .pages import pages
from .storage import migrate_legacy_bought

__all__ = ["app", "create_app", "run"]


def create_app():
    application = Flask(
        __name__,
        static_folder=str(BASE / "static"),
        static_url_path="/static",
    )
    application.secret_key = secrets.token_bytes(32)
    application.config.update(
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Strict",
    )
    application.register_blueprint(api)
    application.register_blueprint(pages)
    migrate_legacy_bought()
    return application


app = create_app()


def run():
    app.run(host="0.0.0.0", port=8080, debug=False)
