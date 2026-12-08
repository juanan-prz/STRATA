# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Acceptance measurements: 3 synthetic streams x N cycles, no model.

Criteria: durable crystals (life >= one breath) in every 1000-cycle window,
flicker <= 5 %, no growth trend, flat cost, bounded top-3 energy. The criteria
themselves live in sirisys_measures.LifeCriteria, shared with run_report.py,
live_c2.py and the live view.

Usage: python3 measure_phase3.py [cycles] [framework_file]
       (5000 cycles, and the newest framework in this folder, unless named)
Writes phase3_measurements.json beside this file.
"""

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sirisys_loader import load_framework, quiet  # noqa: E402
from sirisys_measures import LifeCriteria  # noqa: E402

STREAMS = (0, 1, 2)
OUTPUT = HERE / "phase3_measurements.json"
USAGE = "usage: python3 measure_phase3.py [cycles >= 1] [framework_file]   (default: 5000 cycles, the newest)"


def run(stream: int, cycles: int) -> dict[str, Any]:
    """Live `cycles` cycles of synthetic stream `stream` in a fresh copy of the framework.

    Returns:
        The life's criteria (LifeCriteria.result).
    """
    framework = load_framework(HERE)
    framework.set_ledger(framework.ProofLedger(None))
    life = LifeCriteria(framework)
    with quiet():
        ss = framework.new_session(framework.LLMIntermediary(backend="none"))
        for c in range(cycles):
            t = time.perf_counter()
            framework.run_cycle(ss, c, percepts=framework.synthetic_percepts(c, stream))
            life.after_cycle(ss, c, time.perf_counter() - t)
    return life.result()


def parse_args(argv: list[str]) -> int:
    """Read the cycles from the command line, and pin the framework file if one is named.

    Returns:
        The cycles, at least 1.

    Raises:
        SystemExit: the arguments are not that (exit code 2, with the usage).
    """
    try:
        cycles = int(argv[0]) if argv else 5000
    except ValueError:
        cycles = 0
    if cycles < 1 or len(argv) > 2:  # noqa: PLR2004 — two arguments at most
        print(USAGE, file=sys.stderr)
        raise SystemExit(2)
    if len(argv) > 1:
        os.environ["SIRISYS_FRAMEWORK"] = argv[1]  # the loader's pin
    return cycles


def main(argv: list[str]) -> None:
    """Measure the three streams, print each verdict and write them all to OUTPUT."""
    cycles = parse_args(argv)
    out = {f"stream {s}": run(s, cycles) for s in STREAMS}
    for k, r in out.items():
        verdict = LifeCriteria.verdict(r)  # None: shorter than one 1000-cycle window, not judged
        print(f"{k}: {'n/a' if verdict is None else 'PASS' if verdict else 'FAIL'}  {r}")
    OUTPUT.write_text(json.dumps(out, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
