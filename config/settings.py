"""Shared paths and non-secret settings, resolved once per process."""
import os
from pathlib import Path
from typing import Literal

from dotenv import dotenv_values
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env"
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CATALOGUE_PATH = PROCESSED_DIR / "disease_catalogue.json"
REPORTS_DIR = PROJECT_ROOT / "reports"


class Settings(BaseModel, frozen=True):
    GENOME_BUILD: Literal["GRCh38", "GRCh37"] = "GRCh38"
    GLOBAL_SEED: int = Field(default=42, ge=0, le=2**32 - 1)
    K_MIN_BUCKET: int = Field(default=5, ge=2)

    @property
    def ENSEMBL_HOST(self) -> str:
        return "grch37.rest.ensembl.org" if self.GENOME_BUILD == "GRCh37" else "rest.ensembl.org"


def load_settings(path: Path = ENV_FILE) -> Settings:
    values = dotenv_values(path, interpolate=False)
    return Settings.model_validate({
        key: os.environ.get(key, values.get(key))
        for key in Settings.model_fields
        if key in os.environ or key in values
    })


_settings = load_settings()
GENOME_BUILD = _settings.GENOME_BUILD
GLOBAL_SEED = _settings.GLOBAL_SEED
K_MIN_BUCKET = _settings.K_MIN_BUCKET
ENSEMBL_HOST = _settings.ENSEMBL_HOST
