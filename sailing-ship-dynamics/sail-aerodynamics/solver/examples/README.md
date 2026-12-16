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

## External grid

From the crate directory, build once and supply a binary case on standard input.

```sh
cargo build --offline --locked --release --example grid
target/release/examples/grid 3 < case.bin > loads.bin
```

| Mode | Tack and coupling | Rigid sails |
| --- | --- | --- |
| 0 | Original | Neither |
| 1 | Camber side and area average | Neither |
| 2 | Original side and lowest row | Both |
| 3 | Camber side and area average | Both |

One request contains 2,559 little-endian binary64 values (20,472 bytes). Send the nine [state inputs](../ABI.md#inputs) followed by the two surfaces in contiguous row-major order with shape (2, 17, 25, 3). Close the input after the final triple.

1. Supply the main first and genoa second. Use 1 for a present sail and 0 to disable it.
2. Sample 17 span positions from foot toward head at h = 0.999 × row / 16 and 25 chord positions from luff to leech at t = column / 24. Include the intermediate points for midspan, quarter-chord and three-quarter-chord evaluations.
3. Give each point in metres along aft, starboard and up axes in the unheeled rig frame. Include actual twist, camber and trim in the coordinates. The input angles orient the wake. They do not rotate the supplied surfaces. Density is 1.225 kg/m³.

Success writes exactly 116 little-endian binary64 values (928 bytes) in [ABI order](../ABI.md#outputs). The pressure grid has eight rows of six panels per sail. A failed request exits nonzero. Discard its output. The example uses no bundled external geometry. The synthetic stream in [verify.py](../verify.py) shows how to construct an input.
