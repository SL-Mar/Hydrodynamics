# Parametric rolling

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-parametric.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Principal parametric resonance with weak sinusoidal restoring variation and positive mean stability. Exclude operational safety decisions.

## Submit a model

[Copy the JSON example](example.json) · [JSON Schema](schema.json) · [Solver adapter](../../ADAPTERS.md) · [Common fields and review process](../../CONTRIBUTING.md#model-files)

**Draft exchange format 0.1** · Use this file for the small-angle onset screen. Loading and wave-dependent stability have to be supplied for each study. A limiting-angle study requires additional righting-arm evidence.

Run from the library root after installing the [validator dependencies](../../CONTRIBUTING.md#check-a-file).

~~~sh
python3 validate.py rolling-model/parametric/example.json
~~~

### Model parameters

These values describe the model or loading condition. Keep the operating point in the separate `case` object.

| Field in `parameters` | Units and meaning |
| --- | --- |
| `natural_period_s` | Natural period at this loading, s. |
| `damping_ratio` | Fraction of critical damping, dimensionless. |
| `mean_gm_m` | Mean transverse metacentric height, m. |
| `gm_half_range_m` | Half the peak-to-peak GM variation, m. Keep below mean GM in this profile. |
| `righting_arms` | Optional physics data. Use null when unavailable, otherwise rows [heel in rad, minimum GZ in m, maximum GZ in m], starting at zero heel with increasing angles. |

### Example case

| Field in `case` | Units and meaning |
| --- | --- |
| `encounter_period_s` | Period of the restoring variation as experienced by the moving vessel, s. |

**Hand check** · Encounter period is half the natural period. Relative variation 0.4/2 = 0.2 equals four times the damping ratio, giving zero first-order growth at exact tuning.

## Inputs

Supply encounter and natural frequencies (rad/s), damping ratio, mean GM and half-range of GM (m). For a finite angle estimate supply paired righting arms (m) on a common angle grid (rad).

## Outputs

Report frequency ratio, relative GM modulation and initial growth rate (1/s) at exact tuning. Distinguish an unavailable limiting angle from a zero angle.

## Verification

At exact tuning, modulation equal to four times the damping ratio gives zero leading-order growth. Doubling peak-to-peak variation doubles the half-range.

## Validation gate

Check measured onset, growth, decay and false alarms against inertial records, including non-resonant intervals.

## Review question

At the same loading, do measured growth and decay agree with predictions across a range of encounter periods? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
