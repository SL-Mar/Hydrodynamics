# Evidence for SLMar Sail 0.3.0-demo.2

The original comparisons cover the fixed interface. The additional grid checks use synthetic shapes. Run the [adapter tests](../../../ADAPTERS.md) for changes to rig geometry, density and cache isolation.

## What can be reproduced offline?

Run `python3 verify.py` from this package directory on Linux. Use Python 3.10 or later, Rust and Cargo 1.89 or later, and a C11 compiler available as `cc`. The reference run used Rust 1.89.0 on Linux x86-64. No simulator, online service or Python package installation is required. The driver uses a temporary build directory and stops on a failed check.

| Check | Acceptance rule | Observed |
| --- | --- | --- |
| Source and data identity | SHA-256 matches for the numerical source and both CSV files | All matched |
| Rust and C | Rust tests, documentation example, release build, examples and ABI error handling succeed | 2 unit tests, 10 integration tests and 1 documentation test passed. Both examples returned 436.358 N forward |
| [Synthetic inputs](tests/README.md) | Every output finite and absolute difference ≤ 1e-8 + 1e-10 × absolute reference value | 144 × 116 values, largest absolute difference 0 |
| Panel integration | Reconstruct panel area vectors from two triangles. Compare force, yaw and heel components together using Euclidean distance < 1e-8. Combined pitch error < 1e-8 | Passed in three rig states |
| Line of action | With force F, moment M and line point r, require the magnitude of (M − r × F) × F below 1e-6 in SI units | Passed in all three states |
| Wing benchmark | Absolute error below 1e-8 on each matched circulation, force component and lift coefficient. Separate guard on the native matrix result | Passed for both calculations |
| Mesh sensitivity | Reproduce each recorded coarse-to-fine percentage within 0.01 percentage points | Six cases passed |

These are numerical regression thresholds. For instance, a repeatable pressure field can still have a physical bias. The panel test reconstructs the prescribed geometry independently but uses the same modelling assumptions.

## Optional settings and supplied surfaces

The twisted synthetic surface changes chord sign while keeping a single camber side. The test checks the actual wake segment angle in all eight rows and compares coupling with a separate sum weighted by panel area. The sampled demonstration grid reproduces all 116 outputs within 1e−8 for every combination of tack and independent rigidity flags. The mirror test includes signed zero, heel and angular rates. Changing the supplied geometry at the same input angles must change the forces.

The verifier also sends a synthetic two-sail grid through the command-line example in four modes and rejects invalid mode, truncated and oversized requests. These tests establish numerical behaviour. They provide no independent physical pressure or power measurement.

## Direct comparison with pySailingVLM

The [upstream driver](validation/swept-reference.py) evaluates the Bertin swept wing at 45° sweep, 4° incidence, 1 m total span, 0.2 m chord, air speed 1 m/s and density 1 kg/m³. There are four panels per half-span and one per chord. The [Rust diagnostic](validation/wing.rs) is appended to a temporary copy of the kernel for access to private numerical functions. It bypasses the yacht surface generator and empirical separation model.

| Calculation | Lift coefficient |
| --- | ---: |
| pySailingVLM reference | 0.2401127257606899 |
| Rust segment evaluation with a matching wake and zero core | 0.240112726 |
| Rust influence matrix with straight 1,400 m wake and 0.005 m core | 0.241296326 |

The matched diagnostic uses a separate test assembly with a chord-length leg followed by flow-aligned rays approximated at 100 km. It checks four circulation values and three force components as well as lift. The native matrix diagnostic gives about 0.49% higher lift. Both are idealised wing tests. Neither exercises the test rig's 11° wake offset or demonstrates agreement on a loaded mainsail and genoa.

## Mesh sensitivity

The verifier compiles two temporary grid variants alongside the released 6 × 8 grid per sail. With two full sails this gives 96, 216 and 384 panels. For each case the driver prints combined horizontal force vectors at all three resolutions. The last column is 100 × ‖F96 − F384‖ / ‖F384‖. Angles are in degrees. Apparent wind speed is 8 m/s, roll and yaw rates are zero.

| Wind from relative to bow | Boom | Clew | Heel | Change |
| ---: | ---: | ---: | ---: | ---: |
| 31 | −12 | −12 | 0 | 6.99% |
| 31 | −12 | −12 | −25 | 6.75% |
| 38 | −39 | −12 | −14 | 4.84% |
| 37 | −11 | −31 | −20 | 3.20% |
| 45 | −27 | −24 | −15 | 6.60% |
| 25 | −10 | −12 | 0 | 5.62% |

A finer discretisation still shares the same geometry and wake assumptions. These differences measure sensitivity to resolution. They give no bound on error against observations.

## Separate upstream reproduction

Use the [online protocol](validation/README.md) to reproduce these runs. Each upstream project tests its own software. Only the wing calculation above compares quantities directly with Rust.

| Enabled tests | First clean run | Second clean run |
| --- | ---: | ---: |
| pySailingVLM | 39/39 | 39/39 |
| CN-AeroModels | 36/36 | 35/36 |
| xWASP_CN | 14/14 | 14/14 |
| Total | 89/89 | 88/89 |

CN-AeroModels' `NonlinearLiftingLineTest.maxThrustPowerTest` uses stochastic optimisation. In a separate [series of 30 runs](validation/rotor-repeats.csv), 20 passed and 10 failed at line 558. A failed result was 223.365 kN against 229.65 kN, outside the upstream ±5 kN tolerance. The runner retains that tolerance and returns a failure if the test fails. The distribution can differ between machines and runs.

The upstream suite also disables `DISABLED_NonlinearLiftingLineTest.Interactions`. A separate attempt did not finish within 230 seconds. It remains outside the enabled test count.

## What would increase confidence?

1. Compare pressure distributions and integrated loads on a common two-sail geometry with identical trim, inflow, frames and wake assumptions.
2. Compare with independent measurements at known apparent wind, sail shape and heel, recording uncertainty and keeping test cases separate from calibration.
3. Validate vessel speed, heel and motion with an independently checked hull and righting model before drawing conclusions about trim policy or training performance.

See [model limitations](MODEL.md) and [credits](SOURCES.md).
