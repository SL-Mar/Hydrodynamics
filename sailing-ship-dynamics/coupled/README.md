# Coupled sailing ship dynamics

[**Specification**](SPECIFICATION.md) · [JSON example](example.json) · [Schema](schema.json)

**Theoretical view** · [PDF](theoretical-view-coupled.pdf) · [LaTeX](theoretical-view-coupled.tex)

Sail loads drive the hull. Keel and rudder forces, drag, righting and damping determine the resulting motion and the next apparent wind.

![Mainsheet, genoa sheet, heel, speed, apparent wind angle, drive and side force for two trim strategies as heading changes](../../figures/trim.png)

The [Rovinj simulator comparison](../../figures/README.md#rovinj) follows two trim strategies through a full turn. Read each column at the same heading. The two runs may reach it at different times.

## Evidence and limits

Coupled prototype with planar motion and heel. The righting arm is approximate. No independent full-motion validation is claimed.

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| 47 | [Keuning, Vermeulen and de Ridder (2005) · Manoeuvring and tacking a sailing yacht](https://doi.org/10.5957/csys-2005-012) | Abstract only | Compare the transient speed loss and change of heading through a tack as well as steady equilibrium. |
| 55 | [Keuning and Verwerft (2009) · Side force on keel and rudder](https://doi.org/10.5957/csys-2009-002) | Abstract only | A comparison for appendage loads. The finite-span lift slope here simplifies hull and foil interaction. |
| 62 | [Angelou and Spyrou (2017) · Course stability and yacht manoeuvring](https://doi.org/10.5957/jst.2017.06) | Abstract only | Compare the yaw response to heel and changes of course. A steady speed check alone cannot constrain these effects. |
| 65 | [Kerdraon et al. (2020) · Six-degree-of-freedom dynamic velocity prediction](https://doi.org/10.1016/j.oceaneng.2020.107668) | Record only | A higher-dimensional comparison for the motions omitted from the planar and heel equations. |
| 74 | [Horel (2022) · Benchmarks and databases for sailing vessels](https://doi.org/10.5957/jst/2022.7.3.52) | Abstract only | A starting point for selecting independent experiments. Confirm which channels were measured before judging a force or motion prediction. |
| 53 | [Keuning and Sonnenberg (1999) · Delft systematic yacht hull series](https://doi.org/10.5957/csys-1999-014) | Abstract only | Reference for the upright resistance curve. Check Froude number indexing and hull proportions before extrapolating. |

## Next test

Can measured trim, wind and loading reproduce the observed time histories of leeway, heel and speed through a tack?

[Sailing ship dynamics models](../README.md) · [All models](../../README.md#catalogue)
