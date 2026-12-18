import os
import mysql.connector
from pathlib import Path
from dotenv import load_dotenv
from tempfile import TemporaryDirectory
from threading import Lock

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

_schema_ready = False
_schema_lock = Lock()


def get_connection():
    tidb_host = os.getenv("TIDB_HOST")
    hosted = bool(os.getenv("VERCEL") or tidb_host)
    if tidb_host:
        options = dict(
            host=tidb_host,
            user=os.getenv("TIDB_USER"),
            password=os.getenv("TIDB_PASSWORD"),
            database=os.getenv("TIDB_DATABASE"),
            port=int(os.getenv("TIDB_PORT", "4000"))
        )
    else:
        options = dict(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            port=int(os.getenv("DB_PORT", "3306"))
        )
    options["connection_timeout"] = 8 if hosted else 3

    if hosted:
        connection = connect_hosted_database(options)
    else:
        connection = mysql.connector.connect(**options)

    try:
        ensure_schema(connection)
    except Exception:
        connection.close()
        raise
    return connection


def connect_hosted_database(options):
    import certifi

    options.update(
        ssl_ca=certifi.where(),
        ssl_verify_cert=True,
        ssl_verify_identity=True
    )

    custom_ca = os.getenv("DB_SSL_CA_PEM")
    if custom_ca:
        with TemporaryDirectory() as directory:
            ca_file = Path(directory) / "ca.pem"
            ca_file.write_text(custom_ca.replace("\\n", "\n"), encoding="utf-8")
            options["ssl_ca"] = str(ca_file)
            return mysql.connector.connect(**options)

    return mysql.connector.connect(**options)


def ensure_schema(connection):
    global _schema_ready

    with _schema_lock:
        if _schema_ready:
            return

        schema = (BASE_DIR / "database" / "schema.sql").read_text(encoding="utf-8-sig")
        with connection.cursor() as cursor:
            for table in ("urlshield_users", "scan_history"):
                cursor.execute("""
                    SELECT 1 FROM information_schema.tables
                    WHERE table_schema = DATABASE() AND table_name = %s
                """, (table,))
                if cursor.fetchone() is None:
                    create_table = next(
                        statement.strip() for statement in schema.split(";")
                        if statement.strip().startswith(f"CREATE TABLE IF NOT EXISTS {table} (")
                    )
                    cursor.execute(create_table)

            cursor.execute("""
                SELECT 1 FROM information_schema.columns
                WHERE table_schema = DATABASE() AND table_name = 'scan_history'
                  AND column_name = 'user_id'
            """)
            if cursor.fetchone() is None:
                try:
                    cursor.execute("""
                        ALTER TABLE scan_history
                        ADD COLUMN user_id INT NULL,
                        ADD INDEX idx_scan_history_user (user_id, id),
                        ADD CONSTRAINT fk_scan_history_user
                        FOREIGN KEY (user_id) REFERENCES urlshield_users(id)
                    """)
                except mysql.connector.Error as error:
                    # Another server instance may have completed the same migration.
                    if error.errno != 1060:
                        raise

        _schema_ready = True


if __name__ == "__main__":
    connection = get_connection()

    if connection.is_connected():
        print("MySQL connected successfully!")

    connection.close()
