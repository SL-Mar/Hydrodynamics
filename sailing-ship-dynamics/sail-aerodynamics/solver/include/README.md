# C interface

Include [slmar.h](slmar.h) and link against the Cargo-built shared library. Supply separate, initialized arrays of 9 and 116 doubles and check the returned status before reading results. The header defines the sail stride and grid sizes.

See the [C example](../examples/load.c) for a minimal call and the [interface guide](../ABI.md) for units, indices, signs and error codes.
