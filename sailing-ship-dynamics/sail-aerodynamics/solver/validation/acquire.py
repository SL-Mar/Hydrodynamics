"""Acquire pinned archives without installing anything on the system. Python 3.12."""

import hashlib
import json
import os
import subprocess
import tarfile
from pathlib import Path

src = Path(__file__).resolve().parent
cache = Path(os.environ.get("SAIL_CACHE", "downloads")).resolve()
cache.mkdir(exist_ok=True, parents=True)


def require(cond, text):
    if not cond:
        raise RuntimeError(text)


for r in json.loads((src / "sources.json").read_text()):
    archive = cache / r["archive"]
    if not archive.exists():
        tmp = archive.with_suffix(archive.suffix + ".part")
        subprocess.run(
            ["curl", "-fsSL", "--retry", "3", "--max-time", "300", r["url"], "-o", tmp],
            check=True,
        )
        tmp.replace(archive)
    with archive.open("rb") as f:
        require(
            hashlib.file_digest(f, "sha256").hexdigest() == r["sha256"], str(archive)
        )
    folder = Path(r["folder"])
    folder.parent.mkdir(exist_ok=True)
    with tarfile.open(archive) as t:
        parent = t.getmembers()[0].name.split("/")[0]
        require(parent not in ("", ".", "..") and not Path(parent).exists(), parent)
        require(all(item.name.split("/")[0] == parent for item in t), parent)
        t.extractall(filter="data")
        Path(parent).rename(folder)
    print("Verified", folder, flush=True)
