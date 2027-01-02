"""Isolate scoring, evaluation and migration privileges on the main database."""

from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None

SCHEMAS = ("ref", "models", "exp", "syn", "syn_truth")
ROLES = ("four_admin", "four_pipeline", "four_evaluator", "four_family_api", "fam_public_reader")


def upgrade():
    # Fail on pre-existing roles instead of inheriting unknown memberships.
    for role in ROLES:
        op.execute(f"CREATE ROLE {role} NOLOGIN NOINHERIT NOSUPERUSER NOCREATEDB "
                   "NOCREATEROLE NOREPLICATION NOBYPASSRLS")
        op.execute(f"ALTER ROLE {role} SET search_path = pg_catalog, public")

    op.execute("REVOKE ALL ON DATABASE four FROM PUBLIC")
    op.execute("REVOKE ALL ON SCHEMA public FROM PUBLIC")
    op.execute("GRANT CONNECT ON DATABASE four TO four_pipeline, four_evaluator")
    op.execute("GRANT CREATE ON DATABASE four TO four_admin")
    op.execute("GRANT USAGE ON SCHEMA public TO four_admin")
    op.execute("ALTER TABLE public.alembic_version OWNER TO four_admin")
    op.execute("ALTER DEFAULT PRIVILEGES FOR ROLE four_admin REVOKE EXECUTE ON FUNCTIONS FROM PUBLIC")

    for schema in SCHEMAS:
        op.execute(f"ALTER SCHEMA {schema} OWNER TO four_admin")
        op.execute(f"REVOKE ALL ON SCHEMA {schema} FROM PUBLIC")
        op.execute(f"REVOKE ALL ON ALL TABLES IN SCHEMA {schema} FROM PUBLIC")
        op.execute(f"REVOKE ALL ON ALL SEQUENCES IN SCHEMA {schema} FROM PUBLIC")
    # Transfer only the five application schemas. Owned serial sequences follow.
    op.execute("""
        DO $$
        DECLARE t record;
        BEGIN
          FOR t IN SELECT schemaname, tablename FROM pg_tables
                   WHERE schemaname IN ('ref','models','exp','syn','syn_truth')
          LOOP
            EXECUTE format('ALTER TABLE %I.%I OWNER TO four_admin', t.schemaname, t.tablename);
          END LOOP;
        END $$;
    """)
    for schema in SCHEMAS:
        op.execute(f"GRANT USAGE ON SCHEMA {schema} TO four_evaluator")
        op.execute(f"GRANT SELECT ON ALL TABLES IN SCHEMA {schema} TO four_evaluator")
        if schema != "syn_truth":
            op.execute(f"GRANT USAGE ON SCHEMA {schema} TO four_pipeline")
            op.execute(f"GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA {schema} TO four_pipeline")
    op.execute("GRANT INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA exp TO four_evaluator")
    op.execute("GRANT USAGE ON SEQUENCE exp.metric_metric_id_seq TO four_pipeline, four_evaluator")
    op.execute("GRANT USAGE ON SCHEMA ref TO four_family_api")
    op.execute("GRANT SELECT ON ref.disease, ref.hpo_term TO four_family_api")
    # Login is enabled separately after SCRAM credentials are installed.
    # New tables and the future fam view require explicit grants in their migration.


def downgrade():
    raise RuntimeError("0002 protects ground truth. Review privilege changes in a forward migration.")
