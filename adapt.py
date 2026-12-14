"""Run a checked engineering case against installed native components."""

import argparse
import ctypes as ct
import hashlib
import json
import math
import os
from pathlib import Path
import sys

from jsonschema import ValidationError

import validate

ROOT = Path(__file__).resolve().parent
SAIL = ROOT / "sailing-ship-dynamics" / "sail-aerodynamics" / "solver"
VERSION = "0.1.0"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def sources(*paths):
    return sha(b"".join(hashlib.sha256(Path(p).read_bytes()).digest() for p in paths))


def read(path):
    raw = Path(path).read_bytes()
    data = validate.performance.loads(raw.decode("utf-8"))
    label = validate.validate_data(data, Path(path).suffix.lower())
    return data, dict(model=data.get("model", label.split()[0]),
                      version=data.get("revision", data.get("model_version")),
                      schema=data.get("exchange_version", data.get("schema_version")),
                      sha256=sha(raw))


def host(variable):
    value = os.getenv(variable)
    if not value or not Path(value).is_dir():
        raise ValueError(f"set {variable} to the trusted local application root")
    folder = Path(value).resolve()
    sys.path.insert(0, str(folder))
    sys.dont_write_bytecode = True
    return folder


def roll(model, p, c):
    folder = host("WINDMAR_ROOT")
    from src.optimization import roll_resonance as rr
    if not Path(rr.__file__).resolve().is_relative_to(folder):
        raise ValueError("unexpected roll library origin")
    identity = dict(name="WindMar roll", sha256=sources(rr.__file__))
    tn, damping = p["natural_period_s"], p["damping_ratio"]
    if model == "synchronous":
        tw = c["wave_period_s"]
        if tw < 0.5 or p["length_m"] < 1:
            raise ValueError("below native wave period or length limits")
        beta = c["from_bow_rad"]
        speed = c["stw_mps"]
        omega = math.tau / tw
        encounter = abs(omega + omega**2 / rr.GRAVITY * speed * math.cos(beta))
        if encounter < 1e-3:
            return dict(status="zero-encounter-limit", encounter_period_s=None,
                        encounter_rad_s=encounter, gain=None, amplitude_rad=None), identity
        amp, te, gain = rr.roll_amplitude_deg(
            c["hs_m"], tw, math.degrees(beta), tn, speed / rr.KNOTS_TO_MS,
            damping, cap_deg=math.inf, lpp_m=p["length_m"])
        return dict(status="screen", encounter_period_s=te, gain=gain,
                    encounter_rad_s=math.tau / te, amplitude_rad=math.radians(amp)), identity

    gm, delta = p["mean_gm_m"], p["gm_half_range_m"]
    if gm < 1e-6:
        raise ValueError("below native mean GM limit")
    ratio = tn / c["encounter_period_s"]
    gate = rr.parametric_growth_threshold(delta, gm, damping)
    result = dict(frequency_ratio=ratio, modulation=delta/gm,
                  exact_tuning_threshold=gate["threshold"], growth_per_s=None,
                  limiting_angle_rad=None, status="off-tuning")
    if math.isclose(ratio, 2., rel_tol=1e-9):
        result["growth_per_s"] = math.tau / tn * (delta / (4 * gm) - damping)
        arms = p["righting_arms"]
        if not gate["will_grow"]:
            result["status"] = "no-positive-growth"
        elif arms is None:
            result["status"] = "missing-righting-arms"
        else:
            curve = [(math.degrees(phi), high-low) for phi, low, high in arms]
            outcome = rr.parametric_roll_amplitude(gm, delta, damping, delta_gz_curve=curve)
            if outcome.status == "steady":
                result.update(status="steady", limiting_angle_rad=math.radians(outcome.phi_deg))
            else:
                result["status"] = "no-crossing-in-table"
    return result, identity


def fitted(data, case_id):
    folder = host("WINDMAR_ROOT")
    from src.optimization import ship_model as sm, fitted_model as fm
    if any(not Path(mod.__file__).resolve().is_relative_to(folder) for mod in (sm, fm)):
        raise ValueError("unexpected performance library origin")
    cases = validate.performance.table("inputs.csv")
    if case_id not in cases:
        raise ValueError("unknown performance case")
    row = {k: float(v) for k, v in cases[case_id].items() if k != "case"}
    model = sm.ShipModel.from_dict(data)
    native = model.build_vessel_model()
    weather = dict(heading_deg=0, wind_speed_ms=row["wind_mps"], wind_dir_deg=row["wind_from_deg"],
                   sig_wave_height_m=row["hs_m"], wave_dir_deg=row["wave_from_deg"],
                   swell_height_m=row["swell_m"], swell_dir_deg=row["swell_from_deg"])
    out = native.calculate_fuel_consumption(
        speed_kts=row["stw_kn"], is_laden=row["draught_m"] > native._d_thresh,
        weather=weather, distance_nm=row["distance_nm"], draught_m=row["draught_m"],
        sog_kts=row["sog_kn"])
    return dict(case=case_id, case_sha256=sha(json.dumps(row, sort_keys=True).encode()),
                required_kw=out["required_power_kw"], applied_kw=out["power_kw"],
                hours=out["time_hours"], fuel_t=out["fuel_mt"]), dict(
                    name="WindMar fitted", sha256=sources(sm.__file__, fm.__file__))


class Rig:
    """Bind the compiled library once, with geometry isolated on each call."""
    def __init__(self, p):
        names = ("main_span_m", "main_root_chord_m", "genoa_root_chord_m",
                 "forestay_run_m", "forestay_rise_m", "air_density_kg_m3")
        self.geometry = (ct.c_double * 6)(*(p[k] for k in names))
        # Resolve only the known local Cargo output, never a path from the model.
        meta = (SAIL / "Cargo.toml").read_text().split("[package]", 1)[1]
        name = meta.split('name = "', 1)[1].split('"', 1)[0].replace("-", "_")
        version = meta.split('version = "', 1)[1].split('"', 1)[0]
        target = Path(os.environ.get("CARGO_TARGET_DIR", SAIL / "target")).resolve()
        lib = target / "release" / ("lib" + name + ".so")
        if not lib.is_file():
            raise ValueError("build the release cdylib first, see ADAPTERS.md")
        self.identity = dict(name=name, version=version, interface="slmar_rig_v2",
                             sha256=sha(lib.read_bytes()))
        self.solve = ct.CDLL(str(lib)).slmar_rig_v2
        self.solve.argtypes = [ct.POINTER(ct.c_double), ct.c_size_t] * 3
        self.solve.restype = ct.c_int

    def __call__(self, *values):
        if len(values) != 9:
            raise ValueError("expected nine rig inputs")
        out = (ct.c_double * 116)()
        code = self.solve(self.geometry, 6, (ct.c_double * 9)(*values), 9, out, 116)
        if code:
            raise ValueError(f"rig calculation returned {code}")
        return list(out)


def sails(p, c):
    rig = Rig(p)
    order = ("main_fraction", "genoa_fraction", "boom_deg", "clew_deg", "forward_mps",
             "starboard_mps", "heel_rad", "roll_rad_s", "yaw_rad_s")
    out = rig(*(c[k] for k in order))
    return dict(force_n=[out[i]+out[56+i] for i in range(3)],
                yaw_nm=out[3]+out[59], heel_nm=out[4]+out[60], pitch_nm=out[115],
                abi_output=out), rig.identity


def configure_bridge(data, rig=None):
    """Return a configured native object and its provenance, without starting a drill."""
    folder = host("SLMAR_BRIDGE_ROOT")
    from tools import exchange, live_pin, revisions
    if not Path(exchange.__file__).resolve().is_relative_to(folder):
        raise ValueError("unexpected Bridge library origin")
    ident = dict(name="SLMar Bridge", bridge_adapter_sha256=sources(exchange.__file__),
                 component_manifest_sha256=sources(folder / "versions.json"))
    if data["model"] == "mmg":
        sim = exchange.mmg(data)
        ident.update(revisions.handling("navmar-4q-2"), pin_sha256=live_pin.verify())
        return sim, ident
    if data["model"] != "coupled":
        raise ValueError("expected mmg or coupled profile")
    fleet = folder / "tools/fleet"
    ident.update(name="Bridge SmallCraft",
                 sha256=sources(fleet/"smallcraft.py", fleet/"sailforces.py", exchange.pressure_library()))
    if rig:
        ident.update(rig=rig.identity)
    return exchange.coupled(data, rig), ident


def bridge(data, rig):
    dt = data["case"]["step_s"]
    if dt > 1:
        raise ValueError("exchange interval must be at most one second")
    obj, ident = configure_bridge(data, rig)
    if data["model"] == "mmg":
        sim = obj
        force = sim._forces(sim.u, sim.v, sim.r, sim.psi, sim.n_eff, sim.delta_eff,
                            sim.bt, sim.walk_eff)
        n = math.ceil(dt / 0.05)
        for _ in range(n):
            sim._step(dt / n, stochastic=False)
        return dict(time_s=sim.t, initial_force_xy_n=force[:2], initial_yaw_nm=force[2],
                    external_yaw_nm=sim.exchange_external[2], surge_mps=sim.u, sway_mps=sim.v,
                    yaw_rate_rad_s=sim.r, heading_rad=sim.psi, displacement_en_m=[sim.x, sim.y]), ident
    obj.step(dt)
    b = obj.boat
    b.exchange.drag(math.hypot(b.u, b.v))  # final state must also be in range
    return dict(time_s=obj.t, speed_mps=math.hypot(b.u, b.v), leeway_rad=math.atan2(b.v, b.u),
                heading_rad=b.heading, heel_rad=b.heel, yaw_rate_rad_s=b.r,
                sail_force_xy_n=b.sail_force, water_load_xy_n_yaw_nm=b.water_force,
                displacement_en_m=b.pos), ident


def run(path, case=None, rig_file=None):
    data, identity = read(path)
    name = identity["model"]
    if case is not None and name not in validate.VARIANTS:
        raise ValueError("--case applies to performance files only")
    rig = None
    if rig_file is not None:
        if name != "coupled":
            raise ValueError("--rig requires a coupled motion file")
        profile, profile_id = read(rig_file)
        if profile_id["model"] != "sail-aerodynamics":
            raise ValueError("expected a sail-aerodynamics rig")
        identity["rig"] = profile_id
        rig = Rig(profile["parameters"])
    status = "evaluated"
    if name in validate.VARIANTS:
        result, solver = fitted(data, case or "calm")
    elif name in ("synchronous", "parametric"):
        result, solver = roll(name, data["parameters"], data["case"])
    elif name == "sail-aerodynamics":
        result, solver = sails(data["parameters"], data["case"])
    elif name in ("mmg", "coupled"):
        result, solver = bridge(data, rig)
    else:
        c = data["case"]
        x, y = c["point_xy_m"]
        fx, fy = c["force_xy_n"]
        status, solver = "preflight-only", None
        result = dict(force_xy_n=[fx, fy], yaw_at_origin_nm=c["free_yaw_nm"] + x*fy - y*fx)
    return dict(status=status, model=identity, solver=solver,
                adapter=dict(version=VERSION, sha256=sources(__file__, validate.__file__,
                             validate.performance.__file__)), result=result)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("file", type=Path)
    cli.add_argument("--case", help="performance operating point, default calm")
    cli.add_argument("--rig", type=Path, help="override the coupled case's rig parameters")
    args = cli.parse_args()
    try:
        record = run(args.file, args.case, args.rig)
        print(json.dumps(record, indent=2, allow_nan=False))
        if record["status"] != "evaluated":
            sys.exit(2)
    except ValidationError as error:
        sys.exit(f"Invalid parameter at {error.json_path} ({error.validator})")
    except (ValueError, ArithmeticError, OSError, ImportError, AttributeError) as error:
        sys.exit(str(error))
