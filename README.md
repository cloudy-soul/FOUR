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
`source .venv/bin/activate` and `export PYTHONPATH=src`.

Keep direct dependencies in `requirements.in`. After changing them, resolve
in a clean Python 3.11 environment and review `python -m pip freeze` before
updating `requirements.txt`. Preserve the platform markers for XGBoost.

## Orphadata sample

With `data/raw/en_product4.xml` available, generate the ten-profile sample
and run the synthetic cases with and without their source disease.

```sh
.venv/bin/python src/four/ingest/import_orphadata.py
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
The URLs use local bootstrap credentials for setup only.

```sh
docker compose up -d --wait
docker compose ps
docker compose down
```

Main, node A and node B listen on localhost ports 55432, 55433 and 55434.
Each named volume retains its database and initial password across restarts.
