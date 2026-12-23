import logging, secrets
from logging.handlers import RotatingFileHandler
from pathlib import Path
from flask import Flask, jsonify, request, abort
from app.config import Config
from app.extensions import db, login_manager, csrf, migrate

def create_app(config_class=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    app.config["SECRET_KEY"] = app.config.get("SECRET_KEY") or secrets.token_urlsafe(48)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    Path(app.root_path, "logs").mkdir(parents=True, exist_ok=True)
    db.init_app(app); login_manager.init_app(app); csrf.init_app(app); migrate.init_app(app, db)
    login_manager.login_view = "auth.login_page"
    login_manager.session_protection = "strong"
    login_manager.login_message = "Please sign in to continue."
    from app import models  # registers model metadata and Flask-Login loader
    from app.main import main_bp
    from app.auth.routes import auth_bp
    from app.student.routes import student_bp
    from app.admin.routes import admin_bp
    from app.api.auth import auth_api
    from app.api.public import public_api
    from app.api.student import student_api
    from app.api.admin import admin_api
    for blueprint in (main_bp, auth_bp, student_bp, admin_bp, auth_api, public_api, student_api, admin_api):
        app.register_blueprint(blueprint)
    if app.config.get("PENTEST_LAB_MODE"):
        from app.lab.routes import lab_bp
        app.register_blueprint(lab_bp)

        @app.before_request
        def restrict_lab_mode_to_loopback():
            if request.remote_addr not in ("127.0.0.1", "::1"):
                abort(404)

    @app.context_processor
    def inject_year():
        from datetime import datetime
        return {"current_year": datetime.now().year}

    @app.after_request
    def security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        response.headers.setdefault("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        response.headers.setdefault("Content-Security-Policy", "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'")
        if request.path.startswith(("/student", "/admin", "/api/student", "/api/admin")):
            response.headers["Cache-Control"] = "no-store, private"
        return response

    @login_manager.unauthorized_handler
    def unauthorized():
        if request.path.startswith("/api/"):
            return jsonify(success=False, message="Authentication required", error="UNAUTHORIZED"), 401
        from flask import redirect, url_for, flash
        flash("Please sign in to continue.", "info")
        return redirect(url_for("auth.login_page", next=request.path))

    @app.errorhandler(400)
    @app.errorhandler(403)
    @app.errorhandler(404)
    @app.errorhandler(405)
    @app.errorhandler(413)
    @app.errorhandler(500)
    def handle_http_error(error):
        code = getattr(error, "code", 500)
        if code >= 500:
            logging.getLogger("university.app").error("request_failed method=%s path=%s exception=%s", request.method, request.path, type(error).__name__)
        if request.path.startswith("/api/"):
            names = {400:"BAD_REQUEST",403:"FORBIDDEN",404:"NOT_FOUND",405:"METHOD_NOT_ALLOWED",413:"PAYLOAD_TOO_LARGE",500:"INTERNAL_ERROR"}
            return jsonify(success=False, message="Request could not be completed", error=names.get(code,"ERROR")), code
        return ("The requested page could not be found.", 404) if code == 404 else ("The request could not be completed.", code)

    _configure_logging(app)
    return app

def _configure_logging(app):
    if app.testing: return
    log_dir = Path(app.root_path, "logs")
    for name, filename in (("university.app", "application.log"), ("university.auth", "authentication.log"), ("university.admin", "administration.log")):
        logger = logging.getLogger(name); logger.setLevel(logging.INFO); logger.propagate = False
        if not logger.handlers:
            handler = RotatingFileHandler(log_dir / filename, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(message)s")); logger.addHandler(handler)
