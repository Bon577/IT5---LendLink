from flask import Flask, render_template

from config import Config
from app.extensions import db, migrate, login_manager
import app.models  # noqa: F401


@login_manager.user_loader
def load_user(user_id):
    from app.models import User

    try:
        return db.session.get(User, int(user_id))
    except (TypeError, ValueError):
        return None


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    @app.route("/")
    def index():
        return render_template("base.html")

    return app
