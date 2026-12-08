# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Soak: one long life on synthetic percepts, no model.

It measures memory, the cost of a cycle, non-repetition and durable
crystallization, aggregated on the fly (per-cycle lists would themselves grow
by ~4 MB over 40,000 cycles and contaminate the memory measurement).

Usage: python3 soak.py [cycles] [stream] > soak_result.json
Defaults: 50,000 cycles, stream 0. A measure that needs more cycles than the
life had is written as null: the memory at 10,000 cycles and its growth after
them, the energy's trend (two samples, one every 500 cycles) and the durable
crystals (more than a breath). Distinct shapes leave the genesis (its first
1000 cycles) out, unless the life is no longer than that.
"""

import hashlib
import json
import re
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING, Any

import psutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sirisys_loader import framework_file, load_framework, quiet  # noqa: E402

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    import Sirisys_Framework_v13_17 as S
    from Sirisys_Framework_v13_17 import ConcordancyField
else:
    S = load_framework(HERE)

USAGE = "usage: python3 soak.py [cycles >= 1] [stream]   (defaults: 50000 cycles, stream 0)"
WINDOW = 1000  # cycles in a window of durable crystals
SHAPES_EVERY = 100  # cycles in a window of distinct shapes
SHAPES_FROM = 1000  # the genesis's shapes are left out, if the life is longer
COST_BLOCK = 5000  # cycles in a block of the cycle's cost
SIZE_BLOCK = 10_000  # cycles in a block of the population; the memory is read at its end, and at the life's
ENERGY_EVERY = 500  # cycles between two samples of the top-3 energy
MB = 2**20


def shape(field: "ConcordancyField") -> str:
    """Return the field's shape, every number in a name ignored: two cycles alike in shape match."""

    def norm(name: str) -> str:
        return re.sub(r"\d+", "#", name)

    edges = sorted((norm(e.src), e.rel, norm(e.tgt), e.state.value) for e in field.edges)
    constructs = sorted((norm(n), c.layer.value) for n, c in field.constructs.items())
    return hashlib.sha1(repr((edges, constructs)).encode(), usedforsecurity=False).hexdigest()[:12]


def _mean(values: list[int]) -> float | None:
    """Return the mean of `values`, to one decimal; None if there is none."""
    return round(sum(values) / len(values), 1) if values else None


class _Crystals:
    """The crystals formed, followed until they live a breath (durable) or conclude before it (flicker)."""

    def __init__(self) -> None:
        """Follow no crystal yet."""
        self.born: dict[str, int] = {}  # the crystals not yet a breath old: the cycle each formed
        self.durable: list[int] = []  # the cycle each durable crystal formed
        self.flicker = 0
        self.seen = 0

    def after_cycle(self, field: "ConcordancyField", c: int) -> None:
        """Take in the crystals cycle `c` formed, and settle those a breath old or gone."""
        for n in field.apparents_since(self.seen):
            self.born[n] = c
        self.seen = field.apparents_total
        for n, b in list(self.born.items()):
            alive = n in field.constructs and field.constructs[n].layer == S.Layer.APPARENT
            if not alive:
                self.flicker += (c - b) < S.BREATH_PERIOD
                del self.born[n]
            elif c - b >= S.BREATH_PERIOD:
                self.durable.append(b)
                del self.born[n]


def main(cycles: int, stream: int) -> dict[str, Any]:
    """Live `cycles` cycles of synthetic stream `stream` and measure them.

    Returns:
        The measures: distinct shapes per 100 cycles (A2), memory and cost (C1),
        durable crystals, flicker and the top-3 energy's trend (P3), the
        population per 10,000 cycles, the proofs sealed and the clock.
    """
    proc = psutil.Process()
    S.set_ledger(S.ProofLedger(None))
    crystals = _Crystals()
    window: set[str] = set()
    distinct: list[int] = []  # distinct shapes in each window of SHAPES_EVERY cycles after the genesis
    genesis: list[int] = []  # and in the genesis's
    ms_blocks: list[float] = []
    size_blocks: list[float] = []
    rss: dict[int, int] = {}
    e3: list[float] = []
    t_acc, s_acc = 0.0, 0
    with quiet():
        ss = S.new_session(S.LLMIntermediary(backend="none"))
        for c in range(cycles):
            t = time.perf_counter()
            S.run_cycle(ss, c, percepts=S.synthetic_percepts(c, stream))
            t_acc += time.perf_counter() - t
            f = ss.field
            s_acc += len(f.constructs)
            window.add(shape(f))
            crystals.after_cycle(f, c)
            if c % SHAPES_EVERY == SHAPES_EVERY - 1:
                (distinct if c >= SHAPES_FROM else genesis).append(len(window))
                window = set()
            if c % COST_BLOCK == COST_BLOCK - 1:
                ms_blocks.append(t_acc / COST_BLOCK)
                t_acc = 0.0
            if c % SIZE_BLOCK == SIZE_BLOCK - 1:
                size_blocks.append(s_acc / SIZE_BLOCK)
                s_acc = 0
            if c % ENERGY_EVERY == ENERGY_EVERY - 1:
                energy = ss.concordancy._energy_map(f)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                e3.append(sum(sorted(energy.values(), reverse=True)[:3]))
            if (c + 1) in {min(SIZE_BLOCK, cycles), cycles}:
                rss[c + 1] = proc.memory_info().rss
    if cycles % COST_BLOCK:
        ms_blocks.append(t_acc / (cycles % COST_BLOCK))
    if cycles % SIZE_BLOCK:
        size_blocks.append(s_acc / (cycles % SIZE_BLOCK))
    distinct = distinct or genesis or [len(window)]  # a short life: its genesis, or what it saw
    dw = [
        sum(1 for b in crystals.durable if a <= b < a + WINDOW)
        for a in range(0, cycles - S.BREATH_PERIOD, WINDOW)
    ]
    half = len(e3) // 2
    return {
        "cycles": cycles,
        "stream": stream,
        "framework": framework_file(S).file,
        "A2_distinct_per_100_min": min(distinct),
        "A2_distinct_per_100_mean": _mean(distinct),
        "C1_rss_MB_10k_to_end": [
            round(rss[SIZE_BLOCK] / MB, 1) if SIZE_BLOCK in rss else None,
            round(rss[cycles] / MB, 1),
        ],
        "C1_rss_growth": round(rss[cycles] / rss[SIZE_BLOCK], 3) if SIZE_BLOCK in rss else None,
        "C1_ms_first_last_5k": [round(1000 * ms_blocks[0], 2), round(1000 * ms_blocks[-1], 2)],
        "P3_durable_per_1000_min": min(dw) if dw else None,
        "P3_durable_per_1000_mean": _mean(dw),
        "P3_flicker_share": round(crystals.flicker / max(1, ss.field.apparents_total), 3),
        "constructs_mean_per_10k": [round(x, 1) for x in size_blocks],
        "P3_top3_energy_half_ratio": (
            round((sum(e3[half:]) / (len(e3) - half)) / max(1e-9, sum(e3[:half]) / half), 3) if half else None
        ),
        "ledger_proofs": S.get_ledger().count,
        "clock": list(ss.clock.T),
    }


def parse_args(argv: list[str]) -> tuple[int, int]:
    """Read (cycles, stream) from the command line.

    Returns:
        The cycles (at least 1) and the synthetic stream.

    Raises:
        SystemExit: the arguments are not that (exit code 2, with the usage).
    """
    try:
        cycles = int(argv[0]) if argv else 50_000
        stream = int(argv[1]) if len(argv) > 1 else 0
    except ValueError:
        cycles = 0
        stream = 0
    if cycles < 1 or len(argv) > 2:  # noqa: PLR2004 — two arguments at most
        print(USAGE, file=sys.stderr)
        raise SystemExit(2)
    return cycles, stream


if __name__ == "__main__":
    print(json.dumps(main(*parse_args(sys.argv[1:])), indent=1))
