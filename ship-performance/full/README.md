# Full ship performance model

[**Specification**](SPECIFICATION.md) · [Model file format](../format/README.md) · [Synthetic .wmmodel](../format/full.wmmodel)

**Theoretical view** · [PDF](theoretical-view-full.pdf) · [LaTeX](theoretical-view-full.tex)

Estimate calm-water power, wave effects and load-dependent specific fuel consumption from onboard records. Shaft measurements need a known power basis.

## Evidence and limits

**Published walk-forward evidence** · Sebastien M. Laignel, [Maritime weather routing: does the counterfactual voyage really exist?](https://www.linkedin.com/pulse/maritime-weather-routing-does-counterfactual-voyage-really-laignel-zzizf/), LinkedIn, 31 October 2026, Test 1.

The author retained each forecast as issued and scored it against subsequent log entries for the route actually sailed. The comparison covers main-engine fuel and distance made good, mainly at short lead times.

**Scope** · The case study evaluates the forecasting system in operation. It does not isolate a particular revision of the ship model. Arrival time was excluded because the endpoints differed. The comparison cannot establish savings on an alternative route.

**Validation gate** · Whole-passage forecasts frozen at departure still require separate scoring across successive passages. A separate retrospective fit could use later observations and does not count towards this gate.

**Confidentiality** · The public article is the evidence reference. Vessel-specific results, logs, fitted coefficients and identifiers remain private.

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| 28 | [Liu and Papanikolaou (2020) · Added resistance at arbitrary wave headings](https://doi.org/10.1016/j.oceaneng.2020.107357) | Record only | Compare the directional response with the three fitted sea terms. Their heading weights and swell split are local approximations. |
| 31 | [Mittendorf et al. (2023) · Added resistance from fleet monitoring data](https://doi.org/10.1016/j.oceaneng.2023.113892) | Abstract only | A reference for comparing wave estimates with onboard observations. The SL-Mar passage scores come from a separate study. |
| 30 | [Mittendorf et al. (2022) · Uncertainty in semi-empirical wave resistance](https://doi.org/10.1016/j.oceaneng.2022.111040) | Abstract only | Compare errors by sea state and heading. A passage mean can mask a directional bias. |
| IT | [ITTC (2024), 7.5-04-01-01.1, Rev. 08 · Speed and power trials](https://www.ittc.info/media/11972/75-04-01-011.pdf) | Text consulted | Use the trial procedure to check power definitions, measurements and corrections. The retrospective passage fit follows a different protocol. |
| 43 | [Blendermann (1994) · Identification of wind loads on ships](https://doi.org/10.1016/0167-6105%2894%2990067-1) | Record only | A broader wind-load model for comparison. The scalar axial approximation here omits lateral force and yaw. |

## Next test

How accurately do forecasts frozen at departure predict fuel and duration on successive unseen passages with matching endpoints?

[Ship performance models](../README.md) · [All models](../../README.md#catalogue)
