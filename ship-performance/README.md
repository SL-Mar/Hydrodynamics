# Ship performance models

[**Model file specification**](format/README.md) · [JSON Schema](format/fitted.schema.json) · [Reduced](format/reduced.wmmodel) · [Full](format/full.wmmodel)

Both models start with power demand through water. They differ in the measurements used to identify resistance and fuel consumption.

| Model | Theoretical view | Scope |
| --- | --- | --- |
| [Reduced ship performance model](reduced/README.md) | [PDF](reduced/theoretical-view-reduced.pdf) · [LaTeX](reduced/theoretical-view-reduced.tex) | Profile 0.1.0, synthetic checks and walk-forward protocol |
| [Full ship performance model](full/README.md) | [PDF](full/theoretical-view-full.pdf) · [LaTeX](full/theoretical-view-full.tex) | [Walk-forward case study and limits](full/README.md#evidence-and-limits) |

| Variant | Origin of coefficients | Evidence available |
| --- | --- | --- |
| [Reduced](reduced/README.md) | Generated from eleven values. Two field values can be updated from noon reports | Walk-forward. Use the previous five closed passages and score the next |
| [Full](full/README.md) | Fitted to detailed onboard records | Compare forecasts frozen at each update with later logs for fuel and distance made good |

A comparison of the two models requires forecasts issued at the same time and scored over the same intervals.

[All models](../README.md#catalogue)
