"""Exercise model adapters against installed components, with synthetic inputs."""

import json
import math
import os
from pathlib import Path
import tempfile
import unittest

import adapt
import validate


def sample(key):
    return adapt.ROOT / validate.PROFILES[key] / key / "example.json"


class AdapterTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)

    def case(self, name, params=None, case=None):
        data = json.loads(sample(name).read_text())
        data["parameters"].update(params or {})
        data["case"].update(case or {})
        path = self.folder / (name + ".json")
        path.write_text(json.dumps(data))
        return path

    def test_preflight_has_no_solver(self):
        row = adapt.run(sample("integrated"))
        self.assertEqual(row["status"], "preflight-only")
        self.assertIsNone(row["solver"])
        self.assertEqual(row["result"]["yaw_at_origin_nm"], 1000)
        self.assertEqual(len(row["model"]["sha256"]), 64)

    def test_incompatible_case(self):
        with self.assertRaises(ValueError):
            adapt.run(sample("mmg"), case="calm")
        with self.assertRaises(ValueError):
            adapt.run(sample("coupled"), rig_file=sample("mmg"))

    @unittest.skipUnless(os.getenv("WINDMAR_ROOT"), "requires installed WindMar")
    def test_fitted(self):
        for profile in validate.VARIANTS:
            file = validate.FORMAT / (profile + ".wmmodel")
            data, _ = adapt.read(file)
            for k, row in validate.performance.table("inputs.csv").items():
                result = adapt.run(file, k)["result"]
                expected = validate.performance.calculate(row, data["propulsion"]["params"])
                for key in ("fuel_t", "required_kw", "applied_kw", "hours"):
                    self.assertAlmostEqual(result[key], expected[key], delta=1e-8)

    @unittest.skipUnless(os.getenv("WINDMAR_ROOT"), "requires installed WindMar")
    def test_roll(self):
        normal = adapt.run(sample("synchronous"))
        damped = adapt.run(self.case("synchronous", {"damping_ratio": .1}))
        self.assertNotEqual(normal["model"], damped["model"])
        self.assertAlmostEqual(normal["result"]["gain"], 10)
        self.assertAlmostEqual(damped["result"]["gain"], 5)
        self.assertAlmostEqual(normal["result"]["encounter_period_s"], 12)
        from src.optimization import roll_resonance as rr
        ride = self.case("synchronous", case=dict(stw_mps=12*rr.GRAVITY/math.tau,
                                                 from_bow_rad=math.pi))
        self.assertIsNone(adapt.run(ride)["result"]["encounter_period_s"])

    @unittest.skipUnless(os.getenv("WINDMAR_ROOT"), "requires installed WindMar")
    def test_parametric(self):
        self.assertAlmostEqual(adapt.run(sample("parametric"))["result"]["growth_per_s"], 0)
        for override, status in [({"righting_arms": None}, "missing-righting-arms"),
                                  ({"righting_arms": [[0,0,0],[.1,0,.12],[.5,.4,.4]]}, "steady")]:
            path = self.case("parametric", dict(override, gm_half_range_m=.6))
            result = adapt.run(path)["result"]
            self.assertEqual(result["status"], status)
            self.assertGreater(result["growth_per_s"], 0)
        path = self.case("parametric", case={"encounter_period_s": 9})
        self.assertIsNone(adapt.run(path)["result"]["growth_per_s"])

    @unittest.skipUnless(os.getenv("SLMAR_BRIDGE_ROOT"), "requires installed Bridge")
    def test_mmg(self):
        sim = adapt.run(sample("mmg"))["result"]
        self.assertAlmostEqual(sim["initial_yaw_nm"], 1000)
        self.assertAlmostEqual(sim["displacement_en_m"][0], .05, delta=1e-5)
        p = self.case("mmg", case={"sway_mps": .1})
        original = adapt.run(p)["result"]
        p = self.case("mmg", {"hull_y_v_ns_m": -90000}, {"sway_mps": .1})
        altered = adapt.run(p)["result"]
        self.assertAlmostEqual(altered["initial_force_xy_n"][1] - original["initial_force_xy_n"][1], -3000)
        p = self.case("mmg", case={"shaft_rps": -.5})
        self.assertLess(adapt.run(p)["result"]["initial_force_xy_n"][0], sim["initial_force_xy_n"][0])
        with self.assertRaises(ValueError):
            adapt.run(self.case("mmg", {"density_kg_m3": 998}))

    @unittest.skipUnless(os.getenv("SLMAR_BRIDGE_ROOT"), "requires installed Bridge")
    def test_coupled(self):
        path = sample("coupled")
        rig = sample("sail-aerodynamics")
        default = adapt.run(path, rig_file=rig)
        custom = self.case("sail-aerodynamics", {"main_span_m": 8})
        altered = adapt.run(path, rig_file=custom)
        self.assertNotEqual(default["result"]["heel_rad"], altered["result"]["heel_rad"])
        drag = self.case("coupled", {"resistance": [[0,0], [2,900], [4,3000]]})
        self.assertLess(adapt.run(drag, rig_file=rig)["result"]["speed_mps"],
                        default["result"]["speed_mps"])
        self.assertEqual(adapt.run(path, rig_file=rig), default)
        self.assertAlmostEqual(adapt.run(path)["result"]["time_s"], .1)

    def test_rig(self):
        name = "sail-aerodynamics"
        self.assertEqual(adapt.run(sample(name))["result"]["force_n"], [0., 0., 0.])
        case = dict(forward_mps=-7, starboard_mps=-4)
        base = adapt.run(self.case(name, case=case))["result"]
        self.assertAlmostEqual(base["force_n"][0], 436.3584, delta=.001)
        self.assertEqual(len(base["abi_output"]), 116)
        for key in ["main_span_m", "genoa_root_chord_m", "main_root_chord_m",
                    "forestay_run_m", "forestay_rise_m"]:
            new = adapt.run(self.case(name, {key: 6}, case))["result"]
            self.assertNotAlmostEqual(new["force_n"][0], base["force_n"][0])
        dense = adapt.run(self.case(name, {"air_density_kg_m3": 2.45}, case))["result"]
        self.assertAlmostEqual(dense["force_n"][0], 2*base["force_n"][0])
        self.assertEqual(adapt.run(self.case(name, case=case))["result"], base)
