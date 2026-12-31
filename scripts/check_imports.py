"""Smoke-test all direct dependencies from step A4."""
from importlib import import_module

for module in (
    "pandas numpy sklearn xgboost shap networkx community obonet requests tenacity "
    "pydantic sqlalchemy alembic psycopg fastapi uvicorn httpx pytest dotenv argon2 pyarrow"
).split():
    import_module(module)

print("All 21 A4 imports passed")
