"""Provision local SCRAM credentials after 0002 without printing passwords."""
import argparse
import os
import secrets
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url

from four.core.db import required_url

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--if-needed", action="store_true")
    args = parser.parse_args()
    settings = dotenv_values(ROOT / ".env")
    admin = make_url(required_url(ROOT / ".env", "BOOTSTRAP_DATABASE_URL"))
    port = int(settings.get("MAIN_PORT") or "55432")
    if (admin.host, admin.port, admin.database, admin.username) != ("127.0.0.1", port, "four", "postgres"):
        raise ValueError("Expected the local FOUR bootstrap URL")
    with create_engine(admin).begin() as conn:
        conn.exec_driver_sql("SET LOCAL password_encryption = 'scram-sha-256'")
        for suffix in ("pipeline", "evaluator"):
            role = f"four_{suffix}"
            path = ROOT / f".env.{suffix}"
            if args.if_needed and conn.exec_driver_sql(
                "SELECT rolcanlogin FROM pg_roles WHERE rolname = %s", (role,)
            ).scalar_one():
                if not path.is_file():
                    raise RuntimeError(f"Restore {path.name} for the existing login {role}")
                continue
            if not path.exists():
                url = admin.set(username=role, password=secrets.token_hex(32))
                with open(path, "x", opener=lambda p, flags: os.open(p, flags, 0o600)) as file:
                    file.write(f"MAIN_DATABASE_URL={url.render_as_string(hide_password=False)}\n")
            url = make_url(required_url(path, "MAIN_DATABASE_URL"))
            if not url.password or url != admin.set(username=role, password=url.password):
                raise ValueError(f"Unexpected URL in {path.name}")
            driver = conn.connection.driver_connection
            if driver is None:
                raise RuntimeError("Missing PostgreSQL driver connection")
            driver.pgconn.change_password(role.encode(), url.password.encode())
            conn.exec_driver_sql(f"ALTER ROLE {role} LOGIN")


if __name__ == "__main__":
    main()
