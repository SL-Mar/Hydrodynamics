# Gate 2 · Recreate a yacht’s speed polar

[Article and pressure comparison](../ac33/) · [Rust model](../solver/MODEL.md) · [Offline scorer](check.py)

**Status · No yacht has passed this gate.** The unit of comparison is one identified hull, one loading condition and one sail configuration. Repeat the test for each boat and each configuration. The pressure kernel supplies aerodynamic loads. A coupled host must solve the water forces, moments, steering and stability to predict speed.

## First candidate

The [2018 ORC certificate for Tern, ISR00000168](https://data.orc.org/public/WPub.dll/CC/ISR00000168.pdf#page=1) identifies an Elan 333, hull file `ELAN333.OFF`, 1.905 m draft and 4,856 kg displacement. These are useful identifiers for requesting a matching reference. Zvezda’s current host defaults to 4,500 kg. The certificate identifies a hull file without providing its coordinates here. We have yet to match the appendages, sails, crew, trim and righting data. The certificate speeds are VPP predictions. **Zvezda remains unassessed.**

## Obtain the matching inputs

| Evidence | What to keep with the case |
| --- | --- |
| Identity | Boat ID, design revision, measurement date, reference author, permission to use and file digests |
| Geometry | Lines or offsets at the correct scale, keel and rudder revisions, propeller state, draft and trim |
| Loading and stability | Displacement convention, crew masses and positions, tanks, ballast, righting curve or inclining test, water density |
| Rig and sails | Rig dimensions and rake, planform and section shapes, mast and stay positions, headsail overlap, sail IDs, reef and twist settings, trim policy |
| Reference | Measured runs with instrument uncertainty and current correction, or a separately labelled VPP version and target table |
| Environment | True wind speed relative to water at the stated height, wind profile, direction convention, waves and tack |

[ORC hull measurements](https://orc.org/measurements/hull) explain how the offset file describes hull and appendage sections. [ORC Speed Guides](https://orc.org/sailors/sailor-services/speed-guides) can provide VPP targets by sail combination. An optimum envelope may switch to a spinnaker downwind. Comparing a fixed main and genoa with that envelope would confound sail selection with solver error. For a measured polar, request synchronised true wind, boat speed through water, heading, leeway, heel and trim records over repeat steady legs. Keep raw third-party material with the data owner unless redistribution is authorised.

## Freeze the test before simulation

1. Choose an independent reference and reserve entire wind bands or sailing sessions for evaluation. Freeze the boat files, solver revision, trim search, convergence limits, direction convention, wind bins, required coverage and error tolerances before inspecting predictions. Set tolerances from instrument uncertainty and intended use. Do not fit them to the resulting plot.
2. Run the same true wind speed and angle grid for each tack. Use angles to heading or course through water consistently. Search only trim states allowed by the reference. For each point record speed through water, heel, leeway, rudder, force and moment residuals, plus trial duration.
3. Test recovery from small heading, heel and speed perturbations. Keep failed starts and unstable solutions in the run log. A vanishing force residual alone can describe unstable equilibrium. Never delete an inconvenient bin or bridge it by interpolation.
4. Overlay measured and simulated polar curves by wind speed. Report signed errors by sector, coverage, speed bias, RMSE, maximum absolute error, best upwind and downwind velocity made good and their angles. Use the same angle convention for both VMG projections. Assess repeatability, uncertainty and stability separately.
5. Apply the predeclared limits on the held-out runs. A VPP comparison checks consistency between models. Physical qualification requires independent measured data, matched configuration and review of the complete record. Report the wind range, loading and sail combinations to which the verdict applies.

## Run the offline comparison

Python 3.10+ and the standard library suffice. From this directory run the following.

```sh
python3 -B test_check.py
python3 -B check.py reference.json prediction.json
```

[The synthetic fixture](test_check.py) defines both documents in full. To try it locally, write the example into a new temporary directory.

```sh
case_dir=$(mktemp -d)
python3 -B - "$case_dir" <<'PY'
import json, sys
from pathlib import Path
from test_check import REFERENCE, PREDICTION
for name, data in (("reference", REFERENCE), ("prediction", PREDICTION)):
    (Path(sys.argv[1]) / (name + ".json")).write_text(json.dumps(data))
PY
python3 -B check.py "$case_dir/reference.json" "$case_dir/prediction.json"
```

The example has an invented +0.25 kn bias. For real cases generate each configuration independently from its own source records. Hash the exact bytes of each common input file with SHA-256. If source formats differ, agree on a reviewed canonical description of each component and preserve both originals. Never copy a reference hash into a candidate to bypass a missing match.

Use `kind` equal to `measured`, `vpp` or `synthetic`. Enter magnitudes of true wind angle from 0 to 180 degrees in `twa_deg`. Use a separate document for each tack unless symmetry is an explicit assumption. All speeds are in knots. Record unresolved predictions with `stable` set to false. A comparison requires at least two wind speeds with points on both sides of 90° at each speed. That minimum is a software check. Scientific coverage comes from the frozen protocol.

The scorer rejects mismatched declarations, missing or extra points, duplicates and unstable predictions. It reports equal-weight point errors as prediction minus reference, bias, RMSE and maximum absolute error. It cannot authenticate source files, generate sailing equilibria, verify stability flags, establish reference independence or award a physical pass. Those checks belong to the case review.
