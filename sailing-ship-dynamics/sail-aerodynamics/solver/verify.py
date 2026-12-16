"""Offline release checks. Requires Rust, Cargo and Python 3.10+ standard library."""

import csv
import ctypes as ct
import hashlib
import math
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parent
os.chdir(root)


def require(cond, why):
    if not cond:
        raise RuntimeError(why)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(*cmd):
    print("+", *cmd, flush=True)
    subprocess.run(cmd, check=True)


def solver(path, cols=6, rows=8):
    fun = ct.CDLL(str(path)).slmar_v1
    fun.argtypes = [ct.POINTER(ct.c_double), ct.c_size_t] * 2
    fun.restype = ct.c_int
    n = 2 * (8 + cols * rows) + 4

    def call(x):
        require(len(x) == 9, "input count")
        v = (ct.c_double * n)()
        rc = fun((ct.c_double * 9)(*x), 9, v, n)
        require(
            rc == 0 and all(map(math.isfinite, v)),
            f"solver returned {rc} or nonfinite values",
        )
        return list(v)

    empty = (ct.c_double * n)()
    require(fun(None, 9, empty, n) == -1, "ABI null check")
    a = (ct.c_double * 9)()
    require(fun(a, 9, empty, n - 1) == -1, "ABI output length")
    require(fun(a, 8, empty, n) == -1, "ABI input length")
    a[6] = math.nan
    require(fun(a, 9, empty, n) == -2, "ABI invalid angle")
    return call


def replay(fn):
    for case, n, d in [('reference', 72, '0e90840ff446cdfba700fae17e8d7a240c7e04157f5f63473d95e991f5b060bb'), ('motion', 72, 'bdc0f4bde52042720e6e284c9afe4233637d86325439c383dd155fb1aa96b656')]:
        path = root / "tests" / (case + ".csv")
        require(digest(path) == d, case + " fixture hash, check LF line endings")
        with path.open(newline="") as f:
            reader = csv.reader(f)
            require(
                next(reader)
                == [f"in{i}" for i in range(9)] + [f"out{i}" for i in range(116)],
                case + " columns",
            )
            count = 0
            worst = 0
            for count, row in enumerate(reader, 1):
                x = list(map(float, row))
                require(
                    len(x) == 125 and all(map(math.isfinite, x)),
                    f"{case} row {count} invalid",
                )
                for i, (got, ref) in enumerate(zip(fn(x[:9]), x[9:])):
                    error = abs(got - ref)
                    if error > 1e-8 + 1e-10 * abs(ref):
                        raise RuntimeError(
                            f"{case} sample {count}, out{i}, expected {ref}, got {got}"
                        )
                    worst = max(worst, error)
        require(count == n, case + " row count")
        print(case, count, "rows x 116, max absolute difference", worst, flush=True)


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return tuple(a[i - 2] * b[i - 1] - a[i - 1] * b[i - 2] for i in range(3))


def integral(fn):
    # Reconstruct the physical corners without the solver's area/normal or moment routines.
    for main, jib, boom, clew, heel in [
        (1, 1, -12, -12, -0.31),
        (0.5, 0.75, 16, 22, 0.15),
        (0.6, 1, -39, -12, 0),
    ]:
        out = fn([main, jib, boom, clew, -7, math.copysign(4, boom), heel, 0.015, 0.03])
        pitch = 0
        for j, (scale, angle) in enumerate(((main, boom), (jib, clew))):
            a = math.radians(angle)
            sign = math.copysign(1, a)

            def corner(h, t):
                chord = (4.00 if j else 3.5) * (1 - h) * (1 + (0 if j else 0.4) * h)
                x = (
                    sign
                    * (0.08 if j else 0.06)
                    * math.sin(math.pi * t)
                    * (1.12 - 0.25 * t)
                    * chord
                )
                tilt = math.atan2(3.0, 10.0) if j else 0
                y = -t * chord * math.cos(tilt)
                z = (
                    10.44030650891055 * h + t * chord * math.sin(tilt) + 0.15 * t * (1 - h)
                    if j
                    else scale * (10.00 * h + 0.05 * t * (1 - h))
                )
                if j:
                    x *= scale
                    y *= scale
                x, y = (
                    x * math.cos(a) - y * math.sin(a),
                    y * math.cos(a) + x * math.sin(a),
                )
                if j:
                    y, z = (
                        y * math.cos(tilt) - z * math.sin(tilt),
                        z * math.cos(tilt) + y * math.sin(tilt),
                    )
                z += 1.0 if j else 2.0
                y += 3.5 if j else 0.50
                return (
                    y,
                    x * math.cos(heel) + z * math.sin(heel),
                    z * math.cos(heel) - x * math.sin(heel),
                )

            f = [0.0] * 3
            m = [0.0] * 3
            for i, pa in enumerate(out[j * 56 + 8 : (j + 1) * 56]):
                r, c = divmod(i, 6)
                A, B, C, D = [
                    corner((r + u) * 0.999 / 8, (c + v) / 6)
                    for u, v in [(0, 0), (1, 0), (1, 1), (0, 1)]
                ]
                df = [
                    -pa * sign * (left + right) / 2
                    for left, right in zip(
                        cross(sub(B, A), sub(C, A)), cross(sub(C, A), sub(D, A))
                    )
                ]
                du = cross([sum(t) / 4 for t in zip(A, B, C, D)], df)
                for k in range(3):
                    f[k] += df[k]
                    m[k] += du[k]
            pitch += m[1]
            require(
                math.dist([*f, m[2], -m[0]], out[j * 56 : j * 56 + 5]) < 1e-8,
                "panel integral",
            )
        require(abs(pitch - out[115]) < 1e-8, "pitch integral")
        force = [out[i] + out[i + 56] for i in range(3)]
        moment = [-out[4] - out[60], pitch, out[3] + out[59]]
        require(
            math.hypot(*cross(sub(moment, cross(out[112:115], force)), force)) < 1e-6,
            "force axis",
        )
    print("Independent surface integration passed for three rig states")


def mesh(folder, base, src):
    methods = [(56, base)]
    for cols, rows in [(9, 12), (12, 16)]:
        path = folder / f"mesh{cols}.rs"
        path.write_text(
            src.replace("const C: usize = 6;", f"const C: usize = {cols};").replace(
                "const H: usize = 8;", f"const H: usize = {rows};"
            )
        )
        so = path.with_suffix(".so")
        run(
            "rustc",
            "--edition",
            "2021",
            "-O",
            "--crate-type",
            "cdylib",
            str(path),
            "-o",
            str(so),
        )
        methods.append((cols * rows + 8, solver(so, cols, rows)))
    for a, m, j, h, expected in [
        (31, 12, 12, 0, 6.9944),
        (31, 12, 12, -25, 6.7491),
        (38, 39, 12, -14, 4.8422),
        (37, 11, 31, -20, 3.1975),
        (45, 27, 24, -15, 6.5987),
        (25, 10, 12, 0, 5.6175),
    ]:
        v = math.radians(a)
        pairs = []
        for stride, method in methods:
            y = method(
                [
                    1,
                    1,
                    -m,
                    -j,
                    -8 * math.cos(v),
                    -8 * math.sin(v),
                    math.radians(h),
                    0,
                    0,
                ]
            )
            pairs.append([y[i] + y[i + stride] for i in (0, 1)])
        pct = 100 * math.dist(pairs[0], pairs[2]) / math.hypot(*pairs[2])
        print(
            "Mesh",
            a,
            m,
            j,
            h,
            "horizontal forces N",
            [[round(x, 3) for x in p] for p in pairs],
            "change %",
            round(pct, 4),
        )
        require(
            abs(pct - expected) <= 0.01, "mesh regression drift in percentage points"
        )


def external_grid(exe):
    """Stream two synthetic surfaces, without retaining any geometry files."""
    state = [1., 1., 10., -12., -7., -2., 0., 0., 0.]
    values = state.copy()
    for sail in range(2):
        for row in range(17):
            h = 0.999 * row / 16
            for col in range(25):
                t = col / 24
                x = t * (2 - h)
                y = x * (0.2 - 0.8*h - 0.4*sail) - 0.25*t*(1-t)
                values.extend((x - 3*sail, y, 5*h))
    data = struct.pack("<2559d", *values)
    results = []
    for mode in range(4):
        raw = subprocess.check_output([exe, str(mode)], input=data)
        out = struct.unpack("<116d", raw)
        require(all(map(math.isfinite, out)), "nonfinite grid output")
        results.append(raw)
    require(len(set(results)) == 4, "grid modes indistinguishable")
    for mode, payload in [("4", data), ("0", data[:-1]), ("2", data + b"x")]:
        result = subprocess.run([exe, mode], input=payload, capture_output=True)
        require(result.returncode != 0 and not result.stdout, "accepted malformed grid")
    print("External grid passed four modes and three invalid requests")


def main():
    if not sys.platform.startswith("linux"):
        raise SystemExit(
            "The complete ABI gate is packaged for Linux. Use cargo test for portable Rust checks."
        )
    src = Path("src/pressure.rs")
    require(
        digest(src)
        == "5cd47c5fd11affe7739ac3430f8dd201fdb4c1a233f81c1a1b33075c44daf516",
        "unexpected 0.3.0-demo.2 kernel SHA-256",
    )
    for path, expected in [
        ("src/lib.rs", "3e0a3b07fa3977c634ede74e84f85ea0df201d4306c1edf1011aca4970902411"),
        ("examples/grid.rs", "303cef9833ad9ca26337bad321e2d14f1926948ca7cbabc34854b85dad916d6e"),
    ]:
        require(digest(path) == expected, f"unexpected source hash for {path}")
    with tempfile.TemporaryDirectory(prefix="sail-verify-") as name:
        tmp = Path(name)
        os.environ["CARGO_TARGET_DIR"] = str(tmp / "target")
        run("rustc", "--version")
        for action, args in [
            ("test", []),
            ("build", []),
            ("doc", ["--no-deps"]),
            ("build", ["--example", "grid"]),
            ("run", ["--example", "loads"]),
        ]:
            run("cargo", action, "--locked", "--offline", "--release", *args)
        lib = tmp / "target/release/libslmar_sail.so"
        run(
            "cc",
            "-std=c11",
            "-Wall",
            "-Werror",
            "-Iinclude",
            "examples/load.c",
            str(lib),
            "-lm",
            "-o",
            str(tmp / "load"),
        )
        run(str(tmp / "load"))
        external_grid(tmp / "target/release/examples/grid")
        fn = solver(lib)
        replay(fn)
        integral(fn)
        mesh(tmp, fn, src.read_text())
        wing = tmp / "wing.rs"
        wing.write_text(src.read_text() + "\n" + Path("validation/wing.rs").read_text())
        run("rustc", "--edition", "2021", "-O", str(wing), "-o", str(tmp / "wing"))
        run(str(tmp / "wing"))
    print("PASS  numerical regression and reference fixture checks only")


if __name__ == "__main__":
    main()
