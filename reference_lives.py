# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""The control lives the visualizer reads a life against.

A figure of one life says nothing alone. The visualizer sets it beside
STREAMS lives without a model, of CYCLES cycles, for each profile, cut where the
life being read ends: what nine of every ten of them do is the usual range.

They are written in Sirisys_Visualizer.html itself, so that it stays one file,
with the sha256 of the framework that lived them: with a version that changes
the dynamics, run this again (some half an hour; tests/test_tools.py says so if
it has not been).
    python3 reference_lives.py

Of each life, only what its figures need (gist).
"""

import base64
import gzip
import hashlib
import json
import math
import re
import time
from collections.abc import Iterable
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING

from sirisys_loader import framework_file, load_framework, quiet
from sirisys_view import LifeView, compact

if TYPE_CHECKING:
    from Sirisys_Framework_v13_17 import Record

HERE = Path(__file__).resolve().parent
PAGE = HERE / "Sirisys_Visualizer.html"
PLACE = re.compile(r'(<script type="text/plain" id="reference">)([^<]*)(</script>)')
STREAMS, CYCLES = 24, 10_000
PROFILES = {
    "minimal": False,
    "standard": True,
}  # whether it perceives the hour (without a model, all they differ in)
EVERY = 20  # cycles between two readings of the population


def _runs(values: Iterable[int]) -> list[int]:
    """Return a series as [cycle, value, …], each time the value changes."""
    out: list[int] = []
    for cycle, value in enumerate(values):
        if not out or out[-1] != value:
            out += (cycle, value)
    return out


def gist(stream: int, profile: str, cycles: int = CYCLES) -> "Record":
    """Live a control life.

    Returns:
        cr: of each crystal, the cycles it crystallized and concluded in (-1: not yet),
        its generation and the eighth of the breath it crystallized in; tol and I: the
        tolerance, in thousandths, and the I's state, each time they change; n: the
        population, every EVERY cycles; cfb: the cycle each conflict was born in; head:
        its ledger's.
    """
    S = load_framework(HERE)  # noqa: N806 — the framework's name everywhere
    ledger = S.set_ledger(S.ProofLedger(None))
    with quiet():
        ss = S.new_session(S.LLMIntermediary(backend="none"))
        view = LifeView(S, ss, {})
        hour = PROFILES[profile]
        for cycle in range(cycles):
            percepts = S.synthetic_percepts(cycle, stream, hour)
            S.run_cycle(ss, cycle, percepts=percepts, narrate=False, include_hour=hour)
            view.after_cycle(cycle, percepts)
    summary = json.loads(view.heading())[1]
    phase = summary["ph"]
    return {
        "cr": [
            v
            for _, _, formed, concluded, _, generation, _ in summary["cr"]
            for v in (formed, concluded, generation, int(phase[formed] / 1000 / math.tau * 8) % 8)
        ],
        "tol": _runs(summary["tol"]),
        "I": _runs(summary["I"]),
        "n": summary["n"][::EVERY],
        "cfb": summary["cfb"],
        "head": ledger.head[:16],
    }


def read(page: Path = PAGE) -> "Record":
    """Return the control lives written in the page."""
    found = PLACE.search(page.read_text(encoding="utf-8"))
    if not found or not found[2].strip():
        return {}
    record: Record = json.loads(gzip.decompress(base64.b64decode(found[2])))
    return record


def write(record: "Record", page: Path = PAGE) -> int:
    """Write the control lives in the page.

    Returns:
        How many characters they take in it.
    """
    text = base64.b64encode(gzip.compress(compact(record).encode(), 9, mtime=0)).decode()
    html, places = PLACE.subn(lambda m: m[1] + text + m[3], page.read_text(encoding="utf-8"))
    if places != 1:
        msg = f"{page.name} has no place for the control lives"
        raise SystemExit(msg)
    page.write_text(html, encoding="utf-8")
    return len(text)


def main() -> None:
    """Live them all, two at a time, and write them in the page."""
    source = framework_file(load_framework(HERE))
    started = time.time()
    with ProcessPoolExecutor(2) as pool:
        lives = {
            profile: [pool.submit(gist, stream, profile) for stream in range(STREAMS)] for profile in PROFILES
        }
        record = {
            "framework": source.version,
            "sha": hashlib.sha256(source.path.read_bytes()).hexdigest()[:16],
            "cycles": CYCLES,
            "every": EVERY,
            "lives": {profile: [f.result() for f in futures] for profile, futures in lives.items()},
        }
    size, minutes = write(record) // 1000, (time.time() - started) / 60
    print(f"{STREAMS} lives a profile in {PAGE.name}: {size} KB, {minutes:.0f} minutes")


if __name__ == "__main__":
    main()
