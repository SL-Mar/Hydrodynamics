# One trim setting in Rust and C

[loads.rs](loads.rs) prints forces and pressure grids. [load.c](load.c) calls the shared library and checks the same forward force. With both sails set to −12° the expected forward force is about 436.358 N.

Run these commands from this directory on Linux with Cargo's default target path.

```sh
cd ..
cargo run --locked --offline --release --example loads
cargo build --locked --offline --release
cc -std=c11 -Iinclude examples/load.c -Ltarget/release -lslmar_sail -lm -o load
LD_LIBRARY_PATH=target/release ./load
```

The [interface guide](../ABI.md) explains how angles and the direction of airflow are defined.
