# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""What the view shows of a life: read after each cycle, and recorded beside its ledger.

Read-only: nothing here seals a proof or changes the field. The ledger is the
life's record; this is what a person needs to see it, and it can be made again
from the percepts by living the run once more on the machine that lived it
(Sirisys_Server.py --replay).

LifeView
    Call after_cycle() once per cycle. It keeps, for the view:
      the summary   what each crystal was, and the breath, the tolerance, the
                    population and the I's state in every cycle: enough for the
                    figures and the chart of the whole life;
      the words     what a model said: the crystals' labels, the Sombunal
                    questions, the narration, and the cycles in which it was
                    silent;
      the stretches the field in every cycle, CYCLES at a time;
      the messages  the last KEPT cycles, one each, for the views that follow the
                    life as it goes.

THE RECORDING
  In a run folder:
    view.json               the heading: a JSON array, one value per line: the
                            header, the summary and the words (or null). Written
                            again each time a stretch closes
    view.NNNNNN.jsonl.gz    a stretch: first its constructs, then a row per cycle
  A life saved from the view in one file is the same array followed by its
  stretches. Some 0.5 MB per 1000 cycles.

  A stretch's constructs are columns (COLUMNS), one entry per construct that was
  in the field during it, and their parents:
    id   its number in the life          n    its key
    l    its label (null without one)    b    the cycle it was born in (-1: before the first)
    c    the cycle it crystallized in    d    the cycle it concluded in (-1: not by the stretch's end)
    s    the state it crystallized in    g    its generation (0: not a product of [::])
    h    its handedness                  x, y its parents (-1: none)
    u    times an operand, k products given, both before the stretch

  A row:
    [contraction, phase, breath, tolerance]     in thousandths; the breath is a count
    constructs     id, layer, state, value: for a crystal, tenths of a breath its support
                   has left (-1: a BOTH edge holds it, and it does not age); for the
                   rest, the tension it holds, in % of what its layer is asked
    edges          source, target, state, strength in %, and for a BOTH edge how far
                   it has gone toward its closing, in %
    operations     x, y, z, state: each [::] of the cycle (state 4: a conflict; z is -1
                   if the product concluded in the same cycle)
    percepts       the constructs perceived
    oscillating    the constructs in LEMNISCATE mode
    places         x, y, z of each construct, in 1/200 of the field's radius

PLACES
  The framework has no space, only tensions. Where a construct is drawn is the
  view's reading of them (N3): each edge is a tie, shorter the more it holds
  ("Distance is a function of concordancy strength between Apparents",
  Understanding_TMC p.44), and the medium is an elastic solid (TMC p.55) that
  draws in and out with the breath. The I and its negative circle the center,
  one turn per breath, on opposite sides: a monodromy "runs around" a
  singularity (TMC p.4), and the I stands between the Sombunal and the Absolute
  (TMC p.27). Nothing is placed at the center. No chance is used: the same life
  always has the same places.
"""

import gzip
import json
import math
import re
from bisect import bisect_left
from collections import defaultdict, deque
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType
from typing import TYPE_CHECKING, Any

import numpy as np

if TYPE_CHECKING:  # the static checkers read the current framework; at run time the loader finds it
    from numpy.typing import NDArray

    from Sirisys_Framework_v13_17 import ConcordancyEdge, Construct, Record, Session

    Vector = NDArray[np.float64]

# ── the recording ────────────────────────────────────────────────────────────
FORMAT = 1  # of the recording: a view refuses a later one
CYCLES = 1000  # cycles in a stretch
KEPT = 1000  # cycles whose messages are kept for the views that follow the life
HEADING = "view.json"
STRETCH = re.compile(r"^view\.(\d{6})\.jsonl\.gz$")
STATES = ("TRUE", "FALSE", "BOTH", "NEITHER", "CONFLICT")  # by the number a row gives them
COLUMNS = ("id", "n", "l", "b", "c", "d", "s", "g", "h", "x", "y", "u", "k")
TENSION_SHOWN = 9.99  # the most a tension is told as, against what its layer is asked

# ── places (N3) ──────────────────────────────────────────────────────────────
DEPTH = 0.35  # how far the breath draws the field in: the framework's BREATH_DEPTH, here of a distance
# The I's path around the center: the half-widths of its lemniscate, seen from the front
SELF = (0.21, 0.08, 0.17)
NEAR, FAR = 0.30, 0.95  # no construct is placed nearer the center, nor farther (the limit is 1: TMC p.8)
APART = 0.375  # two constructs closer than this push each other away
STEPS = 12  # of the relaxation, each cycle


def compact(value: object) -> str:
    """Write a value as the recording does: JSON, without spaces."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


# =============================================================================
# PLACES (at the top of this file)
# =============================================================================


def _hash(text: str, salt: int) -> float:
    """Return a number in [0, 1) that depends only on `text` and `salt` (FNV-1a, then mixed)."""
    v = (2166136261 ^ salt) & 0xFFFFFFFF
    for ch in text:
        v = ((v ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    v ^= v >> 15
    v = v * 2246822519 & 0xFFFFFFFF
    v ^= v >> 13
    v = v * 3266489917 & 0xFFFFFFFF
    return ((v ^ v >> 16) & 0xFFFFFFFF) / 4294967296


def _direction(text: str, salt: int) -> "Vector":
    """Return the unit vector `text` and `salt` name: where a construct without parents enters."""
    z, a = _hash(text, salt) * 2 - 1, _hash(text, salt + 7) * 2 * math.pi
    r = math.sqrt(1 - z * z)
    return np.array([r * math.cos(a), z, r * math.sin(a)])


def _self_at(phase: float, negative: bool) -> "Vector":
    """Return where the I is at `phase` of the breath; its negative, half a turn away."""
    a = phase + (math.pi if negative else 0)
    return np.array([SELF[0] * math.cos(a), SELF[1] * math.sin(2 * a), SELF[2] * math.sin(a)])


class Places:
    """Where each construct is, cycle by cycle (PLACES, at the top of this file)."""

    def __init__(self) -> None:
        """Start with nothing placed."""
        self.at: dict[str, Vector] = {}

    def _enter(self, names: list[str], parents: list[tuple[str | None, str | None]], cycle: int) -> "Vector":
        """Return where each construct starts the cycle.

        Where it was; a product, between its parents (TMC p.104); the rest,
        from outside, on a direction of their own.
        """
        was = self.at
        now: dict[str, Vector] = {}
        for name, (a, b) in zip(names, parents, strict=True):
            if name in was:
                now[name] = was[name]
                continue
            way = _direction(name, cycle)
            pa = was.get(a, now.get(a)) if a else None
            pb = was.get(b, now.get(b)) if b else None
            if pa is not None and pb is not None:
                now[name] = (pa + pb) / 2 + way * 0.05
            else:
                now[name] = way * (0.45 if name == "SYSTEM" else 0.92)
        return np.array([now[name] for name in names])

    def cycle(
        self,
        names: list[str],
        parents: list[tuple[str | None, str | None]],
        ties: list[tuple[int, int, float]],
        contraction: float,
        phases: tuple[float, float],
        cycle: int,
    ) -> "Vector":
        """Place the field as a cycle leaves it.

        `names` are its constructs (the Zero Points aside), `parents` the names
        of each one's, `ties` its edges as (source, target, strength), by their
        place in `names`, and `phases` the breath's before and after the cycle.

        Returns:
            One row per name: x, y, z.
        """
        shrink, m = 1 - DEPTH * contraction, len(names)
        p = self._enter(names, parents, cycle)
        me, negative = names.index("I::Am"), names.index("I::AmNot")
        a, b, h = (np.array(column) for column in zip(*ties, strict=True))
        length, stiff = (0.16 + (1 - h) ** 1.35) * shrink, 0.25 + h
        turn, reach = (phases[1] - phases[0]) % (2 * math.pi), APART * shrink
        tied = np.zeros((m, m))
        np.add.at(tied, (a, b), stiff)
        np.add.at(tied, (b, a), stiff)
        held = 0.35 + tied.sum(1)
        for t in range(1, STEPS + 1):
            phase = phases[0] + turn * t / STEPS
            p[me], p[negative] = _self_at(phase, False), _self_at(phase, True)
            pull = -p * 0.05  # everything tends a little to the center
            e = p[b] - p[a]
            d = np.sqrt((e * e).sum(1)) + 1e-9
            f = e * (stiff * (d - length) / d)[:, None]
            np.add.at(pull, a, f)
            np.add.at(pull, b, -f)
            g = p[None] - p[:, None]
            d2 = (g * g).sum(2)
            close = (d2 < reach * reach) & (d2 > 1e-10)  # noqa: PLR2004 — not itself
            gap = np.sqrt(np.where(close, d2, 1))
            pull -= (g * np.where(close, 0.55 * (reach - gap) / gap, 0)[:, :, None]).sum(1)
            moved = p + 0.45 * pull / (held + 0.3 * close.sum(1))[:, None]
            n = np.sqrt((moved * moved).sum(1)) + 1e-9
            moved *= np.where(n < NEAR, NEAR / n, np.where(n > FAR, FAR / n, 1))[:, None]
            moved[me], moved[negative] = p[me], p[negative]
            p = moved
        self.at = {name: p[i] for i, name in enumerate(names)}
        return p


# =============================================================================
# A LIFE, READ CYCLE BY CYCLE
# =============================================================================


@dataclass(slots=True)
class Seen:
    """What the view knows of one construct of the life."""

    id: int
    name: str
    born: int
    label: str | None = None
    parents: tuple[int, int] = (-1, -1)
    generation: int = 0
    handedness: int = 1
    crystallized: int = -1
    concluded: int = -1
    state: int = -1  # the one it crystallized in
    operand: int = 0  # times it has been an operand
    products: int = 0
    before: tuple[int, int] = (0, 0)  # operand and products, before the open stretch
    # What a crystal has left: cycle, value, each time the value changes
    left: list[int] = field(default_factory=list[int])

    def columns(self) -> tuple[object, ...]:
        """Return its entry in each of COLUMNS."""
        return (
            self.id,
            self.name,
            self.label,
            self.born,
            self.crystallized,
            self.concluded,
            self.state,
            self.generation,
            self.handedness,
            *self.parents,
            *self.before,
        )

    def crystal(self) -> list[object]:
        """Return its entry among the summary's crystals."""
        return [
            self.name,
            self.born,
            self.crystallized,
            self.concluded,
            self.state,
            self.generation,
            self.left,
        ]


def criteria_rows(result: "Record") -> list[list[object]]:
    """Return the five criteria of sirisys_measures.LifeCriteria as the view shows them.

    `result` is LifeCriteria.result(). What a life is too short to measure is left
    out; durable crystals are asked of every 1000 cycles, so only of whole ones.

    Returns:
        [name, value, limit] of each: the durable crystals must reach the limit,
        the rest must not pass it.
    """
    cost, whole = result["ms_first_last"], result["durable_per_1000"][: result["cycles"] // CYCLES]
    rows: list[list[object]] = [
        ["durable", min(whole, default=None), 1],
        ["flicker", result["flicker_share"], 0.05],
        ["population", result["constructs_trend"], 1.2],
        ["energy", result["top3_energy_trend"], 1.2],
        ["cost", cost and cost[1], cost and round(1.5 * cost[0] + 0.5, 2)],
    ]
    return [row for row in rows if row[1] is not None]


class _Words:
    """What a model said in the life, for the view."""

    def __init__(self, model: str) -> None:
        """Start with nothing said by `model`."""
        self.model, self.calls, self.failed = model, 0, 0
        self.questions: list[list[object]] = []
        self.narration: list[list[object]] = []
        self.silent: list[list[int]] = []  # [first cycle, the cycle it ended before]
        self._speaking = True

    def add(self, cycle: int, said: "Record") -> None:
        """Add a cycle's: calls, answered (those that brought an answer), question, narration."""
        self.calls += said["calls"]
        self.failed += said["calls"] - said["answered"]
        for kept, text in ((self.questions, said["question"]), (self.narration, said["narration"])):
            if text:
                kept.append([cycle, text])
        if said["answered"]:
            self._speaking = True
        elif said["calls"]:  # reached, and nothing came back
            if self._speaking:
                self.silent.append([cycle, cycle])
            self._speaking = False
        if not self._speaking:
            self.silent[-1][1] = cycle + 1

    def record(self, crystals: list[Seen]) -> "Record":
        """Return the words as the recording keeps them."""
        return {
            "model": self.model,
            "calls": self.calls,
            "fails": self.failed,
            "off": self.silent,
            "l": {c.name: c.label for c in crystals if c.label},
            "q": self.questions,
            "say": self.narration,
        }


class LifeView:
    """Reads a life for the view, cycle by cycle, and records it (at the top of this file).

    One thread calls after_cycle() and close(); whoever reads from another holds
    the same lock around both.
    """

    def __init__(
        self,
        framework: ModuleType,
        session: "Session",
        about: "Record",
        folder: Path | None = None,
        model: str | None = None,
    ) -> None:
        """Watch `session`, at its start.

        `about` describes the life in the header; `folder` is where its
        recording goes (None: kept in memory, compressed); `model` names the
        model that will speak, if one does.
        """
        self.S, self.ss, self.about, self.folder = framework, session, about, folder
        self.words = _Words(model) if model else None
        self.criteria: list[list[object]] = []
        self.places = Places()
        self.length = 0  # cycles read so far
        self.crystals: list[Seen] = []
        self.first_conflict: list[object] | None = None
        self.per_cycle: dict[str, list[int]] = {k: [] for k in ("tol", "k", "ph", "n", "a", "I")}
        self.conflicts: list[int] = []  # the cycle each was born in
        self._ids: dict[str, int] = {}  # the constructs in the field
        self._seen: dict[int, Seen] = {}  # they, their parents, and what the open stretch has seen
        self._next = 0
        self._rows: list[str] = []  # the open stretch
        self._closed: list[Path | bytes] = []
        self._messages: deque[tuple[int, str]] = deque(maxlen=KEPT)
        self._ends: list[int] = []  # the clock at the end of each cycle
        self._phase: float | None = None
        self._alive = 0  # crystals in the field
        f = session.field
        self._terminations, self._apparents = f.terminations_total, f.apparents_total
        # As the last cycle left them: the heading is read while the next one runs
        self._sealed, self._halo = self._proofs(), self._account()
        for name in f.constructs:
            self._meet(name, -1)

    # ── reading a cycle ──────────────────────────────────────────────────
    def after_cycle(
        self,
        cycle: int,
        percepts: "list[Any]",
        said: "Record | None" = None,
        criteria: list[list[object]] | None = None,
    ) -> str:
        """Read the field as `cycle` leaves it, given what it perceived and what the model said.

        `said` (with a model): calls, answered, question, narration. `criteria`:
        a new reading of them, if this cycle brings one (criteria_rows).

        Returns:
            The cycle's message.
        """
        before = dict(self._ids)
        ended = self._conclude(cycle)
        born = [self._meet(name, cycle) for name in self.ss.field.constructs if name not in self._ids]
        operations = self._operations(cycle, before)
        crystallized = self._crystallize(cycle)
        labelled = self._labels()
        row = self._row(cycle, percepts, operations)
        text = compact(row)
        self._rows.append(text)
        self._measure(row)
        for k in range(0, len(operations), 4):
            for i in operations[k : k + 2]:
                if i >= 0:
                    self._seen[i].operand += 1
        if self.words and said:
            self.words.add(cycle, said)
        self.criteria = criteria or self.criteria
        self._sealed, self._halo = self._proofs(), self._account()
        self._ends.append(self._ticks(self.ss.clock.T))
        self.length = cycle + 1
        message = compact(
            {
                "type": "cycle",
                "cycle": cycle,
                "born": [
                    [s.id, s.name, s.born, s.generation, s.handedness, *s.parents]
                    for s in (*(self._start() if cycle == 0 else ()), *born)
                ],
                "crystallized": [[s.id, s.state] for s in crystallized],
                "concluded": ended,
                "labels": [[s.id, s.label] for s in labelled],
                "said": said,
                "criteria": criteria,
                "halo": self._halo,
                "ledger": self._sealed,
            }
        )
        message = f'{message[:-1]},"row":{text}}}'
        self._messages.append((cycle, message))
        if self.length % CYCLES == 0:
            self._close_stretch()
        return message

    def _start(self) -> list[Seen]:
        """Return what the field held before its first cycle."""
        return [s for s in self._seen.values() if s.born < 0]

    @staticmethod
    def _ticks(time: "tuple[int, int] | list[int]") -> int:
        """Return an internal time as one number."""
        return time[0] * 10**9 + time[1]

    def _meet(self, name: str, cycle: int) -> Seen:
        """Take a construct that has appeared in the field."""
        c: Construct = self.ss.field.constructs[name]
        seen = Seen(self._next, name, cycle, handedness=c.chirality)
        self._ids[name], self._seen[seen.id] = seen.id, seen
        self._next += 1
        if self.S.is_conflict_construct(c):
            self.conflicts.append(cycle)
            self.first_conflict = self.first_conflict or [cycle, name]
        return seen

    def _conclude(self, cycle: int) -> list[int]:
        """Let go of what concluded in the cycle.

        Returns:
            Their numbers (those born and concluded within it were never met).
        """
        f = self.ss.field
        new = f.terminations_total - self._terminations
        self._terminations = f.terminations_total
        ended: list[int] = []
        for proof in f.termination_log[-new:] if new > 0 else ():
            i = self._ids.pop(str((proof.meta or {}).get("name")), None)
            if i is not None:
                seen = self._seen[i]
                seen.concluded = cycle
                self._alive -= seen.crystallized >= 0
                ended.append(i)
        return ended

    def _operations(self, cycle: int, before: dict[str, int]) -> list[int]:
        """Return the cycle's [::] operations, and give each product its parents."""
        out: list[int] = []
        for op in self.ss.concordancy.ops_log:  # read only
            if op.get("cycle") != cycle:
                continue
            x, y, z = (self._ids.get(op[k], before.get(op[k], -1)) for k in ("x", "y", "z"))
            product = self._seen.get(z)
            if product is not None and product.born == cycle and product.generation == 0:
                parents = [self._seen[i] for i in (x, y) if i >= 0]
                product.parents = (x, y)
                product.generation = 1 + max((p.generation for p in parents), default=0)
                for i in {p.id for p in parents}:
                    self._seen[i].products += 1
            out += (x, y, z, STATES.index(str(op["state"]).upper()))
        return out

    def _crystallize(self, cycle: int) -> list[Seen]:
        """Mark what crystallized in the cycle and is still in the field."""
        f = self.ss.field
        names, self._apparents = f.apparents_since(self._apparents), f.apparents_total
        formed: list[Seen] = []
        for name in names:
            c = f.constructs.get(name)
            if c is None or c.crystal_state is None or name not in self._ids:
                continue
            seen = self._seen[self._ids[name]]
            seen.crystallized, seen.state = cycle, STATES.index(c.crystal_state.name)
            self._alive += 1
            self.crystals.append(seen)
            formed.append(seen)
        return formed

    def _labels(self) -> list[Seen]:
        """Take the labels a model has given since the last cycle (an approach's is its question)."""
        if not self.words:
            return []
        new: list[Seen] = []
        for name, i in self._ids.items():
            c, seen = self.ss.field.constructs[name], self._seen[i]
            if c.label and seen.label is None and not name.startswith("SOMBUNAL"):
                seen.label = c.label
                new.append(seen)
        return new

    def _strength(self, e: "ConcordancyEdge") -> float:
        """Return how much an edge holds, as ConcordancyField.edge_holds measures it."""
        framework, f = self.S, self.ss.field
        if e.state == framework.TetraState.BOTH:
            return e.weight
        if f.constructs[e.tgt].layer == framework.Layer.APPARENT:
            return e.weight * math.exp(
                -framework.InternalClock.DECAY * (f.breaths - e.born_breath - e.repaired)
            )
        return float(e.weight * self.ss.clock.tension(e.born_at))

    def _breaths_left(self, into: "list[ConcordancyEdge]") -> int:
        """Return, in tenths, the breaths a crystal's support has left; -1 while a BOTH edge holds it."""
        framework = self.S
        both = framework.TetraState.BOTH
        if any(e.state == both and e.weight >= framework.BOTH_FLOOR for e in into):
            return -1
        left: list[float] = [
            math.log(self._strength(e) / framework.APPARENT_FLOOR) / framework.InternalClock.DECAY
            for e in into
            if e.state != both and e.weight > 0
        ]
        return round(max([0, *left]) * 10)

    def _values(self) -> list[int]:
        """Return the field's constructs as a row gives them: id, layer, state, value."""
        framework, f = self.S, self.ss.field
        tension, _, _ = self.ss.cussive._tension_and_admission(f, self.ss.clock)  # noqa: SLF001  # pyright: ignore[reportPrivateUsage]
        lowered = f.tolerance * (1 - framework.BREATH_DEPTH * f.contraction)
        states = f.dominant_states(f.constructs)
        into: defaultdict[str, list[ConcordancyEdge]] = defaultdict(list)
        for e in f.edges:
            into[e.tgt].append(e)
        out: list[int] = []
        for name, c in f.constructs.items():
            i, layer = self._ids[name], c.layer.value
            if name in framework.ANCHORS:
                value = 0
            elif c.layer == framework.Layer.APPARENT:
                value, seen = self._breaths_left(into[name]), self._seen[i]
                if seen.crystallized >= 0 and (not seen.left or seen.left[-1] != value):
                    seen.left += (self.length, value)
            else:
                low = c.layer == framework.Layer.UMBRA_0
                asked: float = (framework.THRESHOLD_UNIT_1 if low else framework.THRESHOLD_APPARENT) * lowered
                value = round(100 * min(TENSION_SHOWN, tension.get(name, 0) / asked))
            out += (i, layer, STATES.index(states[name].name), value)
        return out

    def _edges(self) -> list[int]:
        """Return the field's edges as a row gives them: source, target, state, strength, progress."""
        both, quantum = self.S.TetraState.BOTH, self.S.TetralemmaEngine.EXCHANGE_QUANTUM
        out: list[int] = []
        for e in self.ss.field.edges:
            if e.src in self._ids and e.tgt in self._ids:
                gone = round(100 * min(1, e.weight * e.both_age / quantum)) if e.state == both else 0
                strength = round(100 * min(1, self._strength(e)))
                out += (self._ids[e.src], self._ids[e.tgt], STATES.index(e.state.name), strength, gone)
        return out

    def _place(self, cycle: int, constructs: list[int], edges: list[int]) -> list[int]:
        """Return where each construct of the row is (the Zero Points, at 0: they are not drawn)."""
        f, zero = self.ss.field, self.S.ZERO_POINTS
        names = [n for n in f.constructs if n not in zero]
        at = {self._ids[n]: i for i, n in enumerate(names)}

        def name_of(i: int) -> str | None:
            return self._seen[i].name if i >= 0 else None

        lineage = [self._seen[self._ids[n]].parents for n in names]
        ties = [
            (at[a], at[b], strength / 100)
            for a, b, strength in zip(edges[::5], edges[1::5], edges[3::5], strict=True)
            if a in at and b in at and a != b
        ]
        phase = f.breath_phase
        placed = self.places.cycle(
            names,
            [(name_of(a), name_of(b)) for a, b in lineage],
            ties,
            f.contraction,
            (phase if self._phase is None else self._phase, phase),
            cycle,
        )
        self._phase = phase
        out: list[int] = []
        for i in constructs[::4]:
            out += (round(200 * float(v)) for v in placed[at[i]]) if i in at else (0, 0, 0)
        return out

    def _row(self, cycle: int, percepts: "list[Any]", operations: list[int]) -> "list[Any]":
        """Return the cycle's row (THE RECORDING)."""
        f = self.ss.field
        constructs, edges = self._values(), self._edges()
        breath = [
            round(f.contraction * 1000),
            round(f.breath_phase * 1000),
            f.breaths,
            round(f.tolerance * 1000),
        ]
        perceived = [self._ids[p["tgt"]] for p in percepts if p["tgt"] in self._ids]
        oscillating = [
            self._ids[n]
            for n, c in f.constructs.items()
            if n not in self.S.ANCHORS and f.compute_existence_mode(c) == "LEMNISCATE"
        ]
        places = self._place(cycle, constructs, edges)
        return [breath, constructs, edges, operations, perceived, oscillating, places]

    def _measure(self, row: "list[Any]") -> None:
        """Add the cycle to the summary's series."""
        (contraction, phase, _, tolerance), constructs = row[0], row[1]
        me = constructs[::4].index(self._ids["I::Am"])
        now = {
            "tol": tolerance,
            "k": contraction,
            "ph": phase,
            "n": len(constructs) // 4,
            "a": self._alive,
            "I": constructs[4 * me + 2],
        }
        for key, value in now.items():
            self.per_cycle[key].append(value)

    def _proofs(self) -> tuple[int, str]:
        """Return how many proofs the ledger holds, and its head."""
        ledger = self.S.get_ledger()
        return ledger.count, ledger.head[:16]

    def _account(self) -> list[float]:
        """Return where the Halo of Umbrage has taken what dissolved: banked, repaired, to the [00]."""
        f = self.ss.field
        return [round(v, 2) for v in (f.halo_total, f.halo_repaired, f.halo_to_null)]

    # ── the recording ────────────────────────────────────────────────────
    def _table(self) -> str:
        """Return the open stretch's constructs, by columns."""
        first = self.length - len(self._rows)
        here = [s for s in self._seen.values() if s.concluded < 0 or s.concluded >= first]
        wanted = {s.id for s in here} | {p for s in here for p in s.parents if p >= 0}
        columns = zip(*(self._seen[i].columns() for i in sorted(wanted)), strict=True)
        return compact(dict(zip(COLUMNS, map(list, columns), strict=True)))

    def _packed(self) -> bytes:
        """Return the open stretch, compressed."""
        return gzip.compress(("\n".join((self._table(), *self._rows)) + "\n").encode(), 6, mtime=0)

    def _close_stretch(self) -> None:
        """Put the open stretch away, and forget what the field no longer holds."""
        data = self._packed()
        if self.folder is None:
            self._closed.append(data)
        else:
            path = self.folder / f"view.{len(self._closed):06d}.jsonl.gz"
            path.write_bytes(data)
            self._closed.append(path)
        self._rows = []
        alive = [self._seen[i] for i in self._ids.values()]
        kept = {s.id for s in alive} | {p for s in alive for p in s.parents if p >= 0}
        self._seen = {i: s for i, s in self._seen.items() if i in kept}
        for seen in self._seen.values():
            seen.before = (seen.operand, seen.products)
        self._write_heading()

    def _write_heading(self) -> None:
        """Write view.json, if the life has a folder: whole, or not at all."""
        if self.folder is not None:
            part = self.folder / f"{HEADING}.tmp"
            part.write_text(self.heading(), encoding="utf-8")
            part.replace(self.folder / HEADING)

    def heading(self) -> str:
        """Return the life's heading so far: the header, the summary and the words."""
        proofs, head = self._sealed
        known = {"cycles": self.length, "head": head, "proofs": proofs}
        header = {"strata_life": FORMAT, **self.about, **known, "model": self.words and self.words.model}
        summary = {
            **{k: self.about.get(k) for k in ("stream", "framework", "profile", "percepts")},
            "len": self.length,
            "head": known["head"],
            "proofs": known["proofs"],
            "crit": self.criteria,
            "cf": self.first_conflict,
            "cfb": self.conflicts,
            "cr": [c.crystal() for c in self.crystals],
            **self.per_cycle,
            "halo": self._halo,
        }
        words = self.words.record(self.crystals) if self.words else None
        return "[\n" + ",\n".join(map(compact, (header, summary, words))) + "\n]\n"

    def stretch(self, j: int) -> bytes | None:
        """Return stretch `j`, compressed: a closed one, or the open one as far as it goes; None beyond."""
        if 0 <= j < len(self._closed):
            closed = self._closed[j]
            return closed if isinstance(closed, bytes) else closed.read_bytes()
        return self._packed() if j == len(self._closed) and self._rows else None

    def since(self, cycle: int) -> list[str] | None:
        """Return the messages of the cycles after `cycle`, in order; None if they are no longer kept."""
        missing = self.length - 1 - cycle
        if missing <= 0:
            return []
        if missing > len(self._messages):
            return None
        return [text for c, text in self._messages if c > cycle]

    def proofs(self, i: int, most: int = 20) -> "Record | None":
        """Return what a construct of the field keeps of its proofs; None if it is not in the field.

        Returns:
            How many it has received, and its last ones: the cycle and the relation of each.
        """
        seen = self._seen.get(i)
        if seen is None or self._ids.get(seen.name) != i:
            return None
        c = self.ss.field.constructs[seen.name]
        last = [[bisect_left(self._ends, self._ticks(p.time)), p.relation] for p in c.proof_chain[-most:]]
        return {"total": c.proofs_total, "last": last}

    def close(self) -> None:
        """Close the recording: the open stretch, however short, and the heading (nothing, if never lived)."""
        if not self.length:
            return
        if self._rows:
            self._close_stretch()
        else:
            self._write_heading()

    def write_to(self, folder: Path) -> None:
        """Write a recording kept in memory, once closed, in a run folder."""
        for j, data in enumerate(self._closed):
            if isinstance(data, bytes):
                (folder / f"view.{j:06d}.jsonl.gz").write_bytes(data)
        self.folder = folder
        self._write_heading()


# =============================================================================
# THE LIVES A FOLDER OF RUNS KEEPS
# =============================================================================


def saved_lives(runs: Path) -> "list[Record]":
    """List the run folders in `runs`, the latest first.

    Returns:
        For each: its name, the files a view reads, and the recording's header (None without one).
    """
    lives: list[Record] = []
    for folder in sorted((p for p in runs.iterdir() if p.is_dir()), reverse=True) if runs.is_dir() else ():
        files = sorted(p.name for p in folder.iterdir() if readable(p.name))
        if "ledger.jsonl" not in files:
            continue
        header: Record | None = None
        if HEADING in files:
            with (folder / HEADING).open(encoding="utf-8") as f:
                f.readline()
                header = json.loads(f.readline().rstrip().rstrip(","))
        lives.append({"run": folder.name, "files": files, "header": header})
    return lives


def readable(name: str) -> bool:
    """Return whether a run's file is one a view reads."""
    return name in {HEADING, "ledger.jsonl", "state.json", "answers.jsonl", "criteria.json"} or bool(
        STRETCH.match(name) or re.match(r"^ledger\.\d{6}\.jsonl\.gz$", name)
    )
