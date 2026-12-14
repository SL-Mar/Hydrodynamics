# Synchronous rolling

[**Specification**](SPECIFICATION.md) · [JSON example](example.json) · [Schema](schema.json)

**Theoretical view** · [PDF](theoretical-view-synchronous.pdf) · [LaTeX](theoretical-view-synchronous.tex)

Direct wave excitation can produce a large response near the natural roll frequency. The excitation depends on wave heading and length as well as wave height.

![Linear roll gain plotted against encounter period for two damping ratios](../../figures/roll.svg)

At 12 s, doubling the damping ratio halves the amplification. To convert gain to a roll angle, multiply by the static angle for the applied moment. [Reproduce the comparison](../../figures/README.md#roll-amplification).

## Evidence and limits

Linear response estimate. The damping ratio and effective excitation require observations for the loading condition of interest.

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| IM | [IMO (2007), MSC.1/Circ.1228 · Adverse weather and sea conditions, sections 3.2 and 3.3](https://shp-13383-s3.s3.eu-west-2.amazonaws.com/media/2116/8562/5214/MSC.1-CIRC.1228.pdf) | Text consulted | Distinguishes direct excitation from changes in stability. The circular gives no calibration for the local roll amplitude estimate. |
| RD | [ITTC (2024), 7.5-02-07-04.5 · Estimation of roll damping](https://www.ittc.info/media/11942/75-02-07-045.pdf) | Text consulted | Use decay or forced-roll data to estimate damping at the relevant amplitudes before choosing a constant damping ratio. |
| 40 | [Kawahara, Maekawa and Ikeda (2011) · Simplified roll damping and its limits](https://doi.org/10.1007/978-94-007-1482-3_26) | Record only | Check the vessel and loading against the scope of any empirical damping correlation. |
| 41 | [Yasukawa, Sakuno and Yoshimura (2019) · Roll coupling in manoeuvring](https://doi.org/10.1007/s00773-019-00625-4) | Record only | A comparison for turns where the one-axis oscillator omits the feedback of heel on horizontal motion. |

## Next test

Can independent roll-decay data and a directional wave record reproduce the measured peak and width of the response?

[Rolling model](../README.md) · [All models](../../README.md#catalogue)
