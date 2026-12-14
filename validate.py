"""Validate a locally supplied engineering contribution without contacting a server."""

import argparse
import hashlib
import math
from pathlib import Path
import sys

try:
    from jsonschema import Draft7Validator, ValidationError
except ImportError:
    sys.exit('Install the dependency with python3 -m pip install "jsonschema>=4"')

ROOT = Path(__file__).resolve().parent
FORMAT = ROOT / "ship-performance" / "format"
sys.path.insert(0, str(FORMAT))
import check as performance  # shared strict JSON parser and fitted-profile checks

PROFILES = {
    "synchronous": "rolling-model",
    "parametric": "rolling-model",
    "mmg": "ship-dynamics",
    "integrated": "ship-dynamics",
    "sail-aerodynamics": "sailing-ship-dynamics",
    "coupled": "sailing-ship-dynamics",
}
VARIANTS = ("reduced", "full")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def ordered(rows, label):
    require(all(a[0] < b[0] for a, b in zip(rows, rows[1:])),
            label + " must start at zero and use increasing abscissae")
    require(rows[0][0] == 0, label + " must start at zero")


def inertia(matrix):
    # Cholesky test, preserving the original mixed SI units.
    lower = [[0.0] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(i + 1):
            require(matrix[i][j] == matrix[j][i], "mass_matrix must be symmetric")
            value = matrix[i][j] - sum(lower[i][k] * lower[j][k] for k in range(j))
            require(math.isfinite(value), "mass_matrix is outside numeric range")
            if i == j:
                require(value > 0, "mass_matrix must be positive definite")
                lower[i][j] = math.sqrt(value)
            else:
                lower[i][j] = value / lower[j][j]


def validate(path, variant=None):
    return validate_data(performance.load(path), path.suffix.lower(), variant)


def validate_data(data, suffix, variant=None):
    require(isinstance(data, dict), "expected a JSON object")
    if "propulsion" in data or suffix == ".wmmodel":
        if variant is None:
            curve = data.get("propulsion", {})
            require(isinstance(curve, dict), "invalid propulsion block")
            # Identify the exchange profile only. This cannot establish fit history.
            Draft7Validator(performance.load(FORMAT / "fitted.schema.json")).validate(data)
            n = len(curve["params"]["sfoc"]["load_gkwh"])
            variant = "reduced" if n == 2 else "full"
        performance.parameters(data, variant)
        return variant + " fitted profile"
    require(variant is None, "--variant applies only to fitted performance models")
    model = data.get("model")
    require(isinstance(model, str) and model in PROFILES, "unknown or missing model")
    schema = performance.load(ROOT / PROFILES[model] / model / "schema.json")
    Draft7Validator(schema).validate(data)
    p = data["parameters"]
    if model == "parametric":
        require(p["gm_half_range_m"] < p["mean_gm_m"], "GM half-range must be below mean GM")
        arms = p["righting_arms"]
        if arms is not None:
            ordered(arms, "righting_arms")
            require(all(lo <= hi for _, lo, hi in arms), "GZ minimum exceeds maximum")
    elif model == "integrated":
        inertia(p["mass_matrix"])
    elif model == "coupled":
        rows = p["resistance"]
        ordered(rows, "resistance")
        require(rows[0][1] == 0, "resistance must start at [0, 0]")
        case = data["case"]
        speed = math.hypot(case["surge_mps"], case["sway_mps"])
        require(speed <= rows[-1][0], "case speed exceeds resistance table")
    return model + " draft exchange profile"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path, nargs="?")
    parser.add_argument("--variant", choices=VARIANTS, help="require a specific performance profile")
    parser.add_argument("--examples", action="store_true", help="check the eight supplied examples")
    args = parser.parse_args()
    if args.examples:
        if args.file or args.variant:
            parser.error("--examples takes no file or variant")
        cases = [(FORMAT / (v + ".wmmodel"), v) for v in VARIANTS]
        cases += [(ROOT / family / key / "example.json", None)
                  for key, family in PROFILES.items()]
    elif args.file:
        cases = [(args.file, args.variant)]
    else:
        parser.error("provide a JSON or .wmmodel path, or use --examples")
    for path, variant in cases:
        try:
            label = validate(path, variant)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
        except ValidationError as error:
            location = ".".join(map(str, error.absolute_path)) or "root"
            reason = error.message if error.validator in ("required", "additionalProperties") else error.validator
            sys.exit(f"FAIL {location} ({reason}). Check the model specification.")
        except (ValueError, OSError, ArithmeticError, RecursionError) as error:
            sys.exit(f"FAIL {error}")
        print(f"PASS {label} | SHA-256 {digest}")
    print("Format and consistency only. Check data rights and physical validity separately.")


if __name__ == "__main__":
    main()
