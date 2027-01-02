"""Check all configured connections without changing database contents."""
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from four.core.db import DATABASES, build_engine


def main():
    failed = False
    for name in DATABASES:
        try:
            engine = build_engine(name)
            try:
                with engine.connect() as connection:
                    if connection.scalar(text("SELECT 1")) != 1:
                        raise RuntimeError("Unexpected query result")
                    database = connection.scalar(text("SELECT current_database()"))
                    print(f"{name} ({database}): SELECT 1 passed")
            finally:
                engine.dispose()
        except (ValueError, SQLAlchemyError, RuntimeError) as error:
            print(f"{name}: {type(error).__name__} — check {name.upper()}_DATABASE_URL and Docker Compose")
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
