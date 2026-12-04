"""Load explicit local configuration without evaluating shell code."""

import os
from pathlib import Path

config = Path(__file__).resolve().parents[1] / ".env"
if config.exists():
    for raw in config.read_text(encoding="utf-8-sig").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.strip() in {"DATABASE_URL", "DEMO_PASSWORD", "CORS_ORIGINS"}:
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))
