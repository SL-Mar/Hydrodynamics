# Verification and validation procedure

**Procedure 0.1.0** · [Reduced performance profile 0.1.0](../SPECIFICATION.md)

## A. Public numerical verification

From the repository root run `python3 ship-performance/reduced/template/verify.py`. Use Python 3.10+ and the standard library. The [fixture guide](../template/README.md) specifies how to check another implementation.

Check the case inventory, all seven numeric outputs and the status field. Reject a missing or duplicate case, nonfinite value, status mismatch or absolute error greater than 1e-8 in the field's units. Record every mismatch, including the case ID, field and both values. This checks only the fixed-coefficient equations at the supplied points.

## B. Physical validation protocol

Agree acceptance thresholds, an operating domain, forecast horizons and exclusion rules before scoring. Preserve the forecast inputs, model version and issuance time privately. Fit only on the preceding five completed passages. Score the next unseen passage once and move forward.

Compare fuel and duration between common endpoints. Report signed errors, mean absolute percentage error with equal weight per passage, uncertainty and failures by loading condition. Evaluate short-lead updates separately from departure forecasts. Allow no later weather, inferred orders or observed fuel into a frozen forecast.

Keep operational evidence outside this distribution. Record which quantities could be independently checked.
