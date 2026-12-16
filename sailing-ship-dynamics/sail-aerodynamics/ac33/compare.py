"""Reproduce the original and revised 8 x 6 G3M2 comparison from the external IGES."""

import argparse
import hashlib
from pathlib import Path
import subprocess

import numpy as np
from scipy.interpolate import BSpline, RegularGridInterpolator

ROOT = Path(__file__).resolve().parent
DIGEST = "f1d44f8d2e587fda97dedae2d26a0bb88f437432a203d2af488d9696510b4246"
Q = 32.5


def read_iges(path):
    """Read only the two known polynomial type-128 surfaces in the pinned drawing."""
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError(
            "Unexpected IGES file. Check the original sheet trim download."
        )
    records = {15: "", 95: ""}
    for row in raw.decode("ascii").splitlines():
        if row[72] == "P" and int(row[64:72]) in records:
            records[int(row[64:72])] += row[:64].strip()
    for eid, data in records.items():
        a = np.fromstring(data.rstrip(";").replace("D", "E"), sep=",")
        n, m, p, q = map(int, a[1:5])
        n += 1
        m += 1
        sx, sy, weights, ctrl, _ = np.split(
            a[10:], np.cumsum([n + p + 1, m + q + 1, n * m, 3 * n * m])
        )
        if a[0] != 128 or not np.all(weights == 1):
            raise ValueError("Unsupported surface")
        span = BSpline(sx, np.eye(n), p)
        chord = BSpline(sy, np.eye(m), q)
        net = ctrl.reshape(m, n, 3)[:, :, [0, 2, 1]] * 0.001
        yield mesh(span, chord, net, eid == 95)


def mesh(span, chord, net, genoa):
    """Sample by projected chord fraction at constant section height."""

    def xyz(u, v):
        return np.einsum(
            "...i,...j,ijx->...x",
            chord((1 - v) * chord.t[-1]),
            span(u * span.t[-1]),
            net,
        )

    h, t = np.broadcast_arrays(
        np.linspace(0, 0.999, 17)[:, None], np.linspace(0, 1, 25)[None, :]
    )
    height = xyz(h, np.zeros_like(h))[..., 2]
    # The untrimmed genoa patch extends below the foot.
    if genoa:
        height[0] = 0

    def fixed(v):
        u = h.copy()
        for _ in range(6):
            shift = (height - xyz(u, v)[..., 2]) / (1.87 if genoa else 2.16)
            u = np.where((h < 0.99899) & ((h > 0) | genoa), np.clip(u + shift, 0, 1), h)
        return xyz(u, v)

    luff = fixed(np.zeros_like(t))
    d = (fixed(np.ones_like(t)) - luff)[..., :2]
    lo = np.zeros_like(t)
    hi = np.ones_like(t)
    for _ in range(23):
        mid = (lo + hi) * 0.5
        f = ((fixed(mid) - luff)[..., :2] * d).sum(-1) / (d * d).sum(-1)
        lo, hi = np.where(f < t, mid, lo), np.where(f < t, hi, mid)
    return fixed(np.where((t == 0) | (t == 1), t, mid))


def readings():
    rows = []
    for line in (ROOT / "readings.txt").read_text().splitlines():
        section, height, *points = line.split()
        unit = 55.5 if section.endswith("4") else 69.5
        for pair in points:
            x, y = map(int, pair.split(","))
            rows.append((int(section[0] == "G"), float(height), x / 346, y / unit))
    if len(rows) != 82:
        raise ValueError("Expected 82 matched taps")
    return np.array(rows).T


def pressure(exe, grid, scale, mode):
    d = grid[:, 0, -1] - grid[:, 0, 0]
    feet = np.degrees(np.arctan2(d[:, 1], d[:, 0]))
    wind = -np.sqrt(2 * Q / 1.225)
    angle = np.radians(19)
    args = [1, 1, *feet, wind * np.cos(angle), wind * np.sin(angle), 0, 0, 0]
    packet = (
        np.array(args, dtype="<f8").tobytes() + (grid * scale).astype("<f8").tobytes()
    )
    out = subprocess.check_output([str(exe.resolve()), str(mode)], input=packet)
    v = np.frombuffer(out, dtype="<f8")
    if len(v) != 116 or not np.isfinite(v).all():
        raise ValueError("Invalid grid output")
    field = v[:112].reshape(2, 56)[:, 8:].reshape(2, 8, 6) / Q
    return field, v[0] + v[56]


def compare(exe, grid, scale, mode):
    field, drive = pressure(exe, grid, scale, mode)
    sail, h, x, obs = readings()
    # Read the kernel's signed output directly, as in the original comparison.
    yaxis = 0.999 * (np.arange(8) + 0.5) / 8
    xaxis = (np.arange(6) + 0.5) / 6
    val = RegularGridInterpolator(([0, 1], yaxis, xaxis), field)(
        np.column_stack(
            (sail, h.clip(yaxis[0], yaxis[-1]), x.clip(xaxis[0], xaxis[-1]))
        )
    )
    err = val - obs
    rms = np.sqrt(np.mean(err * err))
    wrong = int((val * obs < 0).sum())
    print(
        f"{scale:2}x  {mode}     {rms:.6f}    {err.mean():+.6f}   {wrong:2}       {drive:9.3f}"
    )
    return rms, wrong


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("iges", type=Path)
    parser.add_argument(
        "--grid", type=Path, default=ROOT.parent / "solver/target/release/examples/grid"
    )
    args = parser.parse_args()
    grid = np.stack(list(read_iges(args.iges)))
    print("CAD  Mode  RMSE        Bias       Signs    Drive (N)")
    for scale, reference in [
        (1, [(1.06281, 9), (1.04415, 7), (0.73081, 3), (0.73309, 3)]),
        (15, [(1.09467, 9), (1.01399, 7), (0.62547, 0), (0.62165, 0)]),
    ]:
        for mode, (target, signs) in enumerate(reference):
            rms, wrong = compare(args.grid, grid, scale, mode)
            if abs(rms - target) > 1e-5 or wrong != signs:
                raise SystemExit(
                    "Regression mismatch. Inspect the grid, operating point and solver."
                )
    print("Reproduced both scales on the 8 x 6 grid. Physical validation remains open.")


if __name__ == "__main__":
    main()
