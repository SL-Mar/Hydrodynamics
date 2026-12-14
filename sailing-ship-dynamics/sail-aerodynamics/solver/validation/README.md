# Reproducing external comparisons

For the fast offline checks, run `python3 ../verify.py` from this directory. The [results and interpretation](../VALIDATION.md) explain what each check establishes.

## Optional network run

The following command downloads, compiles and executes external projects. Use a disposable Linux x86-64 environment with Bash, Python 3, uv, curl, Git, GNU Make, GCC and G++, libgfortran5 and a recent glibc. The tested host used Ubuntu 24.04. Allow several GB of temporary space and network access to package indexes, GitHub, GitLab and Docker Hub. No Docker daemon is needed.

From this directory run

```sh
JOBS=6 bash run-upstream.sh
```

[run-upstream.sh](run-upstream.sh) prints a fresh directory under `TMPDIR` or `/tmp` and keeps it for inspection. Use an absolute `SAIL_CACHE` path to reuse verified source archives and image layers across runs. Keep simultaneous downloads in different caches.

1. [acquire.py](acquire.py) checks the source archive hashes in [sources.json](sources.json). [xdyn.py](xdyn.py) verifies the pinned image manifest and its layer hashes before extracting the xdyn runtime and schemas.
2. uv creates separate environments for [Python 3.10.19](requirements310.lock) and [Python 3.12](requirements-xw.lock), plus CMake 3.31.6. System toolchain and Python package builds can vary. The comparison does not require byte-identical builds.
3. The script runs pySailingVLM with Numba JIT disabled, builds the CN-AeroModels tests in Release mode and runs xWASP_CN against xdyn. It generates SSC header wrappers from the upstream script without its Git metadata step. No test threshold is changed.
4. [swept-reference.py](swept-reference.py) checks the upstream values used by [wing.rs](wing.rs) and writes `logs/swept-wing.json`. [check-references.py](check-references.py) compares a successful run against the [enabled and disabled test inventory](reference-results.json). Missing tests, changed inventories and failed suites cause a nonzero exit.

Inspect `logs/vlm.log`, `logs/cn.log`, `logs/cn.xml`, `logs/xwasp.log` and `logs/xwasp.xml` in the printed directory. Build failures have separate configuration and build logs.

## Repeat the rotor test

Once the upstream build exists, replace the path below with the printed work directory. This step works even if the rotor test failed in the full run.

```sh
python3 repeat-rotor.py /path/to/slmar-references.XXXXXXXX
```

[repeat-rotor.py](repeat-rotor.py) requests 30 iterations, writes a new `logs/repeat30.log` and produces `logs/rotor-repeats.csv`. Use `--parse-only` to reprocess a saved log. Any failed iteration makes the command exit nonzero. The [recorded series](rotor-repeats.csv) lists the first operating point's thrust and power, the outcome of the whole test and the assertion line on failure. Counts vary with the optimiser.
