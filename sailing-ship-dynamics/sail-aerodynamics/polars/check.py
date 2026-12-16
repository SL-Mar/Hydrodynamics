"""Score one declared boat configuration against a preselected polar grid."""
import argparse
import json
import math
from pathlib import Path
import re

CONFIG = ("boat", "hull_sha256", "appendages_sha256", "stability_sha256",
          "rig_sha256", "sails_sha256", "trim_rule", "loading", "water_state",
          "displacement_kg", "crew_kg", "draft_m", "wind_height_m", "twa_basis",
          "speed_basis", "tack")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value, zero=False):
    return (type(value) in (float, int) and math.isfinite(value)
            and (value >= 0 if zero else value > 0))


def config(doc):
    c = doc["configuration"]
    require(isinstance(c, dict), "Missing configuration")
    for key in CONFIG:
        value = c[key]
        if key.endswith("_sha256"):
            valid = isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value)
        elif key.endswith(("_kg", "_m")):
            valid = number(value, zero=key == "crew_kg")
        else:
            valid = isinstance(value, str) and value.strip().lower() not in ("", "unknown", "n/a", "?")
        require(valid, f"Missing or invalid {key}")
    require(c["speed_basis"] == "STW", "Use speed through water")
    require(c["twa_basis"] in ("heading", "water_track"), "Unknown TWA convention")
    require(c["tack"] in ("port", "starboard", "symmetric"), "Unknown tack")
    return c


def index(rows, predicted):
    points = {}
    for row in rows:
        key = row["tws_kn"], row["twa_deg"]
        require(number(key[0]) and number(key[1], True) and key[1] <= 180, "Invalid wind bin")
        require(key not in points, f"Duplicate wind bin {key}")
        if predicted:
            require(row["stable"] is True, f"Unstable or unresolved prediction at {key}")
        speed = row["stw_kn"]
        require(number(speed, True), f"Invalid speed at {key}")
        points[key] = speed
    require(points, "Empty polar")
    return points


def score(reference, prediction):
    kind = reference["kind"]
    require(kind in ("measured", "vpp", "synthetic"), "Unknown reference type")
    for d, key in [(reference, "source"), (prediction, "model_revision")]:
        require(isinstance(d[key], str) and d[key].strip(), f"Missing {key}")
    a, b = config(reference), config(prediction)
    diff = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    require(a == b, f"Configuration mismatch {diff}")
    ref = index(reference["points"], False)
    sim = index(prediction["points"], True)
    require(ref.keys() == sim.keys(),
            f"Missing {sorted(ref.keys()-sim.keys())}, extra {sorted(sim.keys()-ref.keys())}")
    winds = {w for w, _ in ref}
    require(len(winds) >= 2, "Need multiple wind speeds")
    for w in winds:
        angles = [angle for wind, angle in ref if wind == w]
        require(min(angles) < 90 < max(angles), f"Missing upwind or downwind at {w} kn")
    rows = []
    for w, angle in sorted(ref):
        error = sim[w, angle] - ref[w, angle]
        rows.append(dict(tws_kn=w, twa_deg=angle, reference_kn=ref[w, angle],
                         prediction_kn=sim[w, angle], error_kn=error))
    errors = [p["error_kn"] for p in rows]
    n = len(rows)
    return dict(boat=a["boat"], reference_type=kind, source=reference["source"],
                model_revision=prediction["model_revision"], points=rows,
                bias_kn=math.fsum(errors)/n, rmse_kn=math.hypot(*errors)/math.sqrt(n),
                max_abs_error_kn=max(map(abs, errors)),
                physical_validation="Requires independent review" if kind == "measured"
                else "Ineligible")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("prediction", type=Path)
    args = parser.parse_args()
    try:
        docs = [json.loads(p.read_text(encoding="utf-8")) for p in (args.reference, args.prediction)]
        print(json.dumps(score(*docs), indent=2, allow_nan=False))
    except (ValueError, KeyError, TypeError, OSError, OverflowError) as error:
        parser.error(f"Unassessed. {error}")


if __name__ == "__main__":
    main()
