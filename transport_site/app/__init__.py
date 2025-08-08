import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf import CSRFProtect
from werkzeug.middleware.proxy_fix import ProxyFix
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()


def create_app() -> Flask:
    app = Flask(__name__, instance_relative_config=False)

    # Basic config
    app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

    database_url = os.getenv("DATABASE_URL", "sqlite:///app.db")
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Reverse proxy support (for Render/Heroku/etc.)
    app.wsgi_app = ProxyFix(app.wsgi_app)  # type: ignore

    # Import models for Alembic discovery
    from . import models  # noqa: F401

    # Register blueprints
    from .routes.public import public_bp
    from .routes.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp, url_prefix="/admin")

    # CLI helpers
    _register_cli_commands(app)

    return app


def _register_cli_commands(app: Flask) -> None:
    import click
    from .models import User
    from getpass import getpass

    @app.cli.command("create-admin")
    @click.option("--email", required=True, help="Admin email")
    @click.option("--name", required=True, help="Admin name")
    def create_admin(email: str, name: str) -> None:
        """Create an admin user (idempotent by email)."""
        from . import db

        with app.app_context():
            existing = User.query.filter_by(email=email).first()
            if existing:
                click.echo("Admin already exists. Updating name if needed...")
                existing.name = name
                db.session.commit()
                click.echo("Done.")
                return

            password = os.getenv("ADMIN_PASSWORD") or getpass("Set admin password: ")
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            click.echo("Admin created.")