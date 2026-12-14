"""Reject missing tests, skips in enabled cases, errors and failures."""

import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

logs = Path(sys.argv[1])
r = {}
for name, count in [("cn", 36), ("xwasp", 14)]:
    root = ET.parse(logs / (name + ".xml")).getroot()
    cases = root.findall(".//testcase")
    active = [c for c in cases if c.get("status") != "notrun"]
    if len(active) != count or any(
        c.find(key) is not None
        for c in active
        for key in ("skipped", "error", "failure")
    ):
        raise SystemExit(name + " suite failed or changed")
    r[name] = {
        "passed": [c.get("classname") + "." + c.get("name") for c in active],
        "disabled": [
            c.get("classname") + "." + c.get("name") for c in cases if c not in active
        ],
    }
log = (logs / "vlm.log").read_text()
if not re.search(r"Ran 39 tests in .*?s\s+OK\s", log + "\n") or "skipped=" in log:
    raise SystemExit("pySailingVLM failed or changed")
r["pySailingVLM"] = {"passed": re.findall(r"^(test_\w+) \(([^)]+)\)", log, re.M)}
if len(r["pySailingVLM"]["passed"]) != 39:
    raise SystemExit("Missing pySailingVLM test identifiers")
expected = json.loads(Path(__file__).with_name("reference-results.json").read_text())
for name, details in expected.items():
    for key, items in details.items():
        found = json.loads(json.dumps(r[name][key]))
        if sorted(found) != sorted(items):
            raise SystemExit(f"Unexpected test inventory for {name} {key}")
report = logs / "reference-results.json"
report.write_text(json.dumps(r, indent=2) + "\n")
for name, v in r.items():
    print(name, len(v["passed"]), "passed", len(v.get("disabled", [])), "disabled")
print(report)
