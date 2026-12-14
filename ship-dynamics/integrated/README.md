# Integrated ship dynamics model

[**Specification**](SPECIFICATION.md) · [JSON example](example.json) · [Schema](schema.json)

**Theoretical view** · [PDF](theoretical-view-integrated.pdf) · [LaTeX](theoretical-view-integrated.tex)

The proposed architecture extends the Rust sail solver’s separation of applied loads from vessel motion. Each component would report loads at a defined point in a common frame.

## Evidence and limits

Proposed formulation. MMG remains in use. The kinetic energy argument assumes constant inertia and still water. A sheared current also requires treatment of fluid acceleration.

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| FO | [Fossen, Marine Craft Model · Matrix equations and energy properties](https://fossen.biz/html/marineCraftModel.html) | Text consulted | The mass symmetry and skew-symmetry conditions give the power identity in still water. |
| 33 | [Fossen (2005) · Unified state-space model of a ship in a seaway](https://doi.org/10.1142/S0218127405013691) | Abstract only | A framework for extending the planar balance to include wave response and memory. |
| 32 | [Lee et al. (2021) · Two-time-scale manoeuvring in waves](https://doi.org/10.3390/jmse9070700) | Text consulted | A comparison for separating oscillatory loads from slower changes in track. The proposed balance still needs a wave force model. |
| 26 | [Shigunov et al. (2018) · International benchmark on manoeuvrability in waves](https://doi.org/10.1016/j.oceaneng.2018.07.031) | Text consulted | Candidate independent turning tests once wave loads are available. No benchmark result is claimed here. |
| 70 | [Xu and Guedes Soares (2025) · System identification for surface ships](https://doi.org/10.1007/s11804-025-00681-w) | Text consulted | Separate identification manoeuvres from the independent trials used to evaluate a fitted model. |

## Next test

Can the candidate conserve kinetic energy in a load-free test and remove energy under passive drag as the time step decreases?

[Ship dynamics model](../README.md) · [All models](../../README.md#catalogue)
