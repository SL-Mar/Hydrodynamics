"""Synthetic example. Run directly to test the scoring rules."""
from copy import deepcopy
from unittest import TestCase, main

from check import score

CONFIG = dict(boat="Example", hull_sha256="1"*64, appendages_sha256="2"*64,
              stability_sha256="3"*64, rig_sha256="4"*64, sails_sha256="5"*64,
              trim_rule="fixed trim schedule A", loading="even keel, crew central",
              water_state="flat", displacement_kg=4100, crew_kg=240, draft_m=1.8,
              wind_height_m=10, twa_basis="water_track", speed_basis="STW", tack="port")
POINTS = [dict(tws_kn=w, twa_deg=a, stw_kn=v)
          for w, a, v in [(6, 50, 3), (6, 135, 4), (12, 50, 5), (12, 135, 6)]]
REFERENCE = dict(configuration=CONFIG, kind="synthetic", source="invented", points=POINTS)
PREDICTION = dict(configuration=deepcopy(CONFIG), model_revision="example",
                  points=[dict(p, stable=True, stw_kn=p["stw_kn"]+0.25) for p in POINTS])


class TestPolar(TestCase):
    def test_bias(self):
        result = score(REFERENCE, PREDICTION)
        self.assertEqual((result["bias_kn"], result["rmse_kn"]), (0.25, 0.25))
        self.assertEqual(result["physical_validation"], "Ineligible")

    def test_provenance(self):
        for kind, expected in [("measured", "Requires independent review"), ("vpp", "Ineligible")]:
            self.assertEqual(score(dict(REFERENCE, kind=kind), PREDICTION)["physical_validation"], expected)

    def test_wrong_boat_or_condition(self):
        for k, v in [("sails_sha256", "8"*64), ("hull_sha256", "9"*64),
                     ("crew_kg", 400), ("twa_basis", "heading"), ("speed_basis", "SOG")]:
            p = deepcopy(PREDICTION)
            p["configuration"][k] = v
            with self.assertRaises(ValueError):
                score(REFERENCE, p)

    def test_incomplete(self):
        p = PREDICTION["points"]
        for rows in [p[:-1], p+p[:1], p[1:]+[dict(p[0], stable=False)],
                     p[1:]+[dict(p[0], stw_kn=float("nan"))]]:
            with self.assertRaises(ValueError):
                score(REFERENCE, dict(PREDICTION, points=rows))

    def test_partial_reference(self):
        for indices in [(0, 1), (0, 2)]:
            with self.assertRaises(ValueError):
                score(dict(REFERENCE, points=[POINTS[i] for i in indices]),
                      dict(PREDICTION, points=[PREDICTION["points"][i] for i in indices]))


if __name__ == "__main__":
    main()
