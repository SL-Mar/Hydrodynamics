# Sail aerodynamics

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-sail-aerodynamics.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Instantaneous two-sail calculation with prescribed geometry and a fixed wake. Confidence decreases near stall and luffing.

## Submit a model

[Copy the JSON example](example.json) · [JSON Schema](schema.json) · [Solver adapter](../../ADAPTERS.md) · [Common fields and review process](../../CONTRIBUTING.md#model-files)

**Draft exchange format 0.1** · The adapter maps all six geometry and density parameters and the nine case inputs to Rust. The panel grid is fixed. The original interface keeps the compiled rig for replay. The JSON example uses a fictional rig.

Run from the library root after installing the [validator dependencies](../../CONTRIBUTING.md#check-a-file).

~~~sh
python3 validate.py sailing-ship-dynamics/sail-aerodynamics/example.json
~~~

### Model parameters

These values describe the model or loading condition. Keep the operating point in the separate `case` object.

| Field in `parameters` | Units and meaning |
| --- | --- |
| `main_span_m` | Exposed span of the full main, m. |
| `main_root_chord_m` | Root chord of full main, m. |
| `genoa_root_chord_m` | Root chord of full genoa, m. |
| `forestay_run_m` | Horizontal distance between tack and head, m. |
| `forestay_rise_m` | Vertical distance between tack and head, m. |
| `air_density_kg_m3` | Air density, kg/m³. |
| `panels` | Rows along span, columns along chord for each sail. |

### Example case

| Field in `case` | Units and meaning |
| --- | --- |
| `main_fraction` | Exposed main fraction, 0 to 1. |
| `genoa_fraction` | Exposed genoa fraction, 0 to 1. |
| `boom_deg` | Actual boom angle from aft, degrees, positive starboard. |
| `clew_deg` | Actual clew angle from aft, degrees, positive starboard. |
| `forward_mps` | Apparent air velocity toward the bow, m/s. |
| `starboard_mps` | Apparent air velocity toward starboard, m/s. |
| `heel_rad` | Heel in radians, positive starboard rail down. |
| `roll_rad_s` | Roll rate, rad/s. |
| `yaw_rad_s` | Yaw rate, rad/s. |

**Hand check** · Zero airflow and zero rates give zero pressure and force. Follow the [solver ABI](solver/ABI.md) to test nonzero loads. JSON key order is irrelevant. Map values by name.

## Inputs

See [the Rust and C contract](solver/ABI.md) for all nine inputs. Use deployed fractions, signed control angles in degrees, air velocity in m/s, heel in radians and angular rates in rad/s.

## Outputs

The 116 values include 48 panel pressures (Pa) per sail, forces (N), moments (N m) and the resultant axis point (m). Apply the stated frame and pressure signs.

## Verification

Run [the offline protocol](solver/VALIDATION.md). Check force integration, mirror symmetry, speed scaling, mesh changes and the independent swept-wing comparison.

## Validation gate

Compare pressures and total loads against measurements on matching geometry. Use skipper trim assessment to check whether changes in handling are credible.

## Review question

With the main held fixed, how does a change in genoa trim affect the measured pressure field on both sails? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
