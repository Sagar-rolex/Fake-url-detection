import os
import re
from datetime import timedelta
from functools import wraps
from secrets import compare_digest, token_urlsafe
from unicodedata import category

from flask import Blueprint, current_app, jsonify, request, session
from mysql.connector import Error

from user_accounts import authenticate_user, get_user, register_user


auth = Blueprint("auth", __name__, url_prefix="/auth")
EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
MIN_PASSWORD_LENGTH = 8
MAX_PASSWORD_LENGTH = 128
PASSWORD_REQUIREMENTS = "Use 8–128 characters with uppercase and lowercase letters, a number, and a special character."


def valid_signup_password(password):
    if not isinstance(password, str) or not MIN_PASSWORD_LENGTH <= len(password) <= MAX_PASSWORD_LENGTH:
        return False
    categories = {category(character) for character in password}
    return {"Lu", "Ll", "Nd"}.issubset(categories) and any(
        item.startswith(("P", "S")) for item in categories
    )


def session_payload(user):
    if "csrf_token" not in session:
        session["csrf_token"] = token_urlsafe(32)
    return jsonify({"status": "success", "user": user, "csrf_token": session["csrf_token"]})


def start_session(user):
    session.clear()
    session["user_id"] = user["id"]
    session.permanent = True
    return session_payload(user)


def require_csrf(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        expected = session.get("csrf_token")
        provided = request.headers.get("X-CSRF-Token", "")
        if not expected or not compare_digest(expected.encode("utf-8"), provided.encode("utf-8")):
            return jsonify({"error": "Session verification failed. Please refresh and try again."}), 403
        return view(*args, **kwargs)

    return wrapped


def require_login(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("user_id") is None:
            return jsonify({"error": "Please sign in to continue."}), 401
        return view(*args, **kwargs)

    return wrapped


@auth.get("/session")
def get_session():
    user_id = session.get("user_id")
    user = get_user(user_id) if user_id is not None else None
    if user_id is not None and user is None:
        session.clear()
    return session_payload(user)


@auth.post("/signup")
@require_csrf
def signup():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Enter your name, email, and password."}), 400

    name = data.get("name")
    email = data.get("email")
    password = data.get("password")
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 100:
        return jsonify({"error": "Enter a name between 1 and 100 characters."}), 400
    if not isinstance(email, str) or len(email.strip()) > 254 or not EMAIL_PATTERN.fullmatch(email.strip()):
        return jsonify({"error": "Enter a valid email address."}), 400
    if not valid_signup_password(password):
        return jsonify({"error": PASSWORD_REQUIREMENTS}), 400

    user = register_user(name.strip(), email.strip().lower(), password)
    if user is None:
        return jsonify({"error": "Unable to create an account with these details."}), 409
    return start_session(user), 201


@auth.post("/login")
@require_csrf
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Enter your email and password."}), 400

    email = data.get("email")
    password = data.get("password")
    if (not isinstance(email, str) or not email.strip() or len(email.strip()) > 254
            or not isinstance(password, str) or not 1 <= len(password) <= MAX_PASSWORD_LENGTH):
        return jsonify({"error": "Enter your email and password."}), 400

    user = authenticate_user(email.strip().lower(), password)
    if user is None:
        return jsonify({"error": "Unable to sign in. Check your email and password or try again later."}), 401
    return start_session(user)


@auth.post("/logout")
@require_csrf
def logout():
    session.clear()
    return session_payload(None)


@auth.errorhandler(Error)
def auth_database_error(error):
    current_app.logger.exception("Account database operation failed")
    return jsonify({"error": "The account service is temporarily unavailable."}), 503


def configure_authentication(app):
    secret_key = os.getenv("URLSHIELD_SECRET_KEY")
    if not secret_key:
        raise RuntimeError("Set URLSHIELD_SECRET_KEY before starting URL Shield.")

    app.config.update(
        SECRET_KEY=secret_key,
        SESSION_COOKIE_NAME="urlshield_session",
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SECURE=bool(os.getenv("VERCEL")),
        SESSION_COOKIE_SAMESITE="Lax",
        PERMANENT_SESSION_LIFETIME=timedelta(hours=12),
        SESSION_REFRESH_EACH_REQUEST=False,
        MAX_CONTENT_LENGTH=64 * 1024
    )
    app.register_blueprint(auth)

    @app.after_request
    def prevent_private_caching(response):
        if request.path.startswith("/auth/") or request.path in ("/detect", "/history"):
            response.headers["Cache-Control"] = "no-store"
        return response
