# Rust library

[lib.rs](lib.rs) defines the typed Rust interface and converts the flat result array into per-sail loads. [pressure.rs](pressure.rs) holds the numerical kernel, pressure settings, sampled-grid lookup, geometry cache and both C entry points.

Read the [model description](../MODEL.md) before changing panel geometry or the coupling assumptions. The [offline verifier](../verify.py) checks this release's source fingerprint. A new baseline should explain changes in physical outputs before updating that fingerprint.

From this directory, run `cargo doc --offline --locked --no-deps --open` to browse the Rust API.
