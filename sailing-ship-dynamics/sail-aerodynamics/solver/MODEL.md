# Model and assumptions

## From input to pressure

1. Build cambered mainsail and genoa surfaces from the exposed fractions and actual rig angles. Each deployed sail has 8 spanwise rows and 6 chordwise columns. The last row stops just below the head to avoid zero-area panels.
2. Place the bound segment at one quarter of each panel chord and enforce no penetration at three quarters. The wake extends 1,400 m from each leech at an assumed 11° offset from the sail angle. The finite-segment Biot-Savart calculation uses a 0.005 m same-sail core and a 0.28 m inter-sail core.
3. Solve the dense influence matrix with partial pivoting for five linear inputs. These are three velocity components and the roll and yaw rates. Solve each sail alone and the combined system. Cache the responses for up to 256 exact geometry keys per thread. The cache stores no vessel trajectory.
4. Calculate circulation for the current flow. Blend the solo and coupled solutions as the other sail loses attached flow. Difference the circulation along each panel row. For panel area A, normal n, local velocity u, bound segment l and circulation jump ΔΓ, the raw normal pressure is ρ ΔΓ (u × l) · n / A. Air density is 1.225 kg/m³.
5. Limit the attached-flow pressure to ±4q, where q = ρ |u|² / 2. Blend toward an empirical normal-flow load as incidence increases. The separation transition runs from 16° to 43° of model incidence. The normal-flow term uses a coefficient of 1.25. Fill, coupling and separation factors are smooth empirical functions. See the exact expressions in src/pressure.rs.
6. Sum the signed normal panel forces and their moments about the rig model origin. The central axis is the line of action of the resultant plus a possible residual couple. A force arrow alone cannot encode the full moment.

## Geometry

The dimensions below describe the fixed interface. The [parameterised interface](ABI.md#parameterised-rig-interface) accepts a separate geometry at runtime.

This deliberately fictional rig has no operational vessel profile. The main uses a 3.50 m root chord, approximately 10.00 m span and a taper with a roach term. The genoa has a 4.00 m root chord and rotates about the inclined forestay. The fractions change the main height and the genoa chord differently. The surfaces have prescribed camber. Reefing and furling are geometric approximations. The kernel omits mast interference, fabric elasticity, twist controls, flutter and time-resolved wake evolution.

## Optional pressure settings

The default flexible path uses each row’s chord angle for pressure sign, the foot angle for wake side and the lowest row for coupling. A twisted sail can cross the centreline without changing its camber side.

With `camber_tack`, sum the vertical components of chord × midchord offset over the eight row centres, weighted by the local luff segment length. Both vectors start at the luff. The sign of this sum selects the whole sail’s set side. An exactly zero sum falls back to the signed foot angle. The wake leaves at the input foot angle plus 11° times this side. The same side sets pressure sign. The coupling weight is the area-weighted mean attached fraction over 48 panels. Each sail’s weight controls how much of the coupled circulation the other sail uses.

With either camber-based tack or rigidity for that sail, the incidence calculation wraps the difference between mean rig-plane wind angle and the local chord angle before multiplying by the set side. A rigid sail uses unit fill and absolute incidence for separation. It can carry reversed loads. A flexible sail keeps the luffing function. Roll and yaw affect local velocities in both cases. These switches change an empirical approximation. They do not model structural stiffness or solve cloth deformation.

External surfaces bypass the geometry cache. Built-in cache entries distinguish tack modes because the wake can change. Rigidity is evaluated on each call. The same fixed core radii and wake length apply at every physical scale, so geometric scaling can change the relative strength of regularisation.

## Why the frame matters

The solver uses a level frame aligned with heading for the external loads. A viewer attached to the deck also rotates with heel. The Rust method Solution::hull_force_n applies the inverse heel rotation to the total force once. Turning the camera has no effect on the calculated loads.

At positive heel φ, the starboard rail is down. In terms of the level-frame force (X, Y, Z), the deck components are (X, Y cos φ − Z sin φ, Y sin φ + Z cos φ). Do not apply this transform twice. The kernel has no input for vessel pitch attitude, heave velocity or wave-induced inflow.

## What remains unverified

No pressure taps, load cells, measured polars or independent sea trials for this rig were used. A credible vessel comparison would need time-aligned apparent flow, sail shape and trim, measured loads or pressures, heel, vessel speed and uncertainty estimates. Reserve separate cases for testing after any calibration. A full sailing prediction also depends on the host's water forces, steering, actuator rates and righting model.
