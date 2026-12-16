# Sail aerodynamics

[**Specification**](SPECIFICATION.md) · [JSON example](example.json) · [Schema](schema.json)

**Theoretical view** · [PDF](theoretical-view-sail-aerodynamics.pdf) · [LaTeX](theoretical-view-sail-aerodynamics.tex)

The Rust solver estimates the pressure difference on a mainsail and genoa, then integrates the panel loads into forces and moments.

![Pressure differences from the Rust loads example, with the head of each sail at the top](../../figures/pressure.svg)

The [loads example](solver/examples/loads.rs) returns 436 N forward and 1,798 N to port. [Reproduce the pressure map](../../figures/README.md#sail-pressure) or [see trim changes during a simulated turn](../../figures/README.md#rovinj).

## Rust solver

[slmar-sail 0.3.0-demo.2](solver/) · [Source code](solver/src/) · [Run the examples](solver/examples/) · [Offline verification](solver/VALIDATION.md) · [Apache 2.0](solver/LICENSE)

The solver receives the rig state and apparent airflow and returns pressure samples, forces and moments. The host advances the boat and updates the apparent wind. The [coupled motion model](../coupled/README.md) describes that step.

## Evidence and limits

The kernel has numerical checks, a swept-wing comparison and an [AC33 pressure comparison](ac33/README.md) using external geometry. No measured pressure distribution on the operating rig is included. This calculation alone cannot predict yacht speed or heel.

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| VL | [Wieczorek and Gruszczyński, pySailingVLM · Vortex-lattice theory](https://orgsailingvlm.github.io/vlmbook/chapters/description/theory.html) | Text consulted | Reference for the influence matrix and no-penetration condition. The pressure cap, wake geometry and separation blend are specific to the Rust solver. |
| 52 | [Masuyama et al. (2009) · Sail shapes and upwind performance](https://doi.org/10.1007/s00773-009-0056-3) | Record only | A potential comparison where measured sail geometry and inflow are available. Match the rig and trim before comparing loads. |
| 60 | [Persson, Larsson and Finnsgård (2024) · Unsteady sail aerodynamics by indicial response](https://doi.org/10.1016/j.oceaneng.2024.117311) | Abstract only | A method for studying time lag in sail loads. The fixed wake here omits that history. |
| 74 | [Horel (2022) · Benchmarks and databases for sailing vessels](https://doi.org/10.5957/jst/2022.7.3.52) | Abstract only | A starting point for selecting independent experiments. Confirm which channels were measured before judging a force or motion prediction. |

## Next test

With the main held fixed, how does a change in genoa trim affect the measured pressure field on both sails?

[Sailing ship dynamics models](../README.md) · [All models](../../README.md#catalogue)

[From sail pressure to boat speed](ac33/README.md) follows the Rovinj tack and gybe through two validation gates. [Gate 2](polars/README.md) defines a matched whole-boat polar comparison and includes an offline scorer.
