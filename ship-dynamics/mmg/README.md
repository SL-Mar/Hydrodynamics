# MMG manoeuvring

[**Specification**](SPECIFICATION.md) · [JSON example](example.json) · [Schema](schema.json)

**Theoretical view** · [PDF](theoretical-view-mmg.pdf) · [LaTeX](theoretical-view-mmg.tex)

Hull, propeller, rudder and external loads determine surge, sway and yaw. The reference explains the inertia conventions and four-quadrant option used in Bridge.

![Water and ground tracks of a prescribed starboard turn in an eastward current](../../figures/turn.svg)

The heading returns to north after ten minutes. The current has carried the ship 300 m east. This [kinematic illustration](../../figures/README.md#current-during-a-turn) prescribes the motion independently of the MMG forces. See also the [Barcelona simulator views](../../figures/README.md#barcelona).

## Evidence and limits

The implementation is private. Hull coefficients, steering response and propeller behaviour must be checked for each vessel. No complete vessel validation is included here.

## State of the art

Numbers follow the Lab’s NAVMAR literature review of 13 December 2026. Letters mark additional sources. The access column records what the review or supplement consulted. Each PDF links these sources to the relevant equations.

| Key | Source | Access | Role |
| --- | --- | --- | --- |
| 3 | [Yasukawa and Yoshimura (2015) · MMG standard method for ship manoeuvring predictions](https://doi.org/10.1007/s00773-014-0293-y) | Text consulted | Basis for separating hull, rudder and propeller loads. Compare reference points and added-mass terms before transferring coefficients to the diagonal equations. |
| 2 | [Yang and el Moctar (2025) · Four-quadrant forward and backward manoeuvres](https://doi.org/10.1016/j.apor.2025.104779) | Abstract only | A comparison for reversal and sternway. The thrust map and blending rules in Bridge require their own checks. |
| 1 | [Tonelli and Quadvlieg (2026) · Unified damping model for ship hull manoeuvring](https://doi.org/10.1016/j.oceaneng.2026.127744) | Abstract only | Candidate alternative for the transition to large drift angles. The strip equation shown here describes a local cross-flow approximation. |
| 7 | [Tonelli and Quadvlieg (2026) · Corrigendum to the unified damping model](https://doi.org/10.1016/j.oceaneng.2026.128880) | Record only | Read the correction together with [1] before using any published coefficients or equations. |
| 70 | [Xu and Guedes Soares (2025) · System identification for surface ships](https://doi.org/10.1007/s11804-025-00681-w) | Text consulted | Separate identification manoeuvres from the independent trials used to evaluate a fitted model. |

## Next test

Can one coefficient set reproduce turning, zigzag and reversal tests using the measured rudder and shaft histories?

[Ship dynamics model](../README.md) · [All models](../../README.md#catalogue)
