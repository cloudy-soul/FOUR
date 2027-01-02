"""Provision local SCRAM credentials after 0002 without printing passwords."""
import os
import secrets
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]


def main():
    admin = make_url(dotenv_values(ROOT / ".env")["BOOTSTRAP_DATABASE_URL"])
    if (admin.host, admin.port, admin.database, admin.username) != ("127.0.0.1", 55432, "four", "postgres"):
        raise ValueError("Expected the local FOUR bootstrap URL")
    with create_engine(admin).begin() as conn:
        conn.exec_driver_sql("SET LOCAL password_encryption = 'scram-sha-256'")
        for suffix in ("pipeline", "evaluator"):
            role = f"four_{suffix}"
            path = ROOT / f".env.{suffix}"
            if not path.exists():
                url = admin.set(username=role, password=secrets.token_hex(32))
                with open(path, "x", opener=lambda p, flags: os.open(p, flags, 0o600)) as file:
                    file.write(f"MAIN_DATABASE_URL={url.render_as_string(hide_password=False)}\n")
            url = make_url(dotenv_values(path)["MAIN_DATABASE_URL"])
            if not url.password or url != admin.set(username=role, password=url.password):
                raise ValueError(f"Unexpected URL in {path.name}")
            conn.connection.driver_connection.pgconn.change_password(role.encode(), url.password.encode())
            conn.exec_driver_sql(f"ALTER ROLE {role} LOGIN")


if __name__ == "__main__":
    main()
