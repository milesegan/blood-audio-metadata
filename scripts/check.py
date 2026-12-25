"""Run Blood's package checks and reject warnings even on a zero exit status."""

import json
import re
import subprocess
import sys
from pathlib import Path


def check(*args):
    command = ["blood", "--json", "--all-errors", *args]
    print(" ".join(command), flush=True)
    result = subprocess.run(command, cwd=Path(__file__).resolve().parents[1],
                            capture_output=True, text=True)
    sys.stderr.write(result.stderr)
    if result.returncode:
        sys.stderr.write(result.stdout)
        sys.exit(result.returncode)

    report = json.loads(result.stdout)
    warnings = [d for d in report.get("diagnostics", [])
                if d.get("severity", "").lower() in ("warning", "error")]
    if warnings or report.get("warnings") or re.search(r"\bwarning\b", result.stderr, re.I):
        print(json.dumps(warnings or report, indent=2), file=sys.stderr)
        sys.exit("Blood warnings are errors")
    if args[0] == "test":
        print(f"{report['passed']} tests passed")


if __name__ == "__main__":
    check("check")
    check("lint")
    check("test", "--guard")
    check("test", "--guard=underflow")
