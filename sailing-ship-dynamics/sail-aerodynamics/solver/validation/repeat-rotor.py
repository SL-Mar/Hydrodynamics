"""Run or parse thirty upstream rotor tests. Fail if any run failed."""

import argparse
import csv
import re
import subprocess
import sys
from pathlib import Path

case = "NonlinearLiftingLineTest.maxThrustPowerTest"
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("work", type=Path, help="directory printed by run-upstream.sh")
parser.add_argument(
    "--parse-only", action="store_true", help="use an existing logs/repeat30.log"
)
args = parser.parse_args()
work = args.work.resolve()
log = work / "logs/repeat30.log"
status = 0
if not args.parse_only:
    with log.open("x") as stream:
        status = subprocess.run(
            [work / "build/bin/tests", "--gtest_filter=" + case, "--gtest_repeat=30"],
            cwd=work / "cn",
            stdout=stream,
            stderr=subprocess.STDOUT,
        ).returncode

runs = log.read_text().split("[ RUN      ] " + case)[1:]
if len(runs) != 30:
    sys.exit(f"Expected 30 runs, observed {len(runs)}")
rows = []
for number, run in enumerate(runs, 1):
    values = re.search(
        r"TEST 1\s*Thrust force: ([.0-9eE+\-]+) kN\s*Thrust power: ([.0-9eE+\-]+) kW",
        run,
    )
    outcome = re.search(
        r"^\[\s*(OK|FAILED)\s*\] " + re.escape(case) + r" \(", run, re.M
    )
    if not values or not outcome:
        sys.exit(f"Incomplete run {number}")
    locations = re.findall(r"NonlinearLiftingLineTest.cpp:(\d+): Failure", run)
    rows.append((number, *values.groups(), outcome[1], " ".join(locations)))
output = log.with_name("rotor-repeats.csv")
with output.open("w", newline="") as stream:
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(
        [
            "iteration",
            "case1_thrust_kN",
            "case1_power_kW",
            "test_result",
            "failed_lines",
        ]
    )
    writer.writerows(rows)
failed = sum(row[3] != "OK" for row in rows)
print(f"{failed} failures in {len(rows)} runs. Results in {output}")
sys.exit(1 if failed or status else 0)
