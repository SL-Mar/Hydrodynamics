"""Run with python3 -m unittest test_validate from the repository root."""

import copy
import json
from pathlib import Path
import tempfile
import unittest

from jsonschema import Draft7Validator, ValidationError
import validate


class ContributionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.file = Path(self.temp.name) / "my contribution.json"
        self.examples = {}
        for model, family in validate.PROFILES.items():
            folder = validate.ROOT / family / model
            self.examples[model] = validate.performance.load(folder / "example.json")

    def check(self, model, change, accepted=False):
        data = copy.deepcopy(self.examples[model])
        change(data)
        self.file.write_text(json.dumps(data), encoding="utf-8")
        if accepted:
            self.assertIn(model, validate.validate(self.file))
        else:
            with self.assertRaises((ValueError, ValidationError)):
                validate.validate(self.file)

    def test_schemas(self):
        for model, family in validate.PROFILES.items():
            folder = validate.ROOT / family / model
            Draft7Validator.check_schema(validate.performance.load(folder / "schema.json"))
            self.assertIn(model, validate.validate(folder / "example.json"))

    def test_contributor_revision(self):
        def modify(d):
            d.update(revision=2, basis="published")
            d["parameters"]["damping_ratio"] = 0.07

        self.check("synchronous", modify, accepted=True)

    def test_units_and_fields(self):
        self.check("synchronous", lambda d: d["case"].update(from_bow_rad=90))
        self.check("mmg", lambda d: d["case"].update(shaft_rpm=100))
        self.check("mmg", lambda d: d["parameters"].update(draught_m=0))
        self.check("sail-aerodynamics", lambda d: d["case"].update(main_fraction=1.2))
        self.check("coupled", lambda d: d["case"].pop("roll_rad_s"))
        self.check("parametric", lambda d: d.update(exchange_version="9.0"))

    def test_consistency(self):
        self.check("parametric", lambda d: d["parameters"].update(gm_half_range_m=3))
        self.check("parametric", lambda d: d["parameters"]["righting_arms"].append([0.3, 2, 1]))
        self.check("parametric", lambda d: d["parameters"].update(righting_arms=None), True)
        self.check("integrated", lambda d: d["parameters"]["mass_matrix"][0].__setitem__(1, 2))
        self.check("integrated", lambda d: d["parameters"].update(
            mass_matrix=[[1, 2, 0], [2, 1, 0], [0, 0, 1]]))
        self.check("coupled", lambda d: d["parameters"]["resistance"].reverse())
        self.check("coupled", lambda d: d["case"].update(surge_mps=7))

    def test_fitted_file(self):
        self.file = self.file.with_suffix(".wmmodel")
        for model in validate.VARIANTS:
            data = validate.performance.load(validate.FORMAT / (model + ".wmmodel"))
            data.update(model_version=2, parent_version=1)
            data["propulsion"]["params"]["calm_water"]["a"] = 0.4
            self.file.write_text(json.dumps(data), encoding="utf-8")
            self.assertIn(model, validate.validate(self.file))
            with self.assertRaises((ValueError, ValidationError)):
                validate.validate(self.file, "full" if model == "reduced" else "reduced")
            data["provenance"]["notes"] = "not allowed"
            self.file.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValidationError):
                validate.validate(self.file)

    def test_parser(self):
        for text in ['{}', '[]', '{"x": 1, "x": 2}', '{"x": NaN}', '{"x": 1e500}']:
            self.file.write_text(text, encoding="utf-8")
            with self.assertRaises(ValueError):
                validate.validate(self.file)
