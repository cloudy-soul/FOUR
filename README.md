# FOUR

The current prototype ranks diseases by Jaccard similarity over symptom IDs.
The CLI reads local files. The PostgreSQL services are separate.

## Local development

Run from the repository root with uv and Make. On macOS, install the OpenMP
runtime for XGBoost with `brew install libomp` if missing.

```sh
uv venv --seed --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
make check
make demo
```

`make check` verifies imports, dependency consistency and pytest.
Use `make test` for pytest alone. To work interactively, run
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

On a fresh checkout, copy .env.example to .env and replace each CHANGE_ value
with a distinct random hex password before first startup. Keep .env private.
Set file permissions with `chmod 600 .env`. From the host, run the following
once for a new local database. Existing A10 installations should rename
MAIN_DATABASE_URL in .env to BOOTSTRAP_DATABASE_URL before upgrading.

```sh
docker compose up -d --wait
.venv/bin/alembic upgrade head
.venv/bin/alembic current
.venv/bin/python scripts/provision_roles.py
make db-check
make roles-check
```

Main, node A and node B use localhost ports 55432, 55433 and 55434.
Run `docker compose down` to stop them while retaining their named volumes.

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
