# Inputs and expected results

[**Model parameters**](../../format/reduced.wmmodel) · [File specification](../../format/README.md) · [Check the JSON against these cases](../../format/check.py)

The two files share exactly one column, **`case`**. Match rows by that ID.

* [inputs.csv](inputs.csv) gives the conditions to supply to your implementation. These include speed through water (STW), speed over ground (SOG), distance, draught, wind, sea and swell.
* [expected.csv](expected.csv) gives the fixed reference answers for those conditions using the synthetic coefficients below. It includes the three power contributions, required and applied power, elapsed time, fuel and power-limit status.
* `candidate.csv` is the output you generate if you test your own implementation. Use the same columns as `expected.csv`. Keep the reference answers unchanged.

## Side by side

The calm case covers 20 NM at 10 kn through water and over ground, with 8 m draught and no wind or waves. Each subsequent row lists only the changes from calm. Power and fuel are rounded here. Use the files for numerical checks.

| Case | Inputs | Required kW | Applied kW | Hours | Fuel t | Status |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `calm` | Baseline | 3,000.00 | 3,000.00 | 2 | 1.0800 | within |
| `current` | SOG 8 kn | 3,000.00 | 3,000.00 | 2.5 | 1.3500 | within |
| `headwind` | Headwind 10 m/s | 3,204.57 | 3,204.57 | 2 | 1.1536 | within |
| `tailwind` | Tailwind 5 m/s | 2,973.34 | 2,973.34 | 2 | 1.0704 | within |
| `light` | Draught 6 m, headwind 10 m/s | 2,505.72 | 2,505.72 | 2 | 0.9021 | within |
| `headsea` | Head sea 2 m | 3,200.00 | 3,200.00 | 2 | 1.1520 | within |
| `split` | Total height 5 m, beam wind sea and 3 m head swell | 3,770.00 | 3,770.00 | 2 | 1.3572 | within |
| `following` | Following sea 4 m | 3,000.00 | 3,000.00 | 2 | 1.0800 | within |
| `ceiling` | STW and SOG 13 kn, 26 NM | 6,591.00 | 6,000.00 | 2 | 2.1600 | above |
| `floor` | STW and SOG 4 kn, 8 NM | 192.00 | 200.00 | 2 | 0.0720 | below |

**Why does the current case burn more fuel?** Speed through water stays at 10 kn, so the power remains 3,000 kW. The lower speed over ground changes travel time from 20/10 = 2 h to 20/8 = 2.5 h. The extra half-hour costs 0.270 t at 180 g/kWh. These are synthetic checks of the equations.

## Run the checks

From this directory run `python3 verify.py`. To test a different implementation, evaluate [inputs.csv](inputs.csv) and run `python3 verify.py candidate.csv` with its results. Use the same column names and order as [expected.csv](expected.csv). Rows are matched by case ID. The script accepts only the ten named cases. Status must match exactly. Each of seven numeric outputs must agree within 1e-8 in the indicated units, with no relative tolerance.

The [example function](verify.py) implements the operating-point equations with invented parameters. It has no coefficient generator, fitting routine, production solver or ship data. See the [specification](../SPECIFICATION.md) for units, relative directions and domain.

| Synthetic quantity | Value |
| --- | --- |
| Calm power coefficients a, b, c | 0.375, 3, 1 using kn, m and kW |
| Head, beam and swell coefficients | 5, 2, 5 kW per kn per m² |
| Frontal area | 400 m² above 7.5 m draught, otherwise 500 m² |
| Air density and drag coefficient | 1.225 kg/m³ and 0.8 |
| Power bounds and specific fuel consumption | 200 to 6,000 kW and 180 g/kWh |

**Hand checks.** At 10 kn through water and 8 m draught the calm demand is 3,000 kW. For 20 NM at 10 kn over ground the fuel is 1.080 t. At 8 kn over ground, demand stays fixed and fuel becomes 1.350 t. In the split case the wind-sea variance term is 25 − 9 = 16 m². Beam sea and head swell add 10 × (2 × 16 + 5 × 9) = 770 kW.

The ceiling and floor cases test clipping only. Their elapsed time is imposed by the input speed over ground and says nothing about attainable speed.
