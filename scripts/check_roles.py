"""A11 integration checks against the local main database."""
from dotenv import dotenv_values
from sqlalchemy import create_engine
from sqlalchemy.exc import ProgrammingError

from four.core.db import ENV_FILE, build_engine


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify_login(engine, role, denied):
    with engine.connect() as conn:
        require(conn.exec_driver_sql("SELECT session_user, current_user").one() == (role, role), role)
        conn.exec_driver_sql("SELECT * FROM ref.disease LIMIT 0")
        if role == "four_evaluator":
            conn.exec_driver_sql("SELECT * FROM syn_truth.ground_truth LIMIT 0")
        try:
            conn.exec_driver_sql(denied)
        except ProgrammingError as error:
            require(error.orig.sqlstate == "42501", "Unexpected database error")
            print(f"{role}: {denied} denied (42501)")
        else:
            raise RuntimeError(f"Unexpected access for {role}")


def main():
    verify_login(build_engine("main"), "four_pipeline", "SELECT * FROM syn_truth.ground_truth")
    evaluator = dotenv_values(ENV_FILE.with_name(".env.evaluator"))["MAIN_DATABASE_URL"]
    verify_login(create_engine(evaluator), "four_evaluator", "DELETE FROM ref.disease WHERE false")
    with create_engine(dotenv_values(ENV_FILE)["BOOTSTRAP_DATABASE_URL"]).connect() as conn:
        rows = conn.exec_driver_sql("""
            SELECT r.rolname, n.nspname, c.relname, p,
                   has_table_privilege(r.oid, c.oid, p)
            FROM pg_roles r CROSS JOIN pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace
            CROSS JOIN unnest(ARRAY['SELECT','INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER']) p
            WHERE r.rolname IN ('four_pipeline','four_evaluator','four_family_api','fam_public_reader','four_admin')
              AND c.relkind='r' AND n.nspname IN ('ref','models','exp','syn','syn_truth')
        """).all()
        require(len(rows) == 23 * 5 * 7, "Unexpected A11 role or table count")
        for role, schema, table, privilege, granted in rows:
            expected = {
                "four_admin": True,
                "four_pipeline": schema != "syn_truth" and privilege in ("SELECT","INSERT","UPDATE","DELETE"),
                "four_evaluator": privilege == "SELECT" or (
                    schema == "exp" and privilege in ("INSERT","UPDATE","DELETE")
                ),
                "four_family_api": schema == "ref" and table in ("disease","hpo_term") and privilege == "SELECT",
                "fam_public_reader": False,
            }[role]
            require(granted == expected, f"{role} {schema}.{table} {privilege}")
        print(f"{len(rows)} table privilege checks passed")


if __name__ == "__main__":
    main()
