#!/usr/bin/env bash
# Run in new directories. Only the download cache can be shared across runs.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=$(mktemp -d "${TMPDIR:-/tmp}/slmar-references.XXXXXXXX")
echo "Results directory $work"
cd "$work"
unset PYTHONPATH PYTHONOPTIMIZE PYTEST_ADDOPTS GTEST_FILTER GTEST_ALSO_RUN_DISABLED_TESTS
export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export UV_PYTHON_INSTALL_DIR="${UV_PYTHON_INSTALL_DIR:-$work/python}"
export UV_NO_PROGRESS=1
mkdir logs
uv venv --python 3.12 .xw
uv venv --python 3.10.19 .py310
.xw/bin/python "$here/acquire.py"
.xw/bin/python "$here/xdyn.py"
uv pip install --python .xw/bin/python -r "$here/requirements-xw.lock"
uv pip install --python .py310/bin/python -r "$here/requirements310.lock"
uv venv --python 3.12 .build
uv pip install --python .build/bin/python cmake==3.31.6
export PATH="$work/.build/bin:$PATH"
run_cn(){
    # Generate the source archive's header wrappers only. The remainder
    # of this upstream script reads Git metadata absent in release tarballs.
    (cd deps/ssc/ssc && sed '/^# Compute git version variables/,$d' generate_module_header.sh | LC_ALL=C sh)
    opts=()
    for d in xdyn ssc boost eigen3 yaml-cpp googletest mathtoolbox;do opts+=("-DFETCHCONTENT_SOURCE_DIR_${d^^}=$work/deps/$d");done
    cmake -S cn -B build -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTING=ON -DFETCHCONTENT_FULLY_DISCONNECTED=ON "${opts[@]}" >logs/config.log 2>&1
    cmake --build build --target tests -j "${JOBS:-6}" > logs/build.log 2>&1
    cd cn
    ../build/bin/tests --gtest_output=xml:../logs/cn.xml > ../logs/cn.log 2>&1
}
run_py(){
    cd pySailingVLM
    NUMBA_DISABLE_JIT=1 ../.py310/bin/python -B -m unittest -v pySailingVLM/tests/test_*.py > ../logs/vlm.log 2>&1
}
run_xw(){
    export LD_LIBRARY_PATH="$work/xdyn-runtime"
    export PATH="$work/.xw/bin:$work/xdyn-runtime:$PATH" PYTHONPATH="$work/xdyn-runtime:$work/xwasp" GRPC_ENABLE_FORK_SUPPORT=0
    python -m grpc_tools.protoc -Ixdyn-runtime --python_out=xdyn-runtime --grpc_python_out=xdyn-runtime xdyn-runtime/{cosimulation,model_exchange}.proto
    cd xwasp
    timeout 300 python -B -m pytest -vv --junitxml=../logs/xwasp.xml tests > ../logs/xwasp.log 2>&1
}
run_py & py=$!
run_xw & xw=$!
run_cn & cn=$!
failed=0
for task in "$py" "$xw" "$cn";do wait "$task" || failed=1;done
PYTHONPATH="$work/pySailingVLM" NUMBA_DISABLE_JIT=1 .py310/bin/python -B "$here/swept-reference.py" >logs/swept-wing.json
test "$failed" = 0 || { echo "An upstream suite failed. Inspect $work/logs" >&2;exit 1; }
.xw/bin/python "$here/check-references.py" "$work/logs"
