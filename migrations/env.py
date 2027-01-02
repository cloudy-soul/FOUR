"""Run FOUR migrations against the main PostgreSQL database."""
from alembic import context

from dotenv import dotenv_values
from sqlalchemy import create_engine
from four.core.db import ENV_FILE


def run_migrations(connection=None):
    context.configure(connection=connection, dialect_name="postgresql", literal_binds=connection is None)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    run_migrations()
else:
    engine = create_engine(dotenv_values(ENV_FILE)["BOOTSTRAP_DATABASE_URL"])
    try:
        with engine.begin() as connection:
            if connection.exec_driver_sql("SELECT current_database()").scalar_one() != "four":
                raise RuntimeError("Expected database four")
            if connection.exec_driver_sql("SELECT to_regrole('four_admin')").scalar_one() is not None:
                connection.exec_driver_sql("SET LOCAL ROLE four_admin")
            run_migrations(connection)
    finally:
        engine.dispose()
