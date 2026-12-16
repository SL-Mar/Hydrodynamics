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

## Rovinj manoeuvres

[Read the article and validation gates](../sailing-ship-dynamics/sail-aerodynamics/ac33/README.md) · [Rust implementation](../sailing-ship-dynamics/sail-aerodynamics/solver/)

These two uncut SLMar Bridge recordings show Zvezda under full sail in 12 kn of true wind with no engine power or current. The operator inputs were scripted. Read event times from the exercise clock. The tack opens with a short pause and the gybe starts at exercise time 3 s.

| Recording | Wind from | Exercise clock | Speed over ground |
| --- | --- | --- | --- |
| [Tack · 32.04 s](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-tack.mp4) | 046° true | Apparent wind at the rig crosses the bow at 10.1 s. The boom and genoa clew cross at 10.5 s. True wind crosses the bow at 11.0 s. | Minimum 2.43 kn, ends at 4.44 kn |
| [Gybe · 34.54 s](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-gybe.mp4) | 094° true | True wind crosses the stern at 17.5 s. The boom follows at 18.4 s and the genoa clew at 19.5 s. | Minimum 3.88 kn, ends at 6.37 kn |

[![Tack in SLMar Bridge](rovinj-tack.jpg)](rovinj-tack.mp4)

[![Gybe in SLMar Bridge](rovinj-gybe.jpg)](rovinj-gybe.mp4)

The same signed colour scale applies to both sails in every frame. Grey indicates near-zero pressure difference. The scale gives extra colour resolution near zero. During the initial roll on the tack one panel briefly exceeded the negative colour limit of −80 Pa, reaching −91.53 Pa. The numbers retain the full range. The gybe ends with speed recovering and the trim indicator still reporting possible separation on the main.

SL-Mar recorded both exercises in SLMar Bridge 0.1.3-fleet.15.pa2b with SmallCraft 0.2.0, the Zvezda 0.2.0 flexible kernel and Unreal Engine 5.8.2. The silent H.264 recordings are 1920 × 1080 at 24 fps and 1× exercise speed. The 3D viewport updates asynchronously. The skyline is a geometric reconstruction, with [Georg Karl Ell’s Rovinj panorama](https://commons.wikimedia.org/wiki/File:Kroatien_Rovinj_Panorama_Altstadt.jpg) as a visual reference ([CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)).

| File | Frames | SHA-256 |
| --- | ---: | --- |
| [rovinj-tack.mp4](rovinj-tack.mp4) | 769 | `64cfdd38a371790624b30bf3be5002391b4b9cc5d9e26e1b9c4fb091b25eb66a` |
| [rovinj-gybe.mp4](rovinj-gybe.mp4) | 829 | `8501fb1cf4adebd12cd27f6d9ec45ea7a76ace1200fd8f0f1a02e527b2aa7326` |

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
