from shutil import copyfile

from sqlalchemy.engine import make_url

from four.core.db import required_url
from scripts.init_env import ROOT, initialise


def test_private_local_setup(tmp_path, monkeypatch):
    for key in ("MAIN_PORT", "NODE_A_PORT", "NODE_B_PORT"):
        monkeypatch.delenv(key, raising=False)
    copyfile(ROOT / ".env.example", tmp_path / ".env.example")
    initialise(tmp_path)
    path = tmp_path / ".env"
    first = path.read_bytes()
    assert path.stat().st_mode & 0o077 == 0
    assert b"CHANGE_" not in first
    urls = [make_url(required_url(path, name + "_DATABASE_URL")) for name in ("BOOTSTRAP", "NODE_A", "NODE_B")]
    assert [url.port for url in urls] == [55432, 55433, 55434]
    assert len({url.password for url in urls}) == 3
    initialise(tmp_path)
    assert path.read_bytes() == first
