# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Real percepts (this machine), measured over a long life.

Usage: python3 live_c2.py [cycles] [backend: none|ollama|anthropic] [profile: standard|minimal]
       python3 live_c2.py [cycles] [backend] [profile] --replay FILE
Defaults: 3000 cycles, no model, standard profile.

--replay FILE feeds the field, cycle by cycle, the percepts a previous life
recorded instead of reading this machine: the same real percepts, with or
without a model. FILE is a live_c2.py report (its percept_sequence) or the
percepts.jsonl a run folder keeps (Sirisys_Server.py's sirisys_runs/<run>/; the
ledger head to compare with is read from the state.json beside it). Replaying a
life without a model, with no model, seals the same ledger (ledger_head). Since
v13.5 a model never reaches the dynamics, so a life with the model, replayed
without it, seals the same ledger too: the replay says whether it did ("same
ledger as the replayed run"), when it replays the whole of it.

Writes one JSON document to standard output (redirect it to a file):
- the Phase 3 criteria (sirisys_measures.LifeCriteria) and their verdict;
- the topology trace (field_topology), every 12 cycles (twice per base breath);
- what the field perceived: counts per 1000 cycles, and the whole sequence,
  one string per cycle, events separated by ";", each "REL TARGET WEIGHT STATE";
- the questions in which a model worded the Sombunal approach, per 1000 cycles;
- with a model, every label it gave (cycle, kind, the two constructs as it saw
  them, label, and its whole answer), and the key and label of each construct
  that crystallized;
- with a model: the probe and the health of every call;
- the framework file and its sha256[:16], the machine it ran on and when.

Exit codes: 2 when it cannot start (arguments it does not understand, a replay
file that is missing or holds no cycle, or, without --replay, no psutil: the
machine cannot be perceived); 3 with a model, if the model does not answer
before the run starts or its calls keep failing or coming back empty (the JSON
is still written, marked "aborted"). Messages for the person running it go to
the terminal (standard error).
"""

import hashlib
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING, Any, NamedTuple, NoReturn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import field_topology  # noqa: E402 — read-only topology (pure Python, no networkx)
from sirisys_loader import framework_file, load_framework, quiet  # noqa: E402
from sirisys_measures import (  # noqa: E402
    LifeCriteria,
    ModelHealth,
    PerceptRecord,
    Translations,
    machine_record,
    percepts_from_line,
    percepts_line,
)

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    import Sirisys_Framework_v13_17 as S
    from Sirisys_Framework_v13_17 import Percept, Record, Session
else:
    S = load_framework(HERE)

PROFILES = ("standard", "minimal")
ARGUMENTS = 3  # cycles, backend, profile; then, optionally, --replay FILE
WINDOW = 1000  # cycles in a window of the percept counts and the questions
USAGE = (
    "usage: python3 live_c2.py [cycles >= 1] [backend: none|ollama|anthropic] [profile: standard|minimal]"
    " [--replay FILE]   (defaults: 3000 cycles, none, standard)"
)


class Args(NamedTuple):
    """What the command line asks for."""

    cycles: int
    backend: str
    profile: str
    replay: Path | None


def say(msg: str) -> None:
    """Tell the person running it (the JSON goes to standard output)."""
    print(msg, file=sys.stderr, flush=True)


def parse_args(argv: list[str]) -> Args:
    """Read the command line.

    Returns:
        The cycles, the backend, the profile and the replay file, if any.

    Raises:
        SystemExit: the command line is not that (exit code 2, with the usage).
    """
    replay = None
    try:
        if "--replay" in argv:
            i = argv.index("--replay")
            replay, argv = Path(argv[i + 1]), argv[:i] + argv[i + 2 :]
        cycles = int(argv[0]) if argv else 3000
    except (IndexError, ValueError):
        cycles = 0
    backend = argv[1] if len(argv) > 1 else "none"
    profile = argv[2] if len(argv) == ARGUMENTS else "standard"
    if (
        cycles < 1
        or len(argv) > ARGUMENTS
        or backend not in S.LLMIntermediary.BACKENDS
        or profile not in PROFILES
    ):
        say(USAGE)
        raise SystemExit(2)
    return Args(cycles, backend, profile, replay)


def recorded_life(path: Path) -> "tuple[list[list[Percept]], Record]":
    """Read a recorded life: from a live_c2.py report, or from a run folder's percepts.jsonl.

    Returns:
        The percepts of each cycle, and what is known of the life that recorded
        them (the report itself; for a run folder, its cycles and ledger head,
        from the state.json beside it).
    """
    if path.suffix == ".jsonl":
        state = path.with_name("state.json")
        saved: Record = json.loads(state.read_text(encoding="utf-8")) if state.exists() else {}
        known = {"cycles": saved.get("cycle"), "ledger_head": saved.get("ledger", {}).get("head")}
        return PerceptRecord.read(S, path), known
    source = json.loads(path.read_text(encoding="utf-8"))
    return [percepts_from_line(S, line) for line in source["percept_sequence"]], source


def stop(out: "Record", code: int, why: str) -> NoReturn:
    """Write the JSON as it stands, say why on the terminal, and exit with `code`."""
    print(json.dumps(out, indent=1))
    say(why)
    sys.exit(code)


def check_model(args: Args, narrate: bool, out: "Record") -> None:
    """With a model, prove it answers before the run starts; stop (exit 3) if it does not."""
    with quiet():
        probe_llm = S.LLMIntermediary(backend=args.backend)
    probe = ModelHealth.probe(
        probe_llm,
        cycles=args.cycles,
        calls_per_cycle=S.MAX_LLM_CALLS_PER_CYCLE - narrate,
        thread_calls_per_cycle=1 / S.BREATH_PERIOD + narrate,  # the approach's question: once per breath
    )
    out["model_probe"] = probe
    if not probe["ok"]:
        out["aborted"] = f"model probe: {probe['reason']}"
        stop(
            out, 3, f"\n  STOP: the model does not answer properly — {probe['reason']}.\n  Nothing was run.\n"
        )
    say(
        f"  model ok · {probe['model']['name']} · {probe['call_s']} s per name, "
        f"{probe.get('call_full_context_s', probe['call_s'])} s per question with a run's thread · "
        f"model time at most ~{probe['estimated_model_hours_max']} h for {args.cycles} cycles"
    )


def live(
    ss: "Session",
    args: Args,
    recorded: "list[list[Percept]] | None",
    health: ModelHealth,
    translations: Translations,
    life: LifeCriteria,
) -> "Record":
    """Live the cycles, read-only measures beside them.

    Returns:
        The topology trace, the percepts per 1000 cycles, the questions per 1000
        cycles, the whole percept sequence, the crystals' labels, and why the
        life stopped early, if it did (None otherwise).
    """
    narrate = include_hour = args.profile != "minimal"
    genealogy, zero_points = field_topology.Genealogy(), set(S.ZERO_POINTS)
    topo_trace: list[Record] = []
    per_1000: list[Counter[str]] = []
    questions: list[int] = []
    sequence: list[str] = []
    crystal_labels: list[list[Any]] = []  # [cycle, key, label] of each crystal a model named
    aborted = None
    for c in range(args.cycles):
        t_cycle, t_model = time.perf_counter(), health.model_seconds
        translations.cycle = c
        apparents_before = ss.field.apparents_total
        r = S.run_cycle(
            ss, c, percepts=recorded[c] if recorded else None, narrate=narrate, include_hour=include_hour
        )
        life.after_cycle(ss, c, (time.perf_counter() - t_cycle) - (health.model_seconds - t_model))
        f = ss.field
        if c % WINDOW == 0:
            per_1000.append(Counter())
            questions.append(0)
        for e in r["percepts"]:
            per_1000[-1][e["tgt"]] += 1
        sequence.append(percepts_line(r["percepts"]))
        questions[-1] += bool(r["question"])
        crystal_labels.extend(
            [c, n, f.constructs[n].label]
            for n in f.apparents_since(apparents_before)
            if n in f.constructs and f.constructs[n].label
        )
        # Read-only: genealogy every cycle, topology once per half-breath
        genealogy.update(ss.concordancy, c, f)
        if c % (S.BREATH_PERIOD // 2) == 0:
            topo_trace.append(
                field_topology.field_topology(f, cycle=c, zero_points=zero_points, genealogy=genealogy)
            )
        if health.tripped:
            aborted = f"cycle {c}: {health.reason}"
            break
    return {
        "topology_trace": topo_trace,
        "percepts_per_1000": per_1000,
        "questions": questions,
        "sequence": sequence,
        "crystal_labels": crystal_labels,
        "aborted": aborted,
    }


def start(args: Args) -> "tuple[Args, list[list[Percept]] | None, Record, Record]":
    """Read the replay, if any, and open the JSON; stop (exit 2) if the life cannot start.

    Returns:
        The arguments (the cycles cut to what the replay recorded), the recorded
        percepts (None without --replay), what is known of the recorded life,
        and the JSON as it opens.
    """
    framework = framework_file(S)
    recorded: list[list[Percept]] | None = None
    source: Record = {}
    if args.replay:
        if not args.replay.is_file():
            stop({}, 2, f"\n  STOP: {args.replay} is not a file.\n  Nothing was run.\n")
        recorded, source = recorded_life(args.replay)
        if not recorded:
            stop({}, 2, f"\n  STOP: {args.replay.name} holds no recorded cycle.\n  Nothing was run.\n")
        args = args._replace(cycles=min(args.cycles, len(recorded)))
    out: Record = {
        "cycles": args.cycles,
        "backend": args.backend,
        "profile": args.profile,
        "percepts": f"replay of {args.replay.name}" if args.replay else "live (psutil)",
        "framework": framework.file,
        "framework_sha256_16": hashlib.sha256(
            framework.path.read_text(encoding="utf-8").encode()
        ).hexdigest()[:16],
        "machine": machine_record(),
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    if args.replay:
        out["replayed_from"] = {
            "file": args.replay.name,
            "framework_sha256_16": source.get("framework_sha256_16"),
            "backend": source.get("backend"),
            "machine": source.get("machine"),
            "ledger_head": source.get("ledger_head"),
        }
    elif not S.real_percepts_available():
        out["aborted"] = "no psutil: the machine cannot be perceived"
        stop(out, 2, f"\n  STOP: {S.NO_PERCEPTION}.\n  Nothing was run.\n")
    return args, recorded, source, out


def main(argv: list[str]) -> None:
    """Run the life the command line asks for and write its JSON to standard output."""
    S.set_ledger(S.ProofLedger(None))
    args, recorded, source, out = start(parse_args(argv))
    health = ModelHealth()
    if args.backend != "none":
        check_model(args, args.profile != "minimal", out)

    life, translations = LifeCriteria(S), Translations()  # every label a model gave
    t0 = time.time()
    with quiet():
        ss = S.new_session(S.LLMIntermediary(backend=args.backend))
        if ss.llm.available:
            health.attach(ss.llm)
            translations.attach(ss.llm)
        lived = live(ss, args, recorded, health, translations, life)

    criteria, cs = life.result(), life.cs
    aborted = lived["aborted"]
    out.update(
        {
            "seconds": round(time.time() - t0),
            "aborted": aborted,
            "criteria_pass": LifeCriteria.verdict(criteria),
            "criteria": criteria,
            "durable_per_1000": criteria["durable_per_1000"],
            "flicker_share": criteria["flicker_share"],
            "constructs_first_last_1000": [
                round(sum(cs[:WINDOW]) / max(1, len(cs[:WINDOW])), 1),
                round(sum(cs[-WINDOW:]) / max(1, len(cs[-WINDOW:])), 1),
            ],
            "tolerance": round(ss.field.tolerance, 2),
            "ledger_head": S.get_ledger().head,
            "model": ss.llm.model,
            "model_active": ss.llm.available,
            "llm_calls": ss.llm.call_count,
            "model_health": health.report() if args.backend != "none" else None,
            "sombunal_questions_per_1000": lived["questions"],
            "labels": translations.entries,
            "crystal_labels": lived["crystal_labels"],
            "percepts_per_1000": [dict(sorted(p.items())) for p in lived["percepts_per_1000"]],
            "topology_trace": lived["topology_trace"],
            "percept_sequence": lived["sequence"],
        }
    )
    replayed_head = out.get("replayed_from", {}).get("ledger_head")
    if replayed_head and not aborted and source.get("cycles") == args.cycles:
        out["same_ledger_as_replayed"] = out["ledger_head"] == replayed_head
    print(json.dumps(out, indent=1))
    if "same_ledger_as_replayed" in out:
        say(f"\n  same ledger as the replayed run: {'YES' if out['same_ledger_as_replayed'] else 'NO'}\n")
    if aborted:
        say(
            f"\n  STOPPED — model health: {aborted}\n"
            "  The JSON is partial. Check Ollama and the model, then run again.\n"
        )
        sys.exit(3)


if __name__ == "__main__":
    main(sys.argv[1:])
