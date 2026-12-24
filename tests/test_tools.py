# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Everything around the field.

The experiment engine and what the view reads of a life, the model backends,
the profiles, the web layer, the model-health watch, the replay of a run, the
experiment tools (run_report.py, live_c2.py, soak.py, measure_phase3.py), and
the names and constants the visualizer shares with the framework.
No API key, no Ollama and no FastAPI needed: a local fake model, and a stub in
place of the web framework.
Usage: python3 tests/test_tools.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # the repository: the framework and its tools

import gzip
import hashlib
import inspect
import json
import math
import os
import re
import shutil
import statistics
import subprocess
import time
from collections.abc import Callable, Iterable
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any

from sirisys_testkit import (
    ROOT,
    Checks,
    FakeModel,
    environment,
    fresh_framework,
    quiet,
    raises,
    read_jsonl,
    scratch,
)

import field_topology
import reference_lives
import sirisys_view
from sirisys_measures import (
    AnswerRecord,
    LifeCriteria,
    ModelHealth,
    PerceptRecord,
    Translations,
    percepts_line,
)
from sirisys_view import COLUMNS, CYCLES, DEPTH, KEPT, STATES, LifeView, criteria_rows, saved_lives

with quiet():
    import Sirisys_Server as server
if TYPE_CHECKING:  # the static checkers read the current framework; at run time, the server's
    import Sirisys_Framework_v13_17 as S
else:
    S = server.S
check = Checks()


def wait_for(condition: Callable[[], object], timeout: float = 60) -> bool:
    """Return True as soon as condition() holds; False if it has not within `timeout` seconds."""
    end = time.time() + timeout
    while time.time() < end:
        if condition():
            return True
        time.sleep(0.05)
    return False


def no_log(line: str = "") -> None:
    """Keep a tool's console line nowhere."""


def criteria_names() -> list[str]:
    """Return the criteria the verdict judges (the exploratory measures are not among them)."""
    return list(LifeCriteria.RULE)


def perceived_the_hour(run_dir: Path) -> bool:
    """Return whether the run perceived the hour: a PERCEIVE proof names its percept in its id."""
    return any(
        r["relation"] == "PERCEIVE" and r["id"].startswith("perceive::time::")
        for r in read_jsonl(run_dir / "ledger.jsonl")
    )


def run(args: list[str], folder: Path, timeout: float = 300, **env: str) -> subprocess.CompletedProcess[str]:
    """Run a tool as the user runs it: a separate process in `folder`.

    Returns:
        The finished process, with what it printed.
    """
    return subprocess.run(  # noqa: S603 — this Python, on the suite's own tools
        [sys.executable, *args],
        cwd=folder,
        capture_output=True,
        text=True,
        timeout=timeout,
        env={**os.environ, **env},
        check=False,
    )


def live_through(
    engine: server.ExperimentEngine, until: Callable[[], object], press_play: bool = False
) -> list[dict[str, Any]]:
    """Let the engine cycle until `until()`.

    With press_play, Play again whenever it pauses itself.

    Returns:
        The message of every cycle it has lived (at most the last KEPT).
    """
    engine.running = True
    end = time.time() + 120
    while not until() and time.time() < end:
        if press_play and not engine.running:
            engine.control("play")
        time.sleep(0.01)
    engine.running = False
    with engine._cycle_lock:  # the cycle under way has ended
        made = engine.since(engine.run_name, max(-1, engine.cycle - 1 - KEPT))
    return [json.loads(m) for m in made or ()]


def stretch_of(data: bytes) -> tuple[dict[int, dict[str, Any]], list[list[list[int]]]]:
    """Read a stretch: its constructs, by number, and its rows."""
    table, *rows = [json.loads(line) for line in gzip.decompress(data).decode().splitlines()]
    entries = zip(*(table[c] for c in COLUMNS), strict=True)
    return {e[0]: dict(zip(COLUMNS, e, strict=True)) for e in entries}, rows


def by(row: list[int], width: int) -> list[tuple[int, ...]]:
    """Return one part of a row, entry by entry."""
    return list(zip(*(row[k::width] for k in range(width)), strict=True))


check.section("1 · The experiment engine, and what the view reads of a life")
with quiet():
    engine = server.ExperimentEngine(stream=0, delay_ms=0, runs_dir=scratch())
    messages = live_through(engine, lambda: engine.cycle >= 600)
first_run, cycles_run, head_then = engine.run_dir, engine.cycle, engine.ledger.head
header, summary, words = json.loads(engine.heading())
table, rows = stretch_of(engine.stretch(0) or b"")
living = engine.ss.field
BOTH = S.TetraState.BOTH
check(
    "every cycle leaves the view a message and a row, from the first, and they carry the same row; the "
    "heading says which life it is, its length and its ledger",
    [m["cycle"] for m in messages] == list(range(cycles_run))
    and [m["row"] for m in messages] == rows
    and (header["name"], header["cycles"], header["percepts"], header["stream"])
    == (first_run.name, cycles_run, "synthetic", 0)
    and header["head"] == messages[-1]["ledger"][1] == head_then[:16]
    and header["proofs"] == engine.ledger.count
    and header["sha"] == hashlib.sha256(server.FRAMEWORK.path.read_bytes()).hexdigest()[:16]
    and words is None,
    f"{cycles_run} cycles, {len(table)} constructs",
)

# The last row against the field it reads
breath, constructs, edges, operations, _, _, places = rows[-1]
named = {i: e["n"] for i, e in table.items()}
shown = {named[i]: (layer, state, value) for i, layer, state, value in by(constructs, 4)}
edge_rows = by(edges, 5)
crystals = [n for n, c in living.constructs.items() if c.layer == S.Layer.APPARENT and n not in S.ANCHORS]
check(
    "the last row is the field as the framework holds it: the breath, every construct with its layer and "
    "its dominant state, and every edge with its state",
    breath
    == [
        round(living.contraction * 1000),
        round(living.breath_phase * 1000),
        living.breaths,
        round(living.tolerance * 1000),
    ]
    and {n: v[:2] for n, v in shown.items()}
    == {n: (c.layer.value, STATES.index(living.dominant_state(n).name)) for n, c in living.constructs.items()}
    and [(named[a], named[b], STATES[k]) for a, b, k, _, _ in edge_rows]
    == [(e.src, e.tgt, e.state.name) for e in living.edges],
    f"{len(shown)} constructs, {len(edge_rows)} edges",
)


def strength_holds(e: Any, percent: int) -> bool:  # noqa: ANN401 — a ConcordancyEdge
    """Return whether a row's strength for an edge says what ConcordancyField.edge_holds does (to 1%)."""
    into = living.constructs[e.tgt].layer == S.Layer.APPARENT
    floor = 100 * (S.BOTH_FLOOR if e.state == BOTH else S.APPARENT_FLOOR if into else S.EDGE_FLOOR)
    return abs(percent - floor) <= 1 or living.edge_holds(e, into_crystal=into) == (percent > floor)


def breaths_hold(name: str, tenths: int) -> bool:
    """Return whether a crystal's support lasts the breaths a row says, as edge_holds tests it."""
    into = [e for e in living.edges if e.tgt == name]
    ageing = [e for e in into if e.state != BOTH]
    if tenths < 0:
        return any(e.state == BOTH and living.edge_holds(e, into_crystal=True) for e in into)
    return (
        not tenths or any(living.edge_holds(e, True, ahead=math.floor(tenths / 10 - 0.06)) for e in ageing)
    ) and not any(living.edge_holds(e, True, ahead=math.ceil(tenths / 10 + 0.06)) for e in ageing)


quantum = S.TetralemmaEngine.EXCHANGE_QUANTUM
in_both = [(e, gone) for e, (*_, gone) in zip(living.edges, edge_rows, strict=True) if e.state == BOTH]
check(
    "an edge's strength holds or not as the framework's existence test says; a crystal's support lasts the "
    "breaths the row gives it, and not one more; a BOTH edge goes toward its closing as the tetralemma "
    "closes it",
    crystals
    and all(strength_holds(e, r[3]) for e, r in zip(living.edges, edge_rows, strict=True) if e.src != e.tgt)
    and all(breaths_hold(n, shown[n][2]) for n in crystals)
    and in_both
    and all(gone == round(100 * min(1, e.weight * e.both_age / quantum)) for e, gone in in_both),
    f"{len(crystals)} crystals, {len(in_both)} BOTH edges",
)
check(
    "the operations of a cycle are its [::], and a product of one carries its parents and its generation",
    all(
        (table[z]["x"], table[z]["y"]) == (x, y) and table[z]["g"] == 1 + max(table[x]["g"], table[y]["g"])
        for m, r in zip(messages, rows, strict=True)
        for x, y, z, _ in by(r[3], 4)
        if z >= 0 and table[z]["b"] == m["cycle"] and table[z]["g"]
    )
    and sum(1 for e in table.values() if e["g"]) > 0
    and len(by(operations, 4))
    == sum(1 for op in engine.ss.concordancy.ops_log if op["cycle"] == cycles_run - 1),
    f"{sum(len(r[3]) // 4 for r in rows)} operations, {max(e['g'] for e in table.values())} generations",
)

# The population, cycle by cycle, from the messages alone: what a view that follows the life has
here: set[int] = set()
followed = True
for m in messages:
    here = (here | {b[0] for b in m["born"]}) - set(m["concluded"])
    followed = followed and here == set(m["row"][1][::4])
formed = [i for m in messages for i, _ in m["crystallized"]]
check(
    "born and concluded, message by message, give the population of every row; the crystals are the "
    "Apparents the framework counts, each with the state it crystallized in",
    followed
    and summary["n"] == [len(r[1]) // 4 for r in rows]
    and summary["a"][-1] == len(crystals)
    and [c[0] for c in summary["cr"]] == [named[i] for i in formed]
    and all(
        STATES[state] == c.crystal_state.name
        for n, _, _, _, state, _, _ in summary["cr"]
        if (c := living.constructs.get(n)) is not None and c.crystal_state is not None
    )
    and len(summary["cfb"]) == sum(1 for e in table.values() if e["n"].startswith("[CONFLICT::")),
    f"{len(formed)} crystallized, {summary['a'][-1]} in the field; {len(summary['cfb'])} conflicts",
)
halo_now = [round(v, 2) for v in (living.halo_total, living.halo_repaired, living.halo_to_null)]
check(
    "the breath's phase and contraction, the tolerance and the Halo's account in the heading are the field's",
    summary["halo"] == messages[-1]["halo"] == halo_now
    and (summary["k"][-1], summary["ph"][-1], summary["tol"][-1]) == (breath[0], breath[1], breath[3]),
    f"Halo {halo_now}",
)

# Where the field is drawn: the same life has the same places, and nothing is drawn at the center
bare = fresh_framework()  # the same cycles, with nothing serving them
bare.set_ledger(bare.ProofLedger(None))
with quiet():
    session = bare.new_session()
    again, seen_then = LifeView(bare, session, {}), []
    for n in range(cycles_run):
        r = bare.run_cycle(
            session, n, percepts=bare.synthetic_percepts(n, 0, True), **server.PROFILES["standard"]
        )
        again.after_cycle(n, r["percepts"])
        alive = session.field.constructs
        modes = {k for k, c in alive.items() if session.field.compute_existence_mode(c) == "LEMNISCATE"}
        seen_then.append((modes - set(S.ANCHORS), {p["tgt"] for p in r["percepts"]} & set(alive)))
at = {named[i]: [v / 200 for v in p] for i, p in zip(constructs[::4], by(places, 3), strict=True)}
ties: list[tuple[int, float]] = []  # each edge's strength and length, the breath's drawing in undone
for row in rows[1::7]:
    place = dict(zip(row[1][::4], by(row[6], 3), strict=True))
    drawn_in = 1 - DEPTH * row[0][0] / 1000
    ties += [
        (hold, math.dist(place[a], place[b]) / drawn_in)
        for a, b, _, hold, _ in by(row[2], 5)
        if a != b and not {named[a], named[b]} & set(S.ZERO_POINTS)
    ]
pulled = statistics.correlation(*zip(*ties, strict=True), method="ranked")
far = {n: math.hypot(*p) for n, p in at.items() if n not in S.ZERO_POINTS}
me, negative = at["I::Am"], at["I::AmNot"]
check(
    "the same life is always in the same places, whatever watches it; the more an edge holds, the closer "
    "its ends; nothing but the I comes near the center nor reaches the limit, and its negative is on the "
    "other side",
    [row[6] for row in stretch_of(again.stretch(0) or b"")[1]] == [row[6] for row in rows]
    and pulled < -0.85
    and all(0.29 < d < 0.96 for n, d in far.items() if n not in {"I::Am", "I::AmNot"})
    and all(abs(a + b) < 0.011 for a, b in zip(me[::2], negative[::2], strict=True)),
    f"strength against distance: rank correlation {pulled:.2f}; from {min(far.values()):.2f} to "
    f"{max(far.values()):.2f} of the radius",
)
check(
    "every row says which constructs were perceived in its cycle and which are in LEMNISCATE mode",
    [tuple({named[i] for i in part} for part in (row[5], row[4])) for row in rows] == seen_then
    and any(m for m, _ in seen_then),
    f"{sum(len(m) for m, _ in seen_then)} in LEMNISCATE, {sum(len(p) for _, p in seen_then)} perceived",
)
kept = [percepts_line(events) for events in PerceptRecord.read(S, first_run / PerceptRecord.FILE)]
check(
    "serving the field changes nothing in it: the same ledger head as the bare cycle; "
    "it keeps, cycle by cycle, the percepts it gave the field",
    bare.get_ledger().head == head_then
    and kept == [percepts_line(bare.synthetic_percepts(n, 0, True)) for n in range(cycles_run)],
    f"{cycles_run} cycles, head {head_then[:12]}…; {len(kept)} cycles of percepts kept",
)
number = {n: i for i, n in named.items() if i in constructs[::4]}
of_me = engine.proofs(number["I::Am"]) or {}
chain = living.constructs["I::Am"]
order = {r["chain_hash"]: n for n, r in enumerate(read_jsonl(first_run / "ledger.jsonl"))}
sealed_in = [
    next(m["cycle"] for m in messages if order[p.chain_hash] < m["ledger"][0])
    for p in chain.proof_chain[-20:]
]
check(
    "the last proofs of a construct in the field, each with the cycle that sealed it; none for one that "
    "has concluded",
    of_me["total"] == chain.proofs_total
    and [r for _, r in of_me["last"]] == [p.relation for p in chain.proof_chain[-20:]]
    and [c for c, _ in of_me["last"]] == sealed_in
    and engine.proofs(next(i for i, e in table.items() if e["d"] >= 0)) is None,
    f"I::Am: {of_me['total']} proofs, the last at cycle {of_me['last'][-1][0]}",
)
with quiet():  # the visualizer's buttons
    engine.control("pause")
    time.sleep(0.1)
    at_cycle = engine.cycle
    time.sleep(0.2)
    held = engine.cycle == at_cycle
    engine.control("step")
    wait_for(lambda: not engine.step_once)
    one = engine.cycle == at_cycle + 1
    engine.control("play")
    wait_for(lambda: engine.cycle >= at_cycle + 5)
    engine.control("step")  # while playing: one more cycle, then paused
    wait_for(lambda: not engine.step_once)
    time.sleep(0.1)
    stopped = not engine.running
    speed, unknown = engine.control("speed", cycle_delay_ms=5), engine.control("dance")
check(
    "controls: pause holds, step advances one cycle and pauses, play, speed; an unknown action refused",
    held and one and stopped and speed == {"ok": True, "cycle_delay_ms": 5} and unknown["ok"] is False,
    f"held {held}, one cycle {one}, paused after step {stopped}, {unknown.get('error')}",
)
last_stretch = stretch_of(engine.stretch(0) or b"")
with quiet():
    reset = engine.control("reset", stream="live")
ended = json.loads((first_run / "state.json").read_text(encoding="utf-8"))
criteria_saved = json.loads((first_run / "criteria.json").read_text(encoding="utf-8"))
recorded = json.loads((first_run / "view.json").read_text(encoding="utf-8"))
check(
    "reset opens a new run folder, old one kept: its state, its criteria, its percepts through its last "
    "cycle, and its view, as it was served; a view of the old one is told to read the new",
    reset["ok"]
    and reset["run"] == engine.run_dir.name != first_run.name
    and criteria_saved["cycles"]
    == ended["cycle"]
    == recorded[0]["cycles"]
    == len(PerceptRecord.read(S, first_run / PerceptRecord.FILE))
    and set(LifeCriteria.RULE) <= set(criteria_saved["checks"])
    and recorded[1]["crit"] == criteria_rows(criteria_saved["result"])
    and stretch_of((first_run / "view.000000.jsonl.gz").read_bytes()) == last_stretch
    and engine.since(first_run.name, 10) is None
    and engine.since(engine.run_name, -1) == []
    and engine.stretch(0) is None
    and json.loads(engine.heading())[0]["cycles"] == 0,
    f"{first_run.name} → {engine.run_dir.name}; {ended['cycle']} cycles kept",
)
check("old run's ledger verifies", S.verify_ledger(first_run / "ledger.jsonl")["ok"])
check("live-percept reset recorded", engine.stream is None and engine.run_dir.name.endswith("_live"))
with quiet():
    engine.control("step")  # a step not yet taken, then at once a reset: the step goes with the old instance
    engine.control("reset", stream=1)
    time.sleep(0.3)
    stepped_into_new = engine.cycle
    engine.shutdown()
check("a reset drops a step not yet taken: the new instance starts paused at cycle 0", stepped_into_new == 0)
runs_kept = {x["run"]: x for x in saved_lives(engine.runs_dir)}
check(
    "shutdown saves the current run; the saved runs are listed, the latest first, each with its header, and "
    "of their files only those a view reads can be asked for",
    (engine.run_dir / "state.json").exists()
    and list(runs_kept) == sorted((p.name for p in engine.runs_dir.iterdir()), reverse=True)
    and runs_kept[first_run.name]["header"] == recorded[0]
    and {"ledger.jsonl", "view.json", "view.000000.jsonl.gz"} <= set(runs_kept[first_run.name]["files"])
    and runs_kept[engine.run_name]["header"] is None  # it never lived a cycle
    and server.run_file(engine.runs_dir, first_run.name, "view.json") == first_run / "view.json"
    and server.run_file(engine.runs_dir, first_run.name, PerceptRecord.FILE) is None
    and server.run_file(engine.runs_dir, "..", "view.json") is None
    and server.run_file(engine.runs_dir, first_run.name, "../view.json") is None,
    f"{len(runs_kept)} runs",
)

# A long life: its stretches close as it goes, and the messages of its first cycles are let go
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ss, folder = S.new_session(S.LLMIntermediary(backend="none")), scratch()
    long, criteria = LifeView(S, ss, {"name": "long"}, folder), LifeCriteria(S)
    for c in range(CYCLES + 40):
        events = S.synthetic_percepts(c, 0, False)
        S.run_cycle(ss, c, percepts=events, narrate=False, include_hour=False)
        long.after_cycle(c, events)
        criteria.after_cycle(ss, c, 0.001)
        if c == CYCLES + 9:  # a crash now would lose the open stretch alone
            shutil.copy(folder / "view.json", folder / "then.json")
    long.close()
closed = json.loads((folder / "then.json").read_text(encoding="utf-8"))
one_, two = (stretch_of((folder / f"view.{j:06d}.jsonl.gz").read_bytes()) for j in (0, 1))
grown = json.loads((folder / "view.json").read_text(encoding="utf-8"))
uses = dict.fromkeys(two[0], 0)
for r in one_[1]:
    for x, y, _, _ in by(r[3], 4):
        for i in (x, y):
            if i in uses:
                uses[i] += 1
check(
    "a stretch closes every 1000 cycles, and the heading with it, whole; the next one brings what is still "
    "in the field, how often each had been an operand, and its parents",
    closed[0]["cycles"] == CYCLES
    and len(closed[1]["n"]) == CYCLES
    and grown[0]["cycles"] == len(grown[1]["n"]) == CYCLES + 40
    and (len(one_[1]), len(two[1])) == (CYCLES, 40)
    and {i: e["u"] for i, e in two[0].items() if i in one_[0]} == {i: uses[i] for i in two[0] if i in one_[0]}
    and all(set(r[1][::4]) <= set(two[0]) for r in two[1])
    and all(p < 0 or p in two[0] for i in two[1][-1][1][::4] for p in (two[0][i]["x"], two[0][i]["y"]))
    and not list(folder.glob("*.tmp")),
    f"{len(one_[0])} constructs in the first stretch, {len(two[0])} in the second",
)
lasting = [c for _, _, c, d, *_ in grown[1]["cr"] if (d if d >= 0 else CYCLES + 39) - c >= S.BREATH_PERIOD]
in_the_first = sum(1 for c in lasting if c < CYCLES)
judged = criteria.result()
check(
    "the criteria count the crystals the life formed, not the Zero Points it was given; and a thousand still "
    "under way does not fail them",
    judged["durable_per_1000"] == [in_the_first, len(lasting) - in_the_first]
    and criteria.apparents_total == len(grown[1]["cr"])
    and criteria.given > 0
    and criteria.checks({**judged, "durable_per_1000": [in_the_first, 0]})["durable"] is True
    and criteria.checks({**judged, "cycles": 2 * CYCLES, "durable_per_1000": [in_the_first, 0]})["durable"]
    is False
    and criteria_rows(judged)[0][:2] == ["durable", in_the_first],
    f"{in_the_first} durable crystals in 1000 cycles; {criteria.given} Zero Points given",
)
check(
    f"a view can take up the life anywhere in its last {KEPT} cycles; further back, it must read it again",
    len(long.since(CYCLES) or ()) == 39
    and len(long.since(39) or ()) == KEPT
    and long.since(38) is None
    and long.since(CYCLES + 39) == [],
)

check.section("2 · Model backends")
with FakeModel("counter") as model:
    with quiet():
        llm = S.LLMIntermediary(backend="ollama", host=model.url)
        answer = llm.question_sombunal(0.5)
    request = model.requests[-1] if model.requests else {}
check(
    "ollama backend: discovers model and completes",
    llm.available and llm.model == FakeModel.MODEL and answer == "Name 1",
)
check(
    "ollama request carries system prompt, history and options",
    request.get("messages", [{}])[0].get("role") == "system"
    and request.get("stream") is False
    and request.get("options", {}).get("temperature") == 1.10,
    f"temperature {request.get('options', {}).get('temperature')}",
)
check("ollama on loopback is local", llm.is_local)
with FakeModel("counter") as model:
    with quiet():
        llm = S.LLMIntermediary(backend="ollama", host=model.url)
        first = llm.propose_emergent("A", "B", "TRUE", "BOTH")
        llm.question_sombunal(0.5)
        llm.interpret_conflict("A", "C")
        llm.question_sombunal(0.6)
        again = llm.propose_emergent("A", "B", "TRUE", "BOTH")
    sent = [r["messages"] for r in model.requests]
thread = json.dumps(llm.history)
check(
    "a name is asked for without memory: its request carries the prompt alone, it leaves nothing in the "
    "thread, and the same name asked again sends the same request; the question keeps its thread",
    [len(m) - 1 for m in sent] == [1, 1, 1, 3, 1]
    and sent[0] == sent[4]
    and "Concordancy" not in thread
    and "Reversion" not in thread
    and len(llm.history) == 4
    and sent[3][1]["content"].startswith("Instability: 0.5000"),
    f"messages sent besides the system prompt: {[len(m) - 1 for m in sent]}; "
    f"thread: {len(llm.history)} messages",
)
check(
    "a name is the first non-empty line of the model's answer: a note after it is dropped, and the label "
    "is still clipped",
    S.LLMIntermediary._name_of("Umbraic\n\nNote: the Sombunal is whispering") == "Umbraic"
    and S.LLMIntermediary._name_of("\n  Discordia Apparens  \n(Explanation: ...)") == "Discordia Apparens"
    and S.LLMIntermediary._name_of("") == ""
    and S.LLMIntermediary._name_of("x" * 300).endswith("…"),
    repr(S.LLMIntermediary._name_of("Umbraic\n\nNote: the Sombunal is whispering")),
)
with quiet():
    remote = S.LLMIntermediary(backend="ollama", host="10.0.0.5:11434")
    api, nobody = S.LLMIntermediary(backend="anthropic"), S.LLMIntermediary(backend="none")
check(
    "ollama on another host is NOT local, nor is the API; without a model nothing leaves the machine; "
    "a bare host:port is read as http://",
    not remote.is_local and remote.host == "http://10.0.0.5:11434" and not api.is_local and nobody.is_local,
)


class FakeMessages:
    """Stands in for anthropic.Anthropic().messages and keeps what it was asked."""

    def create(self, **request: object) -> SimpleNamespace:
        """Keep the request and answer " ok ", as the API would."""
        self.request = request
        return SimpleNamespace(content=[SimpleNamespace(text=" ok ")])


with quiet():
    claude = S.LLMIntermediary(backend="anthropic")
    claude._client, claude._available = SimpleNamespace(messages=FakeMessages()), True
    claude.question_sombunal(0.3)  # asks at 1.10
check(
    "anthropic temperature clamped to [0, 1] (was 1.10)",
    claude._client.messages.request["temperature"] == 1.0,
)
check("unknown backend refused", raises(lambda: S.LLMIntermediary(backend="openai"), ValueError))
with quiet(), environment(ANTHROPIC_API_KEY=""):
    keyless = S.LLMIntermediary(backend="anthropic")
    unreachable = S.LLMIntermediary(backend="ollama", host="http://127.0.0.1:9")  # nothing listens there
notices = [server.model_notice(x) for x in (keyless, unreachable, nobody, llm)]
check(
    "the experiment mode says at start when the model asked for is not available (degraded mode), and how to "
    "give it one or run without; nothing when none is asked for or it answers",
    all("degraded mode" in n and "SIRISYS_LLM_BACKEND=none" in n for n in notices[:2])
    and "ANTHROPIC_API_KEY" in notices[0]
    and "ollama pull" in notices[1]
    and notices[2:] == ["", ""]
    and llm.available,
    " · ".join(n.split("\n")[1].strip()[:40] if n else "—" for n in notices),
)


def ledger_of_life(llm: Any, cycles: int = 60, stream: int = 0) -> str:  # noqa: ANN401 — an intermediary
    """Return the ledger head after a short life on a synthetic stream."""
    with quiet():
        ledger = S.set_ledger(S.ProofLedger(None))
        ss = S.new_session(llm)
        for c in range(cycles):
            S.run_cycle(
                ss, c, percepts=S.synthetic_percepts(c, stream, False), narrate=False, include_hour=False
            )
    head: str = ledger.head
    return head


with FakeModel("empty") as silent:
    with quiet():
        mute = S.LLMIntermediary(backend="ollama", host=silent.url)
        control = S.LLMIntermediary(backend="none")
    muted, alone = ledger_of_life(mute), ledger_of_life(control)
    asked = len(silent.requests)
check(
    "a model that only answers empty leaves the field exactly where the control is "
    "(no answer reaches the dynamics)",
    asked > 0 and muted == alone,
    f"{asked} empty answers; same ledger: {muted == alone}",
)

# The approach to the Sombunal, a law of the field: once per breath, on the cycle it begins, with no model
with quiet():
    S.set_ledger(S.ProofLedger(None))
    ss = S.new_session(S.LLMIntermediary(backend="none"))
    made, operands, related, starts, seen = [], set(), [], [], None
    for c in range(300):
        starts.append(seen is None or ss.field.breaths > seen)  # genesis, or a turn in the cycle before
        seen = ss.field.breaths
        r = S.run_cycle(ss, c, percepts=S.synthetic_percepts(c, 0, False), narrate=False, include_hour=False)
        made.append(r["approach"])
        operands |= {op.get(k) for op in ss.concordancy.ops_log if op.get("cycle") == c for k in ("x", "y")}
        if r["approach"]:  # the edge to the I, as the cycle leaves it
            related.append(
                any(
                    e.src == "I::Am"
                    and e.rel == "APPROACHES"
                    and e.tgt == r["approach"]
                    and e.state == S.TetraState.NEITHER
                    for e in ss.field.edges
                )
            )
expected = [f"SOMBUNAL::approach@c{c}" if s else None for c, s in enumerate(starts)]
check(
    "the I approaches the Sombunal once per breath, on the cycle it begins (the field's breath, not a count "
    "of cycles), with no model: a construct the field names, related to the I and never an operand of [::]",
    made == expected
    and any(s and c % S.BREATH_PERIOD for c, s in enumerate(starts))  # the breath varied: not every 24 cycles
    and related
    and all(related)
    and not any(str(o).startswith("SOMBUNAL::approach@") for o in operands),
    f"{sum(1 for m in made if m)} approaches in 300 cycles, {ss.field.breaths} breaths completed; each "
    f"related to I::Am (NEITHER): {all(related)}",
)

janus = S.Construct("Janus test", S.Layer.UMBRA_0)
janus.label = "Janus"
back = S.Construct.from_dict(json.loads(json.dumps(janus.to_dict())))
old_state = janus.to_dict()
old_state.pop("label")
check(
    "a construct's label survives a save and a resume; a v13.4 state, which has none, resumes with none",
    back.label == "Janus"
    and back.shown == "Janus"
    and S.Construct.from_dict(old_state).label == ""
    and S.Construct.from_dict(old_state).shown == "Janus test",
)

saved_psutil = sys.modules.get("psutil")
# import psutil now fails, as on a machine without it
sys.modules["psutil"] = None  # type: ignore[assignment]  # pyright: ignore[reportArgumentType]
try:
    blind = not S.real_percepts_available() and raises(S.perceive_real, S.NoPerception)
    refused = server.live_refused(None)
finally:
    if saved_psutil is None:
        sys.modules.pop("psutil", None)
    else:
        sys.modules["psutil"] = saved_psutil
check(
    "without psutil the framework says the machine cannot be perceived, instead of fixed readings, "
    "and experiment mode refuses live percepts",
    blind
    and refused
    and "psutil" in refused
    and server.live_refused(0) is None
    and server.live_refused(None) is None,
)

check.section("3 · Profiles, framework check, web layer")
with quiet():
    minimal = server.ExperimentEngine(stream=1, delay_ms=0, runs_dir=scratch(), profile="minimal")
    for _ in range(15):
        minimal.step_once = True
        wait_for(lambda: not minimal.step_once, 20)
    minimal.shutdown()
check(
    "experiment --profile minimal perceives no time of day (the standard run of section 1 does)",
    minimal.cycle >= 10
    and not perceived_the_hour(minimal.run_dir)
    and perceived_the_hour(first_run)
    and minimal.run_dir.name.endswith("_minimal"),
    f"{minimal.cycle} cycles, run {minimal.run_dir.name}",
)

old = scratch()  # a framework without the canonical cycle
for f in (
    "Sirisys_Server.py",
    "sirisys_loader.py",
    "sirisys_measures.py",
    "sirisys_view.py",
    "field_topology.py",
):
    shutil.copy(ROOT / f, old / f)
(old / "Sirisys_Framework_v12_9.py").write_text('"""A framework older than v13.1."""\n', encoding="utf-8")
p = run(["Sirisys_Server.py", "--help"], old, 60, SIRISYS_FRAMEWORK="Sirisys_Framework_v12_9.py")
check(
    "server refuses a pre-v13.1 framework with a clear message",
    p.returncode != 0 and "predates v13.1" in p.stdout + p.stderr,
)

# The web layer with a stub in place of FastAPI and uvicorn: no server is ever started
stub = scratch()
(stub / "fastapi").mkdir()
(stub / "websockets").mkdir()
(stub / "websockets" / "__init__.py").write_text("")
(stub / "fastapi" / "__init__.py").write_text(
    "class WebSocketDisconnect(Exception): pass\nclass WebSocket: pass\nclass Request: pass\n"
    "class FastAPI:\n def __init__(self,title=None,lifespan=None): self.routes={}; self.lifespan=lifespan\n"
    " def _r(self,k):\n  def d(f): self.routes[k]=f; return f\n  return d\n"
    " def get(self,p,**k): return self._r(('GET',p))\n def post(self,p,**k): return self._r(('POST',p))\n"
    " def websocket(self,p): return self._r(('WS',p))\n"
)
(stub / "fastapi" / "responses.py").write_text(
    "class Response:\n def __init__(self,content='',status_code=200,media_type=None): self.content=content; "
    "self.status_code=status_code\nclass HTMLResponse(Response): pass\nclass FileResponse(Response): pass\n"
    "class JSONResponse(Response): pass\n"
)
(stub / "uvicorn.py").write_text("APP=None\ndef run(app,**k):\n global APP; APP=app\n")
(stub / "web.py").write_text(f"""
import sys, asyncio, io, contextlib, gzip, json, pathlib
sys.path.insert(0, {str(stub)!r}); sys.path.insert(0, {str(ROOT)!r}); sys.argv = ['web']
import Sirisys_Server as srv, uvicorn, fastapi
srv.HERE = pathlib.Path({str(stub)!r})
with contextlib.redirect_stdout(io.StringIO()):
    srv.serve(srv.parse_args(['--delay-ms', '0']))
routes = uvicorn.APP.routes
class Request:
    def __init__(self, body, origin='http://here'):
        self.body, self.headers = body, {{'origin': origin, 'host': 'here'}}
    async def json(self):
        if self.body is None: raise ValueError('no body')
        return self.body
async def go():
    control = routes[('POST', '/api/control/{{action}}')]
    replies = [(await control(action, Request(body))).content
               for action, body in (('play', None), ('reset', {{'stream': 'abc'}}), ('pause', [1, 2]))]
    foreign = [(await control('play', Request(None, origin))).status_code
               for origin in ('http://elsewhere', 'null')]
    # two malformed messages; the life followed from its start, one step, half a second for its
    # message; then play, and a step while playing: one more cycle and the engine pauses itself;
    # then another run followed; then, with a margin for a machine under load, the client goes
    name = routes[('GET', '/api/status')]().content['run']
    follow = lambda run: json.dumps({{'action': 'follow', 'run': run, 'from': -1}})
    sent, script = [], ['[1]', 'not json', follow(name), json.dumps({{'action': 'step'}}), 0.5,
                        json.dumps({{'action': 'play'}}), 0.3, json.dumps({{'action': 'step'}}), 1.5,
                        follow('another'), 0.5]
    class Socket:
        headers = {{'host': 'here'}}
        async def accept(self): pass
        async def send_text(self, text): sent.append(json.loads(text))
        async def receive_text(self):
            while script:
                item = script.pop(0)
                if isinstance(item, str): return item
                await asyncio.sleep(item)
            raise fastapi.WebSocketDisconnect()
    class Foreign:
        headers = {{'host': 'here', 'origin': 'http://elsewhere'}}
        async def accept(self): foreign.append('accepted')
        async def close(self): foreign.append('closed')
    await asyncio.wait_for(routes[('WS', '/ws')](Foreign()), 10)
    await asyncio.wait_for(routes[('WS', '/ws')](Socket()), 10)
    get = lambda path, *a, **k: routes[('GET', path)](*a, **k)
    cycles = [m['cycle'] for m in sent if m['type'] == 'cycle']
    table, *rows = gzip.decompress(get('/api/life/{{j}}', 0).content).decode().splitlines()
    since = json.loads(get('/api/since/{{cycle}}', 1, run=name).content)
    async with uvicorn.APP.lifespan(uvicorn.APP): pass
    print(json.dumps({{'foreign': foreign, 'replies': replies,
                      'sent': [m['type'] for m in sent], 'cycles': cycles,
                      'heading': json.loads(get('/api/life').content)[0], 'rows': len(rows),
                      'beyond': get('/api/life/{{j}}', 7).status_code,
                      'since': [m['cycle'] for m in since],
                      'elsewhere': get('/api/since/{{cycle}}', 1, run='another').content,
                      'proofs': get('/api/proofs/{{construct}}', 0).content,
                      'runs': [r['run'] for r in get('/api/runs').content] == [name],
                      'file': str(get('/api/runs/{{run}}/{{file}}', name, 'view.json').content),
                      'guarded': get('/api/runs/{{run}}/{{file}}', '..', 'web.py').status_code,
                      'acks': [m.get('stepping') for m in sent if m['type'] == 'ack'],
                      'told': [m['running'] if m['type'] == 'status' else m['status']['running']
                               for m in sent if m['type'] in ('status', 'ack')]}}))
asyncio.run(go())
""")
p = run(["web.py"], stub, 60)
output = (p.stdout + p.stderr).strip()
web = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 and p.stdout.strip() else {}
replies, sent = web.get("replies", [{}] * 3), web.get("sent", [])
check(
    "malformed control requests get an answer, not an error (a bad stream, a body that is not an object); "
    "and the page of another site neither orders the engine nor follows its life",
    replies[0].get("ok")
    and replies[1].get("ok") is False
    and "stream" in replies[1].get("error", "")
    and replies[2] == {"ok": True, "running": False}
    and web["foreign"] == [403, 403, "closed"],
    f"{web['foreign']} {replies}"[:90] if web else output[-90:],
)
lived_there = web.get("cycles", [])
check(
    "WebSocket: status first, malformed messages ignored, a step acknowledged; the life followed from its "
    "start brings every cycle's message, once and in order, and another run is told to be read again",
    sent[:1] == ["status"]
    and web.get("acks", [])[:1] == [True]
    and len(lived_there) > 1
    and lived_there == list(range(len(lived_there)))
    and sent.count("stale") == 1
    and sent[-1] == "stale",
    f"{len(sent)} messages, {len(lived_there)} cycles" if web else output[-90:],
)
told = web.get("told", [])
check(
    "WebSocket: when the engine pauses itself (a step while playing), the client is told",
    web.get("acks") == [True, None, True] and True in told and told[-1] is False,
    f"running as told: {told}" if web else output[-90:],
)
check(
    "the life is served as it goes: its heading, its open stretch, the cycles after one, the proofs of a "
    "construct; and the saved runs, of whose files nothing else can be asked for",
    web
    and web["heading"]["cycles"] == web["rows"] == len(lived_there)
    and web["beyond"] == web["guarded"] == 404
    and web["since"] == lived_there[2:]
    and web["elsewhere"] == "null"
    and web["proofs"]["total"] >= len(web["proofs"]["last"])
    and web["runs"]
    and web["file"].endswith("view.json"),
    f"{web['rows']} rows" if web else output[-90:],
)

check.section("4 · Model health")
model = FakeModel("counter")


def intermediary() -> Any:  # noqa: ANN401 — the framework's LLMIntermediary
    """Return an intermediary connected to the fake model."""
    with quiet():
        return S.LLMIntermediary(backend="ollama", host=model.url)


probed = intermediary()
probe = ModelHealth.probe(probed, cycles=100, calls_per_cycle=4)
asked = [r["messages"][-1]["content"].split(":")[0] for r in model.requests]
sent = [len(r["messages"]) - 1 for r in model.requests]  # messages besides the system prompt
check(
    "the probe accepts a model that answers, asking for one name of each kind, without memory, and "
    "times a question that carries a run's full thread; it leaves no thread behind",
    probe["ok"]
    and all(probe["answers"])
    and asked == ["Concordancy", "Reversion", "Instability"]
    and sent == [1, 1, S.LLM_CONTEXT]
    and "call_full_context_s" in probe
    and probed.history == []
    and probe.get("estimated_model_hours_max") is not None,
    f"{probe.get('answers')} for {asked[:2]}; context sent {sent}",
)
system = model.requests[0]["messages"][0]["content"]
asks = [r["messages"][-1]["content"] for r in model.requests]
check(
    "the model is asked for names alone; its rule of 1–3 sentences is for every other answer",
    all("Reply with the name alone" in a for a in asks[:2])
    and "Reply with the name alone" not in asks[2]
    and "Asked to name a construct: reply with the name alone" in system
    and "Any other answer: 1–3 sentences" in system
    and "Responses: 1–3 sentences" not in system,
    f"{len(asks[:2])} naming requests and a question",
)
model.reset("empty")
probe = ModelHealth.probe(intermediary())
check("the probe refuses a model that answers empty", not probe["ok"] and "empty" in probe["reason"])
model.reset("error")
llm, health = intermediary(), ModelHealth()
health.attach(llm)
with quiet():
    names = [llm.propose_emergent("a", "b", "TRUE", "TRUE") for _ in range(4)]
check(
    "watching trips after 3 failed calls in a row (the field itself only sees empty names)",
    health.tripped and health.failures >= 3 and not any(names),
    health.reason,
)
model.reset("error", after=20)  # experiment mode: a model that starts failing
server.log.disabled = True  # its warning, on the console, is for the user
with quiet(), environment(SIRISYS_LLM_BACKEND="ollama", OLLAMA_HOST=model.url):
    watched = server.ExperimentEngine(stream=0, delay_ms=0, runs_dir=scratch())
    watched.running = True
    paused = wait_for(lambda: not watched.running)
    paused_at, status = watched.cycle, watched.status()
    watched.control("play")
    went_on = wait_for(lambda: watched.cycle >= paused_at + 5)
    watched.shutdown()
server.log.disabled = False
said = (status["model"]["watch"] or {}).get("reason") or ""
check(
    "experiment mode pauses once when the model watch trips, says why in its status, and Play goes on",
    paused and status["model"]["active"] and "in a row failed" in said and went_on,
    f"paused at cycle {paused_at}: {said[:50]}",
)

check.section("5 · The replay of a run (Sirisys_Server.py --replay)")


def files_of(folder: Path) -> dict[str, tuple[int, int]]:
    """Return each file of `folder` with its size and modification time: what a replay must not touch."""
    return {f.name: (f.stat().st_size, f.stat().st_mtime_ns) for f in folder.iterdir()}


def replayed(folder: Path) -> server.ReplayEngine:
    """Live the run in `folder` again, to the end of its record.

    Returns:
        The engine.
    """
    with quiet():
        engine = server.ReplayEngine(folder, 0)
        engine.running = True
        wait_for(lambda: not engine.running, 120)
    with engine._cycle_lock:
        return engine


def read_as(engine: server.ExperimentEngine) -> tuple[Any, Any, Any]:
    """Return what the view reads of a life, without what is of the machine and its hour."""
    header, summary, words = json.loads(engine.heading())
    return (
        [{**header, "machine": 0}, {**summary, "crit": 0}, words],
        stretch_of(engine.stretch(0) or b""),
        [{**json.loads(m), "criteria": 0} for m in engine.since(engine.run_name, -1) or ()],
    )


# A run whose model answers for a while and then fails: answers, failures and a watch that trips
model.reset("error", after=60)
server.log.disabled = True
with quiet(), environment(SIRISYS_LLM_BACKEND="ollama", OLLAMA_HOST=model.url):
    recording = server.ExperimentEngine(stream=0, delay_ms=0, runs_dir=scratch())
    made = live_through(recording, lambda: recording.cycle >= 40, press_play=True)
    as_lived, watch = read_as(recording), recording.status()["model"]["watch"]
    recording.shutdown()
calls, folder = model.calls, recording.run_dir
header, answered = AnswerRecord.read(folder / AnswerRecord.FILE)
answers = [a for c in sorted(answered) for a in answered[c]]
check(
    "the experiment mode keeps every answer its model gave, in order, and every failure, beside the "
    "percepts: which model, then each cycle's answers as the cycle ends",
    header == {"backend": "ollama", "model": FakeModel.MODEL, "available": True, "profile": "standard"}
    and len(answers) == calls
    and answers[:60] == [f"Name {n}" for n in range(1, 61)]
    and all(isinstance(a, dict) and "500" in a["error"] for a in answers[60:])
    and len(answers) > 60
    and set(answered) <= set(range(recording.cycle)),
    f"{len(answers)} answers kept of {calls} calls, {len(answers) - 60} of them failures",
)
words, table = as_lived[0][2], as_lived[1][0]
labels = {i: label for m in made for i, label in m["labels"]}
mute_from = next(m["cycle"] for m in made if m["said"]["calls"] and not m["said"]["answered"])
check(
    "the view has the model's words: each label by its construct, the questions and the narration by their "
    "cycle, how many calls brought nothing, and the cycles in which it was silent",
    (words["model"], words["calls"], words["fails"]) == (FakeModel.MODEL, calls, len(answers) - 60)
    and labels
    and {i: e["l"] for i, e in table.items() if e["l"]} == labels
    and set(words["l"].items()) <= {(table[i]["n"], label) for i, label in labels.items()}
    and words["q"] == [[m["cycle"], m["said"]["question"]] for m in made if m["said"]["question"]]
    and words["say"] == [[m["cycle"], m["said"]["narration"]] for m in made if m["said"]["narration"]]
    and words["q"]
    and words["say"]
    and words["off"] == [[mute_from, recording.cycle]],
    f"{len(labels)} labels, {len(words['q'])} questions, {len(words['say'])} narrations; mute {words['off']}",
)

before = files_of(folder)
replay = replayed(folder)
again = read_as(replay)
state = replay.status()
differ = [
    part for part, a, b in zip(("heading", "stretch", "messages"), as_lived, again, strict=True) if a != b
]
check(
    "a replay lives the run again as it went, without asking any model: the view reads the same (the "
    "field, the places, the labels, the narration, the questions), the model watch sees the same, and the "
    "ledger is the same, proof by proof",
    not differ
    and model.calls == calls
    and state["mode"] == "replay"
    and state["model"]["recorded"]
    and state["model"]["watch"] == watch
    and watch["tripped"]
    and state["cycle"] == recording.cycle
    and state["replay"]["ended"]
    and state["replay"]["same_ledger"] is True
    and state["replay"]["compared_through"] == recording.cycle - 1
    and (state["replay"]["unanswered"], state["replay"]["unasked"]) == (0, 0),
    f"{state['cycle']} cycles; differing: {differ or 'nothing'}",
)
check(
    "a replay writes nothing in a run that has its recording, stops at the end of its record, and refuses "
    "to be reset or to go past it",
    files_of(folder) == before
    and not state["replay"]["recording"]
    and not any(replay.control(a)["ok"] for a in ("reset", "play", "step")),
)
replay.shutdown()

# What the replay says when the record does not hold the run: a percept changed, the answers lost
# and what it leaves in a run from before the recordings, which has none
altered, mute, older = (scratch() / folder.name for _ in range(3))
for copy in (altered, mute, older):
    shutil.copytree(folder, copy)
for copy in (altered, older):
    for f in copy.glob("view.*"):
        f.unlink()
lines = (altered / PerceptRecord.FILE).read_text(encoding="utf-8").splitlines()
lines[10] = lines[10].replace("PERCEIVES ", "PERCEIVES altered", 1)
(altered / PerceptRecord.FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")
(mute / AnswerRecord.FILE).unlink()
kept_of = [files_of(older), files_of(altered)]
remade, departed, silent = replayed(older), replayed(altered), replayed(mute)
views = {
    f.name: json.loads(f.read_text(encoding="utf-8")) if f.suffix == ".json" else stretch_of(f.read_bytes())
    for f in older.glob("view.*")
}
original, copied = json.loads((folder / "view.json").read_text(encoding="utf-8")), views.get("view.json")
check(
    "a run without a recording is left one if its replay seals the same ledger, equal to the one it would "
    "have made, its criteria the run's own; if the ledger departs, nothing",
    remade.status()["replay"]["recording"]
    and copied
    and copied[1:] == original[1:]
    and copied[0] == {**original[0], "machine": None}
    and views["view.000000.jsonl.gz"] == as_lived[1]
    and kept_of[0].items() <= files_of(older).items()
    and not departed.status()["replay"]["recording"]
    and files_of(altered) == kept_of[1],
    f"left: {sorted(views)}",
)
unlabelled = json.loads(silent.heading())
check(
    "a replay says where its ledger departs from the run's (a percept changed in the record)",
    departed.status()["replay"]["differs_at"] == 10
    and departed.status()["replay"]["same_ledger"] is False
    and departed.status()["replay"]["compared_through"] == 9,
    str(departed.status()["replay"]),
)
check(
    "a run recorded before its answers were kept replays to the same ledger, without labels, narration "
    "or questions, and says so",
    silent.status()["replay"]["same_ledger"] is True
    and silent.status()["model"]["recorded"] is False
    and not unlabelled[2]
    and not any(e["l"] for e in stretch_of(silent.stretch(0) or b"")[0].values()),
    str(silent.status()["model"]),
)
with quiet():  # and one that ran without a model, recorded likewise
    modelless = server.ExperimentEngine(stream=0, delay_ms=0, runs_dir=scratch())
    live_through(modelless, lambda: modelless.cycle >= 20)
    modelless.shutdown()
(modelless.run_dir / AnswerRecord.FILE).unlink()
bare = replayed(modelless.run_dir)
check(
    "a run recorded before its answers were kept, whose saved state holds no label, replays as a run "
    "without a model, and nothing is said missing",
    bare.status()["model"]["recorded"]
    and bare.status()["model"]["active"] is False
    and bare.words == "without a model"
    and silent.words == "the model's answers not recorded"
    and bare.status()["replay"]["same_ledger"] is True,
    bare.words,
)
for engine in (remade, departed, silent, bare):
    engine.shutdown()

runs = scratch()
for name, keep in (
    ("20260101-000000_live", ("ledger.jsonl",)),
    ("20260102-000000_live", None),
    ("20260103-000000_live", ("ledger.jsonl", PerceptRecord.FILE)),
):
    (runs / name).mkdir()
    for f in keep or ():
        (runs / name / f).write_text("" if f == PerceptRecord.FILE else "{}\n", encoding="utf-8")
shutil.copytree(folder, runs / "20260104-000000_live_minimal")
(runs / "20260105-000000_live").mkdir()
(runs / "20260105-000000_live" / "ledger.jsonl").write_text("", encoding="utf-8")
(runs / "20260105-000000_live" / PerceptRecord.FILE).write_text("", encoding="utf-8")  # nothing recorded yet
refusals = [
    server.replay_refused(runs / name) or ""
    for name in ("20260101-000000_live", "20260102-000000_live", "20260103-000000_live")
]
asked_for = server.parse_args(["--replay", "last"])
check(
    "--replay last finds the latest run that has recorded a cycle; a replay listens on 8001 by default; "
    "a run from before percepts.jsonl, a folder that is not a run, a run with no cycle yet, and "
    "--stream or --profile beside --replay are refused, saying why",
    server.find_run("last", runs) == runs / "20260104-000000_live_minimal"
    and server.find_run(str(runs / "20260104-000000_live_minimal" / "ledger.jsonl"), runs).name.endswith(
        "_minimal"
    )
    and asked_for.port is None
    and server.PORTS["replay"] == 8001
    and "cannot be replayed" in refusals[0]
    and "not a run folder" in refusals[1]
    and "not recorded a cycle" in refusals[2]
    and raises(
        lambda: server.make_engine(server.parse_args(["--replay", "last", "--stream", "0"])), SystemExit
    ),
    " · ".join(r[:40] for r in refusals),
)

# The record of the answers across a crash, as the percepts': a line cut short skipped, a cycle written twice
torn = scratch()
no_model: Any = SimpleNamespace(backend="none", model=None, available=False)  # all a record reads of it
record = AnswerRecord(torn, no_model)
record._answers = ["one"]
record.add(0)
record.close()
with (torn / AnswerRecord.FILE).open("a", encoding="utf-8") as f:
    f.write('{"cycle": 1, "answ')
record = AnswerRecord(torn, no_model)
for cycle, said_then in ((1, "two"), (2, "three"), (2, "three, again")):
    record._answers = [said_then]
    record.add(cycle)
record.close()
check(
    "the record of the answers survives a crash: a line cut short is skipped, a cycle run again keeps "
    "its later line, the model it names is written once",
    AnswerRecord.read(torn / AnswerRecord.FILE)
    == (
        {"backend": "none", "model": None, "available": False, "profile": None},
        {0: ["one"], 1: ["two"], 2: ["three, again"]},
    ),
    str(AnswerRecord.read(torn / AnswerRecord.FILE)),
)
server.log.disabled = False

check.section("6 · The measures and the experiment tools: run_report.py and live_c2.py")
check(
    "psutil is installed: the field can perceive this machine (without it, it cannot)",
    S.real_percepts_available(),
)
# The uncertainty of the instant (read-only, exploratory): open sums in flight, constructs landed,
# how the weight is held, and the I's state
with quiet():
    S.set_ledger(S.ProofLedger(None))
    us = S.new_session(S.LLMIntermediary(backend="none"))
    life = LifeCriteria(S)
    for c in range(60):
        S.run_cycle(us, c, percepts=S.synthetic_percepts(c, 0, False), narrate=False, include_hour=False)
        life.after_cycle(us, c, 0.0)
head_before = S.get_ledger().head
zp = frozenset(S.ZERO_POINTS)
q = S.TetralemmaEngine.EXCHANGE_QUANTUM
before = [(e.src, e.tgt, e.weight, e.state, e.both_age) for e in us.field.edges]
u = field_topology.uncertainty_of_the_instant(us.field, zp, quantum=q)
live = [e for e in us.field.edges if e.src not in zp and e.tgt not in zp]
open_ch = [min(1.0, e.weight * e.both_age / q) for e in live if e.state == S.TetraState.BOTH]
names = [n for n in us.field.constructs if n not in S.ANCHORS]
res = life.result()
check(
    "the uncertainty of the instant counts the BOTH channels still open and the exchange they carry "
    "toward the quantum, the share of constructs that have landed as Apparents, and how the weight is "
    "held; it reads without touching the field, and the life criteria keep it per 1000-cycle window",
    u["open"] == len(open_ch)
    and abs(u["in_flight"] - sum(open_ch)) < 1e-3
    and abs(u["landed"] - sum(us.field.constructs[n].layer == S.Layer.APPARENT for n in names) / len(names))
    < 1e-3
    and abs(sum(u["held"].values()) - 1) < 1e-3
    and u["i_am"] in field_topology.STATES
    and (field_topology.uncertainty_of_the_instant.__defaults__ or ())[1:2] == (q,)
    and [(e.src, e.tgt, e.weight, e.state, e.both_age) for e in us.field.edges] == before
    and S.get_ledger().head == head_before
    and all(len(v) == 1 for v in res["instant_per_1000"].values())
    and abs(sum(res["i_am_states"].values()) - 1) < 0.01
    and "instant" in field_topology.field_topology(us.field, cycle=60, zero_points=set(zp)),
    f"open {u['open']}, in flight {u['in_flight']} quanta, landed {u['landed']}, held {u['held']}, "
    f"I::Am {u['i_am']}",
)
TOOL_FILES = (
    "run_report.py",
    "live_c2.py",
    "sirisys_loader.py",
    "field_topology.py",
    "sirisys_measures.py",
    "soak.py",
    "measure_phase3.py",
    server.FRAMEWORK.file,
)
tools = scratch()  # copies: nothing here touches the user's reports
for f in TOOL_FILES:
    shutil.copy(ROOT / f, tools / f)
model.reset("error", after=30)
p = run(["live_c2.py", "60", "ollama", "minimal"], tools, OLLAMA_HOST=model.url)
out = json.loads(p.stdout) if p.stdout.strip() else {}
check(
    "live_c2 stops (exit 3) when the model starts failing mid-run, and says so",
    p.returncode == 3 and out.get("aborted") and "STOPPED" in p.stderr,
    str(out.get("aborted"))[:80],
)
sha = hashlib.sha256((ROOT / server.FRAMEWORK.file).read_text(encoding="utf-8").encode()).hexdigest()[:16]
ran_on = out.get("machine") or {}
check(
    "live_c2 records the framework's sha256[:16], the machine it ran on and when",
    out.get("framework_sha256_16") == sha
    and ran_on.get("python")
    and ran_on.get("psutil")
    and ran_on.get("cpu_count")
    and out.get("timestamp"),
    f"{out.get('framework_sha256_16')} · {ran_on.get('system')} {ran_on.get('arch')} · "
    f"psutil {ran_on.get('psutil')}",
)
p = run(
    ["run_report.py", "--backend", "ollama", "--cycles", "5", "--seeds", "1"],
    tools,
    120,
    OLLAMA_HOST="http://127.0.0.1:9",
)
check(
    "run_report --backend ollama stops before running when the model is not there",
    p.returncode == 3 and "Nothing was run" in p.stdout and not (tools / "sirisys_report.json").exists(),
)

p = run(["live_c2.py", "40", "none", "minimal"], tools, 120)
(tools / "recorded.json").write_text(p.stdout, encoding="utf-8")
first = json.loads(p.stdout) if p.returncode == 0 else {}
p = run(["live_c2.py", "40", "none", "minimal", "--replay", "recorded.json"], tools, 120)
again = json.loads(p.stdout) if p.returncode == 0 else {}
check(
    "live_c2 --replay feeds a recorded life's percepts back: without a model it seals the same ledger",
    first.get("ledger_head")
    and again.get("ledger_head") == first.get("ledger_head")
    and again.get("percept_sequence") == first.get("percept_sequence")
    and again.get("replayed_from", {}).get("ledger_head") == first.get("ledger_head"),
    f"{str(first.get('ledger_head'))[:16]} both times",
)

model.reset("counter")
p = run(["live_c2.py", "40", "ollama", "minimal"], tools, 300, OLLAMA_HOST=model.url)
(tools / "with_model.json").write_text(p.stdout, encoding="utf-8")
with_model = json.loads(p.stdout) if p.returncode == 0 else {}
p = run(["live_c2.py", "40", "none", "minimal", "--replay", "with_model.json"], tools, 120)
paired = json.loads(p.stdout) if p.returncode == 0 else {}
check(
    "a live life with a model, replayed without it, seals the same ledger, and the replay says so "
    "(the model never reaches the dynamics)",
    with_model.get("model_active")
    and with_model.get("llm_calls", 0) > 0
    and with_model.get("labels")
    and paired.get("same_ledger_as_replayed") is True
    and "same ledger as the replayed run: YES" in p.stderr,
    f"{with_model.get('llm_calls')} model calls; same ledger: {paired.get('same_ledger_as_replayed')}",
)

# The same report in the server's replay: a life that seals its head becomes a run, whole; another, nothing
(tools / "report.json.gz").write_bytes(gzip.compress((tools / "with_model.json").read_bytes()))
altered_report = {**with_model, "percept_sequence": list(with_model["percept_sequence"])}
altered_report["percept_sequence"][20] = "PERCEIVES cpu::altered 0.5 TRUE"
(tools / "altered.json").write_text(json.dumps(altered_report), encoding="utf-8")
(tools / "older.json").write_text(
    json.dumps({**with_model, "framework_sha256_16": "0" * 16}), encoding="utf-8"
)
runs = scratch()


def replayed_report(name: str) -> server.ReplayEngine:
    """Live the life of a report again, to its end."""
    with quiet():
        engine = server.ReportReplay(tools / name, 0, runs)
        engine.running = True
        wait_for(lambda: engine.ended and not engine.running, 60)
        engine.shutdown()
    return engine


server.log.disabled = True
whole, other = replayed_report("report.json.gz"), replayed_report("altered.json")
server.log.disabled = False
left = saved_lives(runs)
said = json.loads((runs / left[0]["run"] / "view.json").read_text(encoding="utf-8"))[2] if left else {}
refusals = [
    server.replay_refused(tools / name) or "" for name in ("older.json", "live_c2.py", "report.json.gz")
]
check(
    "the server replays a live_c2 report: if it seals the report's head, its life is left as a run, with its "
    "ledger, its recording and the model's words; if not, nothing is; a report of another framework, or a "
    "file that is none, is refused, saying why",
    whole.status()["replay"]["same_ledger"] is True
    and other.status()["replay"]["same_ledger"] is False
    and len(left) == 1
    and left[0]["header"]["cycles"] == with_model["cycles"]
    and left[0]["header"]["machine"] == with_model["machine"]["processor"]
    and left[0]["header"]["head"] == with_model["ledger_head"][:16]
    and S.verify_ledger(runs / left[0]["run"] / "ledger.jsonl")["ok"]
    and said["l"].items() >= {key: label for _, key, label in with_model["crystal_labels"]}.items()
    and [q for _, q in said["q"]] == [e[4] for e in with_model["labels"] if e[1] == "question"]
    and server.find_run(str(tools / "report.json.gz"), runs) == tools / "report.json.gz"
    and "SIRISYS_FRAMEWORK=" in refusals[0]
    and "not a report" in refusals[1]
    and not refusals[2],
    f"{left[0]['run'] if left else 'nothing left'}; {len(said.get('l', {}))} crystals named",
)

with quiet():  # a life read from this machine, in the experiment mode
    read_here = server.ExperimentEngine(stream=None, delay_ms=0, runs_dir=scratch())
    read_here.running = True
    wait_for(lambda: read_here.cycle >= 40)
    read_here.shutdown()
p = run(
    ["live_c2.py", "100000", "none", "standard", "--replay", str(read_here.run_dir / PerceptRecord.FILE)],
    tools,
    300,
)
from_server = json.loads(p.stdout) if p.returncode == 0 else {}
# The record across a crash: a line cut short is skipped, and a cycle run again keeps its later line
torn, seen = scratch(), [S.synthetic_percepts(n, 0, True) for n in range(5)]
record = PerceptRecord(torn)
record.add(0, seen[0])
record.add(1, seen[1])
record.close()
with (torn / PerceptRecord.FILE).open("a", encoding="utf-8") as f:
    f.write('{"cycle": 2, "perc')
record = PerceptRecord(torn)
record.add(2, seen[2])
record.add(3, seen[3])
record.add(3, seen[4])  # cycle 3 run again after a crash, on other percepts
record.close()
check(
    "a life the experiment mode read from this machine replays from its run folder (percepts.jsonl) "
    "to the same ledger; the record survives a crash",
    from_server.get("cycles") == read_here.cycle
    and from_server.get("same_ledger_as_replayed") is True
    and "same ledger as the replayed run: YES" in p.stderr
    and [percepts_line(e) for e in PerceptRecord.read(S, torn / PerceptRecord.FILE)]
    == [percepts_line(e) for e in (seen[0], seen[1], seen[2], seen[4])],
    f"{from_server.get('cycles')} cycles; same ledger: {from_server.get('same_ledger_as_replayed')}",
)

bare = scratch()  # the same tools on a machine without psutil
for f in TOOL_FILES:
    shutil.copy(ROOT / f, bare / f)
(bare / "psutil.py").write_text('raise ImportError("psutil hidden for this test")\n', encoding="utf-8")
p = run(["live_c2.py", "5"], bare, 120)
out_bare = json.loads(p.stdout) if p.stdout.strip() else {}
check(
    "without psutil live_c2 does not start (exit 2) and says why, instead of perceiving fixed values",
    p.returncode == 2
    and "psutil" in str(out_bare.get("aborted"))
    and "STOP" in p.stderr
    and "psutil" in p.stderr,
    str(out_bare.get("aborted"))[:80],
)
p = run(
    ["run_report.py", "--percepts", "live", "--backend", "none", "--cycles", "5", "--seeds", "1"], bare, 120
)
refused = p.returncode == 2 and "psutil" in p.stdout and not (bare / "sirisys_report.json").exists()
p = run(["run_report.py", "--backend", "none", "--cycles", "5", "--seeds", "1"], bare, 120)
written = bare / "sirisys_report.json"
recorded = (
    json.loads(written.read_text())["config"].get("machine", {})
    if p.returncode == 0 and written.exists()
    else {}
)
p2 = run(
    ["run_report.py", "--backend", "none", "--cycles", "5", "--first-seed", "3", "--seeds", "2"], bare, 120
)
batch = json.loads(written.read_text())["config"].get("streams") if p2.returncode == 0 else None
check(
    "run_report --first-seed runs a confirmation batch on streams the experiment did not use",
    batch == [3, 4],
    f"streams {batch}",
)
check(
    "run_report with live percepts does not start without psutil either; synthetic runs need none, "
    "and the report records the machine",
    refused and recorded.get("python") and recorded.get("psutil") is None and "machine" in p.stdout,
    f"live refused: {refused}; synthetic ran and recorded {recorded.get('system')} {recorded.get('arch')}",
)

determinism = {}
for mode in ("alike", "counter"):  # answers alike to the same request and seed, or carrying state
    model.reset(mode)
    (tools / "sirisys_determinism.json").unlink(missing_ok=True)
    p = run(
        ["run_report.py", "--backend", "ollama", "--profile", "minimal", "--cycles", "40", "--determinism"],
        tools,
        OLLAMA_HOST=model.url,
    )
    written = tools / "sirisys_determinism.json"
    determinism[mode] = (
        json.loads(written.read_text()).get("determinism") or {}
        if p.returncode == 0 and written.exists()
        else {}
    )
alike, stateful = determinism["alike"], determinism["counter"]
check(
    "the determinism check, in its own file: a model whose answers carry state answers otherwise, "
    "and the ledger is the same (a model never reaches the dynamics)",
    alike.get("same") is True
    and stateful.get("same") is True
    and (stateful.get("example_different_answers") or {}).get("first") is not None
    and not (tools / "sirisys_report.json").exists(),
    f"alike: same ledger {alike.get('same')}; stateful: same ledger {stateful.get('same')}, "
    f"answers that differ: {stateful.get('example_different_answers')}",
)

model.reset("counter")
p = run(
    ["run_report.py", "--backend", "ollama", "--profile", "minimal", "--cycles", "30", "--seeds", "1"],
    tools,
    OLLAMA_HOST=model.url,
)
written = tools / "sirisys_report.json"
same = json.loads(written.read_text()).get("same_ledger") if p.returncode == 0 and written.exists() else None
written.unlink(missing_ok=True)
check(
    "run_report says whether every arm sealed the same ledger, and they do",
    same is True and "same ledger in every arm: YES" in p.stdout,
    f"same_ledger {same}",
)

model.reset("alike")
p = run(
    [
        "run_report.py",
        "--backend",
        "ollama",
        "--profile",
        "minimal",
        "--cycles",
        "8",
        "--seeds",
        "1",
        "--skip-questions-arm",
        "--skip-null-arm",
        "--skip-degraded",
    ],
    tools,
    OLLAMA_HOST=model.url,
)
progress = [line.split()[1] for line in p.stdout.splitlines() if line.startswith("    cycle ")]
given = [line for line in p.stdout.splitlines() if line.split()[:1] == ["names"]]
(tools / "sirisys_report.json").unlink(missing_ok=True)
check(
    "a short run shows its progress, and at the end the names the model gave, to judge",
    p.returncode == 0 and progress == ["0", "2", "4", "6"] and given and "Name " in given[0],
    f"progress at cycles {progress}; {given[0].strip()[:60] if given else 'no names line'}",
)

with quiet():
    import run_report

    first, again = (run_report.run_arm(0, 30, False, no_log, profile="minimal") for _ in range(2))
    other = run_report.run_arm(1, 30, False, no_log, profile="minimal")
distinct = first["percept_catalog"]["distinct_targets"]
with quiet():
    lived = run_report.run_arm(2, 300, False, no_log, profile="minimal")
c = lived["criteria"]
check(
    "the exploratory flicker after the genesis counts only crystals born after it, beside the criterion",
    "flicker_share_after_genesis" in c
    and 0 <= c["flicker_share_after_genesis"] <= 1
    and "flicker_share_after_genesis" not in str(criteria_names()),
    f"flicker {c['flicker_share']}, after the genesis {c['flicker_share_after_genesis']}",
)
check(
    "run_report feeds the synthetic stream when asked, reproducibly",
    distinct > 2 and first["trace"] == again["trace"] and first["trace"] != other["trace"],
    f"{distinct} distinct percepts; seed 0 twice identical: {first['trace'] == again['trace']}; "
    f"seed 1 different: {first['trace'] != other['trace']}",
)

# The live view's criteria are the reports': the same code on the same life
every, server.CRITERIA_EVERY = server.CRITERIA_EVERY, 40
with quiet(), environment(SIRISYS_LLM_BACKEND="none"):
    measured = server.ExperimentEngine(stream=0, delay_ms=0, runs_dir=scratch())
    for _ in range(40):
        measured.step_once = True
        wait_for(lambda: not measured.step_once, 20)
    carried = [m for m in map(json.loads, measured.since(measured.run_name, -1) or ()) if m["criteria"]]
    measured.shutdown()
    reading = json.loads((measured.run_dir / "criteria.json").read_text(encoding="utf-8"))
    reported = run_report.run_arm(0, 40, False, no_log)["criteria"]
server.CRITERIA_EVERY = every


def untimed(r: dict[str, Any]) -> dict[str, Any]:
    """Return a result without its cost, which is a time."""
    return {k: v for k, v in json.loads(json.dumps(r)).items() if k != "ms_first_last"}


check(
    "a life's criteria are run_report's: the same result on the same life, each criterion and the verdict; "
    "the view is given them every CRITERIA_EVERY cycles, and what a short life cannot say is left out",
    reading["cycles"] == 40
    and untimed(reading["result"]) == untimed(reported)
    and reading["verdict"] is None
    and set(reading["checks"]) == {"durable", "flicker", "population", "cost", "energy"}
    and [m["cycle"] for m in carried] == [39]
    and [name for name, _, _ in carried[0]["criteria"]]
    == [name for name, _, _ in criteria_rows(reading["result"])]
    and "durable" not in [name for name, _, _ in carried[0]["criteria"]],
    f"{reading['cycles']} cycles: durable {reading['result']['durable_per_1000']}, flicker "
    f"{reading['result']['flicker_share']}; the verdict needs 1000",
)

# The arm that keeps only the Sombunal questions: exact by construction
model.reset("counter")
with quiet(), environment(OLLAMA_HOST=model.url):
    control = run_report.run_arm(0, 60, False, no_log, backend="ollama", profile="minimal")
    arms = {
        channels: run_report.run_arm(
            0, 60, True, no_log, backend="ollama", profile="minimal", channels=channels
        )
        for channels in ("none", "questions", "all")
    }
# The semantic null: the full arm's answer shape, replayed without meaning and without the model
requests_before = len(model.requests)
with quiet():
    null = run_report.run_arm(
        0, 60, True, no_log, profile="minimal", channels="null", shape=arms["all"]["answer_shape"]
    )
model.close()
full_shape, null_shape = arms["all"]["answer_shape"], null["answer_shape"]


def lengths(shape: Iterable[tuple[str, int]], kind: str) -> list[int]:
    """Return the lengths of the answers of one kind, in order."""
    return [n for k, n in shape if k == kind]


null_replays = all(
    lengths(null_shape, k)[: len(lengths(full_shape, k))]
    == lengths(full_shape, k)[: len(lengths(null_shape, k))]
    for k in {k for k, _ in null_shape}
)  # past the recorded answers it starts over
check(
    "the semantic null answers with the full arm's lengths, kind by kind and in order, meaningless and "
    "without calling the model",
    null_shape
    and null_replays
    and len(model.requests) == requests_before
    and null["labels"]
    and not any("Name" in e[3] for e in null["labels"])
    and null["llm"]["model"] == "semantic-null",
    f"{len(null_shape)} answers replayed; e.g. {null['labels'][-1][3][:40]!r}",
)
asked = {channels: sum(t["sombunal_question"] for t in r["trace"]) for channels, r in arms.items()}
check(
    "withholding every channel through the model path gives the control, bit for bit",
    arms["none"]["ledger_head"] == control["ledger_head"] and arms["none"]["llm"]["health"]["calls"] == 0,
)
heads = {name: r["ledger_head"] for name, r in (*arms.items(), ("null", null))}
check(
    "a model never reaches the dynamics — the full arm, the questions only and the semantic null "
    "seal the control's ledger, cycle by cycle; what the model said is kept as labels",
    set(heads.values()) == {control["ledger_head"]}
    and all(r["ledger_head_by_cycle"] == control["ledger_head_by_cycle"] for r in (*arms.values(), null))
    and len(arms["all"]["labels"])
    == sum(1 for kind, n in arms["all"]["answer_shape"] if n and kind != "narration")
    and all(e[3].startswith("Name ") and e[3] == S.LLMIntermediary._clip(e[4]) for e in arms["all"]["labels"])
    and {label for *_, label in arms["all"]["crystal_labels"]} <= {e[3] for e in arms["all"]["labels"]},
    f"{len(set(heads.values()))} distinct heads; {len(arms['all']['labels'])} labels kept, one for each "
    f"answer; {len(arms['all']['crystal_labels'])} of them crystallized",
)


class Wordy(S.LLMIntermediary):
    """An intermediary whose every answer is longer than a label can be."""

    def _init(self) -> None:
        """Be available, with nothing to connect to."""
        self._available = True

    def _complete(self, temperature: float) -> str:  # noqa: ARG002 — the signature it overrides
        """Answer at a length no label can have."""
        return "The Sombunal " + "withholds " * 30 + "what it reveals."


wordy, said = Wordy(backend="none"), Translations()
said.attach(wordy)
said.cycle = 7
with quiet():
    shown = wordy.question_sombunal(0.5)
((cycle, kind, of, label, answer),) = said.entries
# The view too: a cycle's message carries its whole question
with quiet():
    talker = server.ExperimentEngine(stream=0, delay_ms=0, runs_dir=scratch())
    talker.ss.llm = Wordy(backend="none")
    talker._watch_model()
    asked_live = [m["said"]["question"] for m in live_through(talker, lambda: talker.cycle >= 30)]
talker.shutdown()
check(
    "the reports and the view keep the model's whole answer beside the label the construct shows",
    (cycle, kind, of) == (7, "question", [])
    and label == shown == S.LLMIntermediary._clip(answer)
    and label.endswith("…")
    and answer.endswith("what it reveals.")
    and any(asked_live)
    and talker.said is not None
    and not talker.said.entries
    and set(asked_live) == {None, answer},
    f"label {len(label)} characters, answer {len(answer)}; "
    f"{sum(map(bool, asked_live))} questions in {len(asked_live)} cycles",
)
check(
    "the questions-only arm asks the model nothing but the Sombunal questions, as often as the full arm",
    set(arms["questions"]["llm"]["health"]["calls_by_kind"]) == {"sombunal_question"}
    and asked["questions"] == asked["all"] > 0,
    f"{asked['questions']} questions in both",
)

# The other tools: a short life is measured as far as it goes, and what they cannot read stops them with
# their usage (exit 2), not a traceback
p = run(["soak.py", "300", "1"], tools, 120)
soaked = json.loads(p.stdout) if p.returncode == 0 else {}
refused = {
    " ".join(args): run(args, tools, 60)
    for args in (
        ["soak.py", "0"],
        ["measure_phase3.py", "many"],
        ["live_c2.py", "40", "none", "minimal", "--replay"],
        ["live_c2.py", "40", "none", "minimall"],
    )
}
(tools / "empty.jsonl").write_text("", encoding="utf-8")
nothing = run(["live_c2.py", "40", "none", "minimal", "--replay", "empty.jsonl"], tools, 60)
check(
    "soak.py measures a short life as far as it goes (what needs a longer one is null), and the tools "
    "refuse what they cannot read with their usage, a replay with nothing recorded saying so (exit 2)",
    soaked.get("cycles") == 300
    and soaked["A2_distinct_per_100_min"] > 0
    and soaked["P3_durable_per_1000_min"] is not None
    and soaked["P3_top3_energy_half_ratio"] is None
    and soaked["C1_rss_growth"] is None
    and all(
        r.returncode == 2 and "usage:" in r.stderr and "Traceback" not in r.stderr for r in refused.values()
    )
    and nothing.returncode == 2
    and "holds no recorded cycle" in nothing.stderr,
    f"soak: {soaked.get('A2_distinct_per_100_min')} distinct shapes per 100 cycles at least; refused: "
    f"{[r.returncode for r in refused.values()]}, {nothing.returncode}"
    if soaked
    else (p.stdout + p.stderr)[-120:],
)
p = run(["measure_phase3.py", "60"], tools, 120)
phase3_written = (
    json.loads((tools / "phase3_measurements.json").read_text(encoding="utf-8")) if p.returncode == 0 else {}
)
check(
    "measure_phase3.py measures the three synthetic streams with the shared criteria and writes them; "
    "a life too short to judge is n/a, not FAIL",
    sorted(phase3_written) == ["stream 0", "stream 1", "stream 2"]
    and all(r["cycles"] == 60 for r in phase3_written.values())
    and p.stdout.count(": n/a ") == 3,
    p.stdout.splitlines()[0][:80] if phase3_written else (p.stdout + p.stderr)[-120:],
)

# run_report.py opens with integrity checks: each must fail on a framework without its mechanism.
# Each mutant edits the framework's text, (old, new, every occurrence or exactly one), and still loads.
EVERY, ONCE = True, False
MUTANTS: dict[str, list[tuple[str, str, bool]]] = {
    "conflict identity from the proof record": [
        ("def is_conflict_construct(", "def is_conflict_by_record(", ONCE),
        ("is_conflict_construct(", "is_conflict_by_record(", EVERY),
    ],
    "no name-based conflict test": [
        ("\nif __name__", '\n# x.startswith("[CONFLICT"), y.startswith("[CONFLICT")\nif __name__', ONCE)
    ],
    "prune floors (both_floor, min_references)": [("min_references: int = 1", "min_refs: int = 1", ONCE)],
    "eventuality by banked exchange": [("recursion_exchanged", "recursion_banked", EVERY)],
    "banked exchange persisted": [('"recursion_exchanged":', '"recursion_banked":', ONCE)],
    "exchange quantum": [("EXCHANGE_QUANTUM", "EXCHANGE_QUANTA", EVERY)],
    "no age bound on eventuality": [("\nif __name__", "\nEVENTUALITY_BOUND = 1000\nif __name__", ONCE)],
    "no silent name replacement": [("terminated_names", "terminated_keys", EVERY)],
    "effective BOTH floor (>= 0.32)": [
        (
            "both_floor: float = BOTH_FLOOR,\n        min_references",
            "both_floor: float = 0.3,\n        min_references",
            ONCE,
        )
    ],
    "lifetime witness counts": [("erode_total", "erode_count", EVERY)],
    "proof ledger": [("verify_ledger", "verify_chain", EVERY)],
    "canonical cycle in the framework": [("new_session", "open_session", EVERY)],
    "endogenous orientation (no PRNG)": [("\nif __name__", "\nimport random\nif __name__", ONCE)],
    "self-adjusting tolerance": [("_adjust_tolerance", "_set_tolerance", EVERY)],
    "names are labels (keys from the field)": [("cf.label", "cf.shown", ONCE)],
    "Sombunal approach once per breath": [("    if begins:\n", "    if cycle % BREATH_PERIOD == 0:\n", ONCE)],
    "admission over one breath": [("into_crystal=True, ahead=1)", "into_crystal=True, ahead=0)", ONCE)],
    "Halo toward the Apparent": [("_press_toward_center", "_press_inward", EVERY)],
    "each channel's own escapement": [
        (
            "ex.state, ex.both_age, armed = TetraState.BOTH, 0, True",
            "ex.state, armed = TetraState.BOTH, True",
            ONCE,
        )
    ],
    "only the existent crystallizes": [("name not in existent", "name in existent", ONCE)],
    "[::] from the key": [("join_states(x, y)", "join_states(y, x)", ONCE)],
    "the unreal meets the unreal": [("(unreal_cs, unreal_cs)", "(unreal_cs, both_cs)", ONCE)],
    "a closed channel stays TRUE": [("e.state = TetraState.TRUE", "e.state = TetraState.BOTH", ONCE)],
    "a conflict in NEITHER is unreal too": [("unreal_cs = [", "unreal_cs = [  # and each conflict\n", ONCE)],
    "a conflict does not mature": [
        (
            "class ConcordancyOperator:\n",
            "class ConcordancyOperator:\n    def intensify_conflicts(self) -> None: ...\n",
            ONCE,
        )
    ],
    "the self's loop at the [00]": [
        ('{x_name, y_name} == {"I::Am", "I::AmNot"}', '{x_name, y_name} == {"I::AmNot", "I::Am"}', ONCE)
    ],
    "two conflicts give an ordinary conflict": [
        (
            "weight=cf_weight,\n            state=TetraState.NEITHER,",
            "weight=cf_weight,\n            state=TetraState.BOTH,",
            ONCE,
        )
    ],
    "a crystal's first breath": [("e.tgt in young", "e.src in young", ONCE)],
    "every closure counted": [("return matured", "return int(matured)", ONCE)],
    "the breath at the field's pace": [("field.breathe(closures)", "field.breathe(0)", ONCE)],
    "the scan suspends nothing": [("return matured", "return matured  # never TetraState.NEITHER", ONCE)],
    "the approach carries one Quo": [("weight=TetralemmaEngine.QUO,  # one", "weight=0.35,  # one", ONCE)],
}
mutants_home = scratch()
for f in ("run_report.py", "sirisys_loader.py", "sirisys_measures.py", "field_topology.py"):
    shutil.copy(ROOT / f, mutants_home / f)
(mutants_home / "mutants.json").write_text(json.dumps(MUTANTS), encoding="utf-8")
(mutants_home / "original.py.txt").write_text(
    framework_text := server.FRAMEWORK.path.read_text("utf-8"), "utf-8"
)
(mutants_home / "judge.py").write_text(
    f"""
import importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode = True  # a mutant of the same size, in the same second, must not run as the last
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
original = (here / "original.py.txt").read_text(encoding="utf-8")
out = {{}}
mutants = json.loads((here / "mutants.json").read_text())
for i, (name, edits) in enumerate([("unchanged", []), *mutants.items()]):
    src = original
    for old, new, every in edits:
        if src.count(old) < 1 or (not every and src.count(old) != 1):
            out[name] = "the mutant does not apply"
            break
        src = src.replace(old, new)
    else:
        (here / {server.FRAMEWORK.file!r}).write_text(src, encoding="utf-8")
        spec = importlib.util.spec_from_file_location(f"report_{{i}}", here / "run_report.py")
        report = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(report)
        out[name] = report.integrity_checks()[0]
print(json.dumps(out))
""",
    encoding="utf-8",
)
p = run(["judge.py"], mutants_home, 300)
judged = json.loads(p.stdout.splitlines()[-1]) if p.returncode == 0 and p.stdout.strip() else {}
unchanged = judged.get("unchanged", {})
blind = [
    name
    for name in unchanged
    if not isinstance(judged.get(name), dict) or judged[name].get(name) is not False
]
check(
    "each of run_report's integrity checks holds on the framework and fails on a mutant without its "
    "mechanism (a name-based conflict test written with either quote included)",
    unchanged and all(unchanged.values()) and set(MUTANTS) == set(unchanged) and not blind,
    f"{len(unchanged)} checks, {len(MUTANTS) - len(blind)} caught; blind: {blind}"
    if judged
    else (p.stdout + p.stderr)[-120:],
)


# The tools and suites read the framework through the loader; the static type checkers read it through
# an import that names one version, which must be the one the loader finds
pinned = {
    f.name: set(re.findall(r"(?:import|from) (Sirisys_Framework_v\d+_\d+)\b", f.read_text(encoding="utf-8")))
    for f in sorted([*ROOT.glob("*.py"), *ROOT.glob("tests/*.py")])
    if not f.name.startswith("Sirisys_Framework_")
}
stale = {name: sorted(found) for name, found in pinned.items() if found - {server.FRAMEWORK.path.stem}}
check(
    "the framework the type checkers read is the one the loader runs: every typed import names it",
    sum(1 for found in pinned.values() if found) >= 6 and not stale,
    f"{sum(1 for found in pinned.values() if found)} files name {server.FRAMEWORK.file}"
    + (f"; stale: {stale}" if stale else ""),
)


# A view that drifts from the code it shows is wrong without an error anywhere. The visualizer is
# one file that opens alone, so the names and constants it shares with the framework and with
# sirisys_view.py are written in it: these checks read them there, and run its ledger reader
# where Node.js is installed.
check.section("7 · The visualizer and the framework")
page = (ROOT / "Sirisys_Visualizer.html").read_text(encoding="utf-8")


def declared(name: str) -> Any:  # noqa: ANN401 — a number, a string or a list
    """Return the value of the page's `const <name> = …`: a number, or a list of literals."""
    found = re.search(rf"^const {name} = (.*?);\s*(?://[^\n]*)?\n", page, re.MULTILINE | re.DOTALL)
    return json.loads(found[1].replace("'", '"')) if found else None


shared = {
    "BREATH_DEPTH": S.BREATH_DEPTH,
    "BREATH_PERIOD": S.BREATH_PERIOD,
    "THRESHOLD_UNIT_1": S.THRESHOLD_UNIT_1,
    "THRESHOLD_APPARENT": S.THRESHOLD_APPARENT,
    "APPARENT_FLOOR": S.APPARENT_FLOOR,
    "BOTH_FLOOR": S.BOTH_FLOOR,
    "DECAY": S.InternalClock.DECAY,
    "ERA_CAPACITY": S.InternalClock.ERA_CAPACITY,
    "EXCHANGE_QUANTUM": S.TetralemmaEngine.EXCHANGE_QUANTUM,
    "STRETCH": CYCLES,
    "SELF": list(sirisys_view.SELF),
    "NEAREST": sirisys_view.NEAR,
    "FARTHEST": sirisys_view.FAR,
    "APART": sirisys_view.APART,
    "STATES": [state.name for state in sorted(S.TetraState, key=lambda t: STATES.index(t.name))],
}
drift = {name: (declared(name), value) for name, value in shared.items() if declared(name) != value}
check(
    "the page's constants are the framework's and sirisys_view.py's: the breath, the thresholds, the floors, "
    "the clock, the exchange quantum, the order of the states, the stretches, the places",
    not drift and sirisys_view.DEPTH == S.BREATH_DEPTH,
    str(drift or f"{len(shared)} constants agree"),
)
modes_source = inspect.getsource(S.ConcordancyField.compute_existence_mode)


def relations_of(kind: str) -> set[str]:
    """Return the proof relations compute_existence_mode counts for one mode."""
    found = re.search(rf"{kind}_relations\s*=\s*\{{([^}}]*)\}}", modes_source)
    return set(re.findall(r'"([A-Z]+)"', found[1] if found else ""))


read_in_page = [set(declared(name) or ()) for name in ("LEMNISCATE_RELATIONS", "OMEGA_RELATIONS")]
check(
    "the page tells the framework's own names: the Zero Points, the conflicts, the approaches to the "
    "Sombunal, the I and its negative, and the relations of the LEMNISCATE mode",
    all(re.match(r"^Z\d::", name) for name in S.ZERO_POINTS)
    and r"/^Z\d::/" in page
    and {"I::Am", "I::AmNot", "SYSTEM"} == set(S.ANCHORS) - set(S.ZERO_POINTS)
    and all(f"'{name}'" in page for name in ("I::Am", "I::AmNot", "SYSTEM", "[CONFLICT", "SOMBUNAL"))
    and read_in_page == [relations_of("lemniscate"), relations_of("omega")],
    str(read_in_page),
)
asked_of_server = set(re.findall(r"[`'](/api/[a-z]+)", page))
check(
    "the page is one file: it brings nothing from outside, and asks the server only for what it serves",
    not re.findall(
        r"(?:src|href)=\"https?:|url\(\s*['\"]?https?:|@import|^import\b|\bimport\s*\(", page, re.MULTILINE
    )
    and not re.findall(r"https?://(?!www\.w3\.org/|127\.0\.0\.1)[\w.]+", page)
    and asked_of_server
    and all(route in inspect.getsource(server) for route in asked_of_server),
    ", ".join(sorted(asked_of_server)),
)
controls = reference_lives.read()


def cut_at(life: dict[str, Any], cycles: int) -> dict[str, Any]:
    """Return a control life as if it had ended at `cycles`."""
    crystals = zip(*(life["cr"][k::4] for k in range(4)), strict=True)
    series = {
        name: [
            v
            for pair in zip(life[name][::2], life[name][1::2], strict=True)
            if pair[0] < cycles
            for v in pair
        ]
        for name in ("tol", "I")
    }
    return {
        "cr": [v for a, b, g, e in crystals if a < cycles for v in (a, b if b < cycles else -1, g, e)],
        **series,
        "n": life["n"][: -(-cycles // reference_lives.EVERY)],
        "cfb": [c for c in life["cfb"] if c < cycles],
    }


relived = {profile: reference_lives.gist(0, profile, 240) for profile in reference_lives.PROFILES}
check(
    "the control lives in the page are of this framework (if not: python3 reference_lives.py), "
    f"{reference_lives.STREAMS} of each profile, and one lived again is the same",
    controls
    and controls["sha"] == hashlib.sha256(server.FRAMEWORK.path.read_bytes()).hexdigest()[:16]
    and controls["framework"] == server.FRAMEWORK.version
    and (controls["cycles"], controls["every"]) == (reference_lives.CYCLES, reference_lives.EVERY)
    and all(len(controls["lives"][p]) == reference_lives.STREAMS for p in reference_lives.PROFILES)
    and all(
        {k: v for k, v in relived[p].items() if k != "head"} == cut_at(controls["lives"][p][0], 240)
        for p in reference_lives.PROFILES
    ),
    f"v{controls.get('framework')}, {controls.get('sha')}",
)

# The ledger reader, on the first run of section 1: what it finds with the ledger and the state alone,
# against what the view recorded as the run was lived
node = shutil.which("node")
if node:
    reader = page[page.index("// WHAT A RECORDING HOLDS") : page.index("// SMALL TOOLS")]
    reader += page[page.index("// READING A LEDGER") : page.index("// MEASURES")]
    (stub / "reader.mjs").write_text(
        "import fs from 'fs';\nconst clamp = (x, a, b) => Math.max(a, Math.min(b, x));\n"
        "const nap = () => new Promise((resolve) => setTimeout(resolve));\n"
        f"{reader}\nconst [, , folder, altered] = process.argv;\n"
        "const file = (f) => new Blob([fs.readFileSync(f)]);\n"
        "const life = await readLedger([{ blob: file(folder + '/ledger.jsonl') }]);\n"
        "const wrong = await readLedger([{ blob: file(altered) }]);\n"
        "const state = JSON.parse(fs.readFileSync(folder + '/state.json', 'utf8'));\n"
        "const tide = tideOf(life), last = instantOf(state, life.constructs);\n"
        "const { name, born, formed, concluded, generation } = life.constructs;\n"
        "const { count, head, broken, length } = life;\n"
        "console.log(JSON.stringify({ count, head, broken, length, name, tide,\n"
        "  wrong: wrong.broken, row: last.row,\n"
        "  crystals: name.map((n, i) => [n, born[i], formed[i], concluded[i], generation[i]])\n"
        "    .filter((crystal) => crystal[2] >= 0) }));\n",
        encoding="utf-8",
    )
    proofs = (first_run / "ledger.jsonl").read_text(encoding="utf-8").splitlines()
    proofs[700] = proofs[700].replace('"meta": {', '"meta": {"x": 1, ', 1)
    (stub / "altered.jsonl").write_text("\n".join(proofs) + "\n", encoding="utf-8")
    p = subprocess.run(  # noqa: S603 — Node.js, on the page's own reader
        [node, "reader.mjs", str(first_run), "altered.jsonl"],
        cwd=stub,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    found = json.loads(p.stdout) if p.returncode == 0 else {}
    recorded_table, recorded_rows = last_stretch
    as_seen = json.loads((first_run / "view.json").read_text(encoding="utf-8"))
    as_recorded = {e["n"]: i for i, e in recorded_table.items()}
    renumber = {i: as_recorded.get(n) for i, n in enumerate(found.get("name", []))}
    last_row = found["row"] if found else [[], [], [], [], [], []]
    known = recorded_rows[-1]
    same_constructs = sorted((renumber[i], *rest) for i, *rest in by(last_row[1], 4)) == sorted(
        by(known[1], 4)
    )
    same_edges = sorted((renumber[a], renumber[b], *rest) for a, b, *rest in by(last_row[2], 5)) == sorted(
        by(known[2], 5)
    )
    off = (
        [abs(a - b) for a, b in zip(found["tide"]["tolerance"], as_seen[1]["tol"], strict=True)]
        if found
        else [9999]
    )
    check(
        "the page's ledger reader (with Node.js): from the ledger, the chain whole and every crystal, with "
        "its cycles and its generation; from the state, the last instant, construct by construct and edge by "
        "edge; the tolerance, near what it was; and in a ledger with one proof changed, which one",
        found
        and (found["broken"], found["count"], found["head"][:16])
        == (None, as_seen[0]["proofs"], as_seen[0]["head"])
        and found["length"] == as_seen[0]["cycles"]
        and sorted(c for c in found["crystals"] if c[0] not in S.ZERO_POINTS)
        == sorted([n, b, c, d, g] for n, b, c, d, _, g, _ in as_seen[1]["cr"])
        and same_constructs
        and same_edges
        and sorted(off)[int(len(off) * 0.9)] <= 60
        and found["wrong"]["at"] == 700,
        f"{len(found['crystals'])} crystals, {found['count']} proofs" if found else p.stderr[-200:],
    )

check.finish()
