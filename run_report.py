# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""SIRISYS — instrumented runs and their report.

USAGE
  python3 run_report.py --cycles 20 --seeds 1 --backend ollama --profile minimal     # smoke test
  python3 run_report.py --backend ollama --profile minimal --cycles 1000 --seeds 3   # the experiment
  python3 run_report.py --backend ollama --profile minimal --cycles 1000 --determinism
  python3 run_report.py --backend none --profile minimal --cycles 1000 --seeds 3     # the control alone
  python3 run_report.py --backend none --profile minimal --cycles 10000 --seeds 3    # the long control
  python3 run_report.py --backend ollama --profile minimal --cycles 1000 --first-seed 3 --seeds 5
                                                    # a confirmation batch on five new streams

  Keep the same backend, model, profile and machine for every run you intend to compare,
  and send the file the run writes: sirisys_report.json (or, with --determinism,
  sirisys_determinism.json).

WHAT THE REPORT COMPARES
  Four arms on the same percept streams. A model could reach the field through
  two channels: the names it gives constructs and the questions it puts to the
  Sombunal. Since v13.5 neither reaches the dynamics: names are labels (the keys
  are the field's own) and the approach to the Sombunal is a law of the field,
  which a model only words. The four arms must then seal the same ledger, and
  the report says whether they did ("same ledger in every arm"). Up to v13.4
  names were keys and questions entered as constructs, and the arms separated
  the two channels.
    llm            the model, through both channels;
    llm_questions  the model asking only the Sombunal questions; the names are
                   the control's own (up to v13.4 this arm separated the two
                   channels);
    llm_null       the semantic null: on each stream, the model's answers as the
                   llm arm received them, in the same order and of the same
                   lengths, but meaningless (text derived from a hash). It reaches
                   the field through both channels at the same cadence, without
                   meaning, so it tells an effect of meaning from an effect of
                   merely naming differently;
    degraded       the control, without a model.
  Each run is judged by the self-adjustment criteria (sirisys_measures.
  LifeCriteria, the code measure_phase3.py uses): durable crystals in every
  1000-cycle window, flicker <= 5 %, no growth trend, flat cost of the cycle
  itself (model time excluded), bounded top-3 energy. Each run also records the
  tolerance the field sets for itself, a trace of every cycle, the topology
  every 12 cycles (twice per base breath) and the ledger head after every cycle.

MODEL HEALTH
  A model that fails or answers empty would leave the field's output without
  labels, without notice. With a model, three real calls are made before anything
  runs (a construct name and a conflict name, whose answers the report prints,
  and a question timed with a run's thread, for the estimate of the model's time);
  during the run, it stops when 3 calls in a row fail or more than 10 % of the
  last 50 fail or come back empty. The report is still written, marked
  "aborted", with the reason.

DETERMINISM
  The framework has no PRNG: every choice derives from the ledger head, so a run
  without a model is bit-reproducible on its synthetic stream. A model runtime
  may have randomness of its own even though every request carries a seed
  derived from the history. --determinism runs the model arm on stream 0 twice
  and says whether both runs sealed the same ledger and, if not, the cycle at
  which they parted.

EXIT CODES
  0  the report is written
  1  the framework lacks a mechanism this report measures
  2  the arguments are not understood, or live percepts were asked for and this
     machine cannot be perceived (no psutil)
  3  a model was asked for and is missing or does not answer, or it stopped
     answering during the run (the report is then marked "aborted")
"""

import argparse
import hashlib
import inspect
import json
import platform
import re
import statistics
import sys
import time
import traceback
from collections import Counter, defaultdict, deque
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import TYPE_CHECKING, Any, NoReturn

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))  # the loader, the measures and the framework live beside this file
try:
    import field_topology  # read-only topology and depth
    from sirisys_loader import framework_file, load_framework, quiet
    from sirisys_measures import (
        LifeCriteria,
        ModelHealth,
        Translations,
        describe_machine,
        machine_record,
        prompt_kind,
    )
except ImportError as ex:
    sys.exit(
        f"ERROR: {ex}. Keep run_report.py, sirisys_loader.py, sirisys_measures.py, "
        "field_topology.py and the framework file in one folder."
    )

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    import Sirisys_Framework_v13_17 as S
    from Sirisys_Framework_v13_17 import ConcordancyField, Record, Session
else:
    try:
        S = load_framework(HERE)  # the newest Sirisys_Framework_vX_Y.py in this folder
    except FileNotFoundError as ex:
        sys.exit(f"ERROR: {ex}")

FRAMEWORK = framework_file(S)
REPORT = HERE / "sirisys_report.json"
DETERMINISM_REPORT = HERE / "sirisys_determinism.json"

Log = Callable[..., None]  # a Console: called with a line, or with nothing for an empty one

PROFILES = {
    "standard": {"narrate": True, "include_hour": True},
    "minimal": {"narrate": False, "include_hour": False},
}
# name: (title, model active, channels through which the model reaches the field)
ARMS = {
    "llm": ("LLM active", True, "all"),
    "llm_questions": ("LLM, Sombunal questions only", True, "questions"),
    "llm_null": ("semantic null: the model's answer shape without meaning", True, "null"),
    "degraded": ("degraded control", False, "all"),
}
ACCEPTANCE = (
    "Phase 3, per run: durable crystals (life >= one breath) in every 1000-cycle "
    "window, flicker <= 5 %, constructs trend <= 1.2, cost of the cycle itself flat "
    "(late <= 1.5 x early + 0.5 ms), top-3 energy trend <= 1.2"
)
ZERO_POINTS = frozenset(S.ZERO_POINTS)  # left out of the topology: never operands (TMC p.22)
PROGRESS_EVERY = 25  # cycles between progress lines (fewer in a short run)
SAMPLE_NAMES, SAMPLE_CRYSTALS, SAMPLE_TAIL = 60, 40, 40  # how much of each list a run keeps
BOTH_FLOOR_MIN = 0.32  # BOTH edges are born at a weight of about 0.317: a lower floor prunes none of them
HEX_DIGITS = 64  # the length of a sha256 hex digest


def _prune_default(name: str) -> Any:  # noqa: ANN401 — whatever the framework's default is
    """Return the default of ConcordancyField.prune's parameter `name`; None if it has none."""
    p = inspect.signature(S.ConcordancyField.prune).parameters.get(name)
    return None if p is None else p.default


# Read from the framework, so the report records what ran rather than what this file assumes
BOTH_FLOOR, MIN_REFERENCES = _prune_default("both_floor"), _prune_default("min_references")
EXCHANGE_QUANTUM = getattr(S.TetralemmaEngine, "EXCHANGE_QUANTUM", None)


# =============================================================================
# INTEGRITY: the framework's own laws, before anything is measured
# =============================================================================


def integrity_checks() -> tuple[dict[str, bool], str]:
    """Check, in the loaded framework, the mechanisms this report measures.

    Mechanisms, not a version number: the checks keep passing on later versions
    as long as nothing measured here is removed. A failure means the framework
    changed in substance, and this file must be reviewed before its numbers are
    trusted.

    Returns:
        The checks, each True or False, and the framework file's sha256[:16].
    """
    src = FRAMEWORK.path.read_text(encoding="utf-8")
    scan = inspect.getsource(S.TetralemmaEngine.scan)
    unreal = re.search(r"unreal_cs\s*=\s*\[(.*?)\]", src, re.DOTALL)
    checks = {
        "conflict identity from the proof record": hasattr(S, "is_conflict_construct"),
        # with either quote: the formatter writes them double
        "no name-based conflict test": len(re.findall(r"""startswith\(\s*["']\[CONFLICT""", src)) <= 1,
        "prune floors (both_floor, min_references)": None not in (BOTH_FLOOR, MIN_REFERENCES),
        "eventuality by banked exchange": "recursion_exchanged" in src,
        "banked exchange persisted": '"recursion_exchanged":' in src,
        "exchange quantum": EXCHANGE_QUANTUM is not None,
        "no age bound on eventuality": "EVENTUALITY_BOUND" not in src,
        "no silent name replacement": "terminated_names" in src,
        "effective BOTH floor (>= 0.32)": (BOTH_FLOOR or 0) >= BOTH_FLOOR_MIN,
        "lifetime witness counts": "proofs_total" in src and "erode_total" in src,
        "proof ledger": hasattr(S, "ProofLedger") and hasattr(S, "verify_ledger"),
        "canonical cycle in the framework": hasattr(S, "run_cycle") and hasattr(S, "new_session"),
        "endogenous orientation (no PRNG)": hasattr(S, "orient") and "import random" not in src,
        "self-adjusting tolerance": "def _adjust_tolerance" in src,
        "names are labels (keys from the field)": "z.label" in src and "cf.label" in src,
        # the I approaches the Sombunal once per breath, on the cycle it begins (TMC pp.14, 45)
        "Sombunal approach once per breath": re.search(
            r"if begins:\s*approach, question = _approach_sombunal", src
        )
        is not None
        and "begins = field.breath_begins" in src,
        "admission over one breath": "edge_holds(e, into_crystal=True, ahead=1)" in src,
        "Halo toward the Apparent": "def _press_toward_center" in src,
        "each channel's own escapement": "ex.state, ex.both_age, armed = TetraState.BOTH, 0, True" in src,
        "only the existent crystallizes": "EXISTENT_STATES" in src and "name not in existent" in src,
        "[::] from the key": "join_states(x, y)" in src,
        "the unreal meets the unreal": "(unreal_cs, unreal_cs)" in src,
        # a closed BOTH channel stays existent (TMC p.25)
        "a closed channel stays TRUE": re.search(r"e\.state\s*=\s*TetraState\.TRUE", scan) is not None,
        # a conflict whose dominant state is NEITHER is unreal too (TMC pp.22, 44)
        "a conflict in NEITHER is unreal too": unreal is not None and "conflict" not in unreal.group(1),
        "a conflict does not mature": not hasattr(S.ConcordancyOperator, "intensify_conflicts"),
        # CONFLICT × CONFLICT reverts like any NEITHER × NEITHER, and no pool takes conflicts (TMC pp.44, 102)
        "two conflicts give an ordinary conflict": re.search(
            r"weight=cf_weight,\s*state=TetraState\.NEITHER,\s*src_layer=Layer\.UMBRA_0,\s*tgt_layer=Layer\.UMBRA_0,",
            src,
        )
        is not None
        and not hasattr(S.ConcordancyOperator, "CF_MIN_ENERGY"),
        # the product of [I::Am] :: [I::AmNot] is the [00] (TMC p.16)
        "the self's loop at the [00]": re.search(
            r'if \{x_name, y_name\} == \{"I::Am", "I::AmNot"\}:\s*result_state = TetraState\.NEITHER', src
        )
        is not None,
        # the UCO spares a new crystal's support for one field breath, across a resume (TMC pp.14, 22, 45)
        "a crystal's first breath": (
            "c.first_breath_from = (self.breaths, self.breath_phase)" in src
            and "turned_since(c.first_breath_from)" in src
            and "e.tgt in young" in src
            and '"first_breath_from":' in src
        ),
        # total_closures counts every channel closed at the quantum, re-armed ones included
        "every closure counted": "return matured" in scan,
        # the inward half of the breath goes at the pace of the closures, across a resume (TMC pp.44-45)
        "the breath at the field's pace": (
            "field.breathe(closures)" in src and "k / m" in src and '"closure_mean":' in src
        ),
        # an existing edge is suspended only by the erosion of contradiction, not by the scan (v13.17)
        "the scan suspends nothing": "TetraState.NEITHER" not in scan,
        # the approach's edge is one [Ꮙ], in NEITHER: a Tensin whose Tensout never comes (TMC pp.25-26)
        "the approach carries one Quo": re.search(
            r'"APPROACHES",\s*approach,\s*weight=TetralemmaEngine\.QUO,[^\n]*\n\s*state=TetraState\.NEITHER,',
            src,
        )
        is not None,
    }
    return checks, hashlib.sha256(src.encode()).hexdigest()[:16]


# =============================================================================
# THE ARMS: what the model is given to touch, in each
# =============================================================================


class ArmIntermediary(S.LLMIntermediary):
    """The intermediary as one arm of the experiment sees it.

    `active=False` keeps the model out (the control). `channels` selects how an
    active model reaches the field:
      "all"        it names constructs and asks the Sombunal questions;
      "questions"  it only asks the questions: the constructs keep the field's
                   keys and no label, and the framework still spends its model
                   budget as in "all", so the questions arrive at the same cadence;
      "none"       nothing reaches the model, though the model path is taken: the
                   control reached the long way (tests/test_tools.py checks it is the
                   control bit for bit).
    `health` watches every call the model answers or fails.
    """

    def __init__(
        self, active: bool, channels: str = "all", model: str | None = None, backend: str | None = None
    ) -> None:
        """Connect as the framework's intermediary does, unless the arm keeps the model out."""
        self.active, self.channels = active, channels
        self.shape: list[tuple[str, int]] = []  # (kind, length) of every answer, in order
        self.health = ModelHealth()
        super().__init__(model=model, backend=backend)
        if self.available:
            self.health.attach(self)

    def _init(self) -> None:
        """Connect, if the arm is active; otherwise stay unavailable."""
        if self.active:
            super()._init()

    # Outside "all" and "null" the model is not asked for names: the construct
    # keeps the field's own key and no label (the "none" check in tests/test_tools.py
    # verifies the result is the control bit for bit).
    def propose_emergent(self, x: str, y: str, x_state: str, y_state: str) -> str:
        """Name an emergent construct, if the arm lets the model name; otherwise no label."""
        if self.channels in {"all", "null"}:
            return super().propose_emergent(x, y, x_state, y_state)
        return ""

    def interpret_conflict(self, x: str, y: str) -> str:
        """Name a conflict, if the arm lets the model name; otherwise no label."""
        if self.channels in {"all", "null"}:
            return super().interpret_conflict(x, y)
        return ""

    def question_sombunal(self, instability: float) -> str:
        """Word the approach to the Sombunal, unless nothing reaches the model."""
        return "" if self.channels == "none" else super().question_sombunal(instability)

    def _call(self, prompt: str, temperature: float = 0.85, remember: bool = True) -> str:
        """Return every answer the field receives, recording its shape: (kind, length), 0 when empty."""
        text = super()._call(prompt, temperature, remember)
        self.shape.append((prompt_kind(prompt), len(text.strip())))
        return text


class NullIntermediary(ArmIntermediary):
    """The semantic null.

    It answers every request the field makes with meaningless text of the
    length the model's answer of the same kind had, in the same order, on the
    same stream (the llm arm's recorded shape); an empty answer stays empty.
    Nothing leaves the machine and no PRNG is used: the text is derived from a
    hash of the stream, the kind and the answer's index.
    """

    def __init__(self, shape: Iterable[tuple[str, int]], seed: int) -> None:
        """Answer, on stream `seed`, with the lengths `shape` recorded."""
        self.by_kind: defaultdict[str, list[int]] = defaultdict(list)
        for kind, length in shape:
            self.by_kind[kind].append(length)
        self.used: defaultdict[str, int] = defaultdict(int)
        self.seed = seed
        super().__init__(True, "null")

    def _init(self) -> None:
        """Be available at once: nothing to connect to."""
        self.backend, self.model, self._available = "null", "semantic-null", True

    @property
    def is_local(self) -> bool:
        """Return True: nothing leaves the machine."""
        return True

    def _complete(self, temperature: float) -> str:  # noqa: ARG002 — the signature it overrides
        """Return meaningless text the length of the model's answer of the same kind, in turn."""
        kind = prompt_kind(self.request[-1]["content"])
        lengths = self.by_kind.get(kind) or [0]
        i = self.used[kind]
        self.used[kind] += 1
        return meaningless(lengths[i % len(lengths)], f"null::{self.seed}::{kind}::{i}")


def meaningless(length: int, key: str) -> str:
    """Return letters and spaces derived from a hash of `key`: the length of an answer without its meaning."""
    blocks = -(-length // HEX_DIGITS)
    digits = "".join(hashlib.sha256(f"{key}::{b}".encode()).hexdigest() for b in range(blocks))
    letters = "".join(chr(ord("a") + int(c, 16)) for c in digits)
    text = " ".join(letters[i : i + 6] for i in range(0, len(letters), 6))[:length]
    return text[:-1] + letters[0] if text.endswith(" ") else text


# =============================================================================
# A LIFE, MEASURED
# =============================================================================


def cycle_metrics(ss: "Session") -> "Record":
    """Read the state of the field after a cycle (read-only).

    Returns:
        Its size, its BOTH channels, its crystals, conclusions and conflicts,
        the exchange banked, the constructs ready to crystallize, its layers and
        modes, and the mean proofs per construct.
    """
    field, clock = ss.field, ss.clock
    constructs, edges = field.constructs.values(), field.edges
    both = [e for e in edges if e.state == S.TetraState.BOTH]
    conflicts = [c for c in constructs if S.is_conflict_construct(c)]
    tension: defaultdict[str, float] = defaultdict(float)
    for e in edges:
        tension[e.tgt] += e.weight * clock.tension(e.born_at)
    # what each UNIT_1 construct old enough to crystallize holds (as cussive collapse counts it)
    eligible = [
        tension[n] + c.recursion_exchanged
        for n, c in field.constructs.items()
        if c.layer == S.Layer.UNIT_1
        and n not in S.ANCHORS
        and clock.age_since(c.born_at) >= ss.cussive.min_construct_age
    ]
    banked = [c.recursion_exchanged for c in constructs]
    return {
        "constructs": len(field.constructs),
        "edges": len(edges),
        "both_frac": round(len(both) / max(len(edges), 1), 4),
        "both_age_mean": round(statistics.mean(e.both_age for e in both), 2) if both else 0.0,
        "both_age_max": max((e.both_age for e in both), default=0),
        "edge_states": dict(Counter(e.state.name for e in edges)),
        "apparents": field.apparents_total,
        "terminations": field.terminations_total,
        "reincarnations": field.reincarnations,
        "conflicts": len(conflicts),
        "conflict_energy_max": round(max((c.umbragiac_score for c in conflicts), default=0.0), 3),
        "banked_total": round(sum(banked), 3),
        "banked_constructs": sum(1 for b in banked if b > 0),
        "eligible_unit1": len(eligible),
        "best_total": round(max(eligible), 3) if eligible else 0.0,
        "layers": dict(Counter(c.layer.name for c in constructs)),
        "modes": dict(Counter(str(field.compute_existence_mode(c)) for c in constructs)),
        "proof_depth_mean": (
            round(statistics.mean(c.proofs_total for c in constructs), 2) if constructs else 0.0
        ),
    }


def progress_every(cycles: int) -> int:
    """Return the cycles between progress lines: PROGRESS_EVERY, or four lines in a shorter run."""
    return max(1, min(PROGRESS_EVERY, cycles // 4))


class _Observed:
    """What a run keeps of its life beyond the criteria: who was born and died, crystals and labels."""

    def __init__(self, field: "ConcordancyField") -> None:
        """Start from the field as the session opens it: what is there was born at cycle 0."""
        self.lifespans: list[int] = []
        self.perceived: Counter[str] = Counter()
        self.born_at = dict.fromkeys(field.constructs, 0)
        self.born_names: deque[str] = deque(maxlen=SAMPLE_NAMES)
        self.crystals: deque[str] = deque(maxlen=SAMPLE_CRYSTALS)
        self.crystal_labels: list[list[Any]] = []  # the crystals' [cycle, key, label]
        self.closures = 0

    def after_cycle(
        self,
        field: "ConcordancyField",
        cycle: int,
        r: "Record",
        alive_before: set[str],
        apparents_before: int,
    ) -> tuple[set[str], set[str]]:
        """Take in what cycle `cycle` (its result `r`) did.

        Returns:
            The constructs that died in it, and those born.
        """
        self.perceived.update(e["tgt"] for e in r["percepts"])
        alive = set(field.constructs)
        died, new = alive_before - alive, alive - alive_before
        self.lifespans += [cycle - self.born_at.pop(n) for n in died if n in self.born_at]
        self.born_at.update(dict.fromkeys(new, cycle))
        self.born_names.extend(sorted(new))
        formed = field.apparents_since(apparents_before)
        self.crystals.extend(formed)
        self.crystal_labels.extend(
            [cycle, n, field.constructs[n].label]
            for n in formed
            if n in field.constructs and field.constructs[n].label
        )
        self.closures += r["closures"]
        return died, new


def run_arm(
    seed: int,
    cycles: int,
    llm_active: bool,
    log: Log,
    model: str | None = None,
    backend: str | None = None,
    profile: str = "standard",
    percepts: str = "synthetic",
    channels: str = "all",
    shape: list[tuple[str, int]] | None = None,
) -> "Record":
    """Live one life of `cycles` cycles and record it.

    `seed` selects the synthetic percept stream (the framework has no PRNG);
    with percepts="live" the run reads this machine instead. Everything measured
    here only reads the field: the ledger head is the same with and without it
    (tests/test_observer.py).

    Returns:
        The life's record: its ledger, criteria, trace, topology, the model's
        health and words, what it perceived, lifespans and sizes.
    """
    S.set_ledger(S.ProofLedger(None))  # each run: its own in-memory ledger
    with quiet():
        llm = (
            NullIntermediary(shape or [], seed)
            if channels == "null"
            else ArmIntermediary(llm_active, channels, model=model, backend=backend)
        )
        ss = S.new_session(llm=llm)
    field, prof = ss.field, PROFILES[profile]
    life, genealogy = LifeCriteria(S), field_topology.Genealogy()
    trace: list[Record] = []
    topology: list[Record] = []
    heads: list[str] = []
    errors: list[Record] = []
    seen = _Observed(field)
    translations = Translations()  # every label a model gave
    if llm.available:
        translations.attach(llm)
    aborted, t0 = None, time.perf_counter()

    for cycle in range(cycles):
        apparents_before, alive_before = field.apparents_total, set(field.constructs)
        translations.cycle = cycle
        try:
            with quiet():
                stream = (
                    S.synthetic_percepts(cycle, seed, prof["include_hour"])
                    if percepts == "synthetic"
                    else None
                )
                t, model_t = time.perf_counter(), llm.health.model_seconds
                r = S.run_cycle(ss, cycle, percepts=stream, **prof)
                field_seconds = time.perf_counter() - t - (llm.health.model_seconds - model_t)
        except Exception:  # noqa: BLE001 — the report keeps the traceback and the life so far
            errors.append({"cycle": cycle, "traceback": traceback.format_exc()[-900:]})
            break
        died, new = seen.after_cycle(field, cycle, r, alive_before, apparents_before)

        m = cycle_metrics(ss)
        m.update(
            {
                "cycle": cycle,
                "born": len(new),
                "died": len(died),
                "closures": r["closures"],
                "llm_calls_this_cycle": r["llm_used"],
                "narrated": bool(r["narration"]),
                "sombunal_question": bool(r["question"]),
                "sombunal_approach": bool(r.get("approach")),
                "new_apparents": field.apparents_total - apparents_before,
            }
        )
        trace.append(m)
        heads.append(S.get_ledger().head[:16])  # where two runs part, if they do
        life.after_cycle(ss, cycle, field_seconds)
        genealogy.update(ss.concordancy, cycle, field)
        if cycle % (S.BREATH_PERIOD // 2) == 0:  # every half base breath (the field's own breath varies)
            topology.append(
                field_topology.field_topology(
                    field, cycle=cycle, zero_points=ZERO_POINTS, genealogy=genealogy
                )
            )

        if cycle % progress_every(cycles) == 0:
            log(
                f"    cycle {cycle:4}  constructs {m['constructs']:4}  "
                f"apparents {m['apparents']:4}  conflicts {m['conflicts']:3}  "
                f"BOTH {m['both_frac']:.3f}  calls {llm.health.calls}"
            )
        if llm.health.tripped and channels != "null":  # the null's empty answers are the model's own
            aborted = f"cycle {cycle}: {llm.health.reason}"
            log(f"    MODEL HEALTH — {aborted}")
            break

    criteria = life.result()
    return {
        "seed": seed,
        "channels": channels if llm_active else None,
        "ledger_head": S.get_ledger().head,
        "ledger_head_by_cycle": heads,
        "aborted": aborted,
        "criteria": criteria,
        "criteria_pass": LifeCriteria.verdict(criteria),
        "trace": trace,
        "topology_trace": topology,
        "errors": errors,
        "seconds": round(time.perf_counter() - t0, 1),
        "llm": {"available": llm.available, "model": llm.model, "health": llm.health.report()},
        "answer_shape": llm.shape,
        "percept_catalog": {
            "distinct_targets": len(seen.perceived),
            "counts": dict(seen.perceived.most_common(SAMPLE_TAIL)),
        },
        "lifespans": {
            "n": len(seen.lifespans),
            "median": statistics.median(seen.lifespans) if seen.lifespans else None,
            "mean": round(statistics.mean(seen.lifespans), 2) if seen.lifespans else None,
            "max": max(seen.lifespans, default=None),
        },
        "total_closures": seen.closures,
        "sample_born_names": list(seen.born_names),
        "labels": translations.entries,  # all of them, as [cycle, kind, of, label, answer]
        "crystal_labels": seen.crystal_labels,  # the labels of the constructs that crystallized
        "apparents_named": list(seen.crystals),
        "pool_telemetry_tail": list(ss.concordancy.pool_telemetry)[-SAMPLE_TAIL:],
        "final_sizes": {
            "constructs": len(field.constructs),
            "edges": len(field.edges),
            "apparent_log": field.apparents_total,
            "terminations_total": field.terminations_total,
            "ledger_proofs": S.get_ledger().count,
        },
    }


# =============================================================================
# WHAT THE LIVES SAY TOGETHER
# =============================================================================


def summarize(runs: "list[Record]") -> "Record":
    """Summarize one arm.

    Returns:
        The mean final state, and per run the criteria and the model's health;
        {"error": ...} if no run completed a cycle.
    """
    traces = [r["trace"] for r in runs if r["trace"]]
    if not traces:
        return {"error": "no cycles completed"}
    n = min(map(len, traces))

    def final(key: str, digits: int) -> float:
        mean: float = statistics.mean(t[n - 1][key] for t in traces)  # an int stays one, as reported so far
        return round(mean, digits)

    def per_run(key: str) -> list[Any]:
        return [r["criteria"][key] for r in runs]

    def model(key: str) -> int:
        return sum(r["llm"]["health"][key] for r in runs)

    medians = [r["lifespans"]["median"] for r in runs if r["lifespans"]["median"] is not None]
    return {
        "cycles_completed": n,
        "final_constructs": final("constructs", 1),
        "final_edges": final("edges", 1),
        "final_both_frac": final("both_frac", 4),
        "final_apparents": final("apparents", 1),
        "final_conflicts": final("conflicts", 1),
        "final_terminations": final("terminations", 1),
        "final_reincarnations": final("reincarnations", 1),
        "total_closures": round(statistics.mean(r["total_closures"] for r in runs), 1),
        "distinct_percepts": round(
            statistics.mean(r["percept_catalog"]["distinct_targets"] for r in runs), 1
        ),
        "median_lifespan": round(statistics.mean(medians or [0]), 2),
        "errors": sum(len(r["errors"]) for r in runs),
        "criteria_pass": [r["criteria_pass"] for r in runs],
        "durable_per_1000": per_run("durable_per_1000"),
        "flicker_share": per_run("flicker_share"),
        "constructs_trend": per_run("constructs_trend"),
        "top3_energy_trend": per_run("top3_energy_trend"),
        "tolerance_first_last": per_run("tolerance_first_last"),
        "model_calls": model("calls"),
        "model_failures": model("failures"),
        "model_empty": model("empty"),
        "aborted": [r["aborted"] for r in runs if r["aborted"]],
    }


def compare_runs(a: "Record", b: "Record") -> "Record":
    """Compare two runs of the same stream with the model: did they seal the same ledger?

    Returns:
        Whether they did, both heads, the first cycle whose ledger head differs
        (None if none does), and an example of answers that differ when one is
        among the recorded samples (the first of each kind).
    """
    ha, hb = a["ledger_head_by_cycle"], b["ledger_head_by_cycle"]
    parted = next(
        (i for i, (x, y) in enumerate(zip(ha, hb, strict=False)) if x != y),
        None if len(ha) == len(hb) else min(len(ha), len(hb)),
    )
    example = None
    sa, sb = a["llm"]["health"]["samples"], b["llm"]["health"]["samples"]
    for kind in sorted(set(sa) | set(sb)):
        xs, ys = sa.get(kind, []), sb.get(kind, [])
        i = next((i for i, (x, y) in enumerate(zip(xs, ys, strict=False)) if x != y), None)
        if i is not None and (example is None or i < example["index"]):
            example = {"kind": kind, "index": i, "first": xs[i], "second": ys[i]}
    return {
        "same": a["ledger_head"] == b["ledger_head"],
        "ledger_heads": [a["ledger_head"], b["ledger_head"]],
        "diverged_at_cycle": parted,
        "example_different_answers": example,
    }


# =============================================================================
# THE COMMAND LINE AND THE CONSOLE
# =============================================================================


class Console:
    """Prints each line and keeps it: the report carries its own console."""

    def __init__(self) -> None:
        """Keep no line yet."""
        self.lines: list[str] = []

    def __call__(self, msg: str = "") -> None:
        """Print `msg` and keep it."""
        print(msg)
        self.lines.append(msg)


def _positive(value: str) -> int:
    """Read a command-line integer of at least 1.

    Returns:
        The integer.

    Raises:
        argparse.ArgumentTypeError: it is not one.
    """
    try:
        n = int(value)
    except ValueError:
        n = 0
    if n < 1:
        msg = f"an integer of at least 1, not {value!r}"
        raise argparse.ArgumentTypeError(msg)
    return n


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Read the command line (see the docstring at the top of this file).

    Returns:
        The arguments.
    """
    ap = argparse.ArgumentParser(
        description="SIRISYS instrumented runs (see the docstring at the top of this file)."
    )
    ap.add_argument(
        "--cycles",
        type=_positive,
        default=1000,
        help="cycles per run (the criteria need at least 1000; default 1000)",
    )
    ap.add_argument(
        "--seeds", type=_positive, default=3, help="how many synthetic percept streams (default 3)"
    )
    ap.add_argument(
        "--first-seed",
        type=int,
        default=0,
        help="the first stream (default 0): --first-seed 3 --seeds 5 runs streams 3 to 7, "
        "a confirmation batch on streams the experiment did not use",
    )
    ap.add_argument(
        "--backend",
        choices=S.LLMIntermediary.BACKENDS,
        default=None,
        help="model backend (default: SIRISYS_LLM_BACKEND, else anthropic)",
    )
    ap.add_argument(
        "--model",
        default=None,
        help="model name (default: SIRISYS_LLM_MODEL, else the backend's own; "
        "with Ollama, the first installed model)",
    )
    ap.add_argument(
        "--profile",
        choices=sorted(PROFILES),
        default="standard",
        help="'minimal': no narration and no time-of-day percept",
    )
    ap.add_argument(
        "--percepts",
        choices=["synthetic", "live"],
        default="synthetic",
        help="synthetic: one reproducible stream per seed; live: this machine",
    )
    ap.add_argument(
        "--skip-questions-arm",
        action="store_true",
        help="skip the arm in which the model only asks the Sombunal questions",
    )
    ap.add_argument(
        "--skip-null-arm",
        action="store_true",
        help="skip the semantic null (the model's answer shape without meaning)",
    )
    ap.add_argument("--skip-degraded", action="store_true", help="skip the control arm")
    ap.add_argument(
        "--determinism",
        action="store_true",
        help="run the model arm on stream 0 twice and report whether both runs "
        "sealed the same ledger (writes sirisys_determinism.json)",
    )
    args = ap.parse_args(argv)
    if args.determinism and args.percepts == "live":
        ap.error("--determinism needs the synthetic percepts: live percepts differ on every run")
    return args


def plan(args: argparse.Namespace, model_on: bool) -> tuple[list[str], list[int]]:
    """Choose the arms to run, in order, and the percept streams each one runs.

    Returns:
        (arms, streams).
    """
    if args.determinism:
        return ["llm"], [0, 0]
    arms = (
        (["llm"] if model_on else [])
        + (["llm_questions"] if model_on and not args.skip_questions_arm else [])
        + (["llm_null"] if model_on and not args.skip_null_arm else [])
        + ([] if args.skip_degraded else ["degraded"])
    )
    return arms, list(range(args.first_seed, args.first_seed + args.seeds))


def print_header(
    args: argparse.Namespace,
    checks: dict[str, bool],
    digest: str,
    intermediary: "S.LLMIntermediary",
    log: Log,
    machine: "Record",
) -> None:
    """Print the framework that runs and its checks; exit (code 1) when a check fails."""
    log("=" * 70)
    log("SIRISYS — instrumented report run")
    log("=" * 70)
    for label, ok in checks.items():
        log(f"  [{'ok ' if ok else 'FAIL'}] {label}")
    if not all(checks.values()):
        log("\n  The framework lacks a mechanism this report measures. Stopping.")
        sys.exit(1)
    log(f"  framework file     : {FRAMEWORK.file}  (v{FRAMEWORK.version})")
    log(f"  file sha256[:16]   : {digest}")
    log(f"  machine            : {describe_machine(machine)}")
    log(f"  model active       : {intermediary.available}")
    log(f"  model id           : {intermediary.backend} · {intermediary.model or '(none)'}")
    if args.determinism:
        log(f"  determinism check  : the model arm, stream 0, twice x {args.cycles} cycles")
    else:
        log(f"  cycles x seeds     : {args.cycles} x {args.seeds}")
    log(f"  both_floor {BOTH_FLOOR}  min_references {MIN_REFERENCES}  quantum {EXCHANGE_QUANTUM}")


# =============================================================================
# THE RUN
# =============================================================================


def check_model(
    args: argparse.Namespace, intermediary: "S.LLMIntermediary", streams: list[int], log: Log
) -> "Record | None":
    """With a model, prove it answers before anything runs; without one, say why.

    Exits (code 3) when a model was asked for, or is needed, and does not answer.

    Returns:
        The probe (ModelHealth.probe); None without a model.
    """
    if intermediary.available:
        # at most MAX calls per cycle in the full arm (names, without memory; with the
        # standard profile one of them narrates, with a thread), plus the question
        # that words the Sombunal approach once per breath (about a base breath),
        # with a thread; that question alone in the questions arm
        every = S.BREATH_PERIOD
        questions = 1 / every + (0 if args.determinism or args.skip_questions_arm else 1 / every)
        narrating = 1 if PROFILES[args.profile]["narrate"] else 0
        probe = ModelHealth.probe(
            intermediary,
            cycles=args.cycles * len(streams),
            calls_per_cycle=S.MAX_LLM_CALLS_PER_CYCLE - narrating,
            thread_calls_per_cycle=questions + narrating,
        )
        if not probe["ok"]:
            _stop_on_model(probe, log)
        log(
            f"  model probe        : ok · {probe['call_s']} s per name (without memory); "
            f"{probe.get('call_full_context_s', probe['call_s'])} s per question with a run's thread "
            f"(first call, with loading: {probe['load_s']} s)"
        )
        log(
            f"  model time, at most: ~{probe['estimated_model_hours_max']} h "
            f"for the model runs ({args.cycles} cycles x {len(streams)} streams)"
        )
        if probe.get("model"):
            log(f"  model identity     : {probe['model']}")
        log(f"  sample names       : {' | '.join(a[:40] for a in probe['answers'])}")
        return probe

    explicit = args.backend in {"ollama", "anthropic"}
    log()
    if explicit:
        log(f"  STOP: --backend {args.backend} was asked for, but the model is not available.")
    else:
        log("  WARNING: model NOT active — this run cannot compare model and control.")
    if intermediary.backend == "ollama":
        log(f"  Open the Ollama app (it must answer at {intermediary.host}), check the")
        log("  model is installed with: ollama list — then re-run.")
    elif intermediary.backend == "anthropic":
        log("  Install the package and set the key, then re-run:")
        log("      pip3 install anthropic")
        log('      export ANTHROPIC_API_KEY="sk-ant-..."')
    else:
        log("  Backend 'none' selected: the run uses no model.")
    if args.determinism:
        log("  --determinism checks a model: without one the field is deterministic by")
        log("  construction (tests/test_core.py and tests/test_ontology.py check it).")
    if explicit or args.determinism:
        log("  Nothing was run.")
        sys.exit(3)
    return None


def _stop_on_model(probe: "Record", log: Log) -> NoReturn:
    """Say why the model does not answer properly, and exit (code 3) before anything runs."""
    log()
    log(f"  STOP: the model does not answer properly — {probe['reason']}.")
    log(f"  Answers received: {probe.get('answers')}")
    log("  Nothing was run. Fix the model (ollama list; try a general-purpose")
    log("  model with --model) and run again.")
    sys.exit(3)


def run_plan(
    args: argparse.Namespace, arms: list[str], streams: list[int], log: Log
) -> "tuple[dict[str, Record], str | None]":
    """Run every arm on every stream; stop at the first run whose model stopped answering.

    Returns:
        The arms (their runs and summary), and the reason for stopping, if any.
    """
    out: dict[str, Record] = {}
    shapes: dict[int, list[tuple[str, int]]] = {}
    for name in arms:
        title, active, channels = ARMS[name]
        log(f"\n  --- arm: {title}{', stream 0 twice' if args.determinism else ''} ---")
        runs: list[Record] = []
        for seed in streams:
            runs.append(
                run_arm(
                    seed,
                    args.cycles,
                    active,
                    log,
                    model=args.model,
                    backend=args.backend,
                    profile=args.profile,
                    percepts=args.percepts,
                    channels=channels,
                    shape=shapes.get(seed),
                )
            )
            if name == "llm":
                shapes[seed] = runs[-1]["answer_shape"]
            if runs[-1]["aborted"]:
                out[name] = {"runs": runs, "summary": summarize(runs)}
                return out, f"arm {name}, seed {seed}, {runs[-1]['aborted']}"
        out[name] = {"runs": runs, "summary": summarize(runs)}
    return out, None


def same_ledger(arms: "dict[str, Record]") -> bool | None:
    """Return whether every arm sealed the same ledger on every stream; None with a single arm.

    It is what v13.5 promises: a model labels and words, and never reaches the dynamics.
    """
    runs = [a["runs"] for a in arms.values() if a.get("runs")]
    if len(runs) < 2:  # noqa: PLR2004 — a comparison needs two arms
        return None
    n = min(map(len, runs))
    return all(len({r[i]["ledger_head"] for r in runs}) == 1 for i in range(n))


def _verdict(v: bool | None) -> str:
    """Return a criteria verdict as the summary prints it."""
    return "PASS" if v else "FAIL" if v is False else "n/a"


def _print_arm(name: str, arm: "Record", log: Log) -> None:
    """Print one arm of the summary: its final state, criteria, model calls and ledger heads."""
    s = arm["summary"]
    if "error" in s:
        log(f"  {name:9} {s['error']}")
        return
    log(
        f"  {name:9} constructs {s['final_constructs']:7}  apparents {s['final_apparents']:6}  "
        f"conflicts {s['final_conflicts']:5}  BOTH {s['final_both_frac']:.3f}"
    )
    log(
        f"  {'':9} criteria {[_verdict(v) for v in s['criteria_pass']]}  "
        f"durable/1000 {s['durable_per_1000']}  flicker {s['flicker_share']}"
    )
    log(
        f"  {'':9} model calls {s['model_calls']}  failures {s['model_failures']}  "
        f"empty {s['model_empty']}  errors {s['errors']}"
    )
    log(f"  {'':9} ledger heads {[r['ledger_head'][:16] for r in arm['runs']]}")
    if name == "llm":  # the model's own answers, to judge whether they are names alone
        samples = arm["runs"][0]["llm"]["health"]["samples"]
        for kind in ("name", "conflict"):
            if samples.get(kind):
                log(f"  {'':9} {kind + 's':9} {' | '.join(a[:40] for a in samples[kind][:3])}")


def print_summary(report: "Record", log: Log) -> None:
    """Print the summary: each arm, whether they sealed one ledger, the determinism, and why it stopped."""
    log("\n" + "=" * 70)
    for name, arm in report["arms"].items():
        _print_arm(name, arm, log)

    same = report.get("same_ledger")
    if same is not None:
        log()
        log(
            f"  same ledger in every arm: {'YES' if same else 'NO'}"
            + ("" if same else " — the model reached the dynamics (from v13.5 it must not)")
        )

    d = report.get("determinism")
    if d:
        log()
        if d["same"]:
            log("  determinism: YES — both runs sealed the same ledger.")
        else:
            log(f"  determinism: NO — the two runs parted at cycle {d['diverged_at_cycle']}.")
            ex = d["example_different_answers"]
            if ex:
                log(f"  answers that differ ({ex['kind']}): {ex['first'][:50]!r} | {ex['second'][:50]!r}")
    if report["aborted"]:
        log()
        log(f"  STOPPED — model health: {report['aborted']}")
        log("  The report is partial. Check Ollama and the model, then run again.")


def main(argv: list[str] | None = None) -> None:
    """Run what the command line asks for and write the report (see EXIT CODES at the top)."""
    args = parse_args(argv)
    log = Console()
    checks, digest = integrity_checks()
    with quiet():
        intermediary = S.LLMIntermediary(model=args.model, backend=args.backend)
    arms, streams = plan(args, intermediary.available)
    machine = machine_record()
    print_header(args, checks, digest, intermediary, log, machine)
    if args.percepts == "live" and not S.real_percepts_available():
        log(f"\n  STOP: {S.NO_PERCEPTION}.\n  Nothing was run.")
        sys.exit(2)
    probe = check_model(args, intermediary, streams, log)

    report: Record = {
        "config": {
            "framework": FRAMEWORK.file,
            "framework_version": FRAMEWORK.version,
            "framework_sha256_16": digest,
            "integrity_checks": checks,
            "both_floor": BOTH_FLOOR,
            "min_references": MIN_REFERENCES,
            "exchange_quantum": EXCHANGE_QUANTUM,
            "cycles": args.cycles,
            "streams": streams,
            "determinism_check": args.determinism,
            "llm_active": intermediary.available,
            "model_probe": probe,
            "backend": intermediary.backend,
            "model": intermediary.model,
            "profile": args.profile,
            "percepts": args.percepts,
            "max_llm_calls_per_cycle": S.MAX_LLM_CALLS_PER_CYCLE,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "platform": platform.platform(),
            "python": sys.version.split()[0],
            "machine": machine,
        },
        "acceptance_criteria": ACCEPTANCE,
    }
    report["arms"], report["aborted"] = run_plan(args, arms, streams, log)
    if args.determinism and not report["aborted"]:
        report["determinism"] = compare_runs(*report["arms"]["llm"]["runs"])
    elif not args.determinism:
        report["same_ledger"] = same_ledger(report["arms"])
    print_summary(report, log)

    report["console"] = log.lines
    path = DETERMINISM_REPORT if args.determinism else REPORT
    path.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"\n  written: {path.name}   ({path.stat().st_size // 1024} KB)")
    print("  What it holds: section 5 of the technical guide (docs/).")
    print("=" * 70)
    if report["aborted"]:
        sys.exit(3)


if __name__ == "__main__":
    main()
