# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""SIRISYS server: experiment mode, and the replay of a run, served to the visualizer.

The canonical cycle (run_cycle, in the framework) runs in a worker thread; after
each one, sirisys_view.LifeView reads the field for Sirisys_Visualizer.html. The
life goes at its own pace: watching it, pausing the view or going back in it
changes nothing. Every start, and every Reset, is a new instance in a run folder
of its own; nothing is overwritten:
    sirisys_runs/<date-time>_<live|streamN>[_minimal]/ledger.jsonl     every proof, as it is sealed
    sirisys_runs/<date-time>_<live|streamN>[_minimal]/percepts.jsonl   what it perceived, cycle by cycle
    sirisys_runs/<date-time>_<live|streamN>[_minimal]/answers.jsonl    what the model answered, cycle by cycle
    sirisys_runs/<date-time>_<live|streamN>[_minimal]/view.*           what the view shows (sirisys_view.py)
    sirisys_runs/<date-time>_<live|streamN>[_minimal]/state.json       the instance, when it ends
    sirisys_runs/<date-time>_<live|streamN>[_minimal]/criteria.json    its criteria, when it ends

USAGE
    python3 Sirisys_Server.py                       # this machine's percepts, held: press Resume
    python3 Sirisys_Server.py --play                # start cycling at once
    python3 Sirisys_Server.py --stream 0 --play     # synthetic stream 0: the same run every time
    python3 Sirisys_Server.py --profile minimal     # no narration, no time-of-day percept
    python3 Sirisys_Server.py --replay last         # the latest run again (REPLAY), on port 8001
  Then open http://127.0.0.1:8000 (a replay: 8001). Ctrl+C stops the server and
  saves the instance.
  Options: --delay-ms (pause between cycles, default 80; none in a replay), --host
  (default 127.0.0.1: this machine only), --port (default 8000; 8001 for a replay).
  The model: SIRISYS_LLM_BACKEND=anthropic|ollama|none, SIRISYS_LLM_MODEL,
  OLLAMA_HOST, ANTHROPIC_API_KEY. A model asked for that is not available is
  said at start (degraded mode), and the field runs without it.

INTERFACE (what the visualizer uses)
    GET  /                       the visualizer
    GET  /api/status             the instance: cycle, stream, run folder, ledger, model
    GET  /api/life               the life so far: its header, summary and words
    GET  /api/life/<j>           its cycles, a thousand at a time (gzip); the last stretch, as far as it goes
    GET  /api/since/<cycle>      ?run=<run>: the messages of the cycles after it
    GET  /api/proofs/<id>        the last proofs of a construct in the field
    GET  /api/runs               the saved runs, the latest first
    GET  /api/runs/<run>/<file>  a file of one of them
    POST /api/control/<action>   play · pause · step · reset {"stream": "live" | N}
                                 · speed {"cycle_delay_ms": N}   (a replay takes no reset)
    WS   /ws                     the status first, and again when the engine starts or stops;
                                 {"action": "follow", "run": <run>, "from": <cycle>} brings the message
                                 of every cycle after that one, as it is lived, or
                                 {"type": "stale", "run": <run>} if they are no longer kept or it is
                                 not the life in progress: read the life again; any other
                                 {"action": ...} is a control, answered with an ack
  Any number of views can follow a life, each from where it is. A page of another
  site, open in the same browser, can neither order nor follow it.

THE CRITERIA
  The engine measures the instance as run_report.py does (sirisys_measures.
  LifeCriteria, the self-adjustment criteria of Phase 3), and reads them every
  CRITERIA_EVERY cycles. The verdict needs 1000 cycles. When the instance ends
  (Reset, Ctrl+C) the reading as it stands goes to criteria.json in its run
  folder. Measuring changes nothing in the field; its record grows with the
  instance (some 100 bytes a cycle).

WHAT IT PERCEIVED, AND WHAT THE MODEL ANSWERED
  As each cycle ends, its percepts go to percepts.jsonl (sirisys_measures.
  PerceptRecord) and, with a model, the model's answers, in order, to
  answers.jsonl (AnswerRecord). Recording changes nothing in the field nor in
  the calls. A life read from this machine can then be lived again, the same
  real percepts with or without a model, with
      python3 live_c2.py <cycles> none <profile> --replay sirisys_runs/<run>/percepts.jsonl
  or checked here (REPLAY).

REPLAY
      python3 Sirisys_Server.py --replay sirisys_runs/<run>      (or: --replay last)
  lives a run again from its record, the same percepts and the model's
  answers as it gave them, without asking any model, and compares its ledger
  with the run's own as each cycle ends: the status says how far they are the
  same (on the machine that recorded it, all the way; on another platform the
  arithmetic differs and it departs within the first cycles). To watch a run
  again no replay is needed: the visualizer opens its recording. But a run from
  before the recordings has none: if its replay ends with the same ledger, the
  replay leaves it one (view.*), and writes nothing else. It listens on port
  8001, so it can run beside a live server on 8000.
  A report of live_c2.py keeps what its life perceived and what the model
  answered, so it can be replayed too:
      python3 Sirisys_Server.py --replay report.json      (or .json.gz)
  Its own ledger is known by its head alone: only the end says whether it is
  the same. If it is, the life takes its place in sirisys_runs/, as a run with
  its ledger and its recording; if not, nothing is left. It asks for the
  framework that lived it.
  A run recorded before answers.jsonl replays without its model's labels and
  words (whole, if its saved state shows it had no model); one recorded before
  percepts.jsonl cannot be replayed. In a replay the cost criterion measures
  the replay's own time.

THE MODEL WATCH
  With a model, the engine watches every call as run_report.py does
  (sirisys_measures.ModelHealth). The field does not need the model (since
  v13.5 it only labels and words), but one that fails or answers empty would,
  unnoticed, leave the constructs without labels. When the watch trips, the
  engine pauses once and the status says why; Play goes on.

REQUIREMENTS
    pip3 install -r requirements.txt     (fastapi, uvicorn and websockets for this server)
    Beside this file: Sirisys_Framework_vX_Y.py, sirisys_loader.py, sirisys_measures.py,
    sirisys_view.py and Sirisys_Visualizer.html
"""

import argparse
import asyncio
import contextlib
import gzip
import hashlib
import json
import logging
import re
import shutil
import sys
import tempfile
import threading
import time
from collections import deque
from collections.abc import AsyncGenerator, Mapping
from importlib.util import find_spec
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING, Any, NoReturn, cast
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from sirisys_loader import framework_file, load_framework, quiet  # noqa: E402
from sirisys_measures import (  # noqa: E402
    AnswerRecord,
    LifeCriteria,
    ModelHealth,
    PerceptRecord,
    Translations,
    machine_record,
)
from sirisys_view import HEADING, LifeView, criteria_rows, readable, saved_lives  # noqa: E402

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    from fastapi import FastAPI, WebSocket

    import Sirisys_Framework_v13_17 as S
    from Sirisys_Framework_v13_17 import Percept, Record
else:
    S = load_framework(HERE)

FRAMEWORK = framework_file(S)
if not all(hasattr(S, name) for name in ("run_cycle", "new_session", "ProofLedger")):
    _OLD = (
        f"\n  {FRAMEWORK.file} predates v13.1 — this server needs the canonical "
        f"cycle and the proof ledger. Use the matching older server for it.\n"
    )
    raise SystemExit(_OLD)

# "minimal" removes the narration and the time-of-day percept: the field then
# perceives only the machine it runs on.
PROFILES = {
    "standard": {"narrate": True, "include_hour": True},
    "minimal": {"narrate": False, "include_hour": False},
}
CRITERIA_EVERY = 200  # cycles between two readings of the criteria
PORTS = {"experiment": 8000, "replay": 8001}
EVERY_INTERFACE = frozenset({"0.0.0.0", "::", ""})  # noqa: S104 — compared, to print a usable address
DEFAULT_DELAY_MS = 80
# What to do when the model asked for is not available; the framework says why
# while its output is discarded, so the server says it at start (model_notice)
MODEL_HINTS = {
    "anthropic": "export ANTHROPIC_API_KEY=... in this terminal (and pip3 install anthropic)",
    "ollama": "start Ollama and pull a model (ollama pull <model>), or point OLLAMA_HOST at it",
}
log = logging.getLogger("sirisys")


# =============================================================================
# WHAT CAN BE PERCEIVED
# =============================================================================


def parse_stream(value: object) -> int | None:
    """Read a stream: 'live' (this machine's percepts) → None; N → the synthetic stream N.

    A value that is neither raises int()'s ValueError.

    Returns:
        None for 'live', or the stream's number.
    """
    return None if str(value).lower() == "live" else int(str(value))


def live_refused(stream: int | None) -> str | None:
    """Return why live percepts cannot be used (the machine cannot be perceived), or None."""
    return S.NO_PERCEPTION if stream is None and not S.real_percepts_available() else None


def _stream_arg(value: str) -> int | None:
    """Read --stream for argparse.

    Returns:
        As parse_stream.

    Raises:
        argparse.ArgumentTypeError: it is neither 'live' nor an integer.
    """
    try:
        return parse_stream(value)
    except ValueError:
        msg = f"'live' or an integer, not {value!r}"
        raise argparse.ArgumentTypeError(msg) from None


def _framework_sha() -> str:
    """Return the sha256[:16] of the framework that runs."""
    return hashlib.sha256(FRAMEWORK.path.read_bytes()).hexdigest()[:16]


# =============================================================================
# THE EXPERIMENT: a life as it is lived
# =============================================================================


class ExperimentEngine:
    """Runs cycles in a worker thread, and reads each one for the view.

    Each instance lives in its own run folder with its own ledger; a reset
    starts a new one and leaves the previous one on disk. Two locks, always
    taken in this order: _cycle_lock for a whole cycle (and for a reset or the
    shutdown), _view_lock for what the view reads and those who wait for it.
    """

    MODE = "experiment"
    PAUSES_FOR_MODEL = True  # once, when the model watch trips (THE MODEL WATCH)

    life: LifeCriteria  # the criteria (THE CRITERIA)
    view: LifeView  # what the view shows
    health: ModelHealth | None  # the model watch (THE MODEL WATCH); None without a model
    said: Translations | None  # what the model said, whole
    percepts: PerceptRecord | None  # what the instance perceived
    answers: AnswerRecord | None  # what the model answered
    ledger: "S.ProofLedger"  # the instance's ledger

    def __init__(self, stream: int | None, delay_ms: int, runs_dir: Path, profile: str = "standard") -> None:
        """Open a first instance in `runs_dir` and start the worker thread, paused."""
        self.stream, self.cycle_delay_ms, self.runs_dir, self.profile = stream, delay_ms, runs_dir, profile
        self.running, self.alive, self.step_once = False, True, False
        self._cycle_lock, self._view_lock = threading.Lock(), threading.Lock()
        # (event loop, asyncio.Event) of each open WebSocket
        self._listeners: set[tuple[asyncio.AbstractEventLoop, asyncio.Event]] = set()
        self.percepts = self.answers = None
        self._new_instance()
        threading.Thread(target=self._run_loop, daemon=True).start()

    # ── instances ────────────────────────────────────────────────────────
    def _new_instance(self) -> None:
        """Open a new instance in a run folder of its own."""
        tag = ("live" if self.stream is None else f"stream{self.stream}") + (
            "" if self.profile == "standard" else f"_{self.profile}"
        )
        base = f"{time.strftime('%Y%m%d-%H%M%S')}_{tag}"
        run_dir, n = self.runs_dir / base, 1
        while run_dir.exists():
            n += 1
            run_dir = self.runs_dir / f"{base}_{n}"
        run_dir.mkdir(parents=True)
        with self._view_lock:  # a view reads one instance, whole
            self.run_dir = run_dir
            self.ledger = S.set_ledger(S.ProofLedger(run_dir / "ledger.jsonl"))
            self._begin(folder=run_dir)
        # WHAT IT PERCEIVED, AND WHAT THE MODEL ANSWERED
        self.percepts = PerceptRecord(run_dir)
        self.answers = AnswerRecord(run_dir, self.ss.llm, self.profile)
        log.info(
            "Experiment instance %s (framework %s, LLM %s)", self.run_dir.name, FRAMEWORK.file, self.ss.llm
        )

    def _begin(self, llm: "S.LLMIntermediary | None" = None, folder: Path | None = None) -> None:
        """Open a session at T0 in the ledger just installed, with what measures, watches and shows it.

        `folder` is where what the view shows of it is recorded (None: in memory).
        """
        with quiet():
            self.ss = S.new_session(llm)
        self.cycle, self.last_T = 0, tuple(self.ss.clock.T)
        self.life = LifeCriteria(S)
        self._watch_model()
        self._paused_for_model = False
        model = (self.ss.llm.model or self.ss.llm.backend) if self.ss.llm.available else None
        self.view = LifeView(S, self.ss, self._about(), folder, model)

    def _about(self) -> "Record":
        """Say which life this is, for the header of its recording."""
        return {
            "name": self.run_name,
            "framework": FRAMEWORK.version,
            "sha": _framework_sha(),
            "percepts": "live" if self.stream is None else "synthetic",
            "stream": self.stream,
            "profile": self.profile,
            "when": self.run_name[: len("YYYYMMDD-HHMMSS")],
            "machine": machine_record()["processor"],
        }

    def _close_instance(self) -> None:
        """Close the instance's ledger and records (save() first, to keep its state)."""
        with self._view_lock:
            self.view.close()
        self.ledger.close()
        self._close_records()

    def _close_records(self) -> None:
        """Close what the instance perceived and the model answered."""
        for record in (self.percepts, self.answers):
            if record is not None:
                record.close()
        self.percepts = self.answers = None

    @property
    def run_name(self) -> str:
        """The instance's name: its run folder's."""
        return self.run_dir.name

    def _watch_model(self) -> None:
        """With a model: the watch, and what the model says (the whole of each answer).

        Neither changes the calls.
        """
        self.health, self.said = None, None
        if self.ss.llm.available:
            self.health = ModelHealth()
            self.health.attach(self.ss.llm)
            self.said = Translations()
            self.said.attach(self.ss.llm)

    def _whole_question(self) -> str | None:
        """Return the cycle's Sombunal question as the model wrote it, if it asked one.

        Its label is cut to MAX_NODE_NAME characters. What the model said is kept one cycle.
        """
        if not self.said:
            return None
        asked = [answer for _, kind, _, _, answer in self.said.entries if kind == "question"]
        self.said.entries.clear()
        return asked[-1] if asked else None

    def save(self) -> None:
        """Save the instance as it stands: its state and, once it has cycled, its criteria."""
        with quiet():
            S.save_state(
                self.run_dir / "state.json",
                self.ss.field,
                self.ss.clock,
                self.ss.llm,
                self.cycle,
                self.ss.concordancy,
            )
        if self.cycle:
            criteria = self._read_criteria()
            self.view.criteria = criteria_rows(criteria["result"])
            (self.run_dir / "criteria.json").write_text(json.dumps(criteria, indent=1), encoding="utf-8")

    # ── the worker ───────────────────────────────────────────────────────
    def _run_loop(self) -> None:
        """Cycle while running (or once, for a step), with the chosen pause between cycles."""
        while self.alive:
            if not (self.running or self.step_once):
                time.sleep(0.02)
                continue
            try:
                self._step()
            except Exception:
                log.exception("Cycle %d raised", self.cycle)
                self.running = False
            finally:
                if self.step_once:
                    self.step_once = self.running = False
            time.sleep(max(self.cycle_delay_ms, 0) / 1000)

    def _before_cycle(self, profile: dict[str, bool]) -> "list[Percept] | None":
        """Return the cycle's percepts: None, for run_cycle to read this machine's, or the stream's."""
        if self.stream is None:
            return None
        return S.synthetic_percepts(self.cycle, self.stream, profile["include_hour"])

    def _after_cycle(self, r: "Record") -> None:
        """Keep what the cycle perceived and the model answered.

        The answers first, so that every cycle the percept record holds has its answers.
        """
        if self.answers:
            self.answers.add(self.cycle)
        if self.percepts:
            self.percepts.add(self.cycle, r["percepts"])

    def _step(self) -> None:
        """Run one cycle, read it for the view and wake those who follow.

        If the clock did not advance, the framework's ContinuityError stops the
        worker (_run_loop logs it and pauses).
        """
        profile = PROFILES[self.profile]
        with self._cycle_lock:
            h = self.health
            seconds, calls, answered = (h.model_seconds, h.calls, h.ok) if h else (0.0, 0, 0)
            with quiet():
                percepts = self._before_cycle(profile)
                started = time.perf_counter()
                r = S.run_cycle(self.ss, self.cycle, percepts=percepts, **profile)
                field_seconds = time.perf_counter() - started
            said: Record | None = None
            if h:
                # the field's own time, without the model's calls, as run_report.py measures it
                field_seconds -= h.model_seconds - seconds
                said = {
                    "calls": h.calls - calls,
                    "answered": h.ok - answered,
                    "question": self._whole_question(),
                    "narration": r["narration"],
                }
            self._after_cycle(r)
            now = tuple(self.ss.clock.T)
            if now <= self.last_T:
                msg = f"time did not advance: {self.last_T} -> {now}"
                raise S.ContinuityError(msg)
            self.last_T = now
            if self.PAUSES_FOR_MODEL and h and h.tripped and not self._paused_for_model:
                self._paused_for_model, self.running = True, False  # once: Play goes on
                log.warning("The model watch tripped: %s. Paused: press Play to go on regardless.", h.reason)
            self.life.after_cycle(self.ss, self.cycle, field_seconds)
            due = (self.cycle + 1) % CRITERIA_EVERY == 0
            criteria = criteria_rows(self.life.result()) if due else None
            with self._view_lock:
                self.view.after_cycle(self.cycle, r["percepts"], said, criteria)
                listeners = list(self._listeners)
            self.cycle += 1
            self._cycle_ended()
        for loop, event in listeners:
            with contextlib.suppress(RuntimeError):  # that loop has already closed
                loop.call_soon_threadsafe(event.set)

    def _cycle_ended(self) -> None:
        """Do what follows a whole cycle (only a replay has something to do: REPLAY)."""

    def _read_criteria(self) -> "Record":
        """Read the criteria as run_report.py reports them.

        Returns:
            The result, each criterion, what each asks, the verdict.
        """
        life = self.life
        result = life.result()
        return {
            "cycles": result["cycles"],
            "result": result,
            "checks": life.checks(result),
            "rules": {name: words for name, (words, _) in life.RULE.items()},
            "verdict": life.verdict(result),
        }

    def _model_watch(self) -> "Record | None":
        """Return the model watch so far; None without a model."""
        h = self.health
        if h is None:
            return None
        return {
            "calls": h.calls,
            "ok": h.ok,
            "failures": h.failures,
            "empty": h.empty,
            "tripped": h.tripped,
            "reason": h.reason,
        }

    # ── what clients use ─────────────────────────────────────────────────
    def control(self, action: str, **options: object) -> "Record":
        """Act on the engine: play · pause · step · reset (stream: 'live' or N) · speed (cycle_delay_ms).

        Returns:
            {"ok": True, ...} with what changed, or {"ok": False, "error": ...}.
        """
        if action in {"play", "pause"}:
            self.running = action == "play"
            return {"ok": True, "running": self.running}
        if action == "step":
            self.step_once = True
            return {"ok": True, "stepping": True}
        if action == "reset":
            return self._reset(options)
        if action == "speed":
            try:
                self.cycle_delay_ms = max(0, int(str(options.get("cycle_delay_ms", DEFAULT_DELAY_MS))))
            except ValueError:
                return {"ok": False, "error": "cycle_delay_ms must be an integer"}
            return {"ok": True, "cycle_delay_ms": self.cycle_delay_ms}
        return {"ok": False, "error": f"unknown action: {action}"}

    def _reset(self, options: dict[str, object]) -> "Record":
        """Save the instance and open a new one, on the stream `options` name (by default, the same).

        Returns:
            As control.
        """
        try:
            stream = parse_stream(options["stream"]) if "stream" in options else self.stream
        except ValueError:
            return {"ok": False, "error": f"stream must be 'live' or an integer, not {options['stream']!r}"}
        refused = live_refused(stream)
        if refused:
            return {"ok": False, "error": refused}
        self.running = self.step_once = False
        self.stream = stream
        with self._cycle_lock:
            self.save()  # the old instance stays on disk
            previous = self.run_dir.name
            self._close_instance()
            self._new_instance()
        return {
            "ok": True,
            "reset": True,
            "stream": self.stream,
            "run": self.run_name,
            "previous_run": previous,
        }

    def status(self) -> "Record":
        """Return the instance's status: cycle, stream, run folder, ledger, model, framework."""
        llm = self.ss.llm
        ledger = self.ledger
        return {
            "running": self.running,
            "cycle": self.cycle,
            "T": list(self.ss.clock.T),
            "stream": self.stream if self.stream is not None else "live",
            "cycle_delay_ms": self.cycle_delay_ms,
            "model": {
                "backend": llm.backend,
                "name": llm.model,
                "active": llm.available,
                "watch": self._model_watch(),
            },
            "mode": self.MODE,
            "profile": self.profile,
            "run": self.run_name,
            "ledger": {"count": ledger.count, "head": ledger.head[:16]},
            "framework": FRAMEWORK.file,
            "framework_version": FRAMEWORK.version,
        }

    # ── what the view reads ──────────────────────────────────────────────
    def heading(self) -> str:
        """Return the life so far: its header, summary and words, as its recording keeps them."""
        with self._view_lock:
            return self.view.heading()

    def stretch(self, j: int) -> bytes | None:
        """Return a stretch of the life's cycles, compressed; None if it has not been lived."""
        with self._view_lock:
            return self.view.stretch(j)

    def since(self, run: str, cycle: int) -> list[str] | None:
        """Return the messages of `run`'s cycles after `cycle`; None if it is another run, or too far back."""
        with self._view_lock:
            return self.view.since(cycle) if run == self.run_name else None

    def proofs(self, i: int) -> "Record | None":
        """Return the last proofs of a construct in the field; None if it is not in it."""
        with self._cycle_lock:
            return self.view.proofs(i)

    def listen(self, loop: asyncio.AbstractEventLoop) -> asyncio.Event:
        """Return an event that `loop` sees set each time a cycle ends."""
        event = asyncio.Event()
        with self._view_lock:
            self._listeners.add((loop, event))
        return event

    def stop_listening(self, loop: asyncio.AbstractEventLoop, event: asyncio.Event) -> None:
        """Stop waking `event` (its WebSocket has closed)."""
        with self._view_lock:
            self._listeners.discard((loop, event))

    def shutdown(self) -> None:
        """Stop cycling, save the instance and close its ledger."""
        self.running = self.alive = False
        with self._cycle_lock:
            self.save()
            self._close_instance()
        log.info("Experiment state saved to %s", self.run_dir)


# =============================================================================
# REPLAY (at the top of this file)
# =============================================================================


class RecordedFailure(Exception):  # noqa: N818 — what the run recorded, not an error of the replay
    """A call that failed in the run fails again in its replay, as it failed.

    The same console line, the same entry in the model watch.
    """

    def __init__(self, failure: dict[str, str]) -> None:
        """Raise again what the run recorded: its message and its repr."""
        super().__init__(failure.get("error", ""))
        self._repr = failure.get("repr")

    def __repr__(self) -> str:
        """Return the repr the run recorded."""
        return self._repr or super().__repr__()


class RecordedModel(S.LLMIntermediary):
    """The model of a recorded run.

    Each call is answered as it was answered in the run, in the same order, from
    its answers.jsonl, and no model is asked. Only _complete, where an answer
    comes back, is replaced: the calls themselves (the thread, the console line
    of a failure, the watch) run as they ran. Without a record of the answers it
    is a run without a model.
    """

    def __init__(self, header: "Record | None", answers: dict[int, list[Any]]) -> None:
        """Answer from `answers`, by cycle, as the model `header` describes."""
        self.header: Record = header or {}
        self.recorded = answers
        self._pending: deque[str | dict[str, str]] = deque()
        self.unanswered = self.unasked = 0  # calls the run did not make; answers the replay did not ask for
        super().__init__(backend=self.header.get("backend") or "none")
        self.model = self.header.get("model")

    def _init(self) -> None:
        """Be available as the recorded model was; nothing to connect to."""
        self._available = bool(self.header.get("available"))

    @property
    def is_local(self) -> bool:
        """Return True: nothing leaves the machine."""
        return True

    def begin(self, cycle: int) -> None:
        """Take the answers of `cycle`, in the order the run asked for them."""
        self._pending = deque(self.recorded.get(cycle, ()))

    def end(self) -> None:
        """Count the answers of the cycle the replay did not ask for, and drop them."""
        self.unasked += len(self._pending)
        self._pending.clear()

    def _complete(self, temperature: float) -> str:  # noqa: ARG002 — the signature it overrides
        """Return the next recorded answer of the cycle ("" if the run made no such call).

        Raises:
            RecordedFailure: the run's call failed here.
        """
        if not self._pending:
            self.unanswered += 1
            return ""
        answer = self._pending.popleft()
        if isinstance(answer, dict):
            raise RecordedFailure(answer)
        return str(answer)


GZIP = b"\x1f\x8b"  # how a compressed file begins


class RunLedger:
    """A run's own ledger, read as its replay goes: the chain hash of proof n, n never going back."""

    def __init__(self, path: Path) -> None:
        """Read the ledger at `path` lazily, every proof in order across its segments."""
        self._lines = S._ledger_lines(path)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        self.read, self._last = 0, None

    def chain_hash(self, n: int) -> str | None:
        """Return the chain hash of the run's proof n (0-based); None where its ledger does not reach."""
        while self.read <= n:
            line, error = next(self._lines, (None, "ended"))
            if error or line is None:
                return None
            try:
                self._last = json.loads(line)["chain_hash"]
            except (ValueError, KeyError):  # a line cut short: the run is writing it
                return None
            self.read += 1
        return self._last if self.read == n + 1 else None


def read_report(path: Path) -> "Record":
    """Read a report of live_c2.py, compressed or not."""
    data = path.read_bytes()
    report: Record = json.loads(gzip.decompress(data) if data[:2] == GZIP else data)
    return report


def _report_refused(path: Path) -> str | None:
    """Return why a file cannot be replayed as a report of live_c2.py, or None."""
    try:
        report = read_report(path)
        lived_by, recorded = report["framework_sha256_16"], report["percept_sequence"]
    except (OSError, ValueError, KeyError, TypeError):
        return f"{path.name} is not a report of live_c2.py, nor a file of a run folder"
    if not recorded:
        return f"{path.name} holds no recorded cycle"
    if lived_by != _framework_sha():
        return (
            f"{path.name} was lived by {report['framework']} ({lived_by}): with {FRAMEWORK.file} it would be "
            f"another life. With that file beside this server: SIRISYS_FRAMEWORK={report['framework']}"
        )
    return None


def replay_refused(source: Path) -> str | None:
    """Return why a run folder, or a report of live_c2.py, cannot be replayed; or None."""
    if source.is_file():
        return _report_refused(source)
    if not (source / "ledger.jsonl").exists():
        return f"{source} is not a run folder: it has no ledger.jsonl"
    percepts = source / "percepts.jsonl"
    if not percepts.exists():
        return (
            f"{source.name} has no percepts.jsonl: it was recorded before STRATA kept what a life "
            f"perceives, so it cannot be replayed"
        )
    if not percepts.stat().st_size:
        return f"{source.name} has not recorded a cycle yet"
    return None


def find_run(spec: str, runs_dir: Path) -> Path:
    """Find the run folder --replay names.

    A path, a folder of runs_dir, or 'last' (the latest run there that has
    recorded a cycle). A file inside a run folder names its folder; any other
    is taken as a report of live_c2.py.

    Returns:
        The folder, or the report (not checked: replay_refused says whether it can be replayed).

    Raises:
        SystemExit: 'last', and no run has recorded a cycle yet.
    """
    if spec == "last":
        runs = sorted(
            (p for p in runs_dir.glob("*/percepts.jsonl") if p.stat().st_size), key=lambda p: p.parent.name
        )
        if not runs:
            msg = f"\n  No run in {runs_dir} has recorded a cycle yet.\n"
            raise SystemExit(msg)
        return runs[-1].parent
    path = Path(spec).expanduser()
    if not path.exists() and (runs_dir / spec).exists():
        path = runs_dir / spec
    return path.parent if path.is_file() and (path.parent / "ledger.jsonl").exists() else path


class ReplayEngine(ExperimentEngine):
    """A recorded run lived again (REPLAY).

    The percepts of its percepts.jsonl, the answers of its answers.jsonl, and a
    ledger in memory compared with the run's own. It writes nothing, but for the
    recording the view opens, if the run has none and the ledger is the same.
    """

    MODE = "replay"
    PAUSES_FOR_MODEL = False  # the watch shows what it saw in the run; a replay does not stop for it

    differs_at: int | None  # the first cycle whose ledger departs from the run's
    header: "Record | None"  # which model the run had (answers.jsonl's first line), if known

    def __init__(self, source: Path, delay_ms: int) -> None:
        """Read the run in `source` and open its replay, paused."""
        self.source = Path(source)
        self.recorded = PerceptRecord.read(S, self.source / PerceptRecord.FILE)
        answers = self.source / AnswerRecord.FILE
        self.header, self.answered = AnswerRecord.read(answers) if answers.exists() else (None, {})
        if self.header is None and self._saved_without_labels():
            self.header = {"backend": "none", "model": None, "available": False}  # nothing to record
        self.theirs = RunLedger(self.source / "ledger.jsonl")
        self.compared, self.differs_at, self.recording = -1, None, False
        stream = re.search(r"_stream(\d+)", self.source.name)
        # The profile matters only with a model (narration); a run that recorded no
        # answers is replayed without one
        profile = (self.header or {}).get("profile") or "standard"
        super().__init__(int(stream[1]) if stream else None, delay_ms, self.source.parent, profile)

    def _saved_without_labels(self) -> bool:
        """Return whether a run recorded before answers.jsonl ran without a model.

        Its saved state holds no label a model gave. Without a saved state it is not known.
        """
        try:
            state = json.loads((self.source / "state.json").read_text(encoding="utf-8"))
            return not any(c.get("label") for c in state["field"]["constructs"])
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return False

    def _new_instance(self) -> None:
        """Open the replay, from the run's first cycle, with a ledger in memory."""
        self.run_dir = self.source
        self.ledger = S.set_ledger(self._open_ledger())
        self.model = RecordedModel(self.header, self.answered)
        self._begin(self.model)
        log.info("Replay of %s: %d cycles recorded, %s", self.source.name, len(self.recorded), self.words)

    def _open_ledger(self) -> "S.ProofLedger":
        """Return where the replay seals its proofs: in memory."""
        return S.ProofLedger(None)

    def _about(self) -> "Record":
        """Say which life this is: the run's; on which machine it was lived is not known here."""
        return {**super()._about(), "machine": None}

    @property
    def words(self) -> str:
        """What the replay has of the run's model."""
        if self.header is None:
            return "the model's answers not recorded"
        return "with the model's answers" if self.header.get("available") else "without a model"

    @property
    def ended(self) -> bool:
        """Whether every recorded cycle has been lived again."""
        return self.cycle >= len(self.recorded)

    def _before_cycle(self, profile: dict[str, bool]) -> "list[Percept]":  # noqa: ARG002 — as it overrides
        """Return the percepts the run recorded for this cycle, and take its answers."""
        self.model.begin(self.cycle)
        return self.recorded[self.cycle]

    def _after_cycle(self, r: "Record") -> None:  # noqa: ARG002 — as it overrides
        """Compare the ledger, as this cycle leaves it, with the run's at the same proof."""
        self.model.end()
        if self.differs_at is None:
            theirs = self._sealed_then()
            if theirs == self.ledger.head:
                self.compared = self.cycle
            elif theirs is not None:
                self.differs_at = self.cycle

    def _sealed_then(self) -> str | None:
        """Return the head of the run's ledger as this cycle left it; None if it is not known."""
        return self.theirs.chain_hash(self.ledger.count - 1)

    def _cycle_ended(self) -> None:
        """At the end of the record, stop, and leave the run its recording if it has none."""
        if not self.ended:
            return
        self.running = False
        log.info("Replay of %s ended at cycle %d: %s", self.source.name, self.cycle - 1, self._verdict())
        with self._view_lock:
            self.view.criteria = self._criteria_of_the_run()
            self.view.close()
            if self.same_ledger and not (self.source / HEADING).exists():
                self._leave_recording()
                self.recording = True

    def _leave_recording(self) -> None:
        """Write what the view shows of the run in its folder."""
        self.view.write_to(self.source)
        log.info("What the view shows of it is now in %s", self.source / HEADING)

    def _criteria_of_the_run(self) -> list[list[object]]:
        """Return the run's own criteria, if it saved them: their cost is that of its machine then."""
        try:
            saved = json.loads((self.source / "criteria.json").read_text(encoding="utf-8"))
            return criteria_rows(saved["result"])
        except (OSError, ValueError, KeyError, TypeError):
            return criteria_rows(self.life.result())

    @property
    def same_ledger(self) -> bool | None:
        """Whether the ledger is the run's so far; None where the run's does not reach."""
        if self.differs_at is not None:
            return False
        return True if self.cycle and self.compared == self.cycle - 1 else None

    def _verdict(self) -> str:
        """Return how far the replay sealed the same ledger as the run, in words."""
        if self.differs_at is not None:
            return f"the ledger departs from the run's at cycle {self.differs_at}"
        if self.same_ledger:
            return "the same ledger as the run"
        return (
            f"the same ledger as the run through cycle {self.compared}; "
            "the run's ledger does not reach further"
        )

    def status(self) -> "Record":
        """Return the status, with how the replay stands.

        Its run, how far it is the same, whether each answer was in place, and
        whether it has left the run its recording.
        """
        status = super().status()
        status["model"]["recorded"] = self.header is not None
        replay = {
            "cycles": len(self.recorded),
            "ended": self.ended,
            "same_ledger": self.same_ledger,
            "compared_through": self.compared,
            "differs_at": self.differs_at,
            "unanswered": self.model.unanswered,
            "unasked": self.model.unasked,
            "recording": self.recording,
        }
        return {**status, "replay": replay}

    def control(self, action: str, **options: object) -> "Record":
        """Act as the experiment does, but there is nothing to reset, nor to live past the end.

        Returns:
            As the experiment's.
        """
        if action == "reset":
            return {"ok": False, "error": "a replay lives one run: start another with --replay"}
        if action in {"play", "step"} and self.ended:
            return {"ok": False, "error": "the replay has ended"}
        return super().control(action, **options)

    def shutdown(self) -> None:
        """Stop cycling: a replay has nothing to save."""
        self.running = self.alive = False
        with self._cycle_lock:
            log.info("Replay of %s stopped at cycle %d", self.source.name, self.cycle)


class ReportReplay(ReplayEngine):
    """The life of a live_c2.py report lived again (REPLAY).

    It is lived in a folder of its own, out of sight; if it seals the report's
    ledger head, the folder takes its place among the runs.
    """

    def __init__(self, path: Path, delay_ms: int, runs_dir: Path) -> None:
        """Lay out what the report recorded as a run folder's files, and open its replay, paused."""
        report = read_report(path)
        self.head: str = report["ledger_head"]
        lived_on: Record = report.get("machine") or {}
        self.machine: str | None = lived_on.get("processor")
        when, profile = re.sub(r"\D", "", report["timestamp"]), report["profile"]
        name = f"{when[:8]}-{when[8:14]}_live" + ("" if profile == "standard" else f"_{profile}")
        self._apart = tempfile.TemporaryDirectory()
        self.place, folder = runs_dir / name, Path(self._apart.name) / name
        folder.mkdir()
        model = {k: report[k] for k in ("backend", "model")}
        labels, answered = report["labels"], report["model_active"]
        lines: list[Record] = [{**model, "available": answered, "profile": profile}]
        for cycle, of_cycle in groupby(labels, key=itemgetter(0)):
            lines.append({"cycle": cycle, "answers": [answer for *_, answer in of_cycle]})
        percepts = [{"cycle": n, "percepts": line} for n, line in enumerate(report["percept_sequence"])]
        records = {PerceptRecord.FILE: percepts, "criteria.json": [{"result": report["criteria"]}]}
        # With fewer labels than calls, some left none, and which is not known
        if not answered or len(labels) == report["llm_calls"]:
            records[AnswerRecord.FILE] = lines
        for file, entries in records.items():
            text = "".join(json.dumps(entry, ensure_ascii=False) + "\n" for entry in entries)
            (folder / file).write_text(text, encoding="utf-8")
        super().__init__(folder, delay_ms)
        self.runs_dir = runs_dir

    def _open_ledger(self) -> "S.ProofLedger":
        """Return where the replay seals its proofs: the ledger the report's life did not keep."""
        return S.ProofLedger(self.source / "ledger.jsonl")

    def _about(self) -> "Record":
        """Say which life this is, and the machine the report names."""
        return {**super()._about(), "machine": self.machine}

    def _sealed_then(self) -> str | None:
        """Return the report's ledger head at its last cycle: of the others, it says nothing."""
        return self.head if self.cycle == len(self.recorded) - 1 else None

    def _leave_recording(self) -> None:
        """Give the life its place among the runs, whole."""
        self.view.write_to(self.source)
        self.ledger.close()
        if self.place.exists():
            log.info("%s is already there: nothing was written", self.place)
            return
        shutil.copytree(self.source, self.place)
        log.info("The life of the report is now a run: %s", self.place)


# =============================================================================
# THE INTERFACE (at the top of this file)
# =============================================================================


def _foreign(headers: Mapping[str, str]) -> bool:
    """Whether a request comes from the page of another site, open in the same browser.

    A browser says in Origin which page asks; the page of this server has its own
    host there. No other site may hold, end or follow a life. What is not a
    browser (curl, a script) sends no Origin.
    """
    origin = headers.get("origin")
    return origin is not None and urlsplit(origin).netloc != headers.get("host")


def _options(body: object) -> dict[str, object]:
    """Return a control request's options: a JSON object, without its own 'action' key."""
    if not isinstance(body, dict):
        return {}
    request = cast("dict[object, object]", body)
    return {str(k): v for k, v in request.items() if k != "action"}


def _reply(engine: ExperimentEngine, message: str) -> "Record | None":
    """Return the ack for a WebSocket message {"action": ..., options}; None for anything else."""
    try:
        payload: object = json.loads(message)
    except ValueError:
        return None
    if not isinstance(payload, dict):
        return None
    request = cast("dict[str, object]", payload)
    action = request.get("action")
    if not action:
        return None
    result = engine.control(str(action), **_options(request))
    return {"type": "ack", **result, "status": engine.status()}


class _Follower:
    """Where one WebSocket is in the life it follows (INTERFACE)."""

    def __init__(self, engine: ExperimentEngine) -> None:
        """Follow nothing until the client says from where."""
        self.engine, self.run, self.cycle = engine, "", -1

    def takes(self, message: str) -> bool:
        """Take a "follow" message.

        Returns:
            Whether it was one.
        """
        with contextlib.suppress(ValueError, TypeError, AttributeError):
            request = json.loads(message)
            if request.get("action") == "follow":
                self.run, self.cycle = str(request.get("run")), int(request.get("from", -1))
                return True
        return False

    def messages(self) -> list[str]:
        """Return the messages made since the last ones it took."""
        if not self.run:
            return []
        made = self.engine.since(self.run, self.cycle)
        if made is None:
            stale, self.run = self.run, ""
            return [json.dumps({"type": "stale", "run": stale})]
        self.cycle += len(made)
        return made


async def _serve_socket(engine: ExperimentEngine, ws: "WebSocket", disconnected: type[Exception]) -> None:
    """Serve one WebSocket: the status first, then what it follows as it is lived, and the acks.

    The status is sent again whenever the engine starts or stops otherwise (by
    itself, or by another client). It returns when the client goes.
    `disconnected` is the web framework's WebSocketDisconnect.
    """
    await ws.accept()
    loop = asyncio.get_running_loop()
    cycle_ended = engine.listen(loop)
    receiving: asyncio.Task[str] | None = None  # the pending read of the client's next message
    follower = _Follower(engine)
    try:
        status = engine.status()
        await ws.send_text(json.dumps({"type": "status", **status}))
        told = (status["running"], status["run"])  # what the client was last told
        while True:
            cycle_ended.clear()  # before reading, so nothing lived after it is missed
            if (engine.running, engine.run_name) != told:
                # Started or stopped otherwise: by itself (a step ended, the model watch
                # tripped, a cycle raised) or by another client
                status = engine.status()
                told = (status["running"], status["run"])
                await ws.send_text(json.dumps({"type": "status", **status}))
            for text in follower.messages():
                await ws.send_text(text)
            receiving = receiving or asyncio.create_task(ws.receive_text())
            waking = asyncio.create_task(cycle_ended.wait())
            done, _ = await asyncio.wait(
                {receiving, waking}, timeout=1.0, return_when=asyncio.FIRST_COMPLETED
            )
            waking.cancel()
            if receiving in done:
                finished, receiving = receiving, None
                try:
                    message = finished.result()
                except (disconnected, RuntimeError):
                    break  # the client is gone: stop, rather than spin on a dead socket
                reply = None if follower.takes(message) else _reply(engine, message)
                if reply:
                    told = (reply["status"]["running"], reply["status"]["run"])
                    await ws.send_text(json.dumps(reply))
    except disconnected:
        pass  # the client left while we were sending
    finally:
        if receiving:
            receiving.cancel()
        engine.stop_listening(loop, cycle_ended)


def run_file(runs: Path, run: str, file: str) -> Path | None:
    """Return a file of a saved run, or None: nothing but what the view reads leaves the machine."""
    folders = {p.name: p for p in runs.iterdir() if p.is_dir()} if runs.is_dir() else {}
    path = folders[run] / file if run in folders and readable(file) else None
    return path if path and path.is_file() else None


def _serve_life(app: "FastAPI", engine: ExperimentEngine) -> None:
    """Serve what the view reads of the engine's life."""
    from fastapi.responses import JSONResponse, Response  # noqa: PLC0415

    @app.get("/api/life")
    def api_life() -> Response:
        return Response(engine.heading(), media_type="application/json")

    @app.get("/api/life/{j}")
    def api_stretch(j: int) -> Response:
        data = engine.stretch(j)
        return Response(data or b"", 200 if data else 404, media_type="application/gzip")

    @app.get("/api/since/{cycle}")
    def api_since(cycle: int, run: str = "") -> Response:
        made = engine.since(run, cycle)
        text = "null" if made is None else f"[{','.join(made)}]"
        return Response(text, media_type="application/json")

    @app.get("/api/proofs/{construct}")
    def api_proofs(construct: int) -> JSONResponse:
        return JSONResponse(engine.proofs(construct))


def _serve_runs(app: "FastAPI", engine: ExperimentEngine) -> None:
    """Serve the saved runs."""
    from fastapi.responses import FileResponse, JSONResponse, Response  # noqa: PLC0415

    @app.get("/api/runs")
    def api_runs() -> JSONResponse:
        return JSONResponse(saved_lives(engine.runs_dir))

    @app.get("/api/runs/{run}/{file}")
    def api_file(run: str, file: str) -> Response:
        path = run_file(engine.runs_dir, run, file)
        return FileResponse(path) if path else Response("", 404)


def create_app(engine: ExperimentEngine) -> "FastAPI":
    """Create the web interface of one engine (INTERFACE, at the top of this file).

    Returns:
        The web application.
    """
    # Only the experiment mode needs the web framework: importing this file does not
    from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect  # noqa: PLC0415
    from fastapi.responses import HTMLResponse, JSONResponse  # noqa: PLC0415

    @contextlib.asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncGenerator[None, None]:
        yield
        engine.shutdown()  # Ctrl+C: save the instance

    app = FastAPI(title="SIRISYS experiment", lifespan=lifespan)

    @app.get("/", response_class=HTMLResponse)
    def index() -> HTMLResponse:
        page = HERE / "Sirisys_Visualizer.html"
        if not page.exists():
            return HTMLResponse(f"<h1>{page.name} not found</h1>", status_code=500)
        return HTMLResponse(page.read_text(encoding="utf-8"))

    @app.get("/api/status")
    def api_status() -> JSONResponse:
        return JSONResponse(engine.status())

    @app.post("/api/control/{action}")
    async def api_control(action: str, request: Request) -> JSONResponse:
        if _foreign(request.headers):
            return JSONResponse({"ok": False, "error": "asked from another site"}, 403)
        body: object = None  # no body, or not JSON: no options
        with contextlib.suppress(ValueError):
            body = await request.json()
        return JSONResponse(engine.control(action, **_options(body)))

    @app.websocket("/ws")
    async def ws_endpoint(ws: WebSocket) -> None:
        if _foreign(ws.headers):
            await ws.close()
            return
        await _serve_socket(engine, ws, WebSocketDisconnect)

    _serve_life(app, engine)
    _serve_runs(app, engine)
    return app


# =============================================================================
# THE COMMAND LINE
# =============================================================================


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Read the command line (USAGE, at the top of this file).

    Returns:
        The arguments.
    """
    ap = argparse.ArgumentParser(
        description="SIRISYS — experiment mode, and the replay of a run, served to the visualizer"
    )
    ap.add_argument("--play", action="store_true", help="start cycling at once")
    ap.add_argument(
        "--stream",
        type=_stream_arg,
        default=None,
        help="percepts: 'live' (this machine, the default) or an integer N, the "
        "reproducible synthetic stream N (the framework has no PRNG)",
    )
    ap.add_argument(
        "--delay-ms", type=int, default=None, help="pause between cycles (default 80; none in a replay)"
    )
    ap.add_argument(
        "--profile",
        choices=sorted(PROFILES),
        default=None,
        help="'minimal': no narration and no time-of-day percept (default 'standard')",
    )
    ap.add_argument(
        "--replay",
        metavar="RUN",
        help="live a recorded run again and compare its ledger: its folder, or 'last' (REPLAY)",
    )
    ap.add_argument(
        "--host", default="127.0.0.1", help="address to listen on (default 127.0.0.1: this machine only)"
    )
    ap.add_argument("--port", type=int, default=None, help="default 8000; 8001 for a replay")
    return ap.parse_args(argv)


def _exit(why: str) -> NoReturn:
    """Stop before serving, saying why.

    Raises:
        SystemExit: always, with `why` as its message.
    """
    msg = f"\n  {why}.\n"
    raise SystemExit(msg)


def make_engine(args: argparse.Namespace) -> ExperimentEngine:
    """Create the engine the arguments ask for: an experiment instance, or the replay of a run.

    Returns:
        The engine, paused.
    """
    runs = HERE / "sirisys_runs"
    if args.replay:
        if args.stream is not None or args.profile:
            _exit("A replay lives the run on its own percepts and profile: leave out --stream and --profile")
        source = find_run(args.replay, runs)
        refused = replay_refused(source)
        if refused:
            _exit(refused)
        delay = args.delay_ms or 0
        return ReportReplay(source, delay, runs) if source.is_file() else ReplayEngine(source, delay)
    refused = live_refused(args.stream)
    if refused:
        _exit(f"{refused} (--stream N)")
    delay = DEFAULT_DELAY_MS if args.delay_ms is None else args.delay_ms
    return ExperimentEngine(args.stream, delay, runs, args.profile or "standard")


def model_notice(llm: "S.LLMIntermediary") -> str:
    """Return what to say at start of a model asked for that is not available.

    Returns:
        The notice, for the start of the experiment mode; "" when the model
        answers or none was asked for (SIRISYS_LLM_BACKEND=none).
    """
    if llm.available or llm.backend not in MODEL_HINTS:
        return ""
    asked = llm.backend if llm.model is None else f"{llm.backend} · {llm.model}"
    return (
        f"\n  no model: {asked} is not available (degraded mode). The field runs the same without"
        f"\n  it (the model only translates), but with no readable names, narration nor questions in words."
        f"\n  To use it: {MODEL_HINTS[llm.backend]}."
        f"\n  To run without one, and without this notice: SIRISYS_LLM_BACKEND=none"
    )


def serve(args: argparse.Namespace) -> None:
    """Create the engine and serve it until Ctrl+C."""
    missing = [name for name in ("fastapi", "uvicorn") if not find_spec(name)]
    if missing or not (find_spec("websockets") or find_spec("wsproto")):
        msg = f"\n  MISSING: {', '.join(missing) or 'websocket support'} — pip3 install -r requirements.txt\n"
        raise SystemExit(msg)
    import uvicorn  # noqa: PLC0415 — only the experiment mode needs it

    engine = make_engine(args)
    engine.running = args.play or isinstance(engine, ReplayEngine)  # a replay has nothing to wait for
    app = create_app(engine)
    port = args.port or PORTS[engine.MODE]
    shown = "127.0.0.1" if args.host in EVERY_INTERFACE else args.host
    if isinstance(engine, ReplayEngine):  # a replay asks no model: it plays the answers the run recorded
        recorded = f"{len(engine.recorded)} cycles recorded, {engine.words}"
        about, notice = f"replay of {engine.source.name} · {recorded}", ""
    else:
        about, notice = f"run {engine.run_dir.name}", model_notice(engine.ss.llm)
    print(
        f"\n  SIRISYS — {engine.MODE} · http://{shown}:{port}"
        f"\n  framework {FRAMEWORK.file} · {about}{notice}"
        f"\n  {'cycling' if engine.running else 'held — press Resume in the view'} · Ctrl+C to stop\n"
    )
    uvicorn.run(app, host=args.host, port=port, log_level="warning")


def main(argv: list[str] | None = None) -> None:
    """Serve what the command line asks for, logging to the terminal."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(message)s", datefmt="%H:%M:%S")
    serve(parse_args(argv))


if __name__ == "__main__":
    main()
