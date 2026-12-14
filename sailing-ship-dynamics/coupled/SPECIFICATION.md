# Coupled sailing ship dynamics

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-coupled.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Planar sailing with heel and finite control response. Excludes fully coupled heave and pitch.

## Submit a model

[Copy the JSON example](example.json) · [JSON Schema](schema.json) · [Solver adapter](../../ADAPTERS.md) · [Common fields and review process](../../CONTRIBUTING.md#model-files)

**Draft exchange format 0.1** · Use this file to describe a hull and a single trim condition. A time history needs separate, time-aligned input records. The Bridge motion equations and the Rust sail calculation have different roles. The adapter loads both through the existing Bridge motion engine. Use the optional rig file to supply sail geometry.

Run from the library root after installing the [validator dependencies](../../CONTRIBUTING.md#check-a-file).

~~~sh
python3 validate.py sailing-ship-dynamics/coupled/example.json
~~~

### Model parameters

These values describe the model or loading condition. Keep the operating point in the separate `case` object.

| Field in `parameters` | Units and meaning |
| --- | --- |
| `mass_kg` | Displacement mass, kg. |
| `waterline_m` | Waterline length, m. |
| `roll_inertia_kg_m2` | Effective roll inertia, kg m². |
| `yaw_inertia_kg_m2` | Effective yaw inertia, kg m². |
| `righting_length_m` | Righting arm divided by sine of heel, m, in this approximation. |
| `roll_damping_nms` | Linear roll damping coefficient, N m s/rad. |
| `keel_area_m2` | Keel area, m². |
| `rudder_area_m2` | Rudder area, m². |
| `resistance` | [Speed through water in m/s, upright calm resistance magnitude in N]. Start at [0, 0] and increase speed. Use linear interpolation inside the table only. |

### Example case

| Field in `case` | Units and meaning |
| --- | --- |
| `surge_mps` | Forward velocity through water, m/s. |
| `sway_mps` | Starboard velocity through water, m/s. |
| `yaw_rate_rad_s` | Positive to starboard, rad/s. |
| `step_s` | Integration interval, s. |
| `heel_rad` | Heel in rad, positive starboard rail down. |
| `roll_rad_s` | Roll rate in rad/s. |
| `heading_rad` | Heading clockwise from north, rad, wrapped to ±π. |
| `rudder_rad` | Starboard command positive, rad. |
| `wind_en_mps` | True wind velocity toward [east, north], m/s. |
| `current_en_mps` | Water velocity toward [east, north], m/s. |
| `boom_deg` | Actual boom from aft, degrees, positive starboard. |
| `clew_deg` | Actual clew from aft, degrees, positive starboard. |

**Hand check** · At 2 m/s, zero sway and heading north with no current, the example gives 400 N of opposing resistance and apparent air velocity of −7 m/s forward and −4 m/s starboard.

## Inputs

Supply the initial speed components through water (m/s), heading and heel (rad), yaw and roll rates (rad/s), rig and helm histories, wind and current in a declared frame and time step (s).

## Outputs

Return time histories of through-water speed (m/s), signed leeway, heel and heading (rad), yaw rate (rad/s), forces (N) and moments (N m). Positive sway is to starboard.

## Verification

Check the steady force and moment residuals given in the theory. Refine the time step and check both tacks under mirrored inputs.

## Validation gate

Have skippers repeat defined trim and tacking tasks. Compare measured leeway, heel, speed loss and recovery at matched wind and loading.

## Review question

Can measured trim, wind and loading reproduce the observed time histories of leeway, heel and speed through a tack? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
