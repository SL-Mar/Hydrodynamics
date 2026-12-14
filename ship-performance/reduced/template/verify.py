"""Verify the synthetic operating points of reduced profile 0.1.0."""

import csv
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
INPUTS = "case stw_kn sog_kn distance_nm draught_m wind_mps wind_from_deg hs_m wave_from_deg swell_m swell_from_deg".split()
OUTPUTS = (
    "case calm_kw wind_kw waves_kw required_kw applied_kw hours fuel_t status".split()
)
CASES = (
    "calm current headwind tailwind light headsea split following ceiling floor".split()
)


def read_table(path, columns):
    rows = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != columns:
            raise ValueError(f"{path.name}: incorrect header")
        for row in reader:
            name = row.pop("case")
            if None in row or not all(row.values()) or name in rows:
                raise ValueError(f"{path.name}: malformed or duplicate row {name}")
            rows[name] = row
    if set(rows) != set(CASES):
        raise ValueError(f"{path.name}: unexpected case inventory")
    return rows


def example(row):
    """Fixed fictional coefficients. Replace this function for another implementation."""
    x = {name: float(value) for name, value in row.items()}
    if not all(map(math.isfinite, x.values())):
        raise ValueError("Nonfinite input")
    if min(x[k] for k in ("stw_kn", "sog_kn", "distance_nm", "draught_m")) <= 0:
        raise ValueError("Speed, distance and draught must be positive")
    if x["wind_mps"] < 0 or not 0 <= x["swell_m"] <= x["hs_m"]:
        raise ValueError("Invalid wind or wave inputs")
    if any(not 0 <= v < 360 for k, v in x.items() if k.endswith("_deg")):
        raise ValueError("Expected relative bearings in [0, 360)")

    speed = x["stw_kn"]
    draft = x["draught_m"]
    calm = 0.375 * speed**3 * draft
    v = 0.514444 * speed
    headwind = x["wind_mps"] * math.cos(math.radians(x["wind_from_deg"]))
    area = 400 if draft > 7.5 else 500
    wind = 0.5 * 1.225 * 0.8 * area * ((v + headwind) ** 2 - v**2) * v / 1000
    angle = math.radians(x["wave_from_deg"])
    swell_angle = math.radians(x["swell_from_deg"])
    sea2 = x["hs_m"] ** 2 - x["swell_m"] ** 2
    waves = speed * (
        sea2 * (5 * max(math.cos(angle), 0) + 2 * math.sin(angle) ** 2)
        + 5 * x["swell_m"] ** 2 * max(math.cos(swell_angle), 0)
    )
    required = calm + wind + waves
    applied = min(max(required, 200), 6000)
    status = "above" if required > 6000 else "below" if required < 200 else "within"
    hours = x["distance_nm"] / x["sog_kn"]
    fuel = applied * hours * 180 / 1e6
    return dict(
        calm_kw=calm,
        wind_kw=wind,
        waves_kw=waves,
        required_kw=required,
        applied_kw=applied,
        hours=hours,
        fuel_t=fuel,
        status=status,
    )


def main():
    if len(sys.argv) > 2:
        raise ValueError("Usage: python3 verify.py [candidate.csv]")
    inputs = read_table(HERE / "inputs.csv", INPUTS)
    expected = read_table(HERE / "expected.csv", OUTPUTS)
    actual = (
        read_table(Path(sys.argv[1]), OUTPUTS)
        if len(sys.argv) == 2
        else {key: example(row) for key, row in inputs.items()}
    )
    failures = 0
    for name in CASES:
        for key, target in expected[name].items():
            value = actual[name][key]
            if key == "status":
                ok = value == target
            else:
                number = float(value)
                ok = math.isfinite(number) and math.isclose(
                    number, float(target), rel_tol=0, abs_tol=1e-8
                )
            if not ok:
                failures += 1
                print(f"{name} {key}: got {value}, expected {target}", file=sys.stderr)
    if failures:
        raise SystemExit(f"{failures} failed comparisons")
    print(f"PASS: {len(CASES)} synthetic cases. Ship observations were not tested.")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, csv.Error, ArithmeticError) as error:
        sys.exit(str(error))
