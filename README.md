# SL-Mar Hydrodynamics

Eight models for ship performance, rolling, manoeuvring and sailing. Each **Theoretical view** explains the physics, assumptions and limits.

[Development log](#development-log) · [Model catalogue](#catalogue) · [Collected PDF](theoretical-view.pdf) · [LaTeX source](theoretical-view.tex) · [Rust sail solver](sailing-ship-dynamics/sail-aerodynamics/solver/) · [Verification](#verification)

<table>
<tr>
  <th width="50%"><a href="figures/README.md#barcelona">Barcelona · Tanker berthing</a></th>
  <th width="50%"><a href="figures/README.md#rovinj">Rovinj · Sailing close-hauled</a></th>
</tr>
<tr>
  <td><img src="figures/barcelona.png" alt="Tugs assisting a tanker at berth 32G in the Barcelona simulation"></td>
  <td><img src="figures/rovinj.png" alt="Pressure differences on the sails of a close-hauled yacht in the Rovinj simulation"></td>
</tr>
</table>

[SLMar Bridge gallery](figures/README.md) · [Watch the tanker approach](https://www.youtube.com/watch?v=eGxvuttmwak) · [Watch the Elan 333 at Rovinj](https://www.youtube.com/watch?v=tIIffaT4uus)

## Development log

### 16 December 2026 · Rust sail solver 0.3.0-demo.2

**[From sail pressure to boat speed](sailing-ship-dynamics/sail-aerodynamics/ac33/README.md)** follows two SLMar Bridge manoeuvres and asks how to test the physics behind them.

| [Rovinj tack · 32 s](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-tack.mp4) | [Rovinj gybe · 35 s](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-gybe.mp4) |
| --- | --- |
| [![Loaded sails before the tack](figures/rovinj-tack.jpg)](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-tack.mp4) | [![Loaded sails on the first reach](figures/rovinj-gybe.jpg)](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-gybe.mp4) |

The [Rust update](sailing-ship-dynamics/sail-aerodynamics/solver/CHANGELOG.md) adds an external geometry interface, optional rigid loading, camber-based tack estimation and area-weighted sail interaction. Existing callers retain the flexible behaviour seen in the [recordings](figures/README.md#rovinj-manoeuvres).

* **Gate 1 · Sail pressure.** The updated model reduced the root mean square error in pressure coefficient difference from 1.063 to 0.733 at tunnel scale on one AC33 trim. Three signs remain wrong. [Reproduce the comparison](sailing-ship-dynamics/sail-aerodynamics/ac33/README.md#reproduce-the-comparison).
* **Gate 2 · Boat speed.** [Recreate each yacht’s polar](sailing-ship-dynamics/sail-aerodynamics/polars/README.md) with its own hull, appendages, loading and sail plan. Zvezda still lacks a matched independent polar.

## Engineering studies

SL Mar provides vessel-specific hydrodynamic modelling, calibration, simulation and software integration. For a study, send the vessel type, the question you need answered and the data available. Please keep vessel records private.

[contact@slmar.co](mailto:contact@slmar.co) · [slmar.co](https://slmar.co/)

## Reproducible examples

| [Propulsion power](ship-performance/reduced/README.md) | [Roll amplification](rolling-model/synchronous/README.md) |
| :---: | :---: |
| ![Calm-water demand reaches 3 MW at 10 knots](figures/power.svg) | ![At a 12 second encounter period the roll gain falls from 10 to 5 when damping doubles](figures/roll.svg) |
| [**Turning in current**](ship-dynamics/mmg/README.md) | [**Sail pressure**](sailing-ship-dynamics/sail-aerodynamics/README.md) |
| ![A prescribed ten-minute turn ends 300 metres east of the start](figures/turn.svg) | ![Signed pressure differences on the mainsail and genoa from the Rust example](figures/pressure.svg) |

[Rebuild the four figures](figures/README.md#reproduce-the-figures) from the synthetic examples and the Rust sail solver. The turn uses a prescribed yaw rate. The [current evidence](#current-evidence) describes what has been tested for each model.

## Contribute a ship model

[**Choose a specification and download a template**](CONTRIBUTING.md#model-files) · [Check a file](CONTRIBUTING.md#check-a-file) · [Run a solver](ADAPTERS.md) · [Send a contribution](CONTRIBUTING.md#send-a-contribution)

The [WindMar examples](ship-performance/format/README.md) use the fitted JSON format. The six other templates are draft exchange formats for engineering review. You can copy, modify and check all eight locally for evaluation. See [access and reuse](LICENSES.md) for the scope of the Rust licence and other uses.

## Catalogue

The **validation gate** describes the evidence required for acceptance. [Current evidence](README.md#current-evidence) is reported separately.

| Model family | Model | Specification | Theoretical view | Solver | Validation gate |
| --- | --- | --- | --- | --- | --- |
| [Ship performance models](ship-performance/README.md) | [Reduced](ship-performance/reduced/README.md) | [**0.1.0**](ship-performance/reduced/SPECIFICATION.md) | [PDF](ship-performance/reduced/theoretical-view-reduced.pdf) · [LaTeX](ship-performance/reduced/theoretical-view-reduced.tex) | Private | Walk-forward validation |
|  | [Full](ship-performance/full/README.md) | [**Draft**](ship-performance/full/SPECIFICATION.md) | [PDF](ship-performance/full/theoretical-view-full.pdf) · [LaTeX](ship-performance/full/theoretical-view-full.tex) | Private | Walk-forward validation |
| [Rolling model](rolling-model/README.md) | [Synchronous](rolling-model/synchronous/README.md) | [**Draft**](rolling-model/synchronous/SPECIFICATION.md) | [PDF](rolling-model/synchronous/theoretical-view-synchronous.pdf) · [LaTeX](rolling-model/synchronous/theoretical-view-synchronous.tex) | Private | Inertial measurements at sea |
|  | [Parametric](rolling-model/parametric/README.md) | [**Draft**](rolling-model/parametric/SPECIFICATION.md) | [PDF](rolling-model/parametric/theoretical-view-parametric.pdf) · [LaTeX](rolling-model/parametric/theoretical-view-parametric.tex) | Private | Inertial measurements at sea |
| [Ship dynamics model](ship-dynamics/README.md) | [MMG](ship-dynamics/mmg/README.md) | [**Draft**](ship-dynamics/mmg/SPECIFICATION.md) | [PDF](ship-dynamics/mmg/theoretical-view-mmg.pdf) · [LaTeX](ship-dynamics/mmg/theoretical-view-mmg.tex) | Private | Pilot assessment and high-frequency AIS |
|  | [Integrated](ship-dynamics/integrated/README.md) | [**Draft**](ship-dynamics/integrated/SPECIFICATION.md) | [PDF](ship-dynamics/integrated/theoretical-view-integrated.pdf) · [LaTeX](ship-dynamics/integrated/theoretical-view-integrated.tex) | Planned | Pilot assessment and high-frequency AIS |
| [Sailing ship dynamics models](sailing-ship-dynamics/README.md) | [Sail aerodynamics](sailing-ship-dynamics/sail-aerodynamics/README.md) | [**Draft**](sailing-ship-dynamics/sail-aerodynamics/SPECIFICATION.md) | [PDF](sailing-ship-dynamics/sail-aerodynamics/theoretical-view-sail-aerodynamics.pdf) · [LaTeX](sailing-ship-dynamics/sail-aerodynamics/theoretical-view-sail-aerodynamics.tex) | [slmar-sail 0.3.0-demo.2](sailing-ship-dynamics/sail-aerodynamics/solver/) | Skipper trim assessment and measured loads |
|  | [Coupled motion](sailing-ship-dynamics/coupled/README.md) | [**Draft**](sailing-ship-dynamics/coupled/SPECIFICATION.md) | [PDF](sailing-ship-dynamics/coupled/theoretical-view-coupled.pdf) · [LaTeX](sailing-ship-dynamics/coupled/theoretical-view-coupled.tex) | Private | Skipper manoeuvres and measured motion |

Only the Rust sail solver is included. It calculates pressures, forces and moments. The coupled model also needs hull forces, righting moments and a motion solver to predict speed, heel and leeway.

## From prediction to feedback

![Model and operating conditions feed a solver. Predictions are displayed and compared with measured ship data. Only an approved revision returns to the model.](performance-loop.svg)

The **model** relates speed to power demand. The **solver** finds the speed the ship can sustain in the specified weather. The **rendering engine** displays the result.

Compare the underlying prediction with the observation for the same interval. Check timing, units, loading and weather before revising the model. WindMar changes require walk-forward validation.

## Validation gates

Before a run, record the model and solver versions, operating conditions, withheld cases, scoring criteria and tolerances. Report failures as well as successes.

### Ship performance models

Freeze the model using only information available before each departure. Score the next unseen passage for fuel and duration, then advance the window. Apply this to both reduced and full models. A hindsight replay can explain an error but cannot establish forecast accuracy.

### Rolling model

Compare predictions with synchronised inertial sensor measurements during a passage. Record loading, speed, heading and sea state. For synchronous roll, compare period and amplitude. For parametric roll, assess onset, growth and decay, including false alarms.

### Ship dynamics model

Have pilots assess handling in repeatable manoeuvres. Compare track, speed and turn timing against independent high-frequency AIS observations. Record sampling intervals and gaps. Where AIS cannot resolve the response, use time-aligned onboard measurements or leave that test open.

### Sailing ship dynamics models

Have skippers repeat defined trim changes and manoeuvres. Record wind and control inputs, then compare speed, heel and leeway through each manoeuvre. Assess the sail pressure calculation separately against measured pressures or loads.

## Current evidence

**Reduced performance** · [Synthetic verification](ship-performance/reduced/validation/0.1.0/REPORT.md). The public material covers a fixed set of fictional coefficients. Passage results are withheld.

**Full performance** · [Published walk-forward case study](https://www.linkedin.com/pulse/maritime-weather-routing-does-counterfactual-voyage-really-laignel-zzizf/). Forecasts frozen at each update were checked against later logs for fuel and distance made good. The [evidence](ship-performance/full/README.md#evidence-and-limits) covers mainly short lead times. The departure forecast gate remains open.

**Rolling and ship dynamics** · No passing assessment is documented here. The integrated dynamics model remains a proposal.

**Sailing** · [Numerical checks](sailing-ship-dynamics/sail-aerodynamics/solver/VALIDATION.md) cover the Rust solver. The [AC33 comparison](sailing-ship-dynamics/sail-aerodynamics/ac33/) uses digitised pressure differences for one trim. Measured rig loads and skipper assessments of coupled motion remain outstanding.

## Verification

These checks test the calculations. Physical validation requires independent observations.

<details>
<summary>Run the Rust solver and its offline checks</summary>

Use Linux with Rust and Cargo 1.89 or later, Python 3.10 or later and a C11 compiler.

```sh
cd sailing-ship-dynamics/sail-aerodynamics/solver
cargo run --offline --locked --release --example loads
python3 verify.py
```

[Source](sailing-ship-dynamics/sail-aerodynamics/solver/src/) · [Examples](sailing-ship-dynamics/sail-aerodynamics/solver/examples/) · [Test protocol](sailing-ship-dynamics/sail-aerodynamics/solver/VALIDATION.md) · [Credits](sailing-ship-dynamics/sail-aerodynamics/solver/SOURCES.md)

</details>

<details>
<summary>Compare the ten reduced performance cases</summary>

Run from the repository root with Python 3.10 or later.

```sh
python3 ship-performance/reduced/template/verify.py
```

The `current` row in [inputs.csv](ship-performance/reduced/template/inputs.csv) specifies 10 kn through water and 8 kn over ground over 20 NM. Its row in [expected.csv](ship-performance/reduced/template/expected.csv) gives 3,000 kW for 2.5 hours and 1.350 t of fuel.

[All ten cases side by side](ship-performance/reduced/template/README.md) · [Operational domain](ship-performance/reduced/SPECIFICATION.md#operational-domain) · [Study procedure](ship-performance/reduced/validation/PROCEDURE.md)

</details>

<details>
<summary>Read the references and build the theoretical views</summary>

Numbered citations follow the Lab’s 74-reference NAVMAR review, *Naval hydrodynamics for the ship and yacht simulators* (13 December 2026). Letters identify additional sources. Each bibliography indicates whether the reviewer consulted the text, abstract or bibliographic record.

With TeX Live, run `latexmk -pdf theoretical-view.tex` in the repository root. Each model’s LaTeX file also builds independently.

</details>

---

[How to contribute](CONTRIBUTING.md) · [Access and reuse](LICENSES.md)
