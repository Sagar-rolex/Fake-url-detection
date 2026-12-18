from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

from mysql.connector import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from db_connection import get_connection


PASSWORD_METHOD = "scrypt:32768:8:3"
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION = timedelta(minutes=15)
_DUMMY_PASSWORD_HASH = generate_password_hash(token_urlsafe(32), method=PASSWORD_METHOD)


def public_user(record):
    return {
        "id": record["id"],
        "name": record["display_name"],
        "email": record["email"]
    }


def register_user(name, email, password):
    password_hash = generate_password_hash(password, method=PASSWORD_METHOD)
    with get_connection() as connection:
        with connection.cursor() as cursor:
            try:
                cursor.execute("""
                    INSERT INTO urlshield_users (display_name, email, password_hash)
                    VALUES (%s, %s, %s)
                """, (name, email, password_hash))
            except IntegrityError as error:
                if error.errno == 1062:
                    return None
                raise

            user_id = cursor.lastrowid
            connection.commit()
            return {"id": user_id, "name": name, "email": email}


def get_user(user_id):
    with get_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT id, display_name, email
                FROM urlshield_users WHERE id = %s
            """, (user_id,))
            record = cursor.fetchone()
            return public_user(record) if record else None


def authenticate_user(email, password):
    with get_connection() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute("""
                SELECT id, display_name, email, password_hash,
                       failed_login_attempts, locked_until
                FROM urlshield_users WHERE email = %s FOR UPDATE
            """, (email,))
            record = cursor.fetchone()

            now = datetime.now(timezone.utc).replace(tzinfo=None)
            if record is None or (record["locked_until"] and record["locked_until"] > now):
                check_password_hash(_DUMMY_PASSWORD_HASH, password)
                return None

            if check_password_hash(record["password_hash"], password):
                cursor.execute("""
                    UPDATE urlshield_users SET failed_login_attempts = 0, locked_until = NULL
                    WHERE id = %s
                """, (record["id"],))
                connection.commit()
                return public_user(record)

            attempts = 1 if record["locked_until"] else record["failed_login_attempts"] + 1
            locked_until = now + LOCKOUT_DURATION if attempts >= MAX_LOGIN_ATTEMPTS else None
            cursor.execute("""
                UPDATE urlshield_users SET failed_login_attempts = %s, locked_until = %s
                WHERE id = %s
            """, (attempts, locked_until, record["id"]))
            connection.commit()
            return None
