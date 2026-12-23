# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Run every test suite and print one line for each, then the total.

    core       the proof ledger and the life of one instance
    ontology   what the field must be, from the primary source
    observer   measuring never changes what is measured
    storage    the segmented ledger, power cuts and disk use
    tools      the server, the views, the model backends and the tools

Each suite runs alone, as `python3 tests/test_<name>.py`, in a process of its
own. A suite that fails shows its failing checks, and the exit code is 1.

Usage: python3 tests/run_all.py [suite ...] [--verbose]
       (no suite: all of them; --verbose prints each suite's own output)
"""

import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ("core", "ontology", "observer", "storage", "tools")  # the quick ones first
_FOUND = sorted(p.stem.removeprefix("test_") for p in HERE.glob("test_*.py"))
# every test_*.py of this folder is a suite: one added later runs too, after these
SUITES = [s for s in ORDER if s in _FOUND] + [s for s in _FOUND if s not in ORDER]
TAIL = 15  # lines shown of a suite that ends without its SUMMARY line


def run(name: str, verbose: bool) -> tuple[int, int, bool]:
    """Run one suite and print its line.

    Returns:
        (checks passed, checks run, whether the suite passed).
    """
    start = time.monotonic()
    p = subprocess.run(  # noqa: S603 — this interpreter, a suite of this folder
        [sys.executable, str(HERE / f"test_{name}.py")],
        cwd=HERE.parent,
        capture_output=True,
        text=True,
        check=False,
    )
    seconds = time.monotonic() - start
    out = p.stdout + p.stderr
    summary = re.search(r"^SUMMARY: (\d+)/(\d+) passed", out, re.MULTILINE)
    passed, total = (int(summary.group(1)), int(summary.group(2))) if summary else (0, 0)
    ok = p.returncode == 0 and summary is not None and passed == total
    print(f"  {name:<9} {passed:>3}/{total:<3}  {seconds:5.1f} s  {'PASS' if ok else 'FAIL'}", flush=True)
    if verbose:
        print(out)
    elif not ok:
        failed = [ln for ln in out.splitlines() if ln.lstrip().startswith("FAIL")]
        for ln in failed or out.splitlines()[-TAIL:]:
            print(f"      {ln.strip()}")
    return passed, total, ok


def main() -> None:
    """Run the suites named on the command line, or all of them."""
    args = sys.argv[1:]
    verbose = "--verbose" in args
    chosen = [a for a in args if a != "--verbose"] or list(SUITES)
    unknown = [a for a in chosen if a not in SUITES]
    if unknown:
        sys.exit(f"unknown suite: {', '.join(unknown)} (the suites: {', '.join(SUITES)})")
    print(f"SIRISYS tests · {len(chosen)} suite(s)")
    results = [run(name, verbose) for name in chosen]
    passed, total = sum(r[0] for r in results), sum(r[1] for r in results)
    ok = all(r[2] for r in results)
    print(f"\nTOTAL: {passed}/{total} passed" + ("" if ok else " · a suite failed"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
