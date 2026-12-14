"""Fetch only the xdyn, its non-system libraries and protocol schemas from the upstream Linux image."""

import hashlib
import json
import os
import pathlib
import shutil
import tarfile
import urllib.request as u

root = pathlib.Path("xdyn-runtime")
root.mkdir(exist_ok=True)
repo = "sirehna/xdyn"
pin = "sha256:06c913158f895f77f7d2c89d60e5f3912dda7e5859241293fb6a5d4830920e8d"
auth = json.load(
    u.urlopen(
        "https://auth.docker.io/token?service=registry.docker.io&scope=repository:"
        + repo
        + ":pull"
    )
)["token"]


def get(url):
    r = u.Request(
        "https://registry-1.docker.io/v2/" + repo + "/" + url,
        headers={
            "Accept": "application/vnd.docker.distribution.manifest.v2+json, application/vnd.oci.image.manifest.v1+json"
        },
    )
    r.add_unredirected_header("Authorization", "Bearer " + auth)
    return u.urlopen(r, timeout=100)


raw = get("manifests/" + pin).read()
if "sha256:" + hashlib.sha256(raw).hexdigest() != pin:
    raise ValueError("image digest")
for layer in reversed(json.loads(raw)["layers"]):
    digest = layer["digest"]
    f = pathlib.Path(os.environ.get("SAIL_CACHE", "downloads")) / (
        digest[7:] + ".layer"
    )
    if not f.exists():
        tmp = f.with_suffix(".partial")
        with get("blobs/" + digest) as s, tmp.open("wb") as o:
            shutil.copyfileobj(s, o)
        tmp.replace(f)
    if "sha256:" + hashlib.sha256(f.read_bytes()).hexdigest() != digest:
        raise ValueError("layer digest")
    with tarfile.open(f) as t:
        for item in t:
            name = pathlib.PurePosixPath(item.name).name
            if (
                name
                in [
                    "xdyn-for-cs",
                    "xdyn-for-me",
                    "model_exchange.proto",
                    "cosimulation.proto",
                    "libx-dyn.so",
                    "libicuuc.so.67.1",
                    "libicui18n.so.67.1",
                    "libicudata.so.67.1",
                ]
                and item.isfile()
                and not (root / name).exists()
            ):
                print(item.name, item.size, flush=True)
                (root / name).write_bytes(t.extractfile(item).read())
                (root / name).chmod(0o644 if name.endswith(".proto") else 0o755)
    if (
        len(list(root.glob("*.proto"))) == 2
        and len(list(root.glob("libicu*67.1"))) == 3
        and (root / "libx-dyn.so").exists()
        and len(list(root.glob("xdyn-*"))) == 2
    ):
        break
for f in root.glob("libicu*67.1"):
    link = f.with_suffix("")
    if not link.exists():
        link.symlink_to(f.name)
