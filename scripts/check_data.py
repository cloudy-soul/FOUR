"""Check the frozen B1 snapshot against disk and the PostgreSQL registry."""
import argparse
import hashlib
import json
from datetime import date
from pathlib import Path

from sqlalchemy import text

from config.settings import GENOME_BUILD, PROJECT_ROOT, RAW_DIR
from four.core.db import build_engine

MANIFEST = PROJECT_ROOT / "config" / "reference.json"


def verify_file(path: Path, expected: str) -> None:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Expected a regular file at {path}")
    if path.stat().st_mode & 0o222:
        raise ValueError(f"{path.name} is writable")
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if digest != expected:
        raise ValueError(f"SHA-256 mismatch for {path.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--register", action="store_true", help="Insert missing rows without replacing history")
    args = parser.parse_args()
    snapshot = json.loads(MANIFEST.read_text())
    if snapshot["genome_build"] != GENOME_BUILD:
        raise ValueError("Reference snapshot and configured genome build differ")
    files = snapshot["files"]
    expected = {"clinvar.vcf.gz", "clinvar.vcf.gz.tbi", "hp.obo", "en_product4.xml", "en_product6.xml"}
    if set(files) != expected:
        raise ValueError("Incomplete or unexpected B1 file list")
    for name, metadata in files.items():
        verify_file(RAW_DIR / name, metadata["sha256"])

    engine = build_engine("main")
    try:
        with engine.begin() as conn:
            for name, metadata in files.items():
                params = dict(metadata, name=name, downloaded_on=date.fromisoformat(snapshot["downloaded_on"]))
                if args.register:
                    conn.execute(text("""
                        INSERT INTO ref.data_version (name, version, sha256, downloaded_on, source_url)
                        VALUES (:name, :version, :sha256, :downloaded_on, :source_url)
                        ON CONFLICT (name) DO NOTHING
                    """), params)
                row = conn.execute(text("""
                    SELECT name, version, sha256, downloaded_on, source_url
                    FROM ref.data_version WHERE name = :name
                """), params).mappings().one_or_none()
                if row != params:
                    raise ValueError(f"Missing or conflicting registry entry for {name}")
    finally:
        engine.dispose()
    print(f"Verified {len(files)} read-only files against the manifest and ref.data_version")


if __name__ == "__main__":
    main()
