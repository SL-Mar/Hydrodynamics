# Integrated ship dynamics model

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-integrated.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Proposed planar component interface. The energy test assumes constant inertia and still water. A current with gradients requires additional terms.

## Submit a model

[Copy the JSON example](example.json) · [JSON Schema](schema.json) · [Solver adapter](../../ADAPTERS.md) · [Common fields and review process](../../CONTRIBUTING.md#model-files)

**Draft exchange format 0.1** · Proposed interface only. Use this file to compare mass conventions and single component loads in still water. No production solver consumes it.

Run from the library root after installing the [validator dependencies](../../CONTRIBUTING.md#check-a-file).

~~~sh
python3 validate.py ship-dynamics/integrated/example.json
~~~

### Model parameters

These values describe the model or loading condition. Keep the operating point in the separate `case` object.

| Field in `parameters` | Units and meaning |
| --- | --- |
| `mass_matrix` | Symmetric positive definite 3 × 3 matrix in surge, sway, yaw order. Translation block in kg, translation to rotation terms in kg m, yaw diagonal in kg m². |

### Example case

| Field in `case` | Units and meaning |
| --- | --- |
| `surge_mps` | Forward velocity through water, m/s. |
| `sway_mps` | Starboard velocity through water, m/s. |
| `yaw_rate_rad_s` | Positive to starboard, rad/s. |
| `step_s` | Integration interval, s. |
| `force_xy_n` | Applied [forward, starboard] force in N. |
| `point_xy_m` | Application point [forward, starboard] relative to the origin, m. |
| `free_yaw_nm` | Free yaw moment about that point, N m. |

**Hand check** · The applied load translates to [0 N, 100 N, 1,000 N m]. The initial velocity is purely forward, so instantaneous external power is zero.

## Inputs

Supply body velocity (m/s), yaw rate (rad/s), a symmetric positive definite mass matrix, time step (s) and each force (N), free moment (N m) and application point (m) in one declared frame.

## Outputs

Return resultant force and moment about the origin, acceleration and kinetic energy change. Translate each moment exactly once.

## Verification

In still water check energy conservation without loads and dissipation with passive drag as the step decreases. Check invariance to equivalent force translation.

## Validation gate

Evaluate independent manoeuvres using pilot assessments and high-frequency AIS. Compare with the established MMG baseline under the same forcing.

## Review question

Can the candidate conserve kinetic energy in a load-free test and remove energy under passive drag as the time step decreases? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
