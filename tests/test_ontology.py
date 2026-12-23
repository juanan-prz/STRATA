# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Ontological invariants of the field, checked cycle by cycle.

The other suites guard the record (chain, cuts, tampering, continuity). This
one guards what the field must be, from the primary source:
  - Zero Points are never operands: they are the Universal apparents (TMC p.22).
    Nor is the I's approach to the Sombunal: it is the attempt on the
    unreachable, not a unit of the field (Understanding_TMC p.70).
  - The older operand leads and the product inherits its handedness
    (Law 6, TMC p.35; first chirality dyad, p.50).
  - An Apparent is incontrovertible: while it exists it is never demoted, its
    crystal state never changes and its identity never shifts (TMC p.14).
  - A crystal holds at most the tension of its own commitment, whenever it
    banked it: once collapsed it is no "free modulator" (Understanding_TMC p.81).
  - Half to Each (TMC pp.110, 114): a BOTH channel that closes exchanges one
    [Ꮠ], one [Ꮙ] to each end (TMC pp.24, 26), whatever its weight and age,
    and the scan reports every closure, those that re-arm at once included.
  - The escapement (TMC p.24): each BOTH channel beats on its own. A channel
    that closes re-arms wherever it stands, and a sibling still in BOTH keeps
    the exchange it has accumulated (TMC p.59: no leftovers).
  - The Halo toward the Apparent (TMC pp.47, 55): what dissolves of a
    crystal's exchanges presses on its support from all sides and repairs it,
    never past its strength at birth (TMC p.14).
  - Nothing vanishes silently: every construct that leaves the field leaves a
    TERMINATE proof (Compiler Guide pp.203-204).
  - The Stop Chasm and the Adsurdic threshold (TMC p.41): never more than
    MAX_CONFLICTS_PER_CYCLE conflicts in a cycle, and conflict recursion never
    deeper than MAX_CF_DEPTH.
  - The anchors (Zero Points, I::Am, I::AmNot, SYSTEM) never conclude, and
    I::Am, I::AmNot and SYSTEM never crystallize: they are the field's
    generative substrate, and lock_apparent refuses them.
  - A pair enters a cycle at most once: the foundational pair
    [I::Am] :: [I::AmNot] concords at most once per cycle.
  - The field's own tolerance stays between its floor and 1.
  - "all [Apparents] must be [Existents]" (TMC p.22): no crystal concludes in
    the cycle it forms, none is admitted with a support that would not hold
    one breath later (TMC pp.14, 45), and the UCO does not erode that support
    during the crystal's first breath. "The non-existent [00] ... cannot be an
    apparent" (TMC p.22): a unit crystallizes only in an existent state, TRUE
    or BOTH, never NEITHER.
  - The exchange makes existent (TMC p.25): a BOTH channel that completes its
    exchange at the quantum stays TRUE.
  - [::] from the key (TMC pp.16, 102): on the pair (is, is-not) every product
    is the join, is OR and is-not OR; NEITHER × NEITHER stays the reversion.
    The matrix keeps the UNIT LOGIC line of the same key, "T = F, F = T"
    (TMC p.102), read as a duality: exchanging TRUE and FALSE in both
    operands exchanges the product.
  - The breath at the field's pace (TMC pp.44-45; v13.17): the inward half
    turns sooner when the cycle's closures run above their mean over a breath,
    later when below; the outward half keeps the base pace.
  - The scan suspends nothing (v13.17): a light edge of a diverging group
    keeps its state; an existing edge passes to NEITHER only by the erosion
    of contradiction.
  - The self's loop at the [00] (TMC p.16): the product of the foundational
    pair, "[I am that I am]: :[I am not that I am not]", is NEITHER, Walsh's
    favourite variant of "Self :: Not Self", in either order; the join answers
    every other concordance.
  - The unreal meets the unreal (TMC p.44): units in NEITHER are routed only
    against each other, and their encounter is the conflict. A conflict in
    NEITHER is unreal too: it meets the unreal, and their encounter is a deeper
    conflict (TMC p.41), never a pairing with an existent unit. A conflict does
    not mature: TMC names no growth of a conflict's energy, and since v13.14
    its parents' persistence changes nothing.
  - No randomness with a model in the loop (TMC p.42): every request carries a
    seed oriented by the history, and two identical runs seal the same ledger.
Every life runs the minimal profile. The model is a local, deterministic fake.
Usage: python3 tests/test_ontology.py [cycles per stream]        (default 400)
"""

# pyright: reportPrivateUsage=false
# (the suite reads the framework's internals on purpose)

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the repository: the framework and its tools

import itertools
import json
import math
from collections.abc import Iterator
from typing import Any

from sirisys_testkit import Checks, FakeModel, quiet

from sirisys_loader import load_framework

with quiet():
    S = load_framework()
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400
CO = S.ConcordancyOperator
INVARIANTS = (
    "zp_operand",
    "approach_operand",
    "leader_not_older",
    "chirality_not_leader",
    "crystal_changed",
    "crystal_over_cap",
    "vanished_silently",
    "stop_chasm",
    "adsurdic",
    "anchor_concluded",
    "tolerance_out",
    "crystal_concluded_at_birth",
    "anchor_crystallized",
    "foundational_twice",
)
check = Checks()


def crystals_of(field: Any) -> dict[str, tuple[Any, int]]:  # noqa: ANN401 — the framework's field
    """Return each crystal's state and version: what an Apparent must keep while it exists."""
    return {
        n: (c.crystal_state, c.version) for n, c in field.constructs.items() if c.layer == S.Layer.APPARENT
    }


def broken_in(  # noqa: C901, PLR0912 — one branch per invariant: the list is the specification
    ss: Any,  # noqa: ANN401 — the framework's Session
    cycle: int,
    present: set[str],
    crystals: dict[str, tuple[Any, int]],
    terminations_before: int,
) -> Iterator[str]:
    """Yield the invariants broken in `cycle`, once per offending construct or operation.

    `present`, `crystals` and `terminations_before` are the field as it stood before the cycle.
    """
    f = ss.field
    k = f.terminations_total - terminations_before
    ended = {t.meta["name"]: t for t in (f.termination_log[-k:] if k else [])}
    for name, t in ended.items():
        if t.meta["final_layer"] == "APPARENT" and name not in crystals:
            yield "crystal_concluded_at_birth"
    for name, (state, version) in crystals.items():
        c = f.constructs.get(name)
        if c is not None and (
            c.layer != S.Layer.APPARENT or c.crystal_state != state or c.version != version
        ):
            yield "crystal_changed"
    for c in f.constructs.values():
        if c.layer == S.Layer.APPARENT and c.recursion_exchanged > S.THRESHOLD_APPARENT + 1e-12:
            yield "crystal_over_cap"
    for name in present - set(f.constructs):
        if name not in ended:
            yield "vanished_silently"
    ops = [op for op in ss.concordancy.ops_log if op["cycle"] == cycle]
    conflicts = [op for op in ops if op.get("state") == "CONFLICT"]
    if sum(1 for op in ops if {op["x"], op["y"]} == S.FOUNDATIONAL) > 1:
        yield "foundational_twice"
    if len(conflicts) > CO.MAX_CONFLICTS_PER_CYCLE:
        yield "stop_chasm"
    if any(op.get("depth", 0) > CO.MAX_CF_DEPTH for op in conflicts) or any(
        e.concordancy_depth > CO.MAX_CF_DEPTH for e in f.edges
    ):
        yield "adsurdic"
    if any(a not in f.constructs for a in S.ANCHORS):
        yield "anchor_concluded"
    if any(
        f.constructs[a].layer == S.Layer.APPARENT for a in S.ANCHORS - set(S.ZERO_POINTS) if a in f.constructs
    ):
        yield "anchor_crystallized"
    if not S.TOLERANCE_FLOOR <= f.tolerance <= 1.0:
        yield "tolerance_out"
    for op in ops:
        x, y, z = op["x"], op["y"], op["z"]
        if x in S.ZERO_POINTS or y in S.ZERO_POINTS:
            yield "zp_operand"
        if x.startswith("SOMBUNAL::approach") or y.startswith("SOMBUNAL::approach"):
            yield "approach_operand"
        cx, cy, cz = f.constructs.get(x), f.constructs.get(y), f.constructs.get(z)
        if cx and cy:
            if (tuple(cx.born_at), x) > (tuple(cy.born_at), y):
                yield "leader_not_older"
            if cz and op.get("state") != "CONFLICT" and cz.chirality != cx.chirality:
                yield "chirality_not_leader"


def life(stream: int, cycles: int, llm: Any) -> tuple[dict[str, list[int]], str, int]:  # noqa: ANN401
    """Live one life on synthetic stream `stream`, with the intermediary `llm`.

    Returns:
        The cycles at which each invariant was broken, the ledger head and the
        number of crystals formed.
    """
    S.set_ledger(S.ProofLedger(None))
    broken: dict[str, list[int]] = {name: [] for name in INVARIANTS}
    with quiet():
        ss = S.new_session(llm)
        f = ss.field
        for c in range(cycles):
            before = set(f.constructs), crystals_of(f), f.terminations_total
            S.run_cycle(
                ss, c, percepts=S.synthetic_percepts(c, stream, False), narrate=False, include_hour=False
            )
            for name in broken_in(ss, c, *before):
                broken[name].append(c)
    return broken, S.get_ledger().head, f.apparents_total


check.section(f"1 · Field invariants (3 streams × {N} cycles, no model)")
broken: dict[str, list[int]] = {name: [] for name in INVARIANTS}
formed = 0
for stream in (0, 1, 2):
    with quiet():
        llm = S.LLMIntermediary(backend="none")
    b, _head, crystals = life(stream, N, llm)
    formed += crystals
    for name, cycles in b.items():
        broken[name] += cycles
check(
    "Zero Points are never operands (TMC p.22), nor is the I's approach to the Sombunal "
    "(Understanding_TMC p.70)",
    not broken["zp_operand"] and not broken["approach_operand"],
    f"Zero Points at cycles {broken['zp_operand'][:5]}, approaches at {broken['approach_operand'][:5]}",
)
check("the older operand leads (Law 6, TMC p.35)", not broken["leader_not_older"])
check("the product inherits the leader's handedness (TMC p.50)", not broken["chirality_not_leader"])
check(
    "a crystal is never demoted, restated or shifted (TMC p.14)",
    not broken["crystal_changed"],
    f"{formed} crystals formed",
)
with quiet():
    S.set_ledger(S.ProofLedger(None))
    probe = S.new_session(S.LLMIntermediary(backend="none"))
probe.field.add_construct("CAP::banked", S.Layer.UNIT_1)
probe.field.constructs["CAP::banked"].recursion_exchanged = 2 * S.TetralemmaEngine.EXCHANGE_QUANTUM
probe.field.lock_apparent("CAP::banked")
check(
    "a crystal holds at most the tension of its own commitment, also what it banked before committing "
    "(Understanding_TMC p.81): locked with twice the quantum banked it keeps THRESHOLD_APPARENT, and no "
    "crystal ever holds more",
    probe.field.constructs["CAP::banked"].recursion_exchanged == S.THRESHOLD_APPARENT
    and not broken["crystal_over_cap"],
    f"{len(broken['crystal_over_cap'])} crystal-cycles over the cap",
)
# Half to Each (TMC pp.110, 114): a closing BOTH channel exchanges one [Ꮠ], one [Ꮙ] to each end
# (TMC pp.24, 26), whatever its weight and its age; an anchor banks nothing and a crystal holds at most
# its commitment
with quiet():
    S.set_ledger(S.ProofLedger(None))
    h2e = S.new_session(S.LLMIntermediary(backend="none"))
q, quo = S.TetralemmaEngine.EXCHANGE_QUANTUM, S.TetralemmaEngine.QUO
for name in ("H2E::a", "H2E::b", "H2E::c"):
    h2e.field.add_construct(name, S.Layer.UNIT_1)
h2e.field.add_construct("H2E::crystal", S.Layer.UNIT_1)
h2e.field.lock_apparent("H2E::crystal")
h2e.field.constructs["H2E::crystal"].recursion_exchanged = S.THRESHOLD_APPARENT - quo / 2
closing = []
for src, tgt, w in (("H2E::a", "H2E::b", 0.6), ("I::Am", "H2E::c", 0.9), ("H2E::a", "H2E::crystal", 0.75)):
    e = h2e.field.add_edge(src, "::", tgt, weight=w, state=S.TetraState.BOTH)
    e.both_age = -(-q // w) - 1  # the next scan brings it to the quantum
    closing.append(e)
ends = ("H2E::a", "H2E::b", "H2E::c", "H2E::crystal", "I::Am")
held = {n: h2e.field.constructs[n].recursion_exchanged for n in ends}
with quiet():
    closed = S.TetralemmaEngine().scan(h2e.field)
gain = {n: round(h2e.field.constructs[n].recursion_exchanged - held[n], 9) for n in ends}
check(
    "Half to Each: a BOTH channel that reaches the quantum gives each end one [Ꮙ], whatever it weighed and "
    "however long it stood (the end of two closing channels gets two); an anchor banks nothing; a crystal "
    "fills up to its commitment, no more; the channel's exchange starts afresh; the scan reports the three "
    "closures, the two that re-arm at once included",
    gain["H2E::b"] == quo
    and gain["H2E::c"] == quo
    and gain["H2E::a"] == 2 * quo
    and gain["I::Am"] == 0
    and h2e.field.constructs["H2E::crystal"].recursion_exchanged == S.THRESHOLD_APPARENT
    and all(e.both_age == 0 for e in closing)
    and closed == len(closing),
    f"[Ꮙ] = {quo}, gains {gain}, closures reported {closed}",
)
# The escapement (TMC p.24): each BOTH channel beats on its own. Three channels from one source: when the
# oldest closes, the younger ones keep their age; when the youngest closes, it re-arms although the older
# ones are still in BOTH
with quiet():
    S.set_ledger(S.ProofLedger(None))
    esc = S.new_session(S.LLMIntermediary(backend="none"))
ef, eng = esc.field, S.TetralemmaEngine()
ef.add_construct("ESC::src", S.Layer.UNIT_1)
chan = {}
for tgt, w in (("ESC::a", 0.9), ("ESC::b", 0.8), ("ESC::c", 0.7)):
    ef.add_construct(tgt, S.Layer.UNIT_1)
    chan[tgt] = ef.add_edge("ESC::src", "::", tgt, weight=w, state=S.TetraState.BOTH)
chan["ESC::a"].both_age = -(-q // 0.9) - 1  # the next scan brings the oldest to the quantum
chan["ESC::b"].both_age, chan["ESC::c"].both_age = 5, 7
with quiet():
    eng.scan(ef)
first = {t: (e.state.name, e.both_age) for t, e in chan.items()}
chan["ESC::c"].both_age = -(-q // 0.7) - 1  # now the youngest reaches the quantum
with quiet():
    eng.scan(ef)
second = {t: (e.state.name, e.both_age) for t, e in chan.items()}
check(
    "the escapement (TMC p.24): a channel that closes re-arms and starts afresh, wherever it stands; its "
    "siblings in BOTH keep the exchange they carry (TMC p.59)",
    first == {"ESC::a": ("BOTH", 0), "ESC::b": ("BOTH", 6), "ESC::c": ("BOTH", 8)}
    and second == {"ESC::a": ("BOTH", 1), "ESC::b": ("BOTH", 7), "ESC::c": ("BOTH", 0)},
    f"oldest closes: {first}; youngest closes: {second}",
)
# The admission over one breath (TMC pp.14, 22, 45): a support that holds now but not one breath later
# does not admit a crystal; one that holds a breath later does
with quiet():
    S.set_ledger(S.ProofLedger(None))
    adm = S.new_session(S.LLMIntermediary(backend="none"))
af = adm.field
edge_of = {}
for name, w in (("ADM::edge", 0.105), ("ADM::held", 0.12)):
    af.add_construct(name, S.Layer.UNIT_1)
    edge_of[name] = af.add_edge(f"{name}::source", "::", name, weight=w)
    af.constructs[name].recursion_exchanged = 5.0
for _ in range(8):
    af.clock.tick()
with quiet():
    S.CussiveCollapseEngine().collapse(af, af.clock)
check(
    "the admission over one breath: a support that holds now but not one breath later (TMC p.45) admits no "
    "crystal; one that still holds then does (TMC pp.14, 22)",
    af.edge_holds(edge_of["ADM::edge"], into_crystal=True)
    and not af.edge_holds(edge_of["ADM::edge"], into_crystal=True, ahead=1)
    and af.constructs["ADM::edge"].layer == S.Layer.UNIT_1
    and af.constructs["ADM::held"].layer == S.Layer.APPARENT,
    f"weight 0.105: {af.constructs['ADM::edge'].layer.name}; "
    f"weight 0.12: {af.constructs['ADM::held'].layer.name}",
)
# The first breath (TMC pp.14, 22, 45): a crystal's BOTH support, its source deep in the umbragiac zone, is
# not eroded until the field's carrier has turned once since the crystal's birth, on the field's clock, and
# erodes on the next pass; the same source's edge into a unit that is no crystal erodes from the first pass.
# The breath is slowed here (no closures against a running mean of one), so it lasts longer than a base
# breath: the support is spared past BREATH_PERIOD passes.
with quiet():
    S.set_ledger(S.ProofLedger(None))
    fb = S.new_session(S.LLMIntermediary(backend="none"))
ff = fb.field
held = ff.add_edge("FB::source", "::", "FB::crystal", weight=0.46, state=S.TetraState.BOTH)
loose = ff.add_edge("FB::source", "::", "FB::unit", weight=0.46, state=S.TetraState.BOTH)
ff.closure_mean = 1.0


def turned(f: Any, mark: tuple[int, float] | None) -> float | None:  # noqa: ANN401 — the framework's field
    """How far the field's carrier has turned since `mark`, a (breaths, phase) it was at; None without one."""
    return None if mark is None else 2 * math.pi * (f.breaths - mark[0]) + f.breath_phase - mark[1]


with quiet():
    ff.lock_apparent("FB::crystal")
    born = (ff.breaths, ff.breath_phase)
    trace, turn, kept, legacy, before = [], None, None, None, None
    for cyc in range(4 * S.BREATH_PERIOD):
        if cyc:
            ff.breathe(0)  # the inward half at its slowest pace
        if turn is None and (turned(ff, born) or 0.0) >= 2 * math.pi - S.PHASE_EPSILON:
            turn = cyc
        S.UCO().apply(ff, cyc)
        trace.append((round(held.weight, 4), held.state.name))
        if cyc == S.BREATH_PERIOD // 2:  # a save and a resume in the middle of the breath
            state = json.loads(json.dumps(ff.to_dict()))
            kept = getattr(
                S.ConcordancyField.from_dict(state, ff.clock).constructs["FB::crystal"],
                "first_breath_from",
                None,
            )
            # a state from v13.16 or an early v13.17: the passes left of a base breath
            for cd in state["constructs"]:
                if cd["name"] == "FB::crystal":
                    cd["first_breath_from"], cd["first_breath"] = None, S.BREATH_PERIOD - cyc - 1
            old = S.ConcordancyField.from_dict(state, ff.clock)
            legacy = turned(old, getattr(old.constructs["FB::crystal"], "first_breath_from", None))
            for cd in state["constructs"]:  # a state from before v13.16
                cd.pop("first_breath", None)
            before = getattr(
                S.ConcordancyField.from_dict(state, ff.clock).constructs["FB::crystal"],
                "first_breath_from",
                0,
            )
        if turn is not None and cyc > turn:
            break
spared = trace[:turn] if turn else []
check(
    "the first breath (TMC pp.14, 22, 45): the UCO spares a crystal's support until the field's carrier has "
    "turned once since its birth, on the field's clock, and erodes it on the next pass, while the same "
    "source's edge into a unit erodes from the first pass; the mark survives a save and a resume, a state "
    "that counted passes resumes as far into the breath as those passes at the base pace, and a state from "
    "before v13.16 resumes with none",
    ff.constructs["FB::crystal"].layer == S.Layer.APPARENT
    and turn is not None
    and turn > S.BREATH_PERIOD
    and all(t == (0.46, "BOTH") for t in spared)
    and trace[turn][0] < 0.46
    and getattr(ff.constructs["FB::crystal"], "first_breath_from", 0) is None
    and loose.weight < 0.46
    and kept == born
    and legacy is not None
    and abs(legacy - (S.BREATH_PERIOD // 2 + 1) * 2 * math.pi / S.BREATH_PERIOD) < 1e-9
    and before is None,
    f"spared {sum(t == (0.46, 'BOTH') for t in spared)} passes, a breath of {turn} cycles; then "
    f"{trace[turn] if turn is not None else None}; the unit's edge {loose.weight:.3f}; a resume mid-breath "
    f"keeps {kept}; a state with passes resumes {legacy}",
)


# The breath at the field's pace (TMC pp.44-45; v13.17): the inward half (phase 0 -> pi) turns sooner when the
# closures run above their mean over a breath and later when below; the outward half keeps the base pace; each
# turn adds one breath; the running mean survives a save and a resume, and a state from before v13.17 has none
def one_breath(k: int, mean: float | None) -> tuple[int, int, Any]:
    """Live one breath with `k` closures every cycle and running mean `mean`.

    Returns:
        The cycles of its inward half, those of its outward half, and the field.
    """
    with quiet():
        S.set_ledger(S.ProofLedger(None))
        f = S.new_session(S.LLMIntermediary(backend="none")).field
    f.closure_mean, b0, inward, outward = mean, f.breaths, 0, 0
    while f.breaths == b0:
        if f.breath_phase < math.pi - 1e-9:
            inward += 1
        else:
            outward += 1
        f.breathe(k)
    return inward, outward, f


fast, slow, steady = one_breath(8, 4.0), one_breath(1, 4.0), one_breath(3, None)
state = json.loads(json.dumps(steady[2].to_dict()))
kept = S.ConcordancyField.from_dict(state, steady[2].clock).closure_mean
state.pop("closure_mean")
pre1317 = S.ConcordancyField.from_dict(state, steady[2].clock).closure_mean
check(
    "the breath at the field's pace (TMC pp.44-45): with the closures above their mean the inward half "
    "turns sooner, below it later, and steady at the base pace; the outward half keeps the base pace; the "
    "running mean survives a save and a resume, and a state from before v13.17 resumes with none",
    fast[0] < S.BREATH_PERIOD // 2 < slow[0]
    and steady[0] == S.BREATH_PERIOD // 2
    and fast[1] == slow[1] == steady[1] == S.BREATH_PERIOD // 2
    and kept == 3
    and pre1317 is None,
    f"inward/outward cycles: fast {fast[:2]}, slow {slow[:2]}, steady {steady[:2]}; mean kept {kept}",
)
# The approach keeps the field's breath (TMC pp.14, 45; v13.17): the I approaches the Sombunal on the cycle a
# breath begins, at full expansion, whatever the breath lasts. Here the closures run above their mean in the
# inward half and below it in the outward half, so after the first the breaths are shorter than the base one
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ab = S.new_session(S.LLMIntermediary(backend="none"))
ab.tetralemma.scan = lambda field: 8 if field.breath_phase < math.pi else 1  # the cycle's closures
at, open_at, off, seen = [], [], 0, None
for c in range(120):
    begins = seen is None or ab.field.breaths > seen  # genesis, or a turn in the cycle before
    seen, phase = ab.field.breaths, ab.field.breath_phase
    with quiet():
        r = S.run_cycle(ab, c, percepts=S.synthetic_percepts(c, 0, False), narrate=False, include_hour=False)
    if r["approach"]:
        at.append(c)
        open_at.append((1 - math.cos(phase)) / 2)
    off += begins != bool(r["approach"])  # a breath begun without its approach, or an approach mid-breath
gaps = [b - a for a, b in itertools.pairwise(at)]
check(
    "the approach keeps the field's breath (TMC pp.14, 45): with the breaths shorter than the base one, the "
    "I approaches on the cycle each breath begins, at full expansion, and not every BREATH_PERIOD cycles",
    at[0] == 0
    and off == 0
    and len(gaps) >= 4
    and all(g < S.BREATH_PERIOD for g in gaps[1:])  # the first breath starts at the base pace
    and max(open_at) < 1e-9,
    f"approaches at cycles {at}; contraction at the start of their cycles at most {max(open_at):.1e}",
)
# The approach's edge is one [Ꮙ], in NEITHER (TMC pp.25-26; v13.17): a Tensin whose Tensout never comes
# never converts and never exists, and it weighs the same whatever the I holds (an absolute ground, p.25)
with quiet():
    S.set_ledger(S.ProofLedger(None))
    aq = S.new_session(S.LLMIntermediary(backend="none"))
edges_q, i_means = [], []
for c in range(80):
    with quiet():
        r = S.run_cycle(aq, c, percepts=S.synthetic_percepts(c, 0, False), narrate=False, include_hour=False)
    if r["approach"]:
        e = next(e for e in aq.field.edges if e.tgt == r["approach"])
        edges_q.append((e.src, e.rel, e.weight, e.state))
        i_means.append(round(aq.concordancy._mean_weight(aq.field, "I::Am"), 4))
check(
    "the approach's edge is one Quo, in NEITHER (TMC pp.25-26): every edge I::Am -APPROACHES-> weighs "
    "TetralemmaEngine.QUO, whatever the I's mean weight, and is NEITHER",
    len(edges_q) >= 3
    and all(x == ("I::Am", "APPROACHES", S.TetralemmaEngine.QUO, S.TetraState.NEITHER) for x in edges_q)
    and len(set(i_means)) > 1,
    f"{len(edges_q)} approaches; weights {sorted({x[2] for x in edges_q})}; "
    f"states {sorted({x[3].value for x in edges_q})}; the I's mean weight {sorted(set(i_means))}",
)
# The scan suspends nothing (v13.17): a light edge (0.17) whose sibling has another target keeps its
# state; only the erosion of contradiction suspends an existing edge
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ws = S.new_session(S.LLMIntermediary(backend="none"))
light = ws.field.add_edge("WS::source", "::", "WS::a", weight=0.17, state=S.TetraState.TRUE)
heavy = ws.field.add_edge("WS::source", "::", "WS::b", weight=0.30, state=S.TetraState.TRUE)
with quiet():
    S.TetralemmaEngine().scan(ws.field)
check(
    "the scan suspends nothing: a light edge of a diverging group keeps its state (v13.17 retired the "
    "suspension by weight)",
    light.state == S.TetraState.TRUE and heavy.state == S.TetraState.TRUE,
    f"light {light.state.name}, heavy {heavy.state.name}",
)
# The exchange makes existent (TMC p.25): a BOTH channel with no diverging sibling that reaches the quantum
# closes TRUE and starts afresh
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ex = S.new_session(S.LLMIntermediary(backend="none"))
xf = ex.field
xf.add_construct("EX::src", S.Layer.UNIT_1)
xf.add_construct("EX::tgt", S.Layer.UNIT_1)
lone = xf.add_edge("EX::src", "::", "EX::tgt", weight=0.8, state=S.TetraState.BOTH)
lone.both_age = -(-q // 0.8) - 1  # the next scan brings it to the quantum
with quiet():
    S.TetralemmaEngine().scan(xf)
check(
    "the exchange makes existent (TMC p.25): a BOTH channel that completes its exchange at the quantum "
    "stays TRUE, not NEITHER, and starts afresh",
    lone.state == S.TetraState.TRUE
    and lone.both_age == 0
    and xf.constructs["EX::tgt"].recursion_exchanged == S.TetralemmaEngine.QUO,
    f"{lone.state.name}, age {lone.both_age}, banked {xf.constructs['EX::tgt'].recursion_exchanged}",
)
# Only the existent crystallizes (TMC p.22): three units with tension and support enough to crystallize,
# whose states are TRUE, BOTH and NEITHER; the NEITHER one stays a unit
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ext = S.new_session(S.LLMIntermediary(backend="none"))
tf = ext.field
for name, state in (
    ("EXI::true", S.TetraState.TRUE),
    ("EXI::both", S.TetraState.BOTH),
    ("EXI::neither", S.TetraState.NEITHER),
):
    tf.add_construct(name, S.Layer.UNIT_1)
    tf.add_edge(f"{name}::source", "::", name, weight=0.6, state=state)
    tf.constructs[name].recursion_exchanged = 5.0
for _ in range(8):
    tf.clock.tick()
with quiet():
    S.CussiveCollapseEngine().collapse(tf, tf.clock)
layers = {n: tf.constructs[n].layer.name for n in ("EXI::true", "EXI::both", "EXI::neither")}
check(
    "only the existent crystallizes (TMC p.22): units in TRUE and BOTH become Apparent; one in NEITHER, "
    "the [00], stays a unit with the same tension and support",
    layers == {"EXI::true": "APPARENT", "EXI::both": "APPARENT", "EXI::neither": "UNIT_1"}
    and tf.constructs["EXI::both"].crystal_state == S.TetraState.BOTH,
    f"{layers}",
)
# [::] from the key (TMC pp.16, 102): the matrix is the join on the pair (is, is-not), with the encoding
# written here independently of the framework; NEITHER x NEITHER stays outside it, as the reversion
T_, F_, B_, N_ = S.TetraState.TRUE, S.TetraState.FALSE, S.TetraState.BOTH, S.TetraState.NEITHER
enc = {T_: (1, 0), F_: (0, 1), B_: (1, 1), N_: (0, 0)}
dec = {v: k for k, v in enc.items()}
want = {
    (x, y): None if x == y == N_ else dec[(enc[x][0] | enc[y][0], enc[x][1] | enc[y][1])]
    for x in S.TetraState
    for y in S.TetraState
}
earlier = {(T_, T_): T_, (T_, B_): B_, (B_, T_): B_, (B_, B_): B_, (T_, F_): B_, (F_, T_): B_}
check(
    "[::] from the key (TMC pp.16, 102): every product is the join of its operands' (is, is-not), "
    "NEITHER x NEITHER stays the reversion, and the cells with TRUE or BOTH operands are as before",
    dict(CO.COMPATIBLE) == want and all(CO.COMPATIBLE[k] == v for k, v in earlier.items()),
    f"{sum(CO.COMPATIBLE.get(k) == v for k, v in want.items())}/16 cells",
)
# "Implicit at the UNIT LOGIC level: ... T = F, F = T" (TMC p.102), read as a duality (Level 3): exchanging
# TRUE and FALSE in both operands exchanges the product, and the reversion stays the reversion. The duality
# is the matrix's: existence is not dual, since only TRUE and BOTH crystallize (TMC p.22, checked above)
swap = {T_: F_, F_: T_, B_: B_, N_: N_}
undual = [
    (x, y)
    for (x, y), z in CO.COMPATIBLE.items()
    if CO.COMPATIBLE[(swap[x], swap[y])] != (None if z is None else swap[z])
]
check(
    '[::] keeps the UNIT LOGIC duality (TMC p.102: "T = F, F = T"): exchanging TRUE and FALSE in both '
    "operands exchanges the product",
    len(CO.COMPATIBLE) == 16 and not undual,
    f"{16 - len(undual)}/16 cells",
)
# The self's loop at the [00] (TMC p.16): "[I am that I am]: :[I am not that I am not]", explored at
# the "[00] tier"; Walsh's favourite variant of "Self :: Not Self" is "Neither do you or existence
# exist, nor do you or existence not exist". The foundational product is NEITHER in either order,
# though the join of the operands' states is existent (the matrix itself stays the join: the check above)
with quiet():
    S.set_ledger(S.ProofLedger(None))
    sl = S.new_session(S.LLMIntermediary(backend="none"))
sf = sl.field
joined = CO.COMPATIBLE[(sf.dominant_state("I::Am"), sf.dominant_state("I::AmNot"))]
with quiet():
    loop = [
        sl.concordancy.execute(sf, a, b, 0, {"used": 0})
        for a, b in (("I::Am", "I::AmNot"), ("I::AmNot", "I::Am"))
    ]
loop_states = [sf.dominant_state(z) if z in sf.constructs else None for z in loop]
check(
    "the self's loop at the [00] (TMC p.16): [I::Am] :: [I::AmNot] gives NEITHER in either order, where the "
    "join of its operands would give an existent state",
    joined in (S.TetraState.TRUE, S.TetraState.BOTH) and loop_states == [S.TetraState.NEITHER] * 2,
    f"join {joined.name if joined else None}, loop {[x.name if x else None for x in loop_states]}",
)
# The unreal meets the unreal (TMC p.44): units in NEITHER and one in TRUE; the NEITHER units are routed
# against each other and give the conflict, and none of them is ever paired with an existent unit
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ur = S.new_session(S.LLMIntermediary(backend="none"))
uf = ur.field
for name, state in (("UR::a", N_), ("UR::b", N_), ("UR::t", T_)):
    uf.add_construct(name, S.Layer.UNIT_1)
    uf.add_edge(f"{name}::source", "::", name, weight=0.6, state=state)
unreal = {
    n
    for n, c in uf.constructs.items()
    if c.layer != S.Layer.APPARENT and n not in S.ANCHORS and uf.dominant_state(n) == N_
}
with quiet():
    ur.concordancy.scan_and_apply(uf, 0, {"used": 0})
ops = [op for op in ur.concordancy._ops_log if op.get("cycle") == 0]
met = [op for op in ops if op["x"] in unreal and op["y"] in unreal]
mixed = [op for op in ops if (op["x"] in unreal) != (op["y"] in unreal)]
cap = CO.MAX_CONFLICTS_PER_CYCLE
expected = ["CONFLICT"] * min(len(met), cap) + ["NEITHER"] * max(0, len(met) - cap)
check(
    "the unreal meets the unreal (TMC p.44): units in NEITHER are routed against each other and give the "
    "conflict, past the Stop Chasm the fourth corner (TMC pp.17, 41); none is paired with an existent unit",
    "UR::a" in unreal
    and "UR::t" not in unreal
    and len(met) > cap
    and [op["state"] for op in met] == expected
    and not mixed
    and ur.concordancy.pool_telemetry[-1].get("unreal_pool_size") == len(unreal),
    f"{len(unreal)} unreal units, met {[op['state'] for op in met]}, {len(mixed)} mixed",
)
# A conflict is unreal too (TMC pp.44, 22, 41): a conflict in NEITHER meets an unreal unit and gives a
# deeper conflict; it is never paired with an existent unit
with quiet():
    S.set_ledger(S.ProofLedger(None))
    uc = S.new_session(S.LLMIntermediary(backend="none"))
cf_field = uc.field
cf_field.add_construct("CF::x", S.Layer.UMBRA_0)
cf_field.constructs["CF::x"].conflict = True
cf_field.add_edge("I::AmNot", "::", "CF::x", weight=0.6, state=N_, concordancy_depth=2)
for name, state in (("UC::n", N_), ("UC::t", T_)):
    cf_field.add_construct(name, S.Layer.UNIT_1)
    cf_field.add_edge(f"{name}::source", "::", name, weight=0.6, state=state)
cf_unreal = {
    n
    for n, c in cf_field.constructs.items()
    if c.layer != S.Layer.APPARENT
    and n not in S.ANCHORS
    and not n.startswith("SOMBUNAL::")
    and cf_field.dominant_state(n) == N_
}
with quiet():
    uc.concordancy.scan_and_apply(cf_field, 0, {"used": 0})
cf_ops = [op for op in uc.concordancy._ops_log if op.get("cycle") == 0 and "CF::x" in (op["x"], op["y"])]
cf_met = [op for op in cf_ops if {op["x"], op["y"]} <= cf_unreal]
cf_mixed = [op for op in cf_ops if not {op["x"], op["y"]} <= cf_unreal]
check(
    "a conflict is unreal too (TMC pp.44, 22): a conflict in NEITHER meets an unreal unit and gives a "
    "deeper conflict (TMC p.41); it is never paired with an existent unit",
    "CF::x" in cf_unreal
    and "UC::t" not in cf_unreal
    and any(op["state"] == "CONFLICT" and op["depth"] == 3 for op in cf_met)
    and not cf_mixed,
    f"{len(cf_met)} encounters {[(op['state'], op.get('depth')) for op in cf_met]}, {len(cf_mixed)} mixed",
)
# Two conflicts give an ordinary conflict (TMC pp.44, 102): CONFLICT × CONFLICT is NEITHER × NEITHER, and it
# reverts like any other, one level deeper, in NEITHER on UMBRA_0. The first releases of v13.17 made it a BOTH
# "synthesis" on UNIT_1, and this check fails with it. Conflicts have no pool of their own: they meet in U
with quiet():
    S.set_ledger(S.ProofLedger(None))
    cc = S.new_session(S.LLMIntermediary(backend="none"))
cc_field = cc.field
for name in ("CF::a", "CF::b"):
    cc_field.add_construct(name, S.Layer.UMBRA_0)
    cc_field.constructs[name].conflict = True
    cc_field.constructs[name].umbragiac_score = 1.0  # energetic: no pool takes conflicts by their energy
    cc_field.add_edge("I::AmNot", "::", name, weight=0.6, state=N_, concordancy_depth=2)
with quiet():
    cc.concordancy.scan_and_apply(cc_field, 0, {"used": 0})
cc_pair = {"CF::a", "CF::b"}
cc_ops = [op for op in cc.concordancy._ops_log if op.get("cycle") == 0 and {op["x"], op["y"]} == cc_pair]
cc_new = [cc_field.constructs.get(op["z"]) for op in cc_ops]
cc_edges = [e for op in cc_ops for e in cc_field.edges if e.tgt == op["z"]]
check(
    "two conflicts give an ordinary conflict (TMC pp.44, 102): CONFLICT × CONFLICT reverts like any "
    "NEITHER × NEITHER, one level deeper, in NEITHER on UMBRA_0; there is no conflict pool",
    [(op["state"], op["depth"]) for op in cc_ops] == [("CONFLICT", 3)]
    and all(c is not None and c.conflict and c.layer == S.Layer.UMBRA_0 for c in cc_new)
    and [(e.src, e.state) for e in cc_edges] == [("I::AmNot", N_)]
    and "conflict_pool_size" not in cc.concordancy.pool_telemetry[-1]
    and not hasattr(CO, "CF_MIN_ENERGY"),
    f"{[(op['state'], op.get('depth')) for op in cc_ops]}, "
    f"{[(c.layer.name, c.conflict) for c in cc_new if c]}, {[(e.src, e.state.value) for e in cc_edges]}",
)
# A conflict does not mature (v13.14): TMC names no growth of a conflict's energy. Until v13.13 a conflict
# whose parents were still in the field and had just reverted gained score each cycle ("intensify"). The
# same cycle, with and without its parents' reversion on record, must now be the same cycle


def conflict_cycle(parents_on_record: bool) -> tuple[str, float | None, int]:
    """Run one cycle on a conflict whose parents just reverted, with or without that on record.

    Returns:
        The ledger head, the conflict's score (None if it concluded) and the INTENSIFY proofs sealed.
    """
    with quiet():
        S.set_ledger(S.ProofLedger(None))
        ss = S.new_session(S.LLMIntermediary(backend="none"))
    f = ss.field
    for name in ("NI::a", "NI::b"):
        f.add_construct(name, S.Layer.UMBRA_0)
        f.add_edge(f"{name}::source", "::", name, weight=0.6, state=N_)
    f.add_construct("NI::cf", S.Layer.UMBRA_0)
    f.constructs["NI::cf"].conflict = True
    f.constructs["NI::cf"].umbragiac_score = 0.4
    f.add_edge("I::AmNot", "::", "NI::cf", weight=0.6, state=N_, concordancy_depth=2)
    if parents_on_record:
        ss.concordancy._ops_log.append(
            {"cycle": 0, "x": "NI::a", "y": "NI::b", "z": "NI::cf", "state": "CONFLICT", "depth": 2}
        )
    with quiet():
        S.run_cycle(ss, 1, percepts=S.synthetic_percepts(1, 0, False), narrate=False, include_hour=False)
    c = f.constructs.get("NI::cf")
    intensified = sum(p.relation == "INTENSIFY" for k in f.constructs.values() for p in k.proof_chain)
    return S.get_ledger().head, (c.umbragiac_score if c else None), intensified


(head_on, score_on, int_on), (head_off, score_off, int_off) = conflict_cycle(True), conflict_cycle(False)
check(
    "a conflict does not mature (v13.14; TMC names no growth of a conflict): with its parents in the field "
    "and their reversion on record, a cycle gives it no score, seals no INTENSIFY proof and seals the same "
    "ledger as without that record",
    head_on == head_off
    and score_on == score_off
    and int_on == int_off == 0
    and not hasattr(CO, "intensify_conflicts"),
    f"score {score_on} vs {score_off}, {int_on} INTENSIFY proofs, same ledger {head_on == head_off}",
)
# The Halo toward the Apparent (TMC pp.47, 55): what dissolves of a crystal's exchanges presses on its
# support from all sides and repairs it, never past its strength at birth (TMC p.14); what no construct can
# hold goes to the null, accounted (TMC pp.45, 59)
with quiet():
    S.set_ledger(S.ProofLedger(None))
    hal = S.new_session(S.LLMIntermediary(backend="none"))
hf, lam = hal.field, S.InternalClock.DECAY
hf.add_construct("HALO::crystal", S.Layer.UNIT_1)
hf.lock_apparent("HALO::crystal")
hf.add_construct("HALO::open", S.Layer.UNIT_1)
aging = hf.add_edge("HALO::a", "::", "HALO::crystal", weight=0.6)
held_both = hf.add_edge("HALO::b", "::", "HALO::crystal", weight=0.5, state=S.TetraState.BOTH)
from_crystal = hf.add_edge("HALO::crystal", "::", "HALO::x", weight=0.8)
from_open = hf.add_edge("HALO::open", "::", "HALO::y", weight=0.8)
hf.breaths, born = aging.born_breath + 10, aging.born_breath


def strength(e: Any) -> float:  # noqa: ANN401 — the framework's ConcordancyEdge
    """Return an aging support's strength: its weight decayed over the breaths not repaired."""
    value: float = e.weight * S.np.exp(-lam * (hf.breaths - e.born_breath - e.repaired))
    return value


before, banked = strength(aging), hf.constructs["HALO::open"].recursion_exchanged
hf._back_up_halo([from_crystal, from_open])
after = strength(aging)
share = S.HALO_FRACTION * from_crystal.weight / 2  # two sides: the aging support and the BOTH one
hf._press_toward_center("HALO::crystal", 10.0)  # far more than any support can take
from_anchor = hf.add_edge("I::Am", "::", "HALO::z", weight=0.4)
sealed = hf.add_edge("HALO::open2", "::", "HALO::crystal", weight=0.3)
hf._back_up_halo([from_anchor, sealed])  # an anchor receives nothing; a sealed support carries nothing
offered = (
    S.HALO_FRACTION * (from_crystal.weight + from_open.weight + from_anchor.weight + sealed.weight) + 10.0
)
accounted = hf.halo_total + hf.halo_repaired + hf.halo_to_null
saved = json.loads(json.dumps(aging.to_dict()))  # what a save keeps of the repair
older = {k: v for k, v in saved.items() if k != "repaired"}  # a state written before v13.9
resumed = S.ConcordancyField.from_dict(json.loads(json.dumps(hf.to_dict())), hf.clock)
old_field = {k: v for k, v in json.loads(json.dumps(hf.to_dict())).items() if k != "halo_to_null"}
check(
    "the Halo toward the Apparent: a crystal's dissolved exchange presses on its support from all sides and "
    "repairs what ages, up to its strength at birth and no further (TMC pp.47, 55, 14); a BOTH support "
    "takes nothing; the birth is not rewritten; an open construct's dissolved exchange is still banked; "
    "the repair survives a save and a resume, and a state from before v13.9 resumes with none; what no "
    "construct can hold returns to the null, accounted (TMC pp.45, 59): offered = banked + repaired + to "
    "the null",
    abs(after - (before + share)) < 1e-9
    and abs(strength(aging) - aging.weight) < 1e-9
    and held_both.repaired == 0
    and aging.born_breath == born
    and abs(hf.constructs["HALO::open"].recursion_exchanged - banked - S.HALO_FRACTION * from_open.weight)
    < 1e-12
    and S.ConcordancyEdge.from_dict(saved).repaired == aging.repaired > 0
    and S.ConcordancyEdge.from_dict(older).repaired == 0
    and resumed.halo_repaired == hf.halo_repaired > 0
    and abs(accounted - offered) < 1e-9
    and hf.halo_to_null > 0
    and resumed.halo_to_null == hf.halo_to_null
    and S.ConcordancyField.from_dict(old_field, hf.clock).halo_to_null == 0,
    f"strength {before:.4f} -> {after:.4f} -> {strength(aging):.4f} of {aging.weight}; "
    f"repaired {aging.repaired:.3f} breaths",
)
check("nothing leaves the field without a TERMINATE proof", not broken["vanished_silently"])
check("at most MAX_CONFLICTS_PER_CYCLE conflicts in a cycle (Stop Chasm, TMC p.41)", not broken["stop_chasm"])
check("conflict recursion never passes MAX_CF_DEPTH (Adsurdic threshold, TMC p.41)", not broken["adsurdic"])
# Five Level 3 constants were removed because they never act: CF_DEPTH_FLOOR, CF_WEIGHT_MIN
# and CF_WEIGHT_MAX bounded a conflict's weight, SUSPEND_CAP the UCO's chance to suspend, and
# DIVERGENCE_FLOOR lay below BOTH_THRESHOLD. What they claimed holds by construction, while
# the other constants stay as they are.
weights = [CO.conflict_weight(d, r) for d in range(1, CO.MAX_CF_DEPTH + 1) for r in range(50)]
suspend_max = S.UCO.SUSPEND_BY_DENSITY + S.UCO.SUSPEND_BY_SCORE
check(
    "the bounds of the five removed constants hold by construction",
    min(weights) >= 0.15
    and max(weights) <= 0.80
    and suspend_max <= 0.85
    and S.TetralemmaEngine.BOTH_THRESHOLD >= 0.15,
    f"conflict weight {min(weights):.4f}..{max(weights):.4f}; suspension at most {suspend_max:.2f}",
)
check("the anchors never conclude", not broken["anchor_concluded"])
with quiet():
    S.set_ledger(S.ProofLedger(None))
    anchored = S.new_session(S.LLMIntermediary(backend="none"))
    for name in ("I::Am", "I::AmNot", "SYSTEM"):
        anchored.field.add_construct(name)
        anchored.field.lock_apparent(name)
check(
    "I::Am, I::AmNot and SYSTEM never crystallize: lock_apparent refuses them, and no life crystallizes one",
    not broken["anchor_crystallized"]
    and all(anchored.field.constructs[n].layer != S.Layer.APPARENT for n in ("I::Am", "I::AmNot", "SYSTEM"))
    and anchored.field.apparents_total
    == len([z for z, layer in S.ZERO_POINTS.items() if layer == S.Layer.APPARENT]),
)
check(
    "the foundational pair [I::Am] :: [I::AmNot] concords at most once in a cycle "
    "(a pair enters a cycle once)",
    not broken["foundational_twice"],
)
check("the tolerance stays between its floor and 1", not broken["tolerance_out"])
births = broken["crystal_concluded_at_birth"]
check(
    "no crystal concludes in the cycle it forms: all Apparents must be Existents (TMC p.22)",
    not births,
    f"at cycles {births[:5]}" if births else f"{formed} crystals, none",
)

check.section(f"2 · A model in the loop (fake, deterministic; {N // 2} cycles)")
runs = []
with FakeModel("alike") as model:
    for _attempt in range(2):
        model.reset("alike")
        with quiet():
            llm = S.LLMIntermediary(backend="ollama", host=model.url)
        b, head, _formed = life(0, N // 2, llm)
        runs.append((head, model.seeds, max(len(r["messages"]) for r in model.requests), b))
(head1, seeds1, largest, b1), (head2, seeds2, _largest2, _b2) = runs
check(
    "every model request carries a seed",
    seeds1 and all(isinstance(s, int) for s in seeds1),
    f"{len(seeds1)} requests",
)
check(
    "the seeds follow the history, not a generator",
    len(set(seeds1)) == len(seeds1) and seeds1 == seeds2,
    f"{len(set(seeds1))} distinct of {len(seeds1)}; the same sequence in both runs: {seeds1 == seeds2}",
)
check("two identical runs with the model seal the same ledger", head1 == head2, head1[:16])
check(
    "a request carries the system prompt and at most the last 12 messages",
    largest <= 13,
    f"largest request: {largest} messages",
)
check(
    "the intermediary keeps only its last LLM_HISTORY_WINDOW messages, whatever the length of the life",
    len(llm.history) <= S.LLM_HISTORY_WINDOW and llm.call_count > S.LLM_HISTORY_WINDOW,
    f"{len(llm.history)} kept after {llm.call_count} calls",
)
check("the invariants hold with the model in the loop", not any(b1[name] for name in INVARIANTS))

check.finish()
