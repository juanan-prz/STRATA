# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""Shared measurements for the experiment tools.

Read-only: nothing here seals a proof, changes the field or alters what the
model is asked or answers.

LifeCriteria
    The self-adjustment criteria adopted in Phase 3, computed in one place for
    measure_phase3.py, run_report.py, live_c2.py and the live view
    (Sirisys_Server.py): durable crystals (life of
    at least one breath) in every 1000-cycle window, flicker <= 5 %, no growth
    trend, flat cost, bounded top-3 energy. Also the tolerance the field sets
    for itself, first and last. checks() says which criterion holds, one by one
    (the live view shows them); verdict() is the whole rule.

ModelHealth
    A model that fails or answers empty leaves the constructs without labels,
    without notice: the run looks like a run with a model and is not one.
    probe() proves the model completes before a run starts; attach() watches
    every call during the run and trips when calls keep failing or coming back
    empty.

Translations
    Every label a model gave, with its whole answer: what the translator read in
    the field.

machine_record()
    Which machine a run ran on, recorded in every report so that results from
    different machines are never mixed up.

PerceptRecord, percepts_line(), percepts_from_line()
    What a life perceived, cycle by cycle, kept beside its ledger: a life read
    from the machine can be replayed (live_c2.py --replay), the same real
    percepts with or without a model.

AnswerRecord
    What the model answered, cycle by cycle, beside it: a replay of the life
    (Sirisys_Server.py --replay) shows its labels, narration and questions as
    they were, without asking any model.
"""

import json
import os
import platform
import subprocess
import sys
import time
from collections import Counter, defaultdict, deque
from collections.abc import Callable, Iterator
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any, ClassVar, ParamSpec, TextIO

import field_topology

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    from Sirisys_Framework_v13_17 import LLMIntermediary, Percept, Record, Session

Result = dict[str, Any]
Rule = Callable[[Result], bool]
P = ParamSpec("P")

WINDOW = 1000  # cycles in a window of the criteria
NEW_WINDOW = 200  # cycles in a window of new crystals
COST_SAMPLE = 500  # cycles at each end of a life whose cost and tolerance are compared
ENERGY_EVERY = 100  # cycles between two samples of the top-3 energy
SAMPLES_KEPT = 10  # the first answers of each kind kept to judge them, and the first errors
SYSCTL = "/usr/sbin/sysctl"  # macOS


# =============================================================================
# THE MACHINE
# =============================================================================


def _processor() -> str:
    """Return the processor's name, best effort: sysctl on macOS, /proc/cpuinfo on Linux."""
    try:
        if sys.platform == "darwin":
            return subprocess.run(  # noqa: S603 — fixed arguments, nothing from outside
                [SYSCTL, "-n", "machdep.cpu.brand_string"],
                capture_output=True,
                text=True,
                timeout=2,
                check=False,
            ).stdout.strip()
        for line in Path("/proc/cpuinfo").read_text(encoding="utf-8").splitlines():
            if line.lower().startswith("model name"):
                return line.split(":", 1)[1].strip()
    except (OSError, subprocess.SubprocessError):  # a record, never a gate
        pass
    return platform.processor()


def machine_record() -> Result:
    """Describe the machine a run ran on: system, processor, memory, Python and psutil.

    A record, never a gate: what cannot be read is left as None.

    Returns:
        platform, system, arch, processor, cpu_count, memory_gb, python, psutil.
    """
    rec: Result = {
        "platform": platform.platform(),
        "system": platform.system(),
        "arch": platform.machine(),
        "processor": _processor() or None,
        "cpu_count": os.cpu_count(),
        "memory_gb": None,
        "python": sys.version.split()[0],
        "psutil": None,
    }
    try:
        import psutil  # noqa: PLC0415 — optional: without it the record says so

        rec["psutil"] = psutil.__version__
        rec["memory_gb"] = round(psutil.virtual_memory().total / 2**30, 1)
    except ImportError:
        pass
    return rec


def describe_machine(rec: Result) -> str:
    """Return a machine_record() as one line for the terminal."""
    parts = [
        rec["system"],
        rec["arch"],
        rec["processor"],
        f"{rec['memory_gb']} GB" if rec["memory_gb"] else None,
        f"Python {rec['python']}",
        f"psutil {rec['psutil']}" if rec["psutil"] else "no psutil",
    ]
    return " · ".join(p for p in parts if p)


# =============================================================================
# THE CRITERIA OF A LIFE
# =============================================================================


def _window_means(values: list[float], window: int = WINDOW) -> list[float]:
    """Return the mean of each window of cycles (the last one may be shorter)."""
    return [
        round(sum(values[a : a + window]) / len(values[a : a + window]), 4)
        for a in range(0, len(values), window)
    ]


class LifeCriteria:
    """Feed after_cycle() once per cycle; read result() and verdict() at the end."""

    GENESIS_CYCLES = 100  # the genesis, for the exploratory flicker measure only

    def __init__(self, framework: ModuleType) -> None:
        """Measure a life of `framework` (the module the loader returns)."""
        self.S = framework
        self.ap: list[int] = []  # apparents formed so far, each cycle
        self.cs: list[int] = []  # constructs in the field, each cycle
        self.ts: list[float] = []  # the cycle's own seconds
        self.e3: list[float] = []  # the top-3 energy, every ENERGY_EVERY cycles
        self.tol: list[float] = []  # the field's tolerance, each cycle
        self.born: dict[str, int] = {}  # crystals not yet a breath old: the cycle each formed
        self.durable: list[int] = []  # the cycle each durable crystal formed
        self.flicker, self.seen = 0, 0
        self.given = 0  # the Zero Points that are Apparents before the first cycle: no crystal of the life
        self.apparents_total = 0  # the life's own
        self.late_born, self.late_flicker = 0, 0  # crystals born after the genesis (exploratory)
        self.instant: list[Result] = []  # the uncertainty of each instant (exploratory)

    def after_cycle(self, ss: "Session", cycle: int, field_seconds: float) -> None:
        """Read the field as `cycle` leaves it; `field_seconds`: the cycle's own time, the model's aside."""
        framework, f = self.S, ss.field
        self.ts.append(field_seconds)
        self.ap.append(f.apparents_total)
        self.cs.append(len(f.constructs))
        self.tol.append(f.tolerance)
        for n in f.apparents_since(self.seen):
            if n in framework.ZERO_POINTS:
                self.given += 1
                continue
            self.born[n] = cycle
            self.late_born += cycle >= self.GENESIS_CYCLES
        self.seen = f.apparents_total
        for n, b in list(self.born.items()):
            alive = n in f.constructs and f.constructs[n].layer == framework.Layer.APPARENT
            if not alive:
                gone_early = (cycle - b) < framework.BREATH_PERIOD
                self.flicker += gone_early
                self.late_flicker += gone_early and b >= self.GENESIS_CYCLES
                del self.born[n]
            elif cycle - b >= framework.BREATH_PERIOD:
                self.durable.append(b)
                del self.born[n]
        self.instant.append(
            field_topology.uncertainty_of_the_instant(
                f, frozenset(framework.ZERO_POINTS), quantum=framework.TetralemmaEngine.EXCHANGE_QUANTUM
            )
        )
        if cycle % ENERGY_EVERY == ENERGY_EVERY - 1:
            # what [::] selection weighs, read as the framework computes it
            energy = ss.concordancy._energy_map(f)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
            top = sorted(energy.values(), reverse=True)
            self.e3.append(sum(top[:3]))
        self.apparents_total = f.apparents_total - self.given

    def result(self) -> Result:
        """Measure the life so far.

        Returns:
            The criteria's measures (durable crystals per window, flicker, the
            population's trend, the cost, the energy's trend, the tolerance) and
            the exploratory ones (flicker after the genesis, the instant, the
            I's states).
        """
        n_cycles, framework = len(self.cs), self.S
        ap, cs, ts, e3, tol = self.ap, self.cs, self.ts, self.e3, self.tol
        w = [
            ap[min(a + NEW_WINDOW - 1, n_cycles - 1)] - ap[a - 1]
            for a in range(NEW_WINDOW, n_cycles, NEW_WINDOW)
        ]
        if n_cycles >= 2 * WINDOW:  # the last 1000 cycles against the 1000 before
            last, prev = sum(cs[-WINDOW:]) / WINDOW, sum(cs[-2 * WINDOW : -WINDOW]) / WINDOW
        else:  # shorter lives: second half against first half
            h = n_cycles // 2
            last, prev = sum(cs[h:]) / max(1, n_cycles - h), sum(cs[:h]) / max(1, h)
        k = min(COST_SAMPLE, n_cycles // 2)
        h3 = len(e3) // 2
        durable = Counter(b // WINDOW for b in self.durable)  # by the window it was born in
        return {
            "cycles": n_cycles,
            "durable_per_1000": [
                durable[a // WINDOW] for a in range(0, n_cycles - framework.BREATH_PERIOD, WINDOW)
            ],
            "flicker_share": round(self.flicker / max(1, self.apparents_total), 3),
            # exploratory, not a criterion: flicker among the crystals born after the genesis
            "flicker_share_after_genesis": round(self.late_flicker / max(1, self.late_born), 3),
            "zero_windows": w.count(0),
            "windows": len(w),
            "new_per_200": (min(w), round(sum(w) / len(w), 1), max(w)) if w else None,
            "constructs_final": cs[-1] if cs else 0,
            "constructs_trend": round(last / prev, 3) if prev else None,
            "ms_first_last": (
                (round(1000 * sum(ts[:k]) / max(1, k), 2), round(1000 * sum(ts[-k:]) / max(1, k), 2))
                if k
                else None
            ),
            # mean of the second half vs the first half of the samples (a two-point
            # ratio was too noisy: energy fluctuates 3–20 with no trend)
            "top3_energy_trend": (
                round((sum(e3[h3:]) / (len(e3) - h3)) / max(1e-9, sum(e3[:h3]) / h3), 3) if h3 else None
            ),
            "top3_energy_final": round(e3[-1], 1) if e3 else None,
            "tolerance_first_last": (
                (round(sum(tol[:k]) / max(1, k), 3), round(sum(tol[-k:]) / max(1, k), 3)) if k else None
            ),
            # exploratory, not criteria: the uncertainty of the instant, every cycle
            # (field_topology.uncertainty_of_the_instant), by 1000-cycle window
            "instant_per_1000": {
                "open": _window_means([u["open"] for u in self.instant]),
                "in_flight": _window_means([u["in_flight"] for u in self.instant]),
                "landed": _window_means([u["landed"] for u in self.instant]),
                "held_both": _window_means([u["held"]["BOTH"] for u in self.instant]),
                "held_neither": _window_means([u["held"]["NEITHER"] for u in self.instant]),
            },
            "i_am_states": {
                st: round(sum(u["i_am"] == st for u in self.instant) / max(1, len(self.instant)), 3)
                for st in field_topology.STATES
            },
        }

    # The Phase 3 acceptance rule, criterion by criterion, in the order it is judged: what
    # each asks, in words (the live view shows them), and the test
    RULE: ClassVar[dict[str, tuple[str, Rule]]] = {
        "durable": (
            "at least 1 crystal living a breath in every 1000 cycles",
            # a thousand still under way is not one of them
            lambda r: min(r["durable_per_1000"][: max(1, r["cycles"] // WINDOW)]) >= 1,
        ),
        "flicker": ("at most 5 % of crystals gone within a breath", lambda r: r["flicker_share"] <= 0.05),  # noqa: PLR2004
        "population": (
            "at most ×1.2, the recent population against the earlier: no growth",
            lambda r: r["constructs_trend"] <= 1.2,  # noqa: PLR2004
        ),
        "cost": (
            "last ≤ 1.5 × first + 0.5 ms: flat",
            lambda r: r["ms_first_last"][1] <= 1.5 * r["ms_first_last"][0] + 0.5,
        ),
        "energy": (
            "at most ×1.2, its recent samples against the earlier: bounded",
            lambda r: r["top3_energy_trend"] <= 1.2,  # noqa: PLR2004
        ),
    }

    @staticmethod
    def checks(r: Result) -> dict[str, bool | None]:
        """Judge each criterion of the rule.

        Returns:
            For each criterion, True or False, or None where the life is too
            short to say.
        """
        held: dict[str, bool | None] = {}
        for name, (_, rule) in LifeCriteria.RULE.items():
            try:
                held[name] = bool(rule(r))
            except (TypeError, ValueError, KeyError):  # noqa: PERF203 — each criterion is judged on its own
                held[name] = None
        return held

    @staticmethod
    def verdict(r: Result) -> bool | None:
        """Judge the whole Phase 3 acceptance rule.

        Returns:
            True if every criterion holds; otherwise the first that does not
            (False, or None where it cannot be judged); None for a life shorter
            than one 1000-cycle window, too short to judge.
        """
        if r.get("cycles", 0) < WINDOW:
            return None
        for held in LifeCriteria.checks(r).values():  # in order, as the rule reads
            if held is not True:
                return held
        return True


# =============================================================================
# THE MODEL: what it said, and whether it answers
# =============================================================================


def prompt_kind(prompt: str) -> str:
    """Return which question the intermediary was asked, from the prompt itself."""
    if prompt.startswith("Concordancy:"):
        return "name"
    if prompt.startswith("Reversion:"):
        return "conflict"
    if prompt.startswith("Cycle "):
        return "narration"
    return "sombunal_question"


class Translations:
    """Every label a model gave, in order: what the translator read in the field.

    Wraps, on the instance, the intermediary's three labelling calls and the call
    that reaches the model (_call, as ModelHealth wraps _complete); every answer
    passes through unchanged, so recording changes nothing. Since v13.5 no label
    reaches the dynamics, so this is a reading, not a measure of the field.

    Each entry is [cycle, kind, of, label, answer]:
      kind    "name" (an emergent), "conflict" or "question" (the Sombunal approach);
      of      the two constructs as the model saw them (their labels, or their
              keys), empty for a question;
      label   what the construct shows: the answer cut to MAX_NODE_NAME characters;
      answer  the model's whole answer, as it wrote it.
    Tools set `cycle` before each cycle. Every label lands on a construct,
    including those that die within the cycle they were born in.
    """

    KINDS: ClassVar[dict[str, str]] = {
        "propose_emergent": "name",
        "interpret_conflict": "conflict",
        "question_sombunal": "question",
    }

    def __init__(self) -> None:
        """Start with no entry; `cycle` is set by the tool before each cycle."""
        self.entries: list[list[Any]] = []
        self.cycle: int | None = None
        self._answers: list[str] = []  # what the model wrote during one labelling call

    def attach(self, llm: "LLMIntermediary") -> "LLMIntermediary":
        """Watch `llm`'s labelling calls, on this instance only.

        Returns:
            The same intermediary, watched.
        """
        # wrapped, not replaced: every answer passes unchanged
        reach = llm._call  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        setattr(llm, "_call", self._keeping(reach))  # noqa: B010 — on the instance: no other one is touched
        for method, kind in self.KINDS.items():
            setattr(llm, method, self._labelled(getattr(llm, method), kind))
        return llm

    def _keeping(self, reach: Callable[P, str]) -> Callable[P, str]:
        """Return `reach`, keeping every answer it brings back for the labelling call in progress."""

        def call(*args: P.args, **kwargs: P.kwargs) -> str:
            answer = reach(*args, **kwargs)
            self._answers.append(answer)
            return answer

        return call

    def _labelled(self, inner: Callable[P, str], kind: str) -> Callable[P, str]:
        """Return the labelling call `inner`, adding an entry for every label it gives."""

        def watched(*args: P.args, **kwargs: P.kwargs) -> str:
            self._answers.clear()
            label = inner(*args, **kwargs)
            if label:
                seen = [str(a) for a in args[:2]] if kind != "question" else []
                answer = self._answers[-1] if self._answers else label
                self.entries.append([self.cycle, kind, seen, label, answer])
            return label

        return watched


class ModelHealth:
    """Watches the intermediary's calls.

    Trips (sets `tripped` and `reason`) when MAX_CONSECUTIVE_FAILURES calls in a
    row raise, or when more than MAX_BAD_SHARE of the last WINDOW calls failed or
    came back empty. Tools check `tripped` after each cycle and stop. Watching
    changes nothing in the calls.
    """

    MAX_CONSECUTIVE_FAILURES = 3
    WINDOW = 50
    MAX_BAD_SHARE = 0.10

    def __init__(self) -> None:
        """Start with no call seen."""
        self.calls, self.ok, self.failures, self.empty = 0, 0, 0, 0
        self.by_kind: Counter[str] = Counter()
        self.empty_by_kind: Counter[str] = Counter()
        self.errors: list[str] = []
        self.latencies: list[float] = []
        self.samples: defaultdict[str, list[str]] = defaultdict(list)  # the first answers of each kind
        self.model_seconds = 0.0
        self.recent: deque[bool] = deque(maxlen=self.WINDOW)
        self.consecutive_failures = 0
        self.tripped = False
        self.reason: str | None = None

    def attach(self, llm: "LLMIntermediary") -> "LLMIntermediary":
        """Wrap llm._complete (the single place every backend's answer passes), on this instance only.

        Returns:
            The same intermediary, watched.
        """
        # wrapped, not replaced: every answer passes unchanged
        inner = llm._complete  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]

        def watched(temperature: float) -> str:
            kind = prompt_kind(llm.request[-1]["content"]) if llm.request else "other"
            t = time.perf_counter()
            try:
                out = inner(temperature)
            except Exception as ex:  # the intermediary logs it and returns ""
                self._record(kind, time.perf_counter() - t, failed=True, error=ex)
                raise
            self._record(kind, time.perf_counter() - t, empty=not str(out).strip())
            if str(out).strip() and len(self.samples[kind]) < SAMPLES_KEPT:
                self.samples[kind].append(str(out).strip()[:120])
            return out

        setattr(llm, "_complete", watched)  # noqa: B010 — on the instance: no other one is touched
        return llm

    def _record(
        self,
        kind: str,
        seconds: float,
        failed: bool = False,
        empty: bool = False,
        error: Exception | None = None,
    ) -> None:
        """Count one call and trip the watch if the calls keep failing or coming back empty."""
        self.calls += 1
        self.by_kind[kind] += 1
        self.model_seconds += seconds
        self.latencies.append(seconds)
        if failed:
            self.failures += 1
            self.consecutive_failures += 1
            if len(self.errors) < SAMPLES_KEPT:
                self.errors.append(f"{kind}: {error!r}"[:200])
        else:
            self.consecutive_failures = 0
            if empty:
                self.empty += 1
                self.empty_by_kind[kind] += 1
            else:
                self.ok += 1
        self.recent.append(failed or empty)
        if not self.tripped:
            if self.consecutive_failures >= self.MAX_CONSECUTIVE_FAILURES:
                self.tripped = True
                self.reason = (
                    f"{self.consecutive_failures} model calls in a row failed "
                    f"(last: {self.errors[-1] if self.errors else '?'})"
                )
            elif len(self.recent) == self.WINDOW and sum(self.recent) / self.WINDOW > self.MAX_BAD_SHARE:
                self.tripped = True
                self.reason = (
                    f"{sum(self.recent)} of the last {self.WINDOW} model calls failed or came back empty"
                )

    def report(self) -> Result:
        """Summarize the calls.

        Returns:
            The counts (by kind), the latencies (median, p95, max), the model's
            time, whether the watch tripped and why, the first errors and the
            first answers of each kind.
        """
        lat = sorted(self.latencies)

        def q(p: float) -> float | None:
            return round(lat[min(len(lat) - 1, int(p * len(lat)))], 3) if lat else None

        return {
            "calls": self.calls,
            "ok": self.ok,
            "failures": self.failures,
            "empty": self.empty,
            "calls_by_kind": dict(self.by_kind),
            "empty_by_kind": dict(self.empty_by_kind),
            "latency_s": {"median": q(0.5), "p95": q(0.95), "max": q(1.0)},
            "model_seconds": round(self.model_seconds, 1),
            "tripped": self.tripped,
            "reason": self.reason,
            "errors": self.errors,
            "samples": dict(self.samples),
        }

    @staticmethod
    def identity(llm: "LLMIntermediary") -> Result:
        """Say which model exactly.

        For Ollama, the installed entry (digest, size, parameters, quantization),
        since one tag can name different builds.

        Returns:
            backend and name; with Ollama, the entry's digest, size and details,
            or the error that kept them from being read.
        """
        ident: Result = {"backend": llm.backend, "name": llm.model}
        if llm.backend == "ollama":
            try:
                # the request the intermediary itself makes to find its model
                tags = llm._http_json("GET", "/api/tags", timeout=5)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
                for m in tags.get("models", []):
                    if m.get("name") == llm.model or m.get("model") == llm.model:
                        ident.update({k: m[k] for k in ("digest", "size", "details") if k in m})
            except Exception as ex:  # noqa: BLE001 — identity is a record, not a gate
                ident["error"] = repr(ex)[:120]
        return ident

    @staticmethod
    def probe(
        llm: "LLMIntermediary",
        cycles: int | None = None,
        calls_per_cycle: float | None = None,
        thread_calls_per_cycle: float = 0.0,
    ) -> Result:
        """Prove the model completes, before a run starts.

        Two real completions, one of each kind of name the field asks for: an
        emergent construct, which may include loading the model, then a
        conflict. Their answers are the samples a run's names are judged by. A name is asked
        for without memory, so its latency is the bare one. A third call, a
        question, is timed with a full thread, as the calls that keep one (the
        approach's question, the narration) carry the last messages of it: that
        latency, several times the bare one, is theirs.

        Returns:
            ok, the reason when not ok, the answers, the latencies, the model's
            identity and, given cycles, an upper estimate of the run's model
            time: calls_per_cycle names and thread_calls_per_cycle calls with a
            thread, per cycle.
        """
        if not llm.available:
            return {"ok": False, "reason": "the model is not available"}
        answers: list[str] = []
        secs: list[float] = []
        h = ModelHealth()
        h.attach(llm)
        asks: tuple[Callable[[], str], ...] = (
            lambda: llm.propose_emergent("I::Am", "SYSTEM", "TRUE", "TRUE"),
            lambda: llm.interpret_conflict("SYSTEM", "I::AmNot"),
        )
        for ask in asks:
            t = time.perf_counter()
            answers.append(ask())
            secs.append(time.perf_counter() - t)
        if h.failures:
            return {"ok": False, "reason": f"the model call failed: {h.errors[-1]}", "answers": answers}
        if not all(a.strip() for a in answers):
            return {
                "ok": False,
                "answers": answers,
                "reason": "the model answered empty (a reasoning model can spend its short "
                "budget thinking; choose a general-purpose model)",
            }
        out: Result = {
            "ok": True,
            "answers": answers,
            "load_s": round(secs[0], 2),
            "call_s": round(secs[1], 2),
            "model": ModelHealth.identity(llm),
        }
        full = ModelHealth._full_context_seconds(llm, h)
        if full is not None:
            out["call_full_context_s"] = round(full, 2)
        if cycles and calls_per_cycle:
            per_thread = full if full is not None else secs[1]
            out["estimated_model_hours_max"] = round(
                cycles * (calls_per_cycle * secs[1] + thread_calls_per_cycle * per_thread) / 3600, 1
            )
        return out

    @staticmethod
    def _full_context_seconds(llm: "LLMIntermediary", health: "ModelHealth") -> float | None:
        """Time one question with the thread filled as in a run.

        The intermediary sends the model the last messages of it (LLM_CONTEXT),
        each pair a question and its answer. They differ from one another, so the
        model cannot reuse the previous call's context. The thread is put back
        afterwards.

        Returns:
            The seconds; None when the call fails or answers empty.
        """
        saved = list(llm.history)
        llm.history[:] = [
            m
            for i in range(10)
            for m in (
                {
                    "role": "user",
                    "content": f"Instability: 0.{4000 + i}. The Sombunal prevents complete resolution "
                    f"of any identity. What cannot be reached from within this field, "
                    f"and what does that impossibility reveal? (probe::{i})",
                },
                {"role": "assistant", "content": f"The probe cannot reach its own ground {i}."},
            )
        ]
        failures = health.failures
        t = time.perf_counter()
        answer = llm.question_sombunal(0.5)
        seconds = time.perf_counter() - t
        llm.history[:] = saved
        return seconds if answer.strip() and health.failures == failures else None


# =============================================================================
# THE RECORDS OF A LIFE: what it perceived, and what the model answered
# =============================================================================


def percepts_line(events: "list[Percept]") -> str:
    """Write one cycle's percepts as one line.

    Returns:
        The events separated by ";", each "REL TARGET WEIGHT STATE", the weight
        as Python writes it so that it reads back exactly. Targets have no
        spaces (the machine's states, the hour).
    """
    return ";".join(f"{e['rel']} {e['tgt']} {float(e['weight'])!r} {e['state'].name}" for e in events)


def percepts_from_line(framework: ModuleType, line: str) -> "list[Percept]":
    """Read a recorded line back into the percepts the field received."""
    events: list[Percept] = []
    for item in line.split(";") if line else []:
        rel, tgt, weight, state = item.split(" ")
        events.append(
            {
                "src": "SYSTEM",
                "rel": rel,
                "tgt": tgt,
                "weight": float(weight),
                "state": framework.TetraState[state],
            }
        )
    return events


class _LifeRecord:
    """A record kept beside a life's ledger, one JSON line at a time.

    Each line is made durable as it is written, as the ledger makes each proof.
    A line cut short by a crash is skipped when read, and the next one starts
    on a line of its own; a cycle written twice (a life resumed after a crash
    runs again the cycle it lost) keeps the later line, the one the life went
    on from.
    """

    FILE: ClassVar[str]

    def __init__(self, folder: str | Path) -> None:
        """Open the record in `folder` to add to it, after a line a crash may have cut short."""
        self.path = Path(folder) / self.FILE
        torn = False
        if self.path.exists() and self.path.stat().st_size:
            with self.path.open("rb") as f:
                f.seek(-1, os.SEEK_END)
                torn = f.read(1) != b"\n"
        self._file: TextIO = self.path.open("a", encoding="utf-8")
        if torn:
            self._file.write("\n")

    def _write(self, entry: "Record") -> None:
        """Add one line, and make it durable before going on."""
        self._file.write(json.dumps(entry, ensure_ascii=False) + "\n")
        self._file.flush()
        os.fsync(self._file.fileno())

    def close(self) -> None:
        """Close the record's file."""
        self._file.close()

    @classmethod
    def _entries(cls, path: str | Path) -> Iterator["Record"]:
        """Yield every whole line of the record, read back."""
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            try:
                yield json.loads(line)
            except ValueError:  # noqa: PERF203 — each line is read on its own
                continue  # a line cut short by a crash


class PerceptRecord(_LifeRecord):
    """What a life perceived, so that it can be replayed.

    One line per cycle, {"cycle": N, "percepts": percepts_line(...)}, as each
    cycle ends. Recording changes nothing in the field. read() gives the
    percepts of cycles 0, 1, 2… as far as they run unbroken.
    """

    FILE = "percepts.jsonl"

    def add(self, cycle: int, events: "list[Percept]") -> None:
        """Keep what the field perceived in `cycle`."""
        self._write({"cycle": cycle, "percepts": percepts_line(events)})

    @classmethod
    def read(cls, framework: ModuleType, path: str | Path) -> "list[list[Percept]]":
        """Read the percepts of cycles 0, 1, 2… as recorded in `path`, up to the first gap.

        Returns:
            One list of percepts per cycle, in order.
        """
        by_cycle = {entry["cycle"]: entry["percepts"] for entry in cls._entries(path)}
        recorded: list[list[Percept]] = []
        while len(recorded) in by_cycle:
            recorded.append(percepts_from_line(framework, by_cycle[len(recorded)]))
        return recorded


class AnswerRecord(_LifeRecord):
    """What the model answered, so that a replay shows the life as it went.

    Its labels, its narration and its questions. The first line says which model
    it was: {"backend", "model", "available", "profile"}; then one line for each
    cycle in which the model was reached, {"cycle": N, "answers": [...]}, every
    answer as the model gave it, in order, or, for a call that failed,
    {"error": str, "repr": repr} of what it raised.

    attach() wraps the intermediary's _complete (where every backend's answer
    comes back, as ModelHealth watches it): every answer passes through
    unchanged, so recording changes nothing. add() keeps a cycle's answers as
    the cycle ends; written before its percepts, every cycle the percept record
    holds has its answers here. read() gives the first line and the answers by
    cycle.
    """

    FILE = "answers.jsonl"

    def __init__(self, folder: str | Path, llm: "LLMIntermediary", profile: str | None = None) -> None:
        """Open the record in `folder`; a new one starts with the model's line. With a model, watch it."""
        new = not (Path(folder) / self.FILE).exists()
        super().__init__(folder)
        if new:
            self._write(
                {"backend": llm.backend, "model": llm.model, "available": llm.available, "profile": profile}
            )
        self._answers: list[str | dict[str, str]] = []
        if llm.available:
            self.attach(llm)

    def attach(self, llm: "LLMIntermediary") -> "LLMIntermediary":
        """Keep every answer `llm` receives (or the error it raises), on this instance only.

        Returns:
            The same intermediary, recorded.
        """
        # wrapped, not replaced: every answer passes unchanged
        inner = llm._complete  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]

        def recorded(temperature: float) -> str:
            try:
                answer = inner(temperature)
            except Exception as ex:  # the intermediary logs it and returns ""
                self._answers.append({"error": str(ex), "repr": repr(ex)})
                raise
            self._answers.append(answer)
            return answer

        setattr(llm, "_complete", recorded)  # noqa: B010 — on the instance: no other one is touched
        return llm

    def add(self, cycle: int) -> None:
        """Keep the answers of `cycle`, if the model was reached in it."""
        if self._answers:
            self._write({"cycle": cycle, "answers": self._answers})
            self._answers = []

    @classmethod
    def read(cls, path: str | Path) -> "tuple[Record | None, dict[int, list[Any]]]":
        """Read the record back.

        Returns:
            (the first line, {cycle: [answers]}); the first line is None if it was lost.
        """
        header: Record | None = None
        by_cycle: dict[int, list[Any]] = {}
        for entry in cls._entries(path):
            if "cycle" in entry:
                by_cycle[entry["cycle"]] = entry["answers"]
            elif header is None and not by_cycle:
                header = entry
        return header, by_cycle
