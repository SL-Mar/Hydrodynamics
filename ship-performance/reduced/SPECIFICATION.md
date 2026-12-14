# Reduced ship performance specification

**Model profile 0.1.0** · Fixed-speed propulsion demand and fuel

## Operational domain

Use for steady ahead passage segments in open water, with a known loading condition, positive speed through water and a defined weather basis. Outputs cover propulsion only. Use separate observations to assess performance at a new loading, hull condition or vessel.

**Evidence range.** The exchange example contains synthetic test points only. No vessel-specific speed, draught, wind or wave range is released. Establish limits separately from independent observations and flag extrapolation before operational use.

Exclude harbour manoeuvres, reversing, ice, shallow-water or bank interaction, and rapid propulsion transients. The model supplies neither roll nor motion safety limits. The fixed-speed example does not model steering, currents across the track, auxiliary consumption or shaft-generator loads. Treat capped demand as an infeasible requested operating point. None of the synthetic boundary cases expands the operational domain.

## Model definition

| Parameters | Input | Unit or convention |
| --- | --- | --- |
| 1, 2 | Length between perpendiculars and beam | m |
| 3, 4 | Laden draught and displacement | m, metric tonnes |
| 5, 6 | Ballast draught and displacement | m, metric tonnes |
| 7, 8 | Maximum continuous rating and corresponding shaft speed | kW, rpm |
| 9 | Specific fuel consumption at service load | g/kWh, constant across loads in this form |
| 10 | Calm-water brake power at a documented service speed and draught | kW, with reference speed in kn and draught in m |
| 11 | Sustained speed in a 4 m head sea at that power | kn, same reference draught |

Values 1 through 9 are fixed during a noon-report calibration. Values 10 and 11 establish the power and wave levels. The service speed and draught locate the reference point. They are required metadata.

The generator fits the calm-water exponents to a theoretical resistance calculation around service speed at ballast, intermediate and laden draughts. Set `a = P10 / (Vref^b Tref^c)`. Choose the head-wave coefficient so demand at the speed given by parameter 11 matches P10 in the 4 m reference head sea with associated wind. The reference wind is `sqrt(4 / 0.0248)` m/s. Do not apply a second slamming penalty to that speed. The theoretical beam-to-head ratio scales the second coefficient. The swell coefficient equals the head coefficient.

The public example begins with supplied coefficients. Recreating the theoretical hull, area estimates or production parameter generator from eleven ship values is outside the interface.

## Operating-point inputs

The [input CSV](template/inputs.csv) describes independent constant-condition legs. There is no state to initialise. All numeric values must be finite. Use positive speed, distance and draught. Supply nonnegative wind speed and heights. A missing swell observation cannot be represented as measured zero.

| Fields | Meaning |
| --- | --- |
| `case` | Unique case identifier |
| `stw_kn`, `sog_kn` | V through water for power, ground speed along the leg for duration, both kn |
| `distance_nm`, `draught_m` | Ground distance in nautical miles, mean draught T in m |
| `wind_mps`, `wind_from_deg` | True wind speed U in m/s and direction of origin |
| `hs_m`, `wave_from_deg` | Total significant wave height H in m and the wave direction used for the wind-sea term |
| `swell_m`, `swell_from_deg` | Swell height S in m, from 0 to H inclusive, and swell direction |

All three directions are **from**, clockwise relative to the bow in [0°, 360°). Subtract heading from a true bearing and wrap once into this range. Convert to radians before evaluating trigonometric functions. Zero indicates a head wind or head sea. Use explicit swell information for these tests.

## Calculation

Use the numerical units shown. In the wind term only, convert V to m/s with `v = 0.514444 V`. Let `h(x) = max(cos(x), 0)`. Angles α, β and γ correspond to wind, waves and swell. With clean reference hull and no added fouling factor, the component powers in kW are

```text
Pcalm  = a V^b T^c
Pwind  = 0.5 ρ Cd A ((U cos(α) + v)^2 − v^2) v / 1000
W²     = max(H² − S², 0)
Pwaves = max(0, V (c1 W² h(β) + c2 W² sin²(β) + c3 S² h(γ)))
Preq   = Pcalm + Pwind + Pwaves
Puse   = min(MCR, max(200, Preq))
hours  = distance_nm / sog_kn
fuel_t = Puse × hours × SFOC / 1,000,000
```

Air density ρ is in kg/m³, drag coefficient Cd is dimensionless and A is frontal area in m² for the loading condition. Subtracting still-air drag avoids counting it twice. Following wind can reduce demand. Wave coefficients use kW per kn per m². See the [synthetic constants and worked calculations](template/README.md).

Return `calm_kw`, `wind_kw`, `waves_kw`, `required_kw`, `applied_kw`, `hours`, `fuel_t` and `status` for each case. Use `below` for demand under 200 kW, `above` for demand over MCR and `within` otherwise. Do not infer attainable speed from the clipped fuel figure.

## Calibration and evidence

The [procedure](validation/PROCEDURE.md) specifies how only prior passages enter each calibration. Fuel-based fitting can absorb a fuel consumption error into the calm-power level. An improved fuel estimate alone cannot establish accuracy of shaft power or wave forces.
