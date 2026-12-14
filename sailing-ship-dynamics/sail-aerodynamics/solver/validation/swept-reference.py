"""Report pySailingVLM's actual swept-wing output alongside the fixture."""

import json

from pySailingVLM.tests.test_validation import TestValidation

coef, force, vlm, _ = TestValidation().calculate_main_sail(
    1.0, 1.0, 0.2, 0.5, 4.0, 45.0, 4, 1
)
result = dict(
    circulation=vlm.gamma_magnitude[:4].tolist(),
    force=force.tolist(),
    cl=float(coef[1]),
)
reference = [
    0.02393393354525302,
    0.02518840890512967,
    0.02510397590463146,
    0.021883109517452093,
    0.00031728558358275465,
    0.02401127257606899,
    0.0013584290131677273,
    0.2401127257606899,
]
actual = result["circulation"] + result["force"] + [result["cl"]]
if len(actual) != 8 or not all(abs(x - y) < 1e-8 for x, y in zip(actual, reference)):
    raise SystemExit("Upstream swept-wing fixture changed")
print(json.dumps(result, indent=2))
