# Rust and C interfaces

Rust callers can use solve(Input) and read the named fields of Solution. The demonstration C symbol is declared in include/slmar.h. The ABI is an array of 9 doubles in and 116 doubles out. All indices are zero-based. The shared library is built with cargo build --release --locked --offline.

## Optional Rust inputs

`solve_configured(input, options)` selects pressure settings on the demonstration rig. `PressureOptions::default()` leaves camber-based tack and both rigidity flags off. `rigid[0]` selects the main and `rigid[1]` the genoa. Both C symbols retain their existing defaults and array lengths.

`solve_grid(input, points, options)` uses exactly 850 triples (`GRID_POINTS`) in the [external grid layout](examples/README.md#external-grid). Geometry uses aft-positive x. Input velocity and output forces use forward-positive x. Each fraction must be 0 or 1. Both surfaces must be supplied, including finite placeholders for any disabled sail. The solver rejects a wrong point count, nonfinite coordinates, zero panel area or a vanishing horizontal chord on an active row. Callers remain responsible for panel orientation, distortions and self-intersection. The [pressure settings](MODEL.md#optional-pressure-settings) describe the set side used for pressure sign.

## Inputs

| Index | Quantity | Convention |
| --- | --- | --- |
| 0, 1 | Exposed main and genoa fractions | 0 to 1. A fraction at or below 0.001 disables that sail |
| 2, 3 | Actual boom and genoa clew angles | Degrees from aft. Starboard positive, port negative |
| 4, 5 | Apparent air velocity at the boat origin | m/s forward and starboard in the level heading frame |
| 6 | Heel | Radians, positive starboard rail down |
| 7, 8 | Roll and yaw rate | rad/s, positive increasing heel and increasing heading |

Use signed actual angles after the rig has moved. Sheet orders and absolute opening angles are different quantities. Signed zero can select the camber side. Use consistent signs through a tack. The input flow vector points where the air goes. For apparent wind **from** clockwise bearing β relative to the bow at speed V in m/s, supply (−V cos β, −V sin β). Supply the level flow before roll-rate corrections. The kernel applies the local rotational velocities.

## Outputs

For each sail, add a base offset of 0 for the main or 56 for the genoa.

| Local index | Quantity |
| --- | --- |
| 0, 1, 2 | Forward, starboard and up force in N |
| 3, 4 | Yaw and heeling moments in N m, positive turning to starboard and starboard rail down |
| 5, 6, 7 | Force-magnitude-weighted position in m, zero for an unloaded sail |
| 8 through 55 | Pressure differences in Pa. Index = 8 + 6 × row + column. Rows run from foot to head, columns from luff to leech. Positive acts toward the side on which the sail is set |

Absolute indices 112 to 114 give the point on the resultant central axis closest to the combined load centroid in m. At resultant magnitudes of 1 N or less the centroid is returned. Index 115 gives the combined pitch moment in N m, positive bow down in this convention.

The external position and force tuples use forward, starboard, up. The internal geometry uses aft, starboard, up. For a numerical cross product of the external tuples r and F, the moment components are (−heel, pitch, yaw). This ordering is important when checking the residual couple.

## C caller contract

Pass non-overlapping, valid, aligned arrays of initialized doubles. Keep input alive and output exclusively writable during the synchronous call. The length arguments count doubles. Check the return value before reading output.

| Code | Meaning |
| --- | --- |
| 0 | Success |
| −1 | Null pointer or incorrect count |
| −2 | Nonfinite input or fraction outside the ABI tolerance |
| −3 | Singular or nonfinite pivot |
| −4 | Nonfinite result |

The historical ABI permits fractions up to 1.000001 for numerical tolerance. The safe Rust wrapper enforces 0 through 1 inclusive.

```sh
cargo build --offline --release --locked
cc -std=c11 -Iinclude examples/load.c -Ltarget/release -lslmar_sail -lm -o load
LD_LIBRARY_PATH=target/release ./load
```

The example assumes Linux and Cargo's default target directory.

## Parameterised rig interface

`slmar_rig_v2(rig, 6, input, 9, output, 116)` takes an additional array of six positive finite doubles. Use main span, main root chord, genoa root chord, forestay run, forestay rise (all m) and air density (kg/m³), in that order. The current grid is fixed at 8 × 6 per sail. Case and output units, sign conventions and error codes match the first interface. The geometry is part of the cache key.

The exchange convention places the main tack 0.5 m forward of the origin and 2 m above it. The genoa tack is a further forestay run forward at 1 m above the origin. Luff length follows the run and rise. Prescribed main and genoa camber fractions are 0.06 and 0.08. The rig file cannot specify arbitrary sail shapes. The earlier fixed-geometry interface remains available for replay.
