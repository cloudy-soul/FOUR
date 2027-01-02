import pytest
from pydantic import ValidationError

from config.settings import Settings, load_settings


@pytest.fixture
def env_file(tmp_path, monkeypatch):
    for key in Settings.model_fields:
        monkeypatch.delenv(key, raising=False)
    return tmp_path / ".env"


def test_build_switch(env_file, monkeypatch):
    assert load_settings(env_file) == Settings()
    env_file.write_text("GENOME_BUILD=GRCh38\n")
    assert load_settings(env_file).ENSEMBL_HOST == "rest.ensembl.org"
    env_file.write_text("GENOME_BUILD=GRCh37\nGLOBAL_SEED=0\nK_MIN_BUCKET=8\n")
    settings = load_settings(env_file)
    assert settings.ENSEMBL_HOST == "grch37.rest.ensembl.org"
    assert (settings.GLOBAL_SEED, settings.K_MIN_BUCKET) == (0, 8)
    monkeypatch.setenv("GENOME_BUILD", "GRCh38")
    assert load_settings(env_file).ENSEMBL_HOST == "rest.ensembl.org"


@pytest.mark.parametrize("line", [
    "GENOME_BUILD=unknown", "K_MIN_BUCKET=1", "GLOBAL_SEED=-1", "GLOBAL_SEED=4294967296",
])
def test_invalid_settings(env_file, line):
    env_file.write_text(line)
    with pytest.raises(ValidationError):
        load_settings(env_file)
