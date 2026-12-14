# Model adapters 0.1.0

[File templates](CONTRIBUTING.md#model-files) · [Local checker](validate.py) · [Adapter code](adapt.py) · [Tests](test_adapt.py)

Use the checker to review a file. Use the adapter to evaluate its case with an installed solver. These commands create isolated engineering runs. They do not update a vessel registry, running drill or calibration. They produce numerical results only.

## Quick start

From the library root, use Python 3.10+ and the [validator dependencies](CONTRIBUTING.md#check-a-file). For the sail example, build the local library on Linux with Rust and Cargo 1.89+.

```sh
cargo build --release --locked --offline --manifest-path sailing-ship-dynamics/sail-aerodynamics/solver/Cargo.toml
python3 -B adapt.py sailing-ship-dynamics/sail-aerodynamics/example.json
```

The example is a calm-air check. For a loaded case, copy the file and set `case.forward_mps` to −7 and `case.starboard_mps` to −4 with the other values unchanged. With the example rig, the resultant forward force should be about 436.358 N. The earlier fixed-geometry interface uses different defaults in some builds. The [rig interface](sailing-ship-dynamics/sail-aerodynamics/solver/ABI.md#parameterised-rig-interface) documents the difference.

## Installed applications

The other working solvers are external dependencies. Set `WINDMAR_ROOT` to an authorised WindMar source root containing `src/optimization`. Set `SLMAR_BRIDGE_ROOT` to an authorised Bridge root with the exchange hooks in `tools/exchange.py`. Use trusted installations only. No path or executable is taken from a submitted model.

```sh
python3 -B adapt.py ship-performance/format/reduced.wmmodel --case current
python3 -B adapt.py ship-performance/format/full.wmmodel --case calm
python3 -B adapt.py rolling-model/synchronous/example.json
python3 -B adapt.py rolling-model/parametric/example.json
python3 -B adapt.py ship-dynamics/mmg/example.json
python3 -B adapt.py sailing-ship-dynamics/coupled/example.json --rig sailing-ship-dynamics/sail-aerodynamics/example.json
python3 -B -m unittest -v test_validate test_adapt
```

Integration tests for an unconfigured application are skipped. The sail tests require the built library. The checker remains usable without any solver.

## What runs

| File | Mapping and limitations |
| --- | --- |
| Performance | The existing WindMar reader builds an in-memory fitted model from the [restricted exchange profile](ship-performance/format/README.md). Select a row of [inputs.csv](ship-performance/reduced/template/inputs.csv) by ID. The default is calm. Use the native application for production envelopes outside this profile. |
| Synchronous roll | The native diagnostic receives the file's natural period, damping, length and wave conditions. The adapter converts m/s to kn and radians to degrees, removes the display cap and returns amplitude in radians. A near-zero encounter frequency returns null for period and amplitude. |
| Parametric roll | At exact principal tuning the native threshold is combined with the theoretical small-amplitude growth estimate. The adapter converts paired righting arms to a difference curve for the native energy balance. It leaves unsupported off-tuning growth and unknown limiting angles null. |
| MMG | Bridge uses the supplied SI derivatives for sway and yaw, effective inertias and an external load translated once. It retains its axial law, four-quadrant map and rudder interaction defaults. This is a deep-water comparison at 1,025 kg/m³ with a proxy pitch ratio of 0.8. The prescribed helm and shaft rate are held during the interval. This limited file cannot specify a complete vessel. |
| Sail aerodynamics | The Rust library accepts all six geometry and density values at runtime, using the fixed 8 × 6 grid. The nine operating inputs are mapped by key. The 116 raw outputs accompany the integrated loads. |
| Coupled sailing | The existing Bridge small-craft engine receives the hull, foil areas, mass, inertias, damping and controls. The speed table replaces the hull friction and residual resistance terms. Foil drag and stopped-propeller drag remain. No extrapolation is allowed. Both sails start full. The optional rig file supplies parameters only. The motion case sets the airflow and sail state. Omitting the rig selects the native Bridge rig. |
| Integrated dynamics | Preflight only. The checker verifies the inertia matrix and the adapter translates a force and moment to the origin. No motion solver exists. |

Bridge cases advance one requested interval of at most one second with native substeps. Bridge keeps its own actuator limits, reference parameters for omitted fields and existing motion equations. The adapter does not replace the rendered vessel or start a UE5 session.

## Result contract

Standard output is JSON with the model revision and exact input SHA-256, adapter version and code digest, solver identity, status and result. Component hashes identify the referenced files or binary. They do not attest to calibration quality or capture a complete workstation environment. Retain the original input alongside the result.

An evaluated case returns exit status 0. Errors have nonzero status and go to standard error. The planned integrated model returns a JSON record labelled `preflight-only` and exits with status 2. A successful calculation does not establish physical validation or suitability for operations.
