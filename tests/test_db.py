import pytest

from four.core import db


def test_url_precedence(tmp_path, monkeypatch):
    path = tmp_path / ".env"
    path.with_name(".env.pipeline").write_text("MAIN_DATABASE_URL=postgresql+psycopg://four_pipeline@localhost/local\n")
    monkeypatch.setattr(db, "ENV_FILE", path)
    monkeypatch.delenv("MAIN_DATABASE_URL", raising=False)
    assert db.build_engine("main").url.database == "local"
    monkeypatch.setenv("MAIN_DATABASE_URL", "postgresql+psycopg://four_pipeline@localhost/exported")
    assert db.build_engine("main").url.database == "exported"


def test_missing_url(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "ENV_FILE", tmp_path / ".env")
    monkeypatch.delenv("NODE_A_DATABASE_URL", raising=False)
    with pytest.raises(ValueError, match="NODE_A_DATABASE_URL"):
        db.build_engine("node_a")


def test_unknown_database():
    with pytest.raises(ValueError):
        db.build_engine("other")


def test_main_rejects_admin(monkeypatch):
    monkeypatch.setenv("MAIN_DATABASE_URL", "postgresql+psycopg://postgres@localhost/four")
    with pytest.raises(ValueError, match="four_pipeline"):
        db.build_engine("main")


@pytest.mark.parametrize("line", ["", "MAIN_DATABASE_URL", "MAIN_DATABASE_URL="])
def test_required_url_rejects_missing_or_empty(tmp_path, line):
    path = tmp_path / ".env.pipeline"
    path.write_text(line)
    with pytest.raises(ValueError, match="Missing MAIN_DATABASE_URL"):
        db.required_url(path, "MAIN_DATABASE_URL")
