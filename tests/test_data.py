import hashlib

import pytest

from scripts.check_data import verify_file


def test_frozen_file(tmp_path):
    path = tmp_path / "snapshot"
    path.write_bytes(b"fixture")
    path.chmod(0o444)
    verify_file(path, hashlib.sha256(b"fixture").hexdigest())


@pytest.mark.parametrize("problem", ["missing", "writable", "changed", "symlink"])
def test_invalid_snapshot(tmp_path, problem):
    path = tmp_path / "snapshot"
    if problem != "missing":
        path.write_bytes(b"changed" if problem == "changed" else b"fixture")
        if problem != "writable":
            path.chmod(0o444)
        if problem == "symlink":
            link = tmp_path / "link"
            link.symlink_to(path)
            path = link
    with pytest.raises(ValueError):
        verify_file(path, hashlib.sha256(b"fixture").hexdigest())
