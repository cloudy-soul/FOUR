"""Connection pools for FOUR's PostgreSQL databases."""
import os
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import Engine, create_engine, make_url

ENV_FILE = Path(__file__).resolve().parents[3] / ".env"
DATABASES = ("main", "node_a", "node_b")


def build_engine(name: str) -> Engine:
    """Build one reusable engine per database, preferring exported URLs."""
    if name not in DATABASES:
        raise ValueError(f"Expected one of {DATABASES}")
    key = f"{name.upper()}_DATABASE_URL"
    url = os.environ.get(key)
    if url is None:
        path = ENV_FILE.with_name(".env.pipeline") if name == "main" else ENV_FILE
        url = dotenv_values(path).get(key)
    if not url:
        raise ValueError(f"Missing {key} in environment or .env")
    if name == "main" and make_url(url).username != "four_pipeline":
        raise ValueError("MAIN_DATABASE_URL must use four_pipeline")
    return create_engine(
        url,
        pool_pre_ping=True,
        pool_size=3,
        max_overflow=2,
        pool_timeout=10,
        connect_args={"connect_timeout": 5},
    )


def required_url(path: Path, key: str) -> str:
    """Load a specific local login without falling back to another role."""
    value = dotenv_values(path).get(key)
    if not value:
        raise ValueError(f"Missing {key} in {path.name}")
    return value
