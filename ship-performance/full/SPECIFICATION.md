# Full ship performance model

**Draft engineering specification** · [Model and evidence](README.md) · [Theoretical view](theoretical-view-full.pdf) · [Contribute](../../CONTRIBUTING.md)

## Operational domain

Steady propulsion at a specified loading in open water. Exclude rapid transients and points outside the independently established fit range.

## Inputs

Use the [fitted JSON format](../format/README.md) with the [full example](../format/full.wmmodel). Supply speed through water in kn, draught in m, wind in m/s, sea and swell heights in m and bearings from the bow in degrees. Supply elapsed hours or ground distance and speed.

## Outputs

Return calm, wind, sea, required and applied power in kW, a limit flag and fuel in t. Interpolate g/kWh at applied brake power divided by rated power. Integrate over time before summing fuel.

## Verification

For [the synthetic examples](../format/README.md#reproduce-the-comparison), verify 1.110 t at half load for two hours. Check the change of slope at the middle load point and the endpoint clamps.

## Validation gate

Freeze every input at forecast issue. Compare with subsequent logs for matching intervals, grouped by forecast horizon. Score departure forecasts separately.

## Review question

How much does fuel error change when every fitted quantity is estimated from earlier passages only? Include units, assumptions, tolerances and a synthetic counterexample with any proposed change.
