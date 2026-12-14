# Synchronous rolling

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-synchronous.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Small roll angles under direct wave excitation at steady speed and loading. A representative wave gives a screening estimate only.

## Submit a model

[Copy the JSON example](example.json) · [JSON Schema](schema.json) · [Solver adapter](../../ADAPTERS.md) · [Common fields and review process](../../CONTRIBUTING.md#model-files)

**Draft exchange format 0.1** · WindMar reads length and beam from the vessel file. This exchange file also states period and damping explicitly for comparison. The native roll diagnostic has its own loading inputs and defaults.

Run from the library root after installing the [validator dependencies](../../CONTRIBUTING.md#check-a-file).

~~~sh
python3 validate.py rolling-model/synchronous/example.json
~~~

### Model parameters

These values describe the model or loading condition. Keep the operating point in the separate `case` object.

| Field in `parameters` | Units and meaning |
| --- | --- |
| `natural_period_s` | Natural period at this loading, s. |
| `damping_ratio` | Fraction of critical damping, dimensionless. |
| `length_m` | Length between perpendiculars, m. |
| `excitation` | Use the transverse slope and short-wave factor defined in the theoretical view. |

### Example case

| Field in `case` | Units and meaning |
| --- | --- |
| `wave_period_s` | Wave period, s. |
| `hs_m` | Significant wave height, m. |
| `from_bow_rad` | Direction waves come from, radians clockwise from the bow. Zero is head seas. |
| `stw_mps` | Speed through water, m/s. |

**Hand check** · The example has beam seas and equal natural and encounter periods. The gain is 1/(2 × 0.05) = 10. Convert degrees and knots before filling these fields.

## Inputs

Supply wave period (s), significant height (m), direction from the bow (rad), speed through water (m/s), length (m), natural roll period (s) and positive damping ratio. State the assumed excitation amplitude or wave-slope approximation.

## Outputs

Report encounter frequency (rad/s), encounter period (s), dimensionless response gain and roll amplitude (rad). Flag zero encounter frequency and unknown damping.

## Verification

In beam seas the encounter period equals the wave period. At exact synchronism with damping ratio 0.05 the gain is 10.

## Validation gate

Compare period and amplitude with time-aligned inertial measurements. Include uncertainty in loading, damping and wave direction.

## Review question

Can independent roll-decay data and a directional wave record reproduce the measured peak and width of the response? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
