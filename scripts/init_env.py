"""Create private local settings once, preserving existing credentials."""
import os
import secrets
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def initialise(root: Path):
    target = root / ".env"
    if target.exists():
        return
    template = (root / ".env.example").read_text(encoding="utf-8")
    for name in ("MAIN", "NODE_A", "NODE_B"):
        port = os.getenv(f"{name}_PORT")
        if port:
            if not 1024 <= int(port) <= 65535:
                raise ValueError(f"Invalid {name}_PORT")
            template = "\n".join(
                f"{name}_PORT={int(port)}" if line.startswith(f"{name}_PORT=") else line
                for line in template.split("\n")
            )
        template = template.replace(f"CHANGE_{name}_PASSWORD", secrets.token_hex(32))
    with open(
        target, "x", encoding="utf-8", opener=lambda path, flags: os.open(path, flags, 0o600)
    ) as file:
        file.write(template)


if __name__ == "__main__":
    initialise(ROOT)
