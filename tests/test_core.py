# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Core: the proof ledger and the life of one instance.

Determinism without a PRNG, the cost of a cycle, time that never goes back
(across an era, and past a record older than its ledger), a complete and
tamper-evident record, resume, torn writes, a single writer,
conflict identity across reloads, bounded memory, flat cost, a resumed
instance that equals an uninterrupted one, and a console that resumes as every
program does.
No model and no network: the framework's own run(), with a fixed perception.
Usage: python3 tests/test_core.py        (the first life lasts STEPS=40 cycles)
"""

# pyright: reportPrivateUsage=false
# (the suite reads the framework's internals on purpose)

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the repository: the framework and its tools

import contextlib
import io
import itertools
import json
import os
import re
import statistics
import time
from collections.abc import Iterator
from types import ModuleType
from typing import Any, cast

from sirisys_testkit import (
    FRAMEWORK,
    Checks,
    fresh_framework,
    quiet,
    raises,
    read_jsonl,
    scratch,
)

STEPS = int(os.environ.get("STEPS", "40"))
# The machine's own readings would make two lives incomparable: three fixed states, in turn
READINGS = [
    ("latent", "nominal", 0.55, 0.60),
    ("synchronizing", "coherent", 0.62, 0.48),
    ("resonant", "oscillating", 0.71, 0.66),
]
check = Checks()


def framework() -> ModuleType:
    """Return a fresh copy of the framework whose perception repeats READINGS."""
    m = fresh_framework()
    turn = itertools.count()

    def perceive(include_hour: bool = True) -> list[dict[str, Any]]:  # noqa: ARG001 — as perceive_real
        cpu, mem, cpu_w, mem_w = READINGS[next(turn) % len(READINGS)]
        true = m.TetraState.TRUE
        return [
            {"src": "SYSTEM", "rel": "PERCEIVES", "tgt": f"cpu::{cpu}", "weight": cpu_w, "state": true},
            {"src": "SYSTEM", "rel": "PERCEIVES", "tgt": f"mem::{mem}", "weight": mem_w, "state": true},
            {"src": "SYSTEM", "rel": "PERCEIVES", "tgt": "time::meridian", "weight": 0.75, "state": true},
        ]

    vars(m)["perceive_real"] = perceive  # the framework perceives through it
    return m


def live(m: ModuleType, folder: Path, steps: int) -> tuple[Any, float, str]:
    """Run the framework's own run() in `folder`.

    Returns:
        Its result, the seconds it took and what it printed.
    """
    cwd, printed = Path.cwd(), io.StringIO()
    os.chdir(folder)
    try:
        start = time.perf_counter()
        with contextlib.redirect_stdout(printed):
            result = m.run(steps=steps)
        return result, time.perf_counter() - start, printed.getvalue()
    finally:
        os.chdir(cwd)


def proofs_in(x: object) -> Iterator[dict[str, Any]]:
    """Yield every proof held anywhere in a snapshot."""
    if isinstance(x, dict):
        record = cast("dict[str, Any]", x)  # JSON read back
        if {"witness", "relation", "anchor"} <= record.keys():
            yield record
        else:
            for v in record.values():
                yield from proofs_in(v)
    elif isinstance(x, list):
        for v in cast("list[object]", x):  # JSON read back
            yield from proofs_in(v)


def field_json(field: Any) -> str:  # noqa: ANN401 — a field of a fresh copy of the framework
    """Return `field` as canonical JSON, to compare two fields whole."""
    return json.dumps(field.to_dict(), sort_keys=True, default=str)


def cost_windows(m: ModuleType) -> list[float]:
    """Return the cheapest tenth of cycles 300–450 and of 750–900, in seconds."""
    m.set_ledger(m.ProofLedger(None))
    costs: list[float] = []
    with quiet():
        ss = m.new_session(m.LLMIntermediary(backend="none"))
        for c in range(900):
            start = time.perf_counter()
            m.run_cycle(ss, c)
            costs.append(time.perf_counter() - start)
    return [statistics.quantiles(costs[a:b], n=10)[0] for a, b in ((300, 450), (750, 900))]


check.section(f"1 · Determinism without a PRNG ({STEPS} cycles)")
source = FRAMEWORK.read_text(encoding="utf-8")
check(
    "no PRNG in the framework",
    not re.search(r"^\s*(import|from)\s+(random|secrets)\b|\brandom\.\w+\(", source, re.MULTILINE),
)
named = re.search(r"_v(\d+)_(\d+)\.py$", FRAMEWORK.name)
check(
    "one version, the file name's: no string in the framework writes a version of its own",
    named is not None
    and getattr(fresh_framework(), "__version__", None) == f"{named[1]}.{named[2]}"
    and not re.search(r'"[^"\n]*\bv\d+\.\d+[^"\n]*"', source),
    FRAMEWORK.name,
)
home, twin_home = scratch(), scratch()
m = framework()
(field, _, _, operator, *_), seconds, _ = live(m, home, STEPS)
twin = framework()
(twin_field, *_), _, _ = live(twin, twin_home, STEPS)
twin.get_ledger().close()
check(
    "same percepts → identical field (history-oriented choices)", field_json(field) == field_json(twin_field)
)

check.section("2 · Cost of a cycle")
ledger = home / m.LEDGER_FILE
records = read_jsonl(ledger)
size = ledger.stat().st_size
check(
    "time per cycle within 100 ms (snapshot saved every cycle)",
    1000 * seconds / STEPS <= 100,
    f"{1000 * seconds / STEPS:.1f} ms/cycle · ledger {size / 1024:.0f} KB "
    f"≈ {size / len(records):.0f} B/proof · {len(records) / STEPS:.0f} proofs/cycle",
)

check.section("3 · Time never goes back")
times = [tuple(r["time"]) for r in records]
back = next((i for i in range(1, len(times)) if times[i] < times[i - 1]), None)
check(
    "ledger times non-decreasing (era, offset)",
    back is None,
    f"{len(records)} proofs"
    if back is None
    else f"first violation at {back}: {times[back - 1]}→{times[back]} ({records[back]['relation']})",
)
era = m.InternalClock(0, m.InternalClock.ERA_CAPACITY - 1)
born = era.T
check(
    "the clock crosses an era: the last offset ticks to (era + 1, 0), and ages count across it",
    era.tick() == (1, 0) and era.age_since(born) == 1 and era.age_since((1, 5)) == 0,
)


def resumed_past_its_record() -> tuple[Any, Any, list[tuple[int, ...]], bool]:
    """Live a life saved at cycle 30 that seals proofs up to cycle 40 before a power cut, then resume it.

    Its record is then older than its ledger.

    Returns:
        The last time sealed before the cut, the resumed clock, every time in
        the ledger, and whether the chain verifies.
    """
    folder, mc = scratch(), framework()
    mc.set_ledger(mc.ProofLedger(folder / "ledger.jsonl"))
    with quiet():
        ss = mc.new_session(mc.LLMIntermediary(backend="none"))
        for c in range(40):
            mc.run_cycle(ss, c, percepts=mc.synthetic_percepts(c, 0))
            if c == 29:
                mc.save_session_atomic(folder / "state.json", ss, 30)
    last = mc.get_ledger().last_time
    mc.get_ledger().close()
    mc = framework()
    mc.set_ledger(mc.ProofLedger(folder / "ledger.jsonl"))
    with quiet():
        ss, next_cycle = mc.resume_session(folder / "state.json", mc.LLMIntermediary(backend="none"))
        resumed_at = ss.clock.T
        mc.run_cycle(ss, next_cycle, percepts=mc.synthetic_percepts(next_cycle, 0))
    mc.get_ledger().close()
    stamped = [tuple(r["time"]) for r in read_jsonl(folder / "ledger.jsonl")]
    return last, resumed_at, stamped, mc.verify_ledger(folder / "ledger.jsonl")["ok"]


last, resumed_at, stamped, chain_ok = resumed_past_its_record()
check(
    "a record older than its ledger (a power cut before the save) resumes past the last sealed proof",
    resumed_at > last and stamped == sorted(stamped) and chain_ok,
    f"last sealed {last}, resumed at {resumed_at}",
)

check.section("4 · Nothing trimmed is lost")
state = json.loads((home / m.STATE_FILE).read_text(encoding="utf-8"))
snapshot = list(proofs_in(state["field"]))
sealed = {r["chain_hash"] for r in records}
check(
    "every snapshot proof is in the ledger",
    all(p["chain_hash"] in sealed for p in snapshot),
    f"snapshot holds {len(snapshot)}, ledger holds {len(records)} "
    f"({len(records) - len(snapshot)} only in ledger)",
)
check(
    "snapshot ledger head == ledger file head",
    state["ledger"]["head"] == records[-1]["chain_hash"] and state["ledger"]["count"] == len(records),
)
check(
    "the snapshot keeps the operations the instance keeps (a resumed instance reads what it read)",
    state["ops_log"] == json.loads(json.dumps(operator.ops_log)),
    f"{len(state['ops_log'])} operations",
)

check.section("5 · Tampering is detected")
v = m.verify_ledger(ledger)
check("untouched ledger verifies", v["ok"], f"{v['count']} links")
lines = ledger.read_text(encoding="utf-8").splitlines(True)
k = len(lines) // 2


def edited(rehash: bool = False) -> str:
    """Return line k with its content changed; with rehash, its own hash recomputed too."""
    rec = json.loads(lines[k])
    rec["object"] += "_x"
    if rehash:
        rec["chain_hash"] = m._chain(rec["prev_hash"], m._proof_payload(rec))
    return json.dumps(rec, sort_keys=True, ensure_ascii=False) + "\n"


def tampered(label: str, new_lines: list[str], expect_at: int, reason: str) -> None:
    """Check that a damaged copy of the ledger fails at the right line, for the right reason."""
    copy = home / f"tamper_{label.replace(' ', '_')}.jsonl"
    copy.write_text("".join(new_lines), encoding="utf-8")
    r = m.verify_ledger(copy)
    check(
        f"{label} detected",
        not r["ok"] and r["error_at"] == expect_at and reason in (r["reason"] or ""),
        f"error_at={r['error_at']} reason={r['reason']}",
    )


tampered("content edit", [*lines[:k], edited(), *lines[k + 1 :]], k, "content altered")
tampered("deletion", lines[:k] + lines[k + 1 :], k, "sequence gap")
tampered("reorder", [*lines[:k], lines[k + 1], lines[k], *lines[k + 2 :]], k, "sequence gap")
# The forger rehashes the edited line: that line verifies, the next link breaks
tampered("edit with rehash", [*lines[:k], edited(rehash=True), *lines[k + 1 :]], k + 1, "broken link")
tampered("garbled line", [*lines[:k], "{ not a proof\n", *lines[k + 1 :]], k, "unparseable")

check.section("6 · Resume continues the same chain")
m.get_ledger().close()  # release the single-writer lock
resumed = framework()
_, _, printed = live(resumed, home, 10)
records_after = read_jsonl(ledger)
v = m.verify_ledger(ledger)
check(
    "chain intact across restart",
    v["ok"] and len(records_after) > len(records),
    f"{len(records)} → {len(records_after)} proofs",
)
check("resume reports ledger position", f"{len(records)} proofs" in printed)

check.section("7 · Torn write recovery (power cut mid-line)")
resumed.get_ledger().close()
with ledger.open("a", encoding="utf-8") as f:
    f.write('{"seq": 99999, "partial')
with quiet():  # it reports the recovery itself
    recovered = framework().ProofLedger(ledger)
recovered.close()
v = m.verify_ledger(ledger)
check(
    "torn tail truncated, chain verifies",
    v["ok"] and v["count"] == len(records_after),
    f"{recovered.torn_bytes} bytes moved to .torn",
)
check(".torn sidecar preserves the bytes", ledger.with_name(ledger.name + ".torn").exists())
check(
    "recovered head/count match",
    recovered.count == len(records_after) and recovered.head == records_after[-1]["chain_hash"],
)

check.section("8 · Single writer")
writer = m.ProofLedger(ledger)
check("second writer refused", raises(lambda: m.ProofLedger(ledger), RuntimeError, "fork"))
writer.close()
proof = m.ProofObject(
    id="x",
    subject="s",
    relation="R",
    object="o",
    witness="w",
    anchor="Z0::IDENTITY",
    lagrange="L1",
    time=[0, 0],
)
check(
    "sealing into a closed file ledger raises (no silent loss)",
    raises(lambda: writer.seal(proof), RuntimeError),
)

check.section("9 · Conflict identity survives reload, even with long chains")
m9 = framework()
probe = m9.Construct("probe", m9.Layer.UMBRA_0)
between = {"subject": "a", "object": "b", "anchor": "Z2::CONCORDANCY", "lagrange": m9.LagrangianPoint.L2}
probe.add_proof(m9.ProofObject.make(id="g", relation="CONFLICT", T=(0, 1), tensate_role="TENSOUT", **between))
for i in range(80):  # pushes the founding proof out of the window
    probe.add_proof(m9.ProofObject.make(id=f"p{i}", relation="INTENSIFY", T=(0, 2 + i), **between))
reloaded = m9.Construct.from_dict(json.loads(json.dumps(probe.to_dict())))
check(
    "founding CONFLICT proof outside window, identity kept",
    m9.is_conflict_construct(probe) and m9.is_conflict_construct(reloaded),
    f"in-memory chain {len(probe.proof_chain)} (window {m9.CHAIN_WINDOW}), "
    f"snapshot {len(reloaded.proof_chain)}, proofs_total {reloaded.proofs_total}",
)

check.section("10 · SHIFT records, bounded memory, flat compute cost (400 cycles)")
home10, m10 = scratch(), framework()
(field10, *_), _, _ = live(m10, home10, 400)
ledger10 = home10 / m10.LEDGER_FILE
shifts = sum(1 for r in read_jsonl(ledger10) if r["relation"] == "SHIFT")
check("Sombunal shifts are sealed in the ledger", shifts > 0, f"{shifts} SHIFT records")
longest = max(len(c.proof_chain) for c in field10.constructs.values())
check(
    "working memory bounded",
    longest <= m10.CHAIN_WINDOW
    and len(field10.termination_log) <= m10.TERMINATION_WINDOW
    and len(field10.terminated_names) <= m10.TERMINATED_INDEX_WINDOW,
    f"max chain {longest}, termination_log {len(field10.termination_log)}, "
    f"index {len(field10.terminated_names)}",
)
check("400-cycle ledger verifies", m10.verify_ledger(ledger10)["ok"])
m10.get_ledger().close()
# The canonical cycle alone, without file I/O, compared on the cheapest tenth of each
# window: a cost that grows lifts every cycle, a busy machine (another program, the
# garbage collector) slows only some of them. A window found slower is measured once
# more, on a new life: a cost that grows shows again, a passing load seldom does.
early, late = cost_windows(m10)
remeasured = late / early >= 1.3
if remeasured:
    early, late = cost_windows(framework())
check(
    "compute cost per cycle flat (late/early < 1.3)",
    late / early < 1.3,
    f"{1000 * early:.2f} → {1000 * late:.2f} ms/cycle (cheapest tenth"
    + ("; measured again on a new life)" if remeasured else ")"),
)

check.section("11 · A resumed instance equals an uninterrupted one")


def head_after(total: int, cut: int | None = None) -> str:
    """Return the ledger head after `total` cycles of stream 0, optionally saved and resumed at `cut`."""
    folder, m = scratch(), framework()
    m.set_ledger(m.ProofLedger(folder / "ledger.jsonl"))
    with quiet():
        ss = m.new_session(m.LLMIntermediary(backend="none"))
        for c in range(cut or total):
            m.run_cycle(ss, c, percepts=m.synthetic_percepts(c, 0))
        if cut:
            m.save_session_atomic(folder / "state.json", ss, cut)
            m.get_ledger().close()
            m = framework()
            m.set_ledger(m.ProofLedger(folder / "ledger.jsonl"))
            ss, next_cycle = m.resume_session(folder / "state.json", m.LLMIntermediary(backend="none"))
            for c in range(next_cycle, total):
                m.run_cycle(ss, c, percepts=m.synthetic_percepts(c, 0))
    head: str = m.get_ledger().head
    m.get_ledger().close()
    return head


straight, with_cut = head_after(200), head_after(200, cut=97)
check(
    "same ledger head after 200 cycles, with or without a cut at cycle 97",
    straight == with_cut,
    straight[:16],
)

check.section("12 · The console resumes as every program does")
home12, m12 = scratch(), framework()
live(m12, home12, 3)
m12.get_ledger().close()
state12 = home12 / m12.STATE_FILE
check(
    "run() keeps the previous record and the high-water mark",
    state12.with_name(state12.name + ".prev").exists() and state12.with_name(state12.name + ".hwm").exists(),
)
state12.write_text("{ damaged", encoding="utf-8")
m12 = framework()
_, _, printed = live(m12, home12, 2)
m12.get_ledger().close()
check(
    "a damaged record resumes from the previous one, never from a fresh field",
    f"({state12.name}.prev)" in printed
    and "First boot" not in printed
    and m12.verify_ledger(home12 / m12.LEDGER_FILE)["ok"],
)
unreadable, old = scratch(), scratch()
(unreadable / "state.json").write_text("{ damaged", encoding="utf-8")
(unreadable / "state.json.prev").write_text("[1, 2", encoding="utf-8")
(old / "state.json").write_text(json.dumps({"cycle": 3}), encoding="utf-8")
check(
    "a record unreadable with no readable previous copy, or older than the proof ledger, stops the start "
    "(ContinuityError), never a fresh field",
    raises(lambda: m12.resume_session(unreadable / "state.json"), m12.ContinuityError, "cannot be read")
    and raises(lambda: m12.resume_session(old / "state.json"), m12.ContinuityError, "no proof ledger"),
)
for record in home12.glob(state12.name + "*"):
    record.unlink()
m12 = framework()
kept = len(read_jsonl(home12 / m12.LEDGER_FILE))
check(
    "a ledger whose state is gone is never written over by a new field",
    raises(lambda: live(m12, home12, 1), m12.ContinuityError, "no state record")
    and len(read_jsonl(home12 / m12.LEDGER_FILE)) == kept,
    f"{kept} proofs kept",
)
m12.get_ledger().close()

check.finish()
