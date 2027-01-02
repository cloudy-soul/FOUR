# FOUR

The current prototype ranks diseases by Jaccard similarity over symptom IDs.
The CLI reads local files. The PostgreSQL services are separate.

## Local development

Install Make, uv and Docker with Compose, and start Docker Desktop.
On macOS, install the OpenMP runtime for XGBoost with
`brew install libomp` if missing. From the repository root run

```sh
make db-up migrate test
```

This creates a Python 3.11 virtual environment and installs the pinned
dependencies on first use. It generates private local credentials when
absent, starts three PostgreSQL services, waits for health checks, applies
Alembic migrations, provisions the initial logins and verifies all three
connections before running pytest. No reference downloads are needed.
Keep the generated .env files with their database volumes.

| Command | Purpose |
|---|---|
| `make db-up` | Start the three services and wait for readiness |
| `make migrate` | Start services if needed and apply pending migrations |
| `make db-down` | Stop services while preserving named volumes |
| `make test` | Run pytest without starting PostgreSQL |
| `make check` | Check imports and dependencies, then run pytest |
| `make db-check` | Verify each live database connection |
| `make roles-check` | Verify the A11 role matrix and access restrictions |
| `make demo` | Run the fixture ranking example |

The future targets `ingest`, `train-variant` and `gen-cohort` exit with a
message until their respective phases. For interactive work use
`source .venv/bin/activate` and `export PYTHONPATH=src:.`.

Keep direct dependencies in `requirements.in`. After changing them, resolve
in a clean Python 3.11 environment and review `python -m pip freeze` before
updating `requirements.txt`. Preserve the platform markers for XGBoost.

## Orphadata sample

With `data/raw/en_product4.xml` available, generate the ten-profile sample
and run the synthetic cases with and without their source disease.

```sh
.venv/bin/python -m src.four.ingest.import_orphadata
make catalogue
```

The importer replaces `data/processed/disease_catalogue.json`.
See [data versions](docs/DATA_VERSIONS.md) for the input checksum.

## Docker

The build checks dependencies and runs pytest. The catalogue command needs
the sample above mounted read-only. The fixture demo runs without local data.

```sh
docker build -t four:local .
docker run --rm four:local
docker run --rm four:local -m pytest -q -p no:cacheprovider
docker run --rm -v "$PWD/data:/app/data:ro" four:local scripts/try_catalogue.py
```

## Local PostgreSQL 16

Main, node A and node B use localhost ports 55432, 55433 and 55434.
For an isolated copy, set a distinct COMPOSE_PROJECT_NAME and export
MAIN_PORT, NODE_A_PORT and NODE_B_PORT before first setup. The generated
.env stores those ports. Use the same Compose project name for shutdown.

## Main database permissions

Alembic uses BOOTSTRAP_DATABASE_URL from .env for initial setup and assumes
the non-login four_admin role for migrations after 0002. Revision 0002 is
forward-only to prevent an accidental rollback from reopening access.
Grant access to new objects explicitly in the migration that creates them.

The provisioning script sets SCRAM passwords from .env.pipeline and
.env.evaluator, generating each file if absent. Keep these files private.
The host-side `make roles-check` needs all three files. It checks the A11
table matrix and uses live pipeline and evaluator connections.

For scoring, supply only the pipeline MAIN_DATABASE_URL or .env.pipeline.
The main engine rejects other usernames. Keep .env and .env.evaluator out
of scoring environments. Local processes under the same Mac account can read
all three files. Database roles do not isolate files on the host.

Family roles remain disabled pending the family schema and public view.
The two node databases still use their original local setup credentials.

## Settings and reproducibility

Run from the project root with `export PYTHONPATH=src:.` or use Make.
The settings module reads the three non-secret settings from the root
`.env` at import time. Exported variables take precedence. Restart Python
after changing settings. Docker accepts overrides via `docker run -e`.

| Setting | Default | Accepted values |
|---|---|---|
| GENOME_BUILD | GRCh38 | GRCh38 or GRCh37, selecting the matching Ensembl host |
| GLOBAL_SEED | 42 | Integer from 0 through 4294967295 |
| K_MIN_BUCKET | 5 | Integer of at least 2 |

Initialise random streams once at the start of an experiment.

```python
from config.settings import GLOBAL_SEED
from four.core.seeds import set_seed

rng = set_seed(GLOBAL_SEED)
```

Use the returned generator for new sampling code. Pass the seed explicitly
to libraries with independent random states.

## Evaluation history

With the processed catalogue available, run
`make eval CHANGE='describe the change'` to run pytest and append the
five-seed ranking benchmark to `eval-dec`. Add change-specific measurements
and an interpretation to the same entry. See AGENTS.md for the workflow.

## Experiment tracking

Apply revision 0002a with `.venv/bin/alembic upgrade head` on an existing
A14 installation. With a pipeline URL configured, `make eval CHANGE='...'`
writes one run and its aggregate metrics to the main database and saves a
chart under `reports/<run_id>/recall.svg`. The ID and path appear in
`eval-dec`. Use a non-sensitive change description. Each run records the
test exit code, including failed suites. Use `EVAL_OFFLINE=1 make eval
CHANGE='...'` for local checks without database or figure output.

In pgAdmin, open the Query Tool on four to inspect results.

```sql
SELECT r.started_at, r.run_id, r.experiment_id, r.seed,
       m.split, m.name, m.tags->>'statistic' AS statistic, m.value
FROM exp.run AS r JOIN exp.metric AS m USING (run_id)
ORDER BY r.started_at DESC, m.metric_id;
```

## v2 foundation checks

`make ci` runs Ruff, mypy, dependency checks and pytest. Use `make properties`
to see Hypothesis case counts. The GitHub Actions workflow runs the local
checks and then `make migrate roles-check` on pushes and pull requests using
disposable PostgreSQL services. Private credentials and project downloads
are unnecessary. To update the development lock run

```sh
uv pip compile --python .venv/bin/python -c requirements.txt requirements-dev.in -o requirements-dev.txt
```

PatientProfile accepts an optional list named `hpo_excluded_terms`. Only
include findings explicitly ruled out. Omit unknown findings from both
lists. At least one observed term or variant is still required.

For formal studies, follow the [experiment protocol](docs/experiments/README.md)
and use the [preregistration](docs/templates/preregistration.md),
[results](docs/templates/results.md), [dataset](docs/templates/dataset.md)
and [model](docs/templates/model.md) templates. The [prototype dataset
card](docs/dataset-orphadata-sample.md) describes the regression sample.

## Frozen reference files (B1)

The [release manifest](config/reference.json) pins the five inputs by
SHA-256. The raw files are excluded from Git and Docker. Use the approved
snapshot matching [the recorded hashes](docs/DATA_VERSIONS.md). Publisher
URLs may move to later releases. Never replace a pinned file with a different
release under the same name.

From the host, with the main database running and all five files read-only
under `data/raw/`, run `make data-check`. This checks the configured genome
build, file permissions, SHA-256 and all five registry fields. Use
`make data-register` on an empty migrated database to insert the manifest
metadata for this snapshot. Existing conflicting rows cause a rollback.
Neither command imports the file contents into the reference tables.
