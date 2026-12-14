# Hydrodynamics in SLMar Bridge

[Back to the catalogue](../README.md#catalogue) · [Reproduce the figures](#reproduce-the-figures) · [Validation evidence](../README.md#current-evidence)

These December 2026 simulator captures show how the models are used. The four calculations below use separate, synthetic cases. Neither provides sea-trial evidence.

## Barcelona

![Tanker and assisting tugs at berth 32G, seen from the port quarter](barcelona.png)

From above, the gap between the hull and the quay is visible along the length of the tanker. From the bridge, the officer has to judge how the bow and stern are moving from different sight lines and the instruments.

![View across the bridge consoles towards the foredeck and berth](bridge.png)

[Watch the Barcelona simulation](https://www.youtube.com/watch?v=eGxvuttmwak) · [MMG manoeuvring model](../ship-dynamics/mmg/README.md)

## Rovinj

![SLMar Bridge displaying pressure on the sails and forces in the hull frame during a close-hauled turn](rovinj.png)

The yacht starts on 000° with 12 kn of wind from 046° true. Both runs use 17° of starboard helm. One sets the sheets from the apparent wind angle. The other uses a trim controller trained by reinforcement learning.

![Orange and turquoise traces comparing the two trim strategies through a full turn](trim.png)

Read down the plot at **150°**. The trained controller (turquoise) has eased the mainsheet further and the yacht has more forward speed. Near **280°**, the speed traces almost meet. The horizontal axis is heading, so the two traces can represent different elapsed times. A single turn cannot establish which controller performs better across wind conditions.

[Watch the Elan 333 at Rovinj](https://www.youtube.com/watch?v=tIIffaT4uus) · [Coupled sailing model](../sailing-ship-dynamics/coupled/README.md)

## Reproduce the figures

From the repository root, use Python 3.10 or later and Rust with Cargo 1.89 or later. [The script](build.py) uses the Python standard library and runs the public Rust example offline. The simulator captures above are separate PNG files.

```sh
python3 figures/build.py
python3 figures/build.py --check
```

Use `--check` alone to compare the four SVG files with fresh calculations without rewriting them.

### Power demand

![Required brake power in calm water, with a 6 MW limit](power.svg)

The [reduced example](../ship-performance/reduced/template/verify.py) sweeps 4 to 13 kn at the [calm case](../ship-performance/reduced/template/inputs.csv) draught of 8 m. The curve shows demand before the power limits apply. At 10 kn it gives 3 MW. At 13 kn the requested power exceeds the available 6 MW.

### Roll amplification

![Dimensionless gain at damping ratios of 5 and 10 percent](roll.svg)

The [synchronous example](../rolling-model/synchronous/example.json) specifies a natural period of 12 s and a damping ratio of 5%. The dashed curve doubles that ratio for comparison. The [linear response equation](../rolling-model/synchronous/theoretical-view-synchronous.pdf) gives gains of 10 and 5 at synchronism. These are multiples of the static heel angle.

### Current during a turn

![A ten-minute prescribed turn with and without eastward current](turn.svg)

The [MMG example](../ship-dynamics/mmg/example.json) supplies the initial northward heading, 2 m/s surge, zero sway and a 0.5 m/s eastward current. For this illustration, replace the example's zero yaw rate with a constant 0.6°/s to starboard. The water track closes in 600 s. Adding the current at each instant leaves the ship 300 m east of the start. The turn uses [planar kinematics](../ship-dynamics/mmg/theoretical-view-mmg.pdf) only. It does not predict rudder response or turning diameter from MMG forces.

### Sail pressure

![Two signed pressure grids mapped onto schematic sail outlines](pressure.svg)

The [Rust loads example](../sailing-ship-dynamics/sail-aerodynamics/solver/examples/loads.rs) prints two grids in pascals. Each has eight rows from head to foot and six columns from luff to leech. The schematic outlines preserve the sample order. The shared colour scale places negative values in purple. The solver integrates the loads on its own geometry.

[Run the numerical checks](../README.md#verification) · [Access and reuse](../LICENSES.md)
