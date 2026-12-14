"""Check the restricted synthetic exchange profile and its fixed operating points."""

import csv
import hashlib
import json
import math
from pathlib import Path

from jsonschema import Draft7Validator

HERE = Path(__file__).resolve().parent
CASES = HERE.parent / "reduced" / "template"


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate key {key}")
        result[key] = value
    return result


def finite(s):
    v = float(s)
    if not math.isfinite(v):
        raise ValueError(f"nonfinite number {s}")
    return v


def load(path):
    return loads(path.read_text(encoding="utf-8"))


def loads(text):
    return json.loads(text, object_pairs_hook=unique_pairs,
                      parse_float=finite, parse_constant=finite)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def parameters(model, variant):
    Draft7Validator(load(HERE / "fitted.schema.json")).validate(model)
    v = model["model_version"]
    require(model["parent_version"] == (None if v == 1 else v - 1), "lineage")
    specs = model["vessel_specs"]
    p = model["propulsion"]["params"]
    w, ld = p["wind"], p["loading"]
    require(specs["mcr_kw"] == p["mcr_kw"] >= 200, "MCR")
    for mode in ("laden", "ballast"):
        require(specs["draft_" + mode] == ld[f"draught_{mode}_m"], "draught")
        require(specs["frontal_area_" + mode] == w[f"area_{mode}_m2"], "area")
    threshold = w["draught_laden_threshold_m"]
    require(ld["draught_ballast_m"] < threshold < ld["draught_laden_m"]
            and threshold == ld["laden_threshold_m"], "loading threshold")
    curve = p["sfoc"]["load_gkwh"]
    require(all(a[0] < b[0] for a, b in zip(curve, curve[1:])), "load order")
    if variant == "reduced":
        require(len(curve) == 2 and curve[0][1] == curve[1][1], "flat SFOC")
    else:
        require(variant == "full" and len(curve) == 3, "full curve")
    return p


def sfoc(curve, x):
    if x <= curve[0][0]:
        return curve[0][1]
    for (a, y), (b, z) in zip(curve, curve[1:]):
        if x <= b:
            return y + (z - y) * (x - a) / (b - a)
    return curve[-1][1]


def calculate(row, p):
    x = {k: finite(v) for k, v in row.items() if k != "case"}
    v, t = x["stw_kn"], x["draught_m"]
    a, w = p["calm_water"], p["wind"]
    calm = a["a"] * v ** a["b"] * t ** a["c"]
    area = w["area_laden_m2"] if t > w["draught_laden_threshold_m"] else w["area_ballast_m2"]
    speed = v * 0.514444
    air = x["wind_mps"] * math.cos(math.radians(x["wind_from_deg"]))
    wind = w["rho_air"] * w["cd"] * area * air * (2 * speed + air) * speed / 2000
    hs, sw = x["hs_m"], x["swell_m"]
    beta, gamma = map(math.radians, (x["wave_from_deg"], x["swell_from_deg"]))
    c1, c2, c3 = p["waves"]["coef"]
    waves = v * ((hs**2 - sw**2) * (c1 * max(math.cos(beta), 0) + c2 * math.sin(beta)**2)
                 + c3 * sw**2 * max(math.cos(gamma), 0))
    total = calm + wind + waves
    rated = p["mcr_kw"]
    used = min(rated, max(200, total))
    hours = x["distance_nm"] / x["sog_kn"]
    fuel = used * hours * sfoc(p["sfoc"]["load_gkwh"], used / rated) / 1e6
    status = "below" if total < 200 else "above" if total > rated else "within"
    return dict(calm_kw=calm, wind_kw=wind, waves_kw=waves, required_kw=total,
                applied_kw=used, hours=hours, fuel_t=fuel, status=status)


def table(name):
    with (CASES / name).open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    data = {r["case"]: r for r in rows}
    require(len(data) == len(rows) == 10, "case inventory")
    return data


def main():
    Draft7Validator.check_schema(load(HERE / "fitted.schema.json"))
    inputs, expected = table("inputs.csv"), table("expected.csv")
    require(inputs.keys() == expected.keys(), "case mismatch")
    for name in ("reduced", "full"):
        path = HERE / (name + ".wmmodel")
        p = parameters(load(path), name)
        for key, row in inputs.items():
            got = calculate(row, p)
            for column, value in got.items():
                target = expected[key][column]
                if column == "status":
                    require(value == target, key + " status")
                    continue
                if column == "fuel_t" and name == "full":
                    # The reduced CSV has flat SFOC. Only this full-model
                    # fuel example has an independent hand-calculated answer.
                    if key != "calm":
                        continue
                    target = 1.110
                require(abs(value - finite(target)) <= 1e-8, key + " " + column)
        print("PASS", name, "SHA-256", hashlib.sha256(path.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
