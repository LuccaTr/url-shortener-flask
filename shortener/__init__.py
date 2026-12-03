"""Small URL shortener built with Flask and SQLite."""

import os

from flask import Flask

from . import db, routes


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        DATABASE=os.path.join(app.instance_path, "shortener.sqlite"),
        BASE_URL=os.getenv("BASE_URL", ""),
    )
    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    db.init_app(app)
    app.register_blueprint(routes.bp)
    return app
