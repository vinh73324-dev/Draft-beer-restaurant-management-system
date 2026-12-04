"""Local operator command; deliberately not exposed as a WAITER endpoint."""

import sys, argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.infrastructure.db import transaction
from app.infrastructure.repositories import get
from app.domain.models import MenuItem

p = argparse.ArgumentParser()
p.add_argument("item_id", type=int)
p.add_argument("available", choices=["yes", "no"])
a = p.parse_args()
with transaction() as db:
    m = get(db, MenuItem, a.item_id)
    m.available = a.available == "yes"
    print(m.name, ":", m.available)
