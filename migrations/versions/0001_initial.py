"""Create reference, model, experiment, cohort and ground-truth tables."""

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    op.execute("CREATE SCHEMA ref")
    op.execute("""
        CREATE TABLE ref.data_version (
          name          TEXT PRIMARY KEY,
          version       TEXT NOT NULL,
          sha256        TEXT NOT NULL,
          downloaded_on DATE NOT NULL,
          source_url    TEXT NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE ref.gene (
          symbol            TEXT PRIMARY KEY,
          uniprot_accession TEXT
        )
    """)
    op.execute("""
        CREATE TABLE ref.disease (
          orpha_code TEXT PRIMARY KEY,
          name       TEXT NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE ref.disease_gene (
          orpha_code  TEXT NOT NULL REFERENCES ref.disease(orpha_code),
          gene_symbol TEXT NOT NULL REFERENCES ref.gene(symbol),
          PRIMARY KEY (orpha_code, gene_symbol)
        )
    """)
    op.execute("""
        CREATE TABLE ref.hpo_term (
          hpo_id      TEXT PRIMARY KEY,
          name        TEXT NOT NULL,
          is_obsolete BOOLEAN NOT NULL DEFAULT FALSE
        )
    """)
    op.execute("""
        CREATE TABLE ref.hpo_alt_id (
          alt_id TEXT PRIMARY KEY,
          hpo_id TEXT NOT NULL REFERENCES ref.hpo_term(hpo_id)
        )
    """)
    op.execute("""
        CREATE TABLE ref.hpo_edge (
          child_id  TEXT NOT NULL REFERENCES ref.hpo_term(hpo_id),
          parent_id TEXT NOT NULL REFERENCES ref.hpo_term(hpo_id),
          PRIMARY KEY (child_id, parent_id)
        )
    """)
    op.execute("""
        CREATE TABLE ref.disease_term (
          orpha_code      TEXT NOT NULL REFERENCES ref.disease(orpha_code),
          hpo_id          TEXT NOT NULL REFERENCES ref.hpo_term(hpo_id),
          frequency_label TEXT,
          PRIMARY KEY (orpha_code, hpo_id)
        )
    """)
    op.execute("""
        CREATE TABLE ref.variant (
          variant_key   TEXT PRIMARY KEY,
          genome_build  TEXT NOT NULL,
          chrom         TEXT NOT NULL,
          pos           INTEGER NOT NULL,
          ref_allele    TEXT NOT NULL,
          alt_allele    TEXT NOT NULL,
          gene_symbol   TEXT,
          clnsig        TEXT,
          clnrevstat    TEXT,
          clnvc         TEXT,
          origin_flags  INTEGER,
          label         SMALLINT,
          in_pool       BOOLEAN NOT NULL DEFAULT FALSE,
          fold_id       SMALLINT
        )
    """)
    op.execute("CREATE INDEX ix_variant_gene ON ref.variant(gene_symbol)")
    op.execute("""
        CREATE TABLE ref.variant_annotation (
          variant_key       TEXT PRIMARY KEY REFERENCES ref.variant(variant_key),
          status            TEXT NOT NULL,
          failure_reason    TEXT,
          consequence       TEXT,
          impact            TEXT,
          sift_score        REAL,
          polyphen_score    REAL,
          protein_position  INTEGER,
          amino_acids       TEXT,
          conservation      REAL,
          gnomad_af         REAL,
          af_missing        BOOLEAN,
          in_domain         BOOLEAN,
          annotated_at      TIMESTAMPTZ,
          annotator_version TEXT
        )
    """)
    op.execute("""
        CREATE TABLE ref.protein_domain (
          uniprot_accession TEXT NOT NULL,
          feature_type      TEXT NOT NULL,
          start_pos         INTEGER NOT NULL,
          end_pos           INTEGER NOT NULL,
          description       TEXT
        )
    """)
    op.execute("CREATE INDEX ix_domain_acc ON ref.protein_domain(uniprot_accession)")
    op.execute("""
        CREATE TABLE ref.variant_oof_score (
          variant_key  TEXT PRIMARY KEY REFERENCES ref.variant(variant_key),
          model_id     UUID NOT NULL,
          p_raw        REAL NOT NULL,
          p_calibrated REAL NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE ref.hpo_embedding (
          model_id UUID NOT NULL,
          hpo_id   TEXT NOT NULL REFERENCES ref.hpo_term(hpo_id),
          vector   REAL[] NOT NULL,
          PRIMARY KEY (model_id, hpo_id)
        )
    """)
    op.execute("CREATE SCHEMA models")
    op.execute("""
        CREATE TABLE models.model_version (
          model_id              UUID PRIMARY KEY,
          component             TEXT NOT NULL,
          name                  TEXT NOT NULL,
          created_at            TIMESTAMPTZ NOT NULL DEFAULT now(),
          artifact_path         TEXT NOT NULL,
          artifact_sha256       TEXT NOT NULL,
          training_data_version JSONB,
          feature_list          JSONB,
          params                JSONB,
          metrics               JSONB
        )
    """)
    op.execute("CREATE SCHEMA exp")
    op.execute("""
        CREATE TABLE exp.run (
          run_id        UUID PRIMARY KEY,
          experiment_id TEXT NOT NULL,
          started_at    TIMESTAMPTZ NOT NULL DEFAULT now(),
          git_commit    TEXT,
          seed          INTEGER NOT NULL,
          config        JSONB NOT NULL,
          data_versions JSONB
        )
    """)
    op.execute("""
        CREATE TABLE exp.metric (
          metric_id BIGSERIAL PRIMARY KEY,
          run_id    UUID NOT NULL REFERENCES exp.run(run_id),
          name      TEXT NOT NULL,
          value     DOUBLE PRECISION NOT NULL,
          split     TEXT,
          tags      JSONB
        )
    """)
    op.execute("CREATE SCHEMA syn")
    op.execute("CREATE SCHEMA syn_truth")
    op.execute("""
        CREATE TABLE syn.cohort (
          cohort_id  UUID PRIMARY KEY,
          preset     TEXT NOT NULL,
          seed       INTEGER NOT NULL,
          config     JSONB NOT NULL,
          created_at TIMESTAMPTZ NOT NULL DEFAULT now()
        )
    """)
    op.execute("""
        CREATE TABLE syn.patient (
          case_id      TEXT PRIMARY KEY,
          cohort_id    UUID NOT NULL REFERENCES syn.cohort(cohort_id),
          genome_build TEXT NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE syn.patient_term (
          case_id TEXT NOT NULL REFERENCES syn.patient(case_id),
          hpo_id  TEXT NOT NULL,
          PRIMARY KEY (case_id, hpo_id)
        )
    """)
    op.execute("""
        CREATE TABLE syn.patient_variant (
          case_id     TEXT NOT NULL REFERENCES syn.patient(case_id),
          variant_key TEXT NOT NULL,
          PRIMARY KEY (case_id, variant_key)
        )
    """)
    op.execute("""
        CREATE TABLE syn_truth.ground_truth (
          case_id     TEXT PRIMARY KEY,
          orpha_code  TEXT NOT NULL,
          causal_gene TEXT NOT NULL
        )
    """)
    op.execute("""
        CREATE TABLE syn_truth.term_origin (
          case_id TEXT NOT NULL,
          hpo_id  TEXT NOT NULL,
          origin  TEXT NOT NULL CHECK (origin IN ('archetype','parent_substituted','distractor')),
          PRIMARY KEY (case_id, hpo_id)
        )
    """)
    op.execute("""
        CREATE TABLE syn_truth.variant_role (
          case_id     TEXT NOT NULL,
          variant_key TEXT NOT NULL,
          role        TEXT NOT NULL CHECK (role IN ('causal','background')),
          PRIMARY KEY (case_id, variant_key)
        )
    """)


def downgrade():
    op.execute("DROP TABLE syn_truth.variant_role")
    op.execute("DROP TABLE syn_truth.term_origin")
    op.execute("DROP TABLE syn_truth.ground_truth")
    op.execute("DROP TABLE syn.patient_variant")
    op.execute("DROP TABLE syn.patient_term")
    op.execute("DROP TABLE syn.patient")
    op.execute("DROP TABLE syn.cohort")
    op.execute("DROP SCHEMA syn_truth")
    op.execute("DROP SCHEMA syn")
    op.execute("DROP TABLE exp.metric")
    op.execute("DROP TABLE exp.run")
    op.execute("DROP SCHEMA exp")
    op.execute("DROP TABLE models.model_version")
    op.execute("DROP SCHEMA models")
    op.execute("DROP TABLE ref.hpo_embedding")
    op.execute("DROP TABLE ref.variant_oof_score")
    op.execute("DROP TABLE ref.protein_domain")
    op.execute("DROP TABLE ref.variant_annotation")
    op.execute("DROP TABLE ref.variant")
    op.execute("DROP TABLE ref.disease_term")
    op.execute("DROP TABLE ref.hpo_edge")
    op.execute("DROP TABLE ref.hpo_alt_id")
    op.execute("DROP TABLE ref.hpo_term")
    op.execute("DROP TABLE ref.disease_gene")
    op.execute("DROP TABLE ref.disease")
    op.execute("DROP TABLE ref.gene")
    op.execute("DROP TABLE ref.data_version")
    op.execute("DROP SCHEMA ref")
