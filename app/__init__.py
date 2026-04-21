import logging
import os
from logging.handlers import RotatingFileHandler

from flask import Flask

from .config import config_by_name
from .extensions import csrf, db, login_manager, migrate


def create_app(config_name: str | None = None) -> Flask:
    config_name = config_name or os.getenv("FLASK_CONFIG", "development")
    app = Flask(__name__, instance_relative_config=False)
    app.config.from_object(config_by_name[config_name])

    _init_extensions(app)
    _register_blueprints(app)
    _register_error_handlers(app)
    _register_cli(app)
    _configure_logging(app)

    @app.shell_context_processor
    def shell_context():
        from .models import Todo, User

        return {"db": db, "User": User, "Todo": Todo}

    @app.context_processor
    def inject_globals():
        from datetime import datetime, timezone

        return {"now_year": datetime.now(timezone.utc).year}

    return app


def _init_extensions(app: Flask) -> None:
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)

    from . import models  # noqa: F401  register models with SQLAlchemy


def _register_blueprints(app: Flask) -> None:
    from .auth.routes import auth_bp
    from .main.routes import main_bp
    from .todos.routes import todos_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(todos_bp, url_prefix="/todos")


def _register_error_handlers(app: Flask) -> None:
    from .errors.handlers import register_handlers

    register_handlers(app)


def _register_cli(app: Flask) -> None:
    import click

    @app.cli.command("init-db")
    def init_db() -> None:
        """Create all database tables."""
        db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("drop-db")
    @click.confirmation_option(prompt="Drop all tables?")
    def drop_db() -> None:
        """Drop all database tables."""
        db.drop_all()
        click.echo("Database tables dropped.")


def _configure_logging(app: Flask) -> None:
    if app.debug or app.testing:
        return

    log_dir = os.getenv("LOG_DIR", "logs")
    os.makedirs(log_dir, exist_ok=True)

    handler = RotatingFileHandler(
        os.path.join(log_dir, "app.log"),
        maxBytes=1_000_000,
        backupCount=5,
    )
    handler.setFormatter(
        logging.Formatter(
            "%(asctime)s %(levelname)s %(name)s "
            "%(module)s:%(lineno)d - %(message)s"
        )
    )
    handler.setLevel(logging.INFO)

    app.logger.addHandler(handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info("Todo app startup")
