"""Run current and historical finite checks with Python 3.10+."""
from pathlib import Path
import subprocess
import sys

BASE = Path(__file__).resolve().parent
CURRENT = ("switch", "decoder", "replica", "variance", "slots", "bounds", "cographic",
           "profile", "weighted", "likelihood", "window", "integration",
           "records", "classes", "closures", "budget")
AUXILIARY = ("gate",)
HISTORICAL = ("graph", "route", "construction", "suffix", "posterior")


def check(name):
    script = BASE / (name + "_checks.py")
    result = subprocess.run([sys.executable, "-B", str(script)], cwd=BASE,
                            text=True, capture_output=True)
    if result.returncode:
        raise SystemExit(result.stdout + result.stderr)
    expected = (BASE / (name + "_checks.log")).read_text(encoding="utf8")
    if result.stdout != expected:
        raise SystemExit(f"Output differs for {name}. Inspect Python version and log.")
    print(name, "passed and matched its reference output", flush=True)


if __name__ == "__main__":
    if not __debug__ or sys.version_info < (3, 10):
        raise SystemExit("Use Python 3.10+ with assertions")
    if sys.argv[1:] == ["--quantum"]:
        check("quantum")
        check("prior")
        raise SystemExit(0)
    if sys.argv[1:]:
        raise SystemExit("Optional argument: --quantum")
    for name in CURRENT:
        check(name)
    for name in AUXILIARY:
        check(name)
    for name in HISTORICAL:
        check("legacy/" + name)
    print(f"{len(CURRENT)} current, {len(AUXILIARY)} auxiliary and {len(HISTORICAL)} historical suites passed")
