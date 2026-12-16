# From sail pressure to boat speed

**SL-Mar · 16 December 2026** · [Tack](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-tack.mp4) · [Gybe](https://raw.githubusercontent.com/SL-Mar/Hydrodynamics/main/figures/rovinj-gybe.mp4) · [Rust source](../solver/) · [Development log](../../../README.md#development-log)

Three seconds into the gybe recording, the predicted pressure difference across Zvezda’s mainsail ranges from 10 to 92 Pa. At 15.6 seconds the sail looks almost uniformly grey. The range has narrowed to −0.3 to 2 Pa. By 32 seconds the sail carries load again, with a range of 10 to 99 Pa. The boat has changed its point of sail, and the same colour scale follows the entire manoeuvre.

| [Tack · 32 s](../../../figures/rovinj-tack.mp4) | [Gybe · 35 s](../../../figures/rovinj-gybe.mp4) |
| --- | --- |
| ![Zvezda on the approach to the tack](../../../figures/rovinj-tack.jpg) | ![Zvezda before bearing away to gybe](../../../figures/rovinj-gybe.jpg) |

The [recordings and event times](../../../figures/README.md#rovinj-manoeuvres) show the **flexible Zvezda 0.2.0 kernel** running in SLMar Bridge. The [public Rust update](../solver/CHANGELOG.md) also supports prescribed rigid shapes for a separate wind-tunnel experiment. These two uses raise different questions. Does the model put the right pressure in the right place? When coupled to the hull, does it predict the boat’s speed across a range of courses?

## From apparent wind to loads

The solver divides each sail into eight rows and six columns. It places a bound vortex at a quarter of each panel chord and enforces a no-through-flow condition at three quarters. The wake follows a prescribed direction. A vortex-lattice calculation estimates circulation for the main alone, the genoa alone and the pair together. The local velocity includes the effect of rolling and turning.

Along each chord, the change in circulation between successive panels determines a normal load. Dividing by panel area gives a pressure difference in pascals. The solver limits the attached-flow contribution and blends it with an empirical normal-flow estimate as incidence increases. With flexible sails, a section can lose its load when it stops filling. The [model equations and assumptions](../solver/MODEL.md) describe the wake, regularisation and empirical terms.

Summing the panel forces and their moments gives the rig load. The simulator combines that load with water resistance, lateral forces, steering and righting moment to advance speed, leeway, heading and heel. A pressure plot alone cannot establish that the boat balances correctly.

## Reading the colours

The cloth displays one signed pressure difference per panel, positive towards the side on which the sail is set. Both faces show the same field. Bridge interpolates the panel values before applying a fixed colour scale from −80 to +180 Pa. Close to zero, the contours are 5 Pa apart. They are 20 Pa apart at higher loads. A colour change can therefore represent different pressure increments in different parts of the legend.

We compared 1,334 sets of renderer parameters with the recorded 96-panel fields. The largest discrepancy was below 0.000008 Pa. Replaying all 1,747 post-initial model ticks reproduced the recorded model outputs. These checks cover data transfer and repeatability. Experimental accuracy requires external observations.

## Gate 1 · AC33 pressure distribution

![AC33 tunnel measurements shown as discrete points beside two predicted panel fields at tunnel scale](pressure-field.svg)

Each rectangle maps the sail from luff to leech and foot to head. The coloured dots are the available measurements. Gaps between sections carry no measured values. Both computed maps use the same tunnel dimensions and colour limits.

The AC33 experiment used rigid sails. In the previous solver, a flexible sail could unload as its local angle of attack changed sign. Applying that rule to the rigid genoa suppressed most of the predicted pressure difference near its head. The experimental option keeps a prescribed rigid surface loaded on either side of zero incidence. The independent camber option estimates tack from the sail shape, uses that side for the wake and weights the influence of the other sail across its area. The existing flexible defaults remain available.

The reference is [Viola, Pilate & Flay (2011), Figure 8, G3M2](https://www.pure.ed.ac.uk/ws/portalfiles/portal/14078555/Viola_etal_2011IJSCT.pdf#page=11), [DOI 10.3940/rina.ijsct.2011.b1.111](https://doi.org/10.3940/rina.ijsct.2011.b1.111). The experimental circles give the two face pressures at discrete locations. We paired them to estimate ΔCp = (windward pressure − leeward pressure) / 32.5 Pa. The curves in the paper are a separate numerical calculation. We excluded one obscured pair in G1. The reference consists of 37 genoa and 45 mainsail pairs from **one trim**, with estimated section heights. Only the computed fields span the whole sail.

The [digitising annotations](readings.txt) record our approximate readings of the plotted markers, independent of the authors' original workbook. Each row gives the sail and section number, estimated height fraction, then pairs of horizontal offset from the luff and vertical marker separation in pixels. The plot is 346 pixels wide in the 1240 × 1754 rendering of PDF page 11. The coefficient scale is 69.5 pixels per unit for sections 1 to 3 and 55.5 for section 4. A two-pixel shift of each marker in opposite directions changes ΔCp by about 0.06 to 0.07. That estimate covers only reading the plot.

## Reproduce the comparison

1. Obtain the [archived IGES sheet trim file](https://web.archive.org/web/20250905152558id_/https://voilab.eng.ed.ac.uk/sites/voilab.eng.ed.ac.uk/files/attachments/Viola_et_al-IJSCT2010-sheet.igs) from the [benchmark archive](https://web.archive.org/web/20250814071519id_/https://voilab.eng.ed.ac.uk/benchmarks). The file is external and the archive can be unavailable. The SHA-256 must be `f1d44f8d2e587fda97dedae2d26a0bb88f437432a203d2af488d9696510b4246`.
2. From the repository root, use a Python environment with NumPy and SciPy. Tested with NumPy 2.4.2 and SciPy 1.17.0. Set the last argument to the path to your copy.

```sh
cd sailing-ship-dynamics/sail-aerodynamics
cargo build --manifest-path solver/Cargo.toml --release --locked --offline --example grid
python3 ac33/compare.py /path/to/Viola_et_al-IJSCT2010-sheet.igs
python3 ac33/plot.py /path/to/Viola_et_al-IJSCT2010-sheet.igs
```

[compare.py](compare.py) reads polynomial IGES entities 15 and 95, surfaces M2 and G3. It samples them at constant section height and projected chord fraction, transforms the coordinates to metres aft, starboard and up, and passes both grids to [the Rust example](../solver/examples/grid.rs). It computes both scales upright at 19° apparent wind, with no boat rotation and air density 1.225 kg/m³. Rust returns a signed jump for each panel. We interpolate to the tap locations between panel centres and clamp to the nearest centre outside the range. Each tap pair has equal weight.

| Mode | Tack and coupling | Rigid loading | Tunnel RMSE | 15× RMSE | Wrong signs at 15× |
| --- | --- | --- | ---: | ---: | ---: |
| 0 | Original | Off | 1.063 | 1.095 | 9 |
| 1 | Revised | Off | 1.044 | 1.014 | 7 |
| 2 | Original | Both sails | 0.731 | 0.625 | 0 |
| 3 | Revised | Both sails | 0.733 | 0.622 | 0 |

Rigid loading accounts for most of the improvement. At tunnel scale, rigid loading alone gives a slightly smaller error than the combined change. This comparison gives no basis to claim that the revised interaction model improves every trim.

## What passed

**Numerical replay passes. Physical validation remains open.** The script checks whether the 8 × 6 solver reproduces recorded root mean square errors to 0.00001 and matches the sign counts. That tolerance concerns software reproducibility. The study specified no physical pass threshold. We used the same pressure data to investigate and recheck the solver. There is no independent holdout.

The 15× comparison scales the 1:15 tunnel geometry up while keeping dynamic pressure fixed. Fixed core and wake lengths make the numerics sensitive to scale. The full-size geometry run is a sensitivity test. At tunnel dimensions, mode 3 still gives three incorrect signs. The revised 15× drive rises from 1,890 N to 2,311 N on grid refinement. The 16 × 12 refinement used a separate research build. The public example checks the 8 × 6 results only.

Before accepting the model for physical prediction, set pressure and load tolerances for an unseen trim, include experimental uncertainty, verify mesh convergence and compare integrated forces and moments with matched balance measurements. Figure 8 supplies no simultaneous balance data. The [Rovinj exercises](../../../figures/README.md#rovinj-manoeuvres) illustrate sailing with flexible defaults in the host simulator.

The paper and CAD file remain with their respective authors. This directory contains our comparison, digitising annotations and replay script. The Rust package licence is scoped to [the solver](../solver/LICENSE).

## Gate 2 · Recreate the polar of each boat

A speed polar plots the steady speed attainable at each true wind angle for a set of true wind speeds. Run the coupled model across the reference grid, trim the sails under the same constraints and check that each solution remains stable. A single tack or gybe is a transient and cannot supply that grid.

The [per-boat polar protocol and checker](../polars/) require an identified hull, appendages, loading, stability and sail plan. They separate measured speeds from velocity prediction program (VPP) targets. **Zvezda remains unassessed.** The closest certificate we reviewed describes a different loading condition, and the sail inventory has yet to be matched.

## Credits and scope

SL-Mar developed the Rust implementation and produced the SLMar Bridge recordings. The experimental reference is I. M. Viola, J. P. Pilate and R. G. J. Flay, [*Upwind sail aerodynamics: A pressure distribution database for the validation of numerical codes*](https://www.research.ed.ac.uk/en/publications/upwind-sail-aerodynamics-a-pressure-distribution-database-for-the/), 2011, volume 153, issue 1, pages 47–58. The University of Edinburgh’s VOILab benchmark archive supplied the geometry reference.

The [method and software credits](../solver/SOURCES.md) document contributions to the field from Zuzanna Wieczorek and Grzegorz Gruszczyński (pySailingVLM), Aurélien Babarit (CN-AeroModels), and the LHEEA, Centrale Nantes and CNRS teams (xWASP_CN). The recording credits and checksums are in the [gallery](../../../figures/README.md#rovinj-manoeuvres). See [reuse terms](../../../LICENSES.md) for licence boundaries.
