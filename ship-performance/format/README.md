# WindMar model file specification

**Exchange profile 1.0** · [JSON Schema, Draft 7](fitted.schema.json) · [Reduced example](reduced.wmmodel) · [Full example](full.wmmodel) · [Check the files](check.py)

A `.wmmodel` is one UTF-8 JSON object. It describes a model at one revision. Supply operating conditions separately in [inputs.csv](../reduced/template/inputs.csv). Compare computed results by case ID with [expected.csv](../reduced/template/expected.csv). Those answers apply to the **reduced example**.

This specification defines a small, loadable **synthetic subset** of WindMar 2.1 for engineering comparisons. Native files can include many more fields. Never contribute an exported operational model. Start from the fixtures. Schema validation cannot tell whether a number came from a real vessel.

## Envelope

| Key | Meaning and exchange rule |
| --- | --- |
| `schema_version` | String `"2.1"`. The local reader can migrate 1.0, 1.1 and 2.0 in memory. Submit 2.1 explicitly here. |
| `model_version`, `parent_version` | Revision of this parameter set. Start at integer 1 with null parent. Increment by one and point to the preceding revision on change. Independent of the schema, specification and solver versions. |
| `model_type`, `propulsion.form` | Both `"fitted"`. The reader dispatches on the form. Both reduced and full formulations use it. |
| `vessel_specs` | Duplicate rated power in kW, laden and ballast draughts in m, frontal areas in m². See the consistency rules below. |
| `calibration`, `seakeeping` | Empty objects. The native reader fills defaults. No calibration or stability claim accompanies those defaults. |
| `roll_model_type` | `"physics-gm"` is the reader default. These fixtures exercise propulsion only. |
| `provenance` | Fixed fictional identity, placeholder ISO 8601 timestamp and import label, exactly as in the fixtures. |
| `hull_events`, `fouling` | Empty history, unassessed fouling and empty curve. The calm-power multiplier is one. |
| `propulsion.params` | Evaluated coefficients below. No observations, fit history or generator inputs are needed for a fixed operating point. |

The full native envelope may also carry a data model reference, calibrated seakeeping, free text, identifiers, dated events and fouling information. These are excluded from this profile. A native re-export can add defaults and will generally fall outside this restricted schema.

## Fitted parameters

All numbers must be finite. Use the [equations and bearing conventions](../reduced/SPECIFICATION.md#calculation).

| Path below `propulsion.params` | Unit and interpretation |
| --- | --- |
| `mcr_kw` | Maximum continuous rating in kW, equal to `vessel_specs.mcr_kw`. Use at least 200 kW in this example. |
| `calm_water.a`, `.b`, `.c` | Brake power in kW equals a × STWᵇ × draughtᶜ. STW in kn and draught in m fix the units of a. |
| `wind.method`, `.rho_air`, `.cd` | `windage`, air density in kg/m³, dimensionless drag coefficient. |
| `wind.area_laden_m2`, `.area_ballast_m2` | Match `frontal_area_laden` and `frontal_area_ballast` in the vessel block. Use laden area strictly above `wind.draught_laden_threshold_m`. |
| `loading.draught_laden_m`, `.draught_ballast_m`, `.laden_threshold_m` | Match `draft_laden` and `draft_ballast` in the vessel block. The threshold lies between those draughts and equals the wind threshold. |
| `waves.hs_basis`, `.coef` | `windsea-derived`. Three nonnegative kW/(kn m²) coefficients in order for head wind sea, beam wind sea and head swell. The examples require explicit swell information. |
| `sfoc.type`, `.load_gkwh` | `piecewise_linear_load`. Ordered pairs of load fraction (0 to 1) and specific consumption (g/kWh). Interpolate linearly and hold the nearest endpoint outside the range. |

The [reduced model](../reduced/SPECIFICATION.md) uses a flat consumption curve represented here by two equal ordinates. Its eleven design inputs are upstream of this format. The [full model](../full/SPECIFICATION.md) example uses three load points. The examples deliberately share the same resistance coefficients to isolate the fuel calculation. The shape of a curve cannot prove its calibration history.

## Validate your own file

Follow the [contribution guide](../../CONTRIBUTING.md#check-a-file). From the repository root, run `python3 validate.py myship.wmmodel`. Add `--variant reduced` or `--variant full` to enforce the chosen profile. Use the fixture checks below only for the supplied examples.

## Reproduce the comparison

From the repository root, with Python 3.10+ and the Python package `jsonschema` version 4 or later installed, run

```sh
python3 ship-performance/format/check.py
python3 ship-performance/reduced/template/verify.py
```

The first command validates both files, checks cross-field rules and computes the synthetic cases from the stored coefficients. The second runs the original fixed-coefficient check with the standard library only. At 3,000 kW for two hours, load is 0.5. The reduced curve gives 180 g/kWh and 1.080 t. The full curve gives 185 g/kWh and 1.110 t.

For changes, identify the formulation, exchange profile, model revision and SHA-256 of the exact file bytes. The WindMar reader also hashes its normalised JSON representation. Normalisation can insert defaults, so do not equate that identifier with the file digest.

[Performance models](../README.md) · [Contribute](../../CONTRIBUTING.md)
