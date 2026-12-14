# SLMar Sail releases

## 0.3.0-demo.1

Added the optional `slmar_rig_v2` geometry interface. The original interface retains its fixed geometry. The [kernel](src/pressure.rs) SHA-256 is `d994ec1fbc5e089f3bf07afac0edc78ed8c8fff94c54f0ed4142d49883ffac52`. The earlier hashes identify earlier revisions.

## 0.2.0-demo.1

Engineering demonstration with fictional geometry, synthetic test cases, the `slmar_v1` interface, a safe Rust wrapper, two examples and the [verification dataset](tests/README.md).

| Identifier | Value |
| --- | --- |
| Component | `slmar-sail` |
| C interface | `slmar_v1`, 9 inputs and 116 outputs |
| SHA-256 of [pressure.rs](src/pressure.rs) | `e0e5547d6ea2ba10b04a15eab6e9a4b41ee2ba923ee5085dae4c2e838fc7da99` |

The verifier checks the source and replay hashes before accepting results. Changes to wake direction, vortex cores, panel layout or separation laws require a new comparison with the archived baseline. Keep changes to simulator versions and vessel models separate from the solver version.
