# Reduced ship performance model

[**Specification**](SPECIFICATION.md) · [Model file format](../format/README.md) · [Synthetic .wmmodel](../format/reduced.wmmodel)

**Theoretical view** · [PDF](theoretical-view-reduced.pdf) · [LaTeX](theoretical-view-reduced.tex)

**Model profile 0.1.0** · Eleven parameters · Steady ahead operation

Estimate propulsion brake power and fuel at a specified speed through water, draught and weather. The model uses a common power law for laden and ballast operation.

![Synthetic speed and power curve for the calm case at 8 m draught](../../figures/power.svg)

At 13 kn the example requires 6,591 kW. The 6,000 kW limit leaves a 591 kW shortfall. [Reproduce the curve](../../figures/README.md#power-demand).

| Question | Read or run |
| --- | --- |
| Where does the comparison apply? | [Operational domain](SPECIFICATION.md#operational-domain) |
| What does the model compute? | [Equations and conventions](SPECIFICATION.md) |
| Can I check my implementation? | Run `python3 template/verify.py` or [submit a local results CSV](template/README.md) |
| How should the next passage be withheld? | [Procedure](validation/PROCEDURE.md) |
| Which checks have been run? | [Report for 0.1.0](validation/0.1.0/REPORT.md) |

The [public verification report](validation/0.1.0/REPORT.md) covers numerical checks only. Physical evidence remains private.

The [verification example](template/README.md) starts from fictional coefficients. The coefficient generator, vessel model and engine log remain private. We welcome [independent comparisons](../../CONTRIBUTING.md), especially paired laden and ballast passages.

[Model history](CHANGELOG.md) · [Validation index](validation/README.md) · [Ship performance models](../README.md)

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| HM | [Holtrop and Mennen (1982) · An approximate power prediction method](https://doi.org/10.3233/ISP-1982-2933501) | Record only | The resistance estimate supplies the curve shape. The eleven inputs, two service points and fitting weights belong to the SL-Mar reduction. |
| 28 | [Liu and Papanikolaou (2020) · Added resistance at arbitrary wave headings](https://doi.org/10.1016/j.oceaneng.2020.107357) | Record only | Compare the directional response with the three fitted sea terms. Their heading weights and swell split are local approximations. |
| 30 | [Mittendorf et al. (2022) · Uncertainty in semi-empirical wave resistance](https://doi.org/10.1016/j.oceaneng.2022.111040) | Abstract only | Compare errors by sea state and heading. A passage mean can mask a directional bias. |
| 31 | [Mittendorf et al. (2023) · Added resistance from fleet monitoring data](https://doi.org/10.1016/j.oceaneng.2023.113892) | Abstract only | A reference for comparing wave estimates with onboard observations. The SL-Mar passage scores come from a separate study. |
| 43 | [Blendermann (1994) · Identification of wind loads on ships](https://doi.org/10.1016/0167-6105%2894%2990067-1) | Record only | A broader wind-load model for comparison. The scalar axial approximation here omits lateral force and yaw. |

## Next test

Can one draught correction reproduce both laden and ballast fuel demand across loading conditions?

[Ship performance models](../README.md) · [All models](../../README.md#catalogue)
