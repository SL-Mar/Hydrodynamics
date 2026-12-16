# SLMar Sail

A small Rust library that estimates the pressure difference across two sails and integrates it into forces and moments. This edition uses an invented demonstration rig and synthetic inputs. Experimental release 0.3.0-demo.2, licensed under [Apache-2.0](LICENSE).

## Why resolve the sail surface?

A sailor easing the genoa can change the loading of the mainsail as well. A single colour per sail hides where the load moves. This kernel returns 48 pressure samples per sail and uses the same panel forces to calculate drive, side force, vertical force and moments. A caller can draw the pressure field, compare sheet settings and inspect the resulting loads on the boat.

The host supplies the actual boom and clew angles, apparent airflow and motion at one instant. It owns time integration, rig dynamics, hull response and controls. Keeping that boundary explicit lets a user test a force calculation independently of the motion model. There is no dependency on Unreal Engine, a proprietary simulator or an external numerical library.

[Run with a JSON rig](../../../ADAPTERS.md) · [Parameterised interface](ABI.md#parameterised-rig-interface)

## Try it

Use Rust 1.89 or newer with Cargo. There are no external Cargo dependencies.

```sh
cargo run --offline --locked --release --example loads
cargo test --offline --locked --release
cargo doc --offline --locked --no-deps --open
```

With both sails full, boom and clew at −12°, and apparent air velocity of −7 m/s forward and −4 m/s starboard, the example gives **436.358 N forward, 1798.421 N to port and 157.948 N up** at zero heel. It prints two pressure grids from head to foot. See the [Rust example](examples/loads.rs), [C example](examples/load.c), [interface and sign conventions](ABI.md) and [model description](MODEL.md).

## Prescribed shapes and twist

`solve(input)` retains the flexible demonstration rig. To use the spanwise camber sign for the wake and pressure, enable `camber_tack`. This also weights coupling by the attached area of each sail. The two `rigid` flags independently disable luffing for prescribed shapes. Separation still applies.

```rust
use slmar_sail::{solve_configured, Input, PressureOptions};

let options = PressureOptions { camber_tack: true, rigid: [true, false] };
let state = Input {
    main_fraction: 1.0, genoa_fraction: 1.0, boom_deg: -10.0, clew_deg: -15.0,
    forward_mps: -7.0, starboard_mps: -3.0, ..Input::default()
};
let loads = solve_configured(state, options).unwrap();
assert!(loads.main.force_n[0].is_finite());
```

For external shapes use `solve_grid(state, &points, options)` or the [binary example](examples/README.md#external-grid). It takes a sampled surface for each sail and returns the same 8 × 6 pressure layout and integrated loads as the demonstration. See [model assumptions](MODEL.md#optional-pressure-settings).

## How far has it been validated?

**Numerical verification, with one cross-code wing benchmark.** We have not established the accuracy of pressures or manoeuvring predictions against measurements on the yacht.

| Evidence | Result | What it establishes |
| --- | --- | --- |
| Synthetic sweep | 144 states × 116 outputs matched on the tested Linux build | Regression against this example geometry |
| Panel integration | Three rig states, independent reconstruction | Consistency between pressure fields, forces and moments |
| Swept wing | Matched wake gives lift coefficient 0.240113. Stock influence matrix with a straight wake gives 0.241296 | Agreement for a specific test geometry depends on the wake and vortex core |
| Mesh sensitivity | 3.20% to 6.99% difference between 96 and 384 panels in six cases | Discretisation matters. The fine grid is another approximation |
| Three upstream suites | 89/89 enabled tests on one clean run, 88/89 on another | A CN-AeroModels rotor optimisation test was inconsistent. See the [failure record](validation/rotor-repeats.csv) |

Run the complete **offline** Rust and numerical checks from this package directory on Linux with Python 3.10+, Rust, Cargo and a C compiler.

```sh
python3 verify.py
```

The [test protocol](VALIDATION.md) gives the tolerances, data provenance, separate upstream reproduction procedure and unresolved questions. The two CSV fixtures contain synthetic solver states and their reference outputs. They contain no measurements from vessels.

## Relationship to other software

SLMar Sail is an independent implementation. The three projects below informed the design. None is built into this library.

* [pySailingVLM](https://github.com/orgSailingVLM/pySailingVLM) informed the vortex lattice and pressure calculation. A separate swept-wing fixture compares with its results.
* [CN-AeroModels](https://gitlab.com/lheea/CN-AeroModels) informed the treatment of sail interaction and load aggregation. Its original tests exercise its own models.
* [xWASP_CN](https://gitlab.com/lheea/xwasp_cn) informed the separation of load calculation and ship equilibrium. Its original tests use xdyn.

See [credits and source versions](SOURCES.md). This package contains the sail load kernel only. The sheet controller used in the reinforcement learning study, boat dynamics, proprietary assets and renderer are outside its scope.

## Intended use

Research, numerical comparisons and simulator development. The built-in geometry represents one fictional rig. External shapes require independent checks of scale and panel quality. Luffing and separated flow are estimated. The calculated pressures and moments are unsuitable for structural design, operational trim advice or certified training assessments without further validation.
