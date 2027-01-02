"""Persist aggregate experiment results and their figures together."""
import json
import re
import shutil
import subprocess
from pathlib import Path
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Engine, text

from config.settings import GLOBAL_SEED, PROJECT_ROOT, REPORTS_DIR


class Metric(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid", allow_inf_nan=False)
    name: str = Field(pattern=r"\S")
    value: float
    split: str | None = None
    tags: dict = Field(default_factory=dict)


def git_state():
    def git(*args):
        return subprocess.check_output(
            ["git", *args], cwd=PROJECT_ROOT, text=True, stderr=subprocess.DEVNULL,
            timeout=5,
        ).strip()

    try:
        return git("rev-parse", "HEAD"), bool(git("status", "--porcelain"))
    except (OSError, subprocess.SubprocessError):
        return None, None


class ExperimentTracker:
    def __init__(self, engine: Engine, reports_dir: Path = REPORTS_DIR):
        self.engine = engine
        self.reports_dir = reports_dir

    def record(self, experiment_id: str, metrics: list[Metric], *, config: dict,
               data_versions: dict, seed: int = GLOBAL_SEED,
               figures: dict[str, bytes] | None = None) -> UUID:
        """Save one completed run. Pass only aggregate, non-sensitive metadata."""
        if not experiment_id.strip() or not metrics:
            raise ValueError("An experiment ID and at least one metric are required")
        if type(seed) is not int or not 0 <= seed < 2**32:
            raise ValueError("Expected an unsigned 32-bit seed")
        figures = figures or {}
        for name in figures:
            if not re.fullmatch(r"[A-Za-z0-9_-]+\.(svg|png|pdf)", name):
                raise ValueError("Invalid figure filename")

        run_id = uuid4()
        directory = self.reports_dir / str(run_id)
        commit, dirty = git_state()
        metadata = dict(config, git_dirty=dirty, figures=list(figures))
        rows = [dict(run_id=run_id, name=m.name, value=m.value, split=m.split,
                     tags=json.dumps(m.tags, allow_nan=False)) for m in metrics]
        created = False
        try:
            with self.engine.begin() as conn:
                conn.execute(text("""
                    INSERT INTO exp.run (run_id, experiment_id, git_commit, seed, config, data_versions)
                    VALUES (:id, :experiment, :commit, :seed, CAST(:config AS jsonb), CAST(:versions AS jsonb))
                """), dict(id=run_id, experiment=experiment_id, commit=commit, seed=seed,
                           config=json.dumps(metadata, allow_nan=False),
                           versions=json.dumps(data_versions, allow_nan=False)))
                conn.execute(text("""
                    INSERT INTO exp.metric (run_id, name, value, split, tags)
                    VALUES (:run_id, :name, :value, :split, CAST(:tags AS jsonb))
                """), rows)
                if figures:
                    directory.mkdir(parents=True)
                    created = True
                    for name, content in figures.items():
                        (directory / name).write_bytes(content)
        except Exception:
            if created:
                shutil.rmtree(directory)
            raise
        return run_id
