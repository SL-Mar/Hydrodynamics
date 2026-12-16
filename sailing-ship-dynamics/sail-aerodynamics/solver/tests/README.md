# Synthetic regression cases

[reference.csv](reference.csv) and [motion.csv](motion.csv) each sweep 72 apparent wind bearings at five-degree intervals at 8 m/s. Both use full sail, boom and clew angles of −12°. The second uses heel of −0.2 rad, roll rate 0.03 rad/s and yaw rate 0.01 rad/s. These are isolated solver inputs. No recorded track or controller is involved.

Each row contains nine inputs followed by 116 precomputed outputs in [ABI order](../ABI.md). The reference values come from this same solver and fictional geometry. They check repeatability only. Run `python3 ../verify.py` for the regression, surface integration and independent wing checks.

[options.rs](options.rs) tests independent sail settings, reflection with signed zero and angular rates, malformed inputs and cache isolation for different external shapes. The kernel unit tests exercise the wake and coupling on a twisted surface and round-trip the synthetic geometry through the grid interface.
