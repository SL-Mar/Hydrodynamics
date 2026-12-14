# MMG manoeuvring

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-mmg.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Planar manoeuvring within the identified speed, loading and water-depth range. Low-speed reversals require appropriate four-quadrant data.

## Submit a model

[Copy the JSON example](example.json) · [JSON Schema](schema.json) · [Solver adapter](../../ADAPTERS.md) · [Common fields and review process](../../CONTRIBUTING.md#model-files)

**Draft exchange format 0.1** · This submission describes a planar MMG comparison with a minimal linear hull law. Bridge uses internal ship data and private force laws. The exchange file omits wake interactions, cross-flow strips and the complete propulsion map. Supply any extensions separately with their conventions.

Run from the library root after installing the [validator dependencies](../../CONTRIBUTING.md#check-a-file).

~~~sh
python3 validate.py ship-dynamics/mmg/example.json
~~~

### Model parameters

These values describe the model or loading condition. Keep the operating point in the separate `case` object.

| Field in `parameters` | Units and meaning |
| --- | --- |
| `origin` | Body origin at midships on centreline. Use forward, starboard and down axes. |
| `length_m` | Length between perpendiculars, m. |
| `draught_m` | Draught, m. |
| `density_kg_m3` | Water density, kg/m³. |
| `effective_surge_kg` | Mass including surge added mass, kg. |
| `effective_sway_kg` | Mass including sway added mass, kg. |
| `yaw_inertia_kg_m2` | Effective yaw inertia, kg m². |
| `hull_y_v_ns_m` | Derivative of sway force with respect to sway velocity, N s/m. |
| `hull_y_r_ns` | Derivative of sway force with respect to yaw rate, N s/rad. |
| `hull_n_v_ns` | Derivative of yaw moment with respect to sway velocity, N s. |
| `hull_n_r_nms` | Derivative of yaw moment with respect to yaw rate, N m s/rad. |
| `propeller_diameter_m` | Diameter, m. |
| `rudder_area_m2` | Rudder area, m². |

### Example case

| Field in `case` | Units and meaning |
| --- | --- |
| `surge_mps` | Forward velocity through water, m/s. |
| `sway_mps` | Starboard velocity through water, m/s. |
| `yaw_rate_rad_s` | Positive to starboard, rad/s. |
| `step_s` | Integration interval, s. |
| `heading_rad` | Heading clockwise from north, rad, wrapped to ±π. |
| `rudder_rad` | Starboard command positive, rad. |
| `shaft_rps` | Signed shaft speed in rev/s, ahead positive. |
| `current_en_mps` | Uniform [east, north] current, m/s. |
| `force_xy_n` | Applied [forward, starboard] force in N. |
| `point_xy_m` | Application point [forward, starboard] relative to the origin, m. |
| `free_yaw_nm` | Free yaw moment about that point, N m. |

**Hand check** · The external yaw contribution is +1,000 N m. With zero heading and sway, initial east velocity is +0.5 m/s. Use dimensional derivatives here. Convert nondimensional derivatives before submission.

## Inputs

Use forward and starboard axes with positive yaw to starboard. Supply elapsed time (s), surge and sway (m/s), heading and rudder angle (rad), yaw rate (rad/s), signed shaft rate (rev/s), current and external loads. Identify the mass and moment conventions.

## Outputs

Report surge and sway forces (N), yaw moment (N m) about the declared origin, velocities through water and east and north displacement over ground (m).

## Verification

At heading zero, eastward current adds to eastward ground velocity. A starboard force 10 m forward with magnitude 100 N contributes +1,000 N m.

## Validation gate

Match time-aligned pilot assessments and high-frequency AIS tracks. Include turn initiation, reversals, drift and reported sampling gaps.

## Review question

Can one coefficient set reproduce turning, zigzag and reversal tests using the measured rudder and shaft histories? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
