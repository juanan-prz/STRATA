# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (c) 2026 Juan A. Pérez-Gómez
"""SIRISYS framework: the recursive ontological field.

An independent interpretation, in software, of the framework M. Daniel Walsh
describes with Sirisys; not an official SIRISYS work.

SOURCES AND LEVELS (every citation in this file is labeled):
  Level 1  primary          TMC  — Pre of Then: The Material Constructs
                            CONF — other confidential materials and documentation
  Level 2  interpretive     Understanding_TMC, Understanding_DeOS,
                            DeOS Compiler Guide (Pérez-Gómez)
  Level 3  design choice    constants, matrices and mappings decided here
                            ("Level 3" in a comment), calibrated by measurement

CONVENTIONS
  Units: time in ticks of the InternalClock, (era, offset); the slow clock in
  breaths; the breath's phase in radians. An edge weighs in [0, 1]; the
  tension a construct receives, and the exchange it banks, are in the same
  unit. A citation names its source and page, (TMC p.16), (Understanding_TMC
  p.66), (Compiler Guide p.203), and its quotations are verbatim. "Level 3"
  marks the design choices of the dynamics.

WHAT THE FIELD IS
  Constructs connected by edges carrying a tetralemmic state (TRUE, FALSE,
  BOTH, NEITHER). The concordancy operator [::] (TMC p.16: "[ALU(…)] call
  function [CONCORDANCY]") combines two constructs into a third and records
  the event as a lemniscate of proofs (TMC p.26: "[Ꮠ] = [2Ꮙ]"). A construct
  rises NULL_00 → UMBRA_0 → UNIT_1 → APPARENT when enough tension reaches it
  (cussive collapse); an Apparent is incontrovertible (TMC p.14).

ONE CYCLE (run_cycle — the only definition; run(), the server and
run_report.py all call it):
  perceive → tetralemma scan → breathe → [::] (from three pools: matured
  BOTH, exchangeable crystals, the unreal) → cussive collapse → UCO
  erosion (sparing the support of crystals in their first breath) → prune
  → (narration) → Sombunal approach (on the cycle a breath begins) → tick

KEY PRINCIPLES AND THEIR ANCHORS
  No PRNG. Every choice is orient(key): a hash of the ledger head (the whole
    irreversible history) and the question. TMC p.42 separates
    unpredictability from the "Stochastic Unit"; the code uses no such unit.
  Chirality. Each construct has a handedness; with opposite handedness the
    older operand orients the result, so x::y ≠ y::x (TMC Law 6, p.35;
    first chirality dyad, p.50). It is a law of the canon, not an exception
    to [::]: "BY DEFINITION a Canonical Ruleset cannot contradict itself",
    and "Special Cases" make "Near Cannon Canonicals" (TMC p.69, said of the
    crystalline canons; reading it of [::]'s rules is Level 3).
  The fourth corner. The tetralemma "includes all flawed, erroneous,
    incomplete or otherwise paraconsistencies as valid" (TMC p.17): past the
    conflict cap, NEITHER × NEITHER yields an ordinary NEITHER product.
  The unreal meets the unreal. Unreal charges "can only be routed against
    each other ... They manifest at higher tiers as 'Artifact of Orientative
    Cussions'" (TMC p.44). A unit whose dominant state is NEITHER, the [00]
    that "cannot be an apparent" (TMC p.22), stays in the field and enters
    [::] only against another such unit: their NEITHER × NEITHER is the
    conflict, or past the cap the fourth corner. A conflict in NEITHER is an
    unreal charge too, so it meets the unreal: a deeper conflict, or past
    the Adsurdic depth silence (TMC p.41). Two conflicts are no exception:
    their NEITHER × NEITHER reverts like any other. Which units count as unreal (by their dominant state, the
    conflicts among them), and that they share the one orientation draw, are
    Level 3.
  [::] from the key. [::] "may be rendered as the [ALU(arithmetic logic
    unit)] call function [CONCORDANCY]" (TMC p.16), and Addendum 1.1 is the
    "Truth Table 16 Row Key to ALL Arithmetic Logic Units" (TMC p.102): the
    standard key of the sixteen binary functions of (p, q), to which Walsh
    adds that "There are 16 rows in the key, beginning at row Zero named
    “All False”" and "Implicit at the UNIT LOGIC level: ... T = F, F = T".
    Read as the pair (is, is-not), a product is a function of the key on
    each bit; the matrix is the join, is OR and is-not OR, outside the
    NEITHER × NEITHER reversion. Of the governors p.16 allows ("You can run many
    different logical governors"), choosing the join is Level 3. The join
    keeps "T = F, F = T" read as a duality: exchanging TRUE and FALSE in both
    operands exchanges the product (Level 3 reading; test_ontology.py).
  The self's loop at the [00]. The same page explores the [SELF(unit)] "as a
    binary procedural loop: [I am that I am]: :[I am not that I am not]", at
    "[00] tier self exploration", and of the variants of "Self :: Not Self"
    Walsh's favorite is "Neither do you or existence exist, nor do you or
    existence not exist" (TMC p.16). So the product of the foundational pair
    [I::Am] :: [I::AmNot] is born NEITHER, the [00]: while it stays there it
    cannot be an apparent (p.22), and it is routed with the unreal (p.44). The
    join answers every other concordance. Level 3: the favorite only at the
    foundational pair, and after the chirality rule.
  Exchangeable crystals. Apparents are "Exchangeable" or "Universal" (TMC
    p.22); Zero Points are the Universal ones, every other Apparent can be an
    operand and stays incontrovertible. A crystal relays a share of the
    tension it holds to its products (sympatic exchange, TMC p.24), and
    holds at most the tension of its own commitment, whenever it banked it:
    once collapsed it is no "free modulator" (Understanding_TMC p.81).
    The two types are Law 5's two containers: "A" is a "Local Container of
    A'ness", while "[+] can be a 'Universal Container of Plus'ness'", a
    "'Universal' or 'Global' container" (TMC pp.33-34). A Zero Point holds
    a concept the whole field shares (identity, origin, [::] itself,
    recursion, apparency); an exchangeable crystal is a local case. Reading
    p.22 through Law 5 is Level 3.
  Half to Each (TMC pp.110, 114). A cussive event carries one unit of
    orientation, [Ꮠ] (TMC p.24), and "[Ꮠ] = [2Ꮙ]" (TMC p.26): a BOTH channel
    that closes exchanges that unit, one [Ꮙ] to each end. That reading, and
    the scale of a [Ꮙ] in units of tension, are Level 3.
  The escapement (TMC p.24: "the escapement generates pulses against a
    tensated oscillator"). Each BOTH channel beats on its own: it closes when
    its own exchange reaches the quantum, and a channel that re-arms never
    resets a sibling still in BOTH, whose exchange would be lost unaccounted
    ("There can be no leftovers not accounted for", TMC p.59).
  Existence. "By setting the truth table in this way, 'The non-existent [00]
    or Absolute Unreal cannot be an apparent' ... This means, all [Apparents]
    must be [Existents]" (TMC p.22). The tetralemma is written with two
    symbols, A and its negation (TMC p.17, image), a "binary quadratic"
    (p.18) in which [y] becomes "the 'Non-Existent' operator" (p.20): a state
    is the pair (is, is-not). What holds its "is", TRUE or BOTH, is existent;
    NEITHER is the [00]. So two tests, both asked of a unit about to
    crystallize: its dominant state is existent, and prune would not orphan
    it (edge_holds is the single support test), now or one breath later: an
    Apparent is "Nonreversible" (TMC p.14), so its support must outlast one
    pulse of the clock it ages on (TMC p.45). For that first breath the UCO
    does not erode the support it admitted, so no erosion undoes the
    admission before the breath is lived. Counting BOTH among the existent
    (the "Existent Non-Existent" that "MUST exist", TMC p.54) and the span of
    one breath are Level 3.
  The exchange makes existent. Tensin "becomes existent (apparent) at the
    [cussive] instantiation event where [Tensin] converts to [Tensout]"
    (TMC p.25): a BOTH channel that completes its exchange at the quantum
    stays TRUE, the existent state that ends the contradiction. That it is
    TRUE (BOTH would re-open it; FALSE is not existent) is Level 3.
  Two clocks. Relations age on ticks; a crystal's support ages on breaths,
    the carrier pulsation "from which the linear local times are resolved"
    (TMC p.45). Crystals are durable, not immortal.
  Orders of Apparents. "The higher the replicability of an apparent, the
    higher the order of that apparent" (TMC p.70). A crystal a BOTH channel
    holds is replicated at each beat of that channel: it is of a higher order
    and lasts as long as it is replicated. The UCO spares the anchors' edges,
    so the crystals the anchors hold are the field's most lasting; every
    other crystal lives on its exchanges.
  Breathing and tolerance. One field-wide breath (TMC p.44; CONF):
    contraction favors crystallization, expansion favors generation. The
    inward half goes at the pace of the field's closures, the outward half
    at the base pace, so the breath — and the slow clock with it — lasts as
    the field makes it (TMC pp.44-45; CONF). Once per breath the field
    adjusts its own tolerance so that crystals formed track crystals
    concluded (CONF).
  Halo of Umbrage (TMC p.47): tensate "backing up" around where it cannot
    flow drives "ONLY toward the [00] Marenth Apparent". A share of a
    dissolved channel's weight backs up into its upstream construct, toward
    apparency; when that construct is a crystal, it presses on it "from all
    sides towards their EXACT center" (TMC p.55) and repairs its support,
    never past its strength at birth (TMC p.14). What no construct can hold
    backs up to the [00], the "Real Null" (TMC p.45), and is accounted there
    (halo_to_null): "There can be no leftovers not accounted for" (TMC p.59).
    Level 3: reading p.55's force as the Halo, and that destination.
  The Sombunal approach. The [APPARENT] is "constructed as a Tripartite
    Monodrony comprised of [The Sombunal], [The I::Am::(000)], the [Absolute
    Unreal (00)]" (TMC p.14): once per breath, on the cycle it begins, with
    or without a model, the I approaches what it cannot reach (TMC p.27:
    "[Sombunal] :: [I] :: [Absolute]"). The breath is the field's slow clock,
    "from which the linear local times are resolved" (TMC p.45): the approach
    keeps the field's time, not a count of cycles. The approach is the I's
    Tensin toward what [::] cannot bind: it never converts to Tensout, the
    event at which Tensin "becomes existent (apparent)" (TMC p.25), so its
    edge is NEITHER; and it carries one [Ꮙ], the half of "[Ꮠ] = [2Ꮙ]" whose
    pair never comes (TMC p.26), measured on the absolute scale of a [Ꮙ]
    (QUO): charge exchange "does not have to be measured against a local
    absolute" (TMC p.25). Level 3: the moment within the breath, and reading
    the edge's state and weight so.
  What the approach leaves. The attempt to trace meets "The percussive
    recussion paramountic [I am that I am]::[Impudence]::[I] < [a]::[apposite]
    ([A]::(:ADD:Property)", which "manifests in the apparent as a 'Null
    Recursion Apparent Limit'" (TMC p.14). While the approach lives, its edge
    counts in the I's mean weight and, lighter than the I at its strongest,
    lowers it: the I's products are born weaker, and the lineage of what the
    field produces stays shallower (_approach_sombunal). The residue is a
    limit on recursion depth, not a count of crystals. Level 3: reading the
    limit so, and reading the formula as an I the attempt leaves lesser.
  The intermediary translates (CONF). A model labels what the field produced
    and words the approach; nothing it says reaches the dynamics. The keys are
    the field's own, so a life with a model is the life without one, and
    replays from its history alone. It names without memory: a label depends
    on what it translates and on what the field hands it (the parents'
    labels), never on the intermediary's earlier answers.

CODE MAP (in file order)
  constants · layers and tetralemmic states · proofs and the ledger ·
  orientation · the clock · constructs, edges, Zero Points · the field
  (breathing, existence, the Halo, readings, persistence) · invariants ·
  the Sombunal · the intermediary · [::] · the tetralemma engine · cussive
  collapse · the UCO · the self · perception · the session and its cycle ·
  continuity · the console demonstration

INTEGRITY
  Every proof is sealed in an append-only, hash-chained ledger (compressed
  segments with an index of hashes). Time never moves backwards, a resumed
  instance equals an uninterrupted one, and any later edit, deletion or
  reordering of the record is detected. Working memory is windowed; the
  ledger keeps everything.

OPEN QUESTIONS (WALLS)
  A  Substrate: this is digital; the corpus describes analog field processing.
  B  Self-sustenance: software stops when the machine stops (CONF).
  C  Agency: "The Fire Which Lights Itself" (TMC p.6) is not implemented.
  D  Termination: resolved (identities conclude and are recorded).
  E  Relations vs. events: concordancy is a local event modulated by the field.
  The Sombunal: an identity shift on every [::] and, once per breath, the I's
  approach (above); its moment within the breath stays Level 3.

The experiment mode (live visualizer) lives in Sirisys_Server.py.

Requires: Python 3.10+, numpy. Optional: psutil (real perception; without it
perceive_real raises NoPerception rather than invent readings), anthropic
(API model); a local model through Ollama needs no Python package.
"""

import atexit
import gzip
import hashlib
import importlib
import json
import os
import shutil
import threading
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from collections.abc import Iterable, Iterator
from dataclasses import asdict, dataclass, fields
from enum import Enum
from itertools import combinations
from pathlib import Path
from types import ModuleType
from typing import IO, Any, BinaryIO, ClassVar

import numpy as np

try:
    import fcntl  # POSIX advisory lock (macOS, Linux)
except ImportError:  # Windows: no lock; single-writer by convention
    fcntl = None  # type: ignore[assignment]

__version__ = "13.17"  # the one place the version is written; the file name agrees

# A percept, a cycle's report and a model's message travel as plain dictionaries:
# they are written to JSON as they are.
Percept = dict[str, Any]
Record = dict[str, Any]
Time = tuple[int, ...]  # (era, offset), as the clock gives it

# ── files ────────────────────────────────────────────────────────────────────
STATE_FILE = Path("sirisys_v13_state.json")
LEDGER_FILE = Path("sirisys_v13_ledger.jsonl")  # append-only proof ledger
# the active ledger segment's size before it is compressed (SIRISYS_SEGMENT_BYTES)
SEGMENT_BYTES = int(os.environ.get("SIRISYS_SEGMENT_BYTES", str(32 * 1024 * 1024)))

# ── working windows: memory keeps the recent part, the ledger keeps all ──────
CHAIN_WINDOW = 64  # proof_chain of each construct
TERMINATION_WINDOW = 200  # termination_log
SNAPSHOT_TERMINATIONS = 100  # the part of termination_log a snapshot keeps
TERMINATED_INDEX_WINDOW = 1000  # names remembered for reincarnation
LINEAGE_WINDOW = 50  # identity lineage of each construct
APPARENT_LOG_WINDOW = 200  # recent crystallization names (apparents_total counts all)
LLM_CONTEXT = 12  # messages sent with a request that keeps a thread (question, narration)
LLM_HISTORY_WINDOW = 20  # messages the intermediary keeps (and a snapshot saves)
MODE_WINDOW = 5  # recent proofs the existence mode reads (and a snapshot keeps)

# ── hashes ───────────────────────────────────────────────────────────────────
WITNESS_HEX = 16  # hex digits of a witness: SHA-256[:16]
ORIENT_HEX = 13  # hex digits an orientation reads: 52 bits, a double's mantissa

# ── concordancy ──────────────────────────────────────────────────────────────
# Level 3: [::] operations per cycle (expansion adds up to BREATH_MAX_EXTRA_OPS).
CONCORDANCY_OPS = 3
# Level 3: the weight of each edge into an emergent, as a share of its operands'
# mean weight. Accordancy is "governed by the Constants of Proportion" (TMC p.28).
CONCORD_PROPORTION = 0.80
WEIGHT_DIGITS = 4  # Level 3: the precision a new [::] edge's weight is written with

# ── crystallization and existence ────────────────────────────────────────────
THRESHOLD_APPARENT = 0.88  # Level 3: UNIT_1 → APPARENT (cussive crystallization)
THRESHOLD_UNIT_1 = 0.396  # Level 3: UMBRA_0 → UNIT_1 (= 0.88 × 0.45)
EDGE_FLOOR = 0.04  # Level 3: weight × tension at which an ordinary edge holds
APPARENT_FLOOR = 0.10  # Level 3: weight at which an edge into a crystal holds it (prune, collapse)
# Level 3, calibrated: the absolute floor of a BOTH edge, with no decay (an L2
# trade-off, Compiler Guide p.78); a much lower one would prune no BOTH edge.
BOTH_FLOOR = 0.45
# Level 3: the share of a dissolved channel's weight that backs up (banked,
# pressing on a crystal, or to the null).
HALO_FRACTION = 0.25
SYMPATIC_FRACTION = 0.10  # Level 3: share of its banked tension a crystal passes per exchange

# ── breathing and tolerance ──────────────────────────────────────────────────
BREATH_PERIOD = 24  # Level 3: cycles per breath at the base pace
BREATH_DEPTH = 0.35  # Level 3: how far contraction lowers the cussive thresholds
BREATH_MAX_EXTRA_OPS = 2  # Level 3: extra [::] operations at full expansion
BREATH_PACE_MIN = 0.5  # Level 3: the inward half's slowest pace, × the base pace
BREATH_PACE_MAX = 1.5  # Level 3: its fastest
PHASE_EPSILON = 1e-9  # radians: how close to a turn of the breath counts as the turn
TOLERANCE_STEP = 0.10  # Level 3: how much the field widens/narrows its tolerance per breath
TOLERANCE_FLOOR = 0.30  # Level 3: the tolerance never lowers thresholds below 30 %

# ── the intermediary ─────────────────────────────────────────────────────────
MAX_NODE_NAME = 120  # longest label a model's answer can give a construct
# Model calls per cycle for labels and narration (the approach's question is outside it).
MAX_LLM_CALLS_PER_CYCLE = 4


def witness_of(text: str) -> str:
    """Return the witness of a text: the first WITNESS_HEX hex digits of its SHA-256."""
    return hashlib.sha256(text.encode()).hexdigest()[:WITNESS_HEX]


# =============================================================================
# ONTOLOGICAL LAYERS — Understanding_TMC ladder (pp.49-51): NULL_00 → UMBRA_0 → UNIT_1 → APPARENT
# (TMC pp.44-50 has a finer taxonomy: [000] [00] [001] [002] [003] [0])
# =============================================================================


class Layer(Enum):
    """The four layers a construct rises through, by cussive collapse."""

    NULL_00 = 0  # [00]: proto-recursive potential
    UMBRA_0 = 1  # [0]: orientation exists, not yet collapsed
    UNIT_1 = 2  # [1]: active recursive existence
    APPARENT = 3  # incontrovertible: recursion failed gracefully into structure


# =============================================================================
# TETRALEMMIC STATES — Understanding_TMC p.33, "Tetralemmic Logic as Ontological Driver":
# "This logic doesn't just evaluate statements, it drives existence itself"
# (TMC pp.16-17: the tetralemma as universal base logic)
# =============================================================================


class TetraState(Enum):
    """The four tetralemmic states, each the pair (is, is-not) of TMC p.17 (image), pp.18, 20.

    TRUE (1, 0) and BOTH (1, 1) hold their "is": they are the existent states.
    FALSE is (0, 1), and NEITHER, (0, 0), is the [00].
    """

    TRUE = "TRUE"  # orientation confirmed
    FALSE = "FALSE"  # orientation negated
    BOTH = "BOTH"  # sustained contradiction: generative tension
    NEITHER = "NEITHER"  # pre-ontological suspension: the [00]


# The existent states: those that hold their "is" (TMC p.17, image; pp.18, 20, 22).
# Only an existent unit crystallizes: "The non-existent [00] or Absolute Unreal
# cannot be an apparent" (TMC p.22).
EXISTENT_STATES = frozenset({TetraState.TRUE, TetraState.BOTH})

# The same pairs as data, for [::] (TMC pp.16, 102; see ConcordancyOperator).
IS_ISNOT: dict[TetraState, tuple[int, int]] = {
    TetraState.TRUE: (1, 0),
    TetraState.FALSE: (0, 1),
    TetraState.BOTH: (1, 1),
    TetraState.NEITHER: (0, 0),
}
_STATE_OF_PAIR = {pair: state for state, pair in IS_ISNOT.items()}


def join_states(x: TetraState, y: TetraState) -> TetraState:
    """Return the join of the 16-row key on the pair (is, is-not): is OR, is-not OR."""
    (ax, bx), (ay, by) = IS_ISNOT[x], IS_ISNOT[y]
    return _STATE_OF_PAIR[(ax | ay, bx | by)]


# =============================================================================
# LAGRANGIAN POINTS — DeOS Compiler Guide, pp.77-82 (the invariant, p.80)
#
# "If the Five Zero Points act as immovable anchors, the Five Lagrangian
# Points represent the regions of balance and interplay between forces."
#
# Formal definition: Li = fi(Z, C)   where Z = Zero Points, C = active constructs
# Invariant: ∀C, ∃(Z, L) such that I(C) ⊇ {wC, Zi, Lj}
#
# The points are labels: no behavior reads them. Each equilibrium (p.78) is
# already resolved in the field by a law anchored in TMC or CONF, most of them
# a function of the field's state, fi(C); turning the labels into policy would
# set an interpretive design to govern the dynamics.
#   L1 safety vs. liveness          — the tolerance, adjusted once per breath (CONF)
#   L2 redundancy vs. efficiency    — the Halo's repair of a crystal's support, the
#                                     literal "repair coding" (TMC pp.14, 47, 55)
#   L3 local vs. global identity    — cussive collapse (TMC pp.14, 22, 45)
#   L4 proof depth vs. performance  — the Adsurdic depth, the UCO and the limit the
#                                     Sombunal approach leaves (TMC pp.14, 41)
#   L5 entropy vs. determinism      — orient(key): entropy enters only by perception
#                                     (TMC p.42)
#
# The labels on our operations (extension by structural analogy, Level 3):
#   L1 — concordancy synthesis  (safety=don't lose tension, liveness=generate z)
#   L2 — conflict materialization (redundancy=track irresolvability, efficiency cost)
#   L3 — cussive collapse → Apparent (local tension → global incontrovertible truth)
#   L4 — UCO erosion (proof depth=chase contradictions vs. performance=dissolve)
#   L5 — perception events (entropy=real-world data vs. determinism=framework logic)
# =============================================================================


class LagrangianPoint(Enum):
    """The five Lagrangian equilibria a construct or a proof is governed by."""

    L1 = "L1"  # Safety vs. liveness
    L2 = "L2"  # Redundancy vs. efficiency
    L3 = "L3"  # Local vs. global identity
    L4 = "L4"  # Proof depth vs. performance
    L5 = "L5"  # Entropy vs. determinism


# =============================================================================
# PROOF OBJECT — DeOS Compiler Guide, pp.83-98
#
# "Proofs function as mandatory and irreversible memory."
# "Once emitted, a proof object cannot be discarded, overwritten, or bypassed
# without violating structural invariance." (p.83)
#
# Proof = ⟨id, subject, relation, object, witness, meta⟩, where meta holds the
# anchor Zi, the Lagrangian point Lj and the time (era, offset).
#
# Proofs accumulate in a chain — they are never erased, only extended.
# A proof can itself become the subject of a new proof (recursive chaining).
# =============================================================================


@dataclass
class ProofObject:
    """One proof: what happened to which construct, when, anchored where.

    `relation` is one of CONCORDANCE, CONFLICT, COLLAPSE, PERCEIVE, ERODE,
    REINCARNATE, TERMINATE or SHIFT (ledgers before v13.14 also hold INTENSIFY).
    """

    id: str  # e.g. "concordancy::c3", "conflict::tensin_left::c7"
    subject: str  # witness of the construct being certified
    relation: str  # see the class docstring
    object: str  # witness or ZP name validated against
    witness: str  # SHA-256[:16] of this proof's own identity
    anchor: str  # Zi — Zero Point anchoring this proof
    lagrange: str  # Li — Lagrangian equilibrium governing it
    time: list[int]  # [era, offset] of emission

    # ── LEMNISCATE STRUCTURE  (TMC p.26: "[Ꮠ] = [2Ꮙ]"; "They only exist in a pair.") ──
    # When a [::] event produces three correlated proofs (one per participant —
    # x, y, z), the three share op_witness. Grouping by op_witness reconstructs
    # the complete lemniscate: two Ꮙ entangled around a shared "On" state.
    # TMC p.26 gives each [Ꮙ] "1 In, 1 Out, 1 On"; recording an event as two
    # intakes and one output is Understanding_TMC's reading (pp.61-63), Level 2.
    # tensate_role marks each proof's position within the Ꮙ:
    #   TENSIN_LEFT  — left intake  (x)
    #   TENSIN_RIGHT — right intake (y)
    #   TENSOUT      — outgoing emergent or conflict (z)
    # Every other proof (PERCEIVE, ERODE, COLLAPSE, REINCARNATE, TERMINATE,
    # SHIFT, genesis, question) stands alone: no role, no op_witness.
    op_witness: str | None = None
    tensate_role: str | None = None

    # ── META: what a proof records beyond its identity ──
    # A TERMINATE proof keeps the construct's final state (final_mode,
    # final_Vc, lifetime, cause; WALL D, Compiler Guide pp.203-204). COLLAPSE,
    # REINCARNATE, ERODE and SHIFT proofs carry meta too, and so do the two
    # intake proofs of a concordance (the operand's sense); all others leave
    # it None.
    meta: dict[str, Any] | None = None

    # ── LEDGER CHAIN (set by ProofLedger.seal at emission) ──
    seq: int | None = None  # global emission order
    prev_hash: str | None = None  # chain_hash of the previous proof
    chain_hash: str | None = None  # SHA-256(prev_hash || canonical content)

    def to_dict(self) -> Record:
        """Return the proof as a JSON-ready dictionary (its ledger line)."""
        return asdict(self)

    @classmethod
    def from_dict(cls, d: Record) -> "ProofObject":
        """Rebuild a proof from its dictionary."""
        return cls(**{f.name: d[f.name] for f in fields(cls)})

    @staticmethod
    def make(
        id: str,  # noqa: A002 — the field names of the proof tuple
        subject: str,
        relation: str,
        object: str,  # noqa: A002
        anchor: str,
        lagrange: LagrangianPoint,
        T: Time,  # noqa: N803 — T = (era, offset), the corpus's notation
        op_witness: str | None = None,
        tensate_role: str | None = None,
        meta: dict[str, Any] | None = None,
    ) -> "ProofObject":
        """Emit a proof with a deterministic witness, and seal it in the ledger.

        The same inputs always produce the same witness: proofs are reproducible.
        `op_witness` and `tensate_role` entangle the proof with its lemniscate
        partners when it is emitted by a [::] event (Ꮠ = 2Ꮙ). `meta` carries
        what the proof records beyond its identity (for a TERMINATE proof, the
        construct's last state); it is sealed in the ledger but is not part of
        the witness.

        Returns:
            The proof, sealed: its seq, prev_hash and chain_hash are set.
        """
        w = witness_of(f"{id}::{subject}::{relation}::{object}::{anchor}::{lagrange.value}::{T}")
        p = ProofObject(
            id=id,
            subject=subject,
            relation=relation,
            object=object,
            witness=w,
            anchor=anchor,
            lagrange=lagrange.value,
            time=list(T),
            op_witness=op_witness,
            tensate_role=tensate_role,
            meta=meta,
        )
        # Every emitted proof is sealed into the append-only ledger.
        _ledger.seal(p)
        return p


# =============================================================================
# PROOF LEDGER (append-only, hash-chained)
#
# DeOS Compiler Guide: a proof, once emitted, "cannot be discarded,
# overwritten, or bypassed". TMC p.14: "You may repair that broken window to
# a flawless state. You may not restore it to its previous state."
#
# Every ProofObject passes through seal():
#   seq        — global emission order
#   prev_hash  — chain_hash of the previous proof (GENESIS_HASH for the first)
#   chain_hash — SHA-256(prev_hash || canonical JSON of the proof)
#
# With a path, each sealed proof is appended as one JSON line and flushed.
# sync() forces it to disk (called at every save_state). The snapshot may trim
# proof_chain for size; the ledger never trims.
#
# verify_ledger(path) recomputes the chain from genesis. Any edit, deletion,
# insertion or reordering made after the fact breaks it at the first altered
# line. The history can be audited afterwards: reading it is needed to
# know it, not to guarantee it.
# =============================================================================

GENESIS_HASH = "0" * 64
_PROOF_FIELDS = tuple(f.name for f in fields(ProofObject))
GZIP_LEVEL = 6  # compression of a closed segment
READ_CHUNK = 65536  # bytes read at a time when a line's start is searched backwards
# The two serializations of a proof, built once (json.dumps would build each on every call):
# the canonical one the chain hashes, and the one a ledger line is written in.
_CANONICAL = json.JSONEncoder(sort_keys=True, ensure_ascii=False, separators=(",", ":"))
_LINE = json.JSONEncoder(sort_keys=True, ensure_ascii=False)


def _proof_payload(d: Record) -> str:
    """Return the canonical serialization used for chaining (chain_hash excluded)."""
    return _CANONICAL.encode({k: v for k, v in d.items() if k != "chain_hash"})


def _chain(prev_hash: str, payload: str) -> str:
    """Return the chain hash of a proof: SHA-256(prev_hash || payload)."""
    return hashlib.sha256((prev_hash + payload).encode("utf-8")).hexdigest()


class ProofLedger:
    """Append-only, hash-chained ledger in SEGMENTS.

    <name>.jsonl            the active segment (plain JSON lines, flushed per proof)
    <name>.NNNNNN.jsonl.gz  closed segments (gzip), created when the active one
                            reaches SEGMENT_BYTES
    <name>.index.json       the ordered list of closed segments, each with its
                            first seq, count, last hash, last time and the
                            SHA-256 of its compressed file

    The chain is continuous across segments. Rotation is crash-safe: the
    compressed copy is written and renamed first, then the index, and only
    then is the active segment truncated; recovery repairs any intermediate
    state without losing or duplicating a committed proof. Without a path the
    ledger lives in memory only (tests, experiments).
    """

    def __init__(self, path: Path | None = None) -> None:
        """Open the ledger at `path`, locked and recovered, or an in-memory one without a path.

        Raises:
            RuntimeError: another writer holds the ledger; a second one would
                fork the chain.
        """
        self.path = Path(path) if path else None
        self.head = GENESIS_HASH
        self.count = 0
        self.torn_bytes = 0  # bytes recovered from a torn last line
        self.last_time: Time | None = None  # (era, offset) of the last sealed proof
        self._lock = threading.Lock()
        self._fh: IO[str] | None = None
        self._active_bytes = 0
        if self.path:
            # Lock first, then recover: one writer per ledger, ever.
            self._fh = self.path.open("a", encoding="utf-8")  # held open; close() closes it
            if fcntl is not None:
                try:
                    fcntl.flock(self._fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    self._fh.close()
                    self._fh = None
                    msg = (
                        f"Ledger {self.path} is already open by another writer — refusing to fork the chain."
                    )
                    raise RuntimeError(msg) from None
            self._recover(self.path)
            atexit.register(self.close)

    # ── segment bookkeeping ──────────────────────────────────────────────
    @staticmethod
    def _base(path: Path) -> str:
        """Return the ledger's name without its .jsonl suffix."""
        return str(path).removesuffix(".jsonl")

    @staticmethod
    def index_path(path: Path) -> Path:
        """Return the path of the index of closed segments."""
        return Path(ProofLedger._base(path) + ".index.json")

    @staticmethod
    def segment_path(path: Path, n: int) -> Path:
        """Return the path of the n-th closed segment (counted from 1)."""
        return Path(f"{ProofLedger._base(path)}.{n:06d}.jsonl.gz")

    @staticmethod
    def read_index(path: Path) -> list[Record]:
        """Return the closed segments, in order (empty if none was closed)."""
        ip = ProofLedger.index_path(path)
        index: list[Record] = json.loads(ip.read_text(encoding="utf-8")) if ip.exists() else []
        return index

    @staticmethod
    def _rfind_newline(f: BinaryIO, start: int) -> int:
        """Return the position of the last newline at or before `start`, or -1."""
        pos = start
        while pos >= 0:
            lo = max(0, pos - READ_CHUNK + 1)
            f.seek(lo)
            buf = f.read(pos - lo + 1)
            i = buf.rfind(b"\n")
            if i >= 0:
                return lo + i
            pos = lo - 1
        return -1

    def _recover(self, path: Path) -> None:
        """Bring the ledger back to its last committed proof after any interruption.

        Three interruptions are repaired, in this order: a compressed segment
        the index never listed (discarded); a torn last line, a power cut in
        the middle of a write (kept aside in <name>.torn, never committed); and
        an active segment that was compressed but not yet truncated (emptied).
        The torn line is repaired first, so that a torn first line after a
        rotation is not read as a proof.
        """
        index = self.read_index(path)
        # A compressed segment the index does not list was never committed.
        n = len(index) + 1
        while self.segment_path(path, n).exists():
            self.segment_path(path, n).unlink()
            n += 1
        if index:
            last = index[-1]
            self.head, self.count = last["last_hash"], last["first_seq"] + last["count"]
            self.last_time = tuple(last["last_time"])
        with path.open("rb+") as f:
            size = f.seek(0, os.SEEK_END)
            if size:
                f.seek(size - 1)
                if f.read(1) != b"\n":
                    size = self._set_aside_torn_line(f, path, size)
            if size and index:
                # Crash after the index was written but before truncation:
                # the active segment still holds lines already compressed.
                f.seek(0)
                first = json.loads(f.readline().decode("utf-8"))
                if first["seq"] < self.count:
                    f.truncate(0)
                    size = 0
            if size == 0:
                return
            start = self._rfind_newline(f, size - 2) + 1
            f.seek(start)
            last = json.loads(f.read(size - start).decode("utf-8"))
            self.head = last["chain_hash"]
            self.count = last["seq"] + 1
            self.last_time = tuple(last["time"])
            self._active_bytes = size

    def _set_aside_torn_line(self, f: BinaryIO, path: Path, size: int) -> int:
        """Move a torn last line into <name>.torn.

        A torn write (a power cut mid-line) was never committed: its bytes are
        preserved in a sidecar, and the segment ends at the last whole line.

        Returns:
            The segment's new size, in bytes.
        """
        cut = self._rfind_newline(f, size - 1) + 1
        f.seek(cut)
        torn = f.read()
        with Path(str(path) + ".torn").open("ab") as t:
            t.write(torn + b"\n")
        f.truncate(cut)
        self.torn_bytes = size - cut
        print(f"  [LEDGER] Torn last line recovered ({self.torn_bytes} bytes → .torn)")
        return cut

    def _rotate(self, fh: IO[str], path: Path) -> None:
        """Close the active segment into a compressed one (crash-safe order)."""
        fh.flush()
        os.fsync(fh.fileno())
        index = self.read_index(path)
        seg = self.segment_path(path, len(index) + 1)
        tmp = Path(str(seg) + ".tmp")
        raw = path.read_bytes()
        first_seq = json.loads(raw[: raw.index(b"\n")].decode("utf-8"))["seq"]
        with tmp.open("wb") as g:
            g.write(gzip.compress(raw, GZIP_LEVEL))
            g.flush()
            os.fsync(g.fileno())
        tmp.replace(seg)
        index.append(
            {
                "file": seg.name,
                "first_seq": first_seq,
                "count": self.count - first_seq,
                "last_hash": self.head,
                "last_time": list(self.last_time or ()),
                "sha256": hashlib.sha256(seg.read_bytes()).hexdigest(),
            }
        )
        ip = self.index_path(path)
        itmp = Path(str(ip) + ".tmp")
        itmp.write_text(json.dumps(index, indent=1), encoding="utf-8")
        itmp.replace(ip)
        fh.truncate(0)
        fh.seek(0)
        self._active_bytes = 0

    def seal(self, p: ProofObject) -> ProofObject:
        """Chain a proof to the head, and write it if the ledger has a file.

        Returns:
            The proof, with its seq, prev_hash and chain_hash set.

        Raises:
            RuntimeError: the ledger's file was closed; the proof would be lost.
        """
        if self.path is not None and self._fh is None:
            msg = f"Ledger {self.path} is closed — proof {p.id} would be lost."
            raise RuntimeError(msg)
        with self._lock:
            p.seq = self.count
            p.prev_hash = self.head
            # one shallow dict serves the chain and the line (the same JSON as asdict):
            # the payload is the proof without its chain_hash, which then joins it
            d = {f: getattr(p, f) for f in _PROOF_FIELDS if f != "chain_hash"}
            p.chain_hash = _chain(self.head, _CANONICAL.encode(d))
            d["chain_hash"] = p.chain_hash
            self.last_time = tuple(p.time)
            self.head = p.chain_hash
            self.count += 1
            fh, path = self._fh, self.path
            if fh is not None and path is not None:
                line = _LINE.encode(d) + "\n"
                fh.write(line)
                fh.flush()
                self._active_bytes += len(line.encode("utf-8"))
                if self._active_bytes >= SEGMENT_BYTES:
                    self._rotate(fh, path)
        return p

    def sync(self) -> None:
        """Force every sealed proof to disk."""
        if self._fh:
            with self._lock:
                self._fh.flush()
                os.fsync(self._fh.fileno())

    def close(self) -> None:
        """Sync, release the lock and close the file (idempotent)."""
        if self._fh:
            self.sync()
            if fcntl is not None:
                fcntl.flock(self._fh.fileno(), fcntl.LOCK_UN)
            self._fh.close()
            self._fh = None

    def to_dict(self) -> Record:
        """Return the ledger's position: its path, head and count."""
        return {"path": str(self.path) if self.path else None, "head": self.head, "count": self.count}


def _ledger_lines(path: Path) -> Iterator[tuple[str | None, str | None]]:
    """Yield every line of the ledger in order: closed segments, then the active one.

    Each item is (line, None), or (None, error) if a listed segment is missing
    or was altered (its SHA-256 no longer matches the index); nothing follows
    an error.
    """
    path = Path(path)
    index = ProofLedger.read_index(path)
    for entry in index:
        seg = path.with_name(entry["file"])
        if not seg.exists():
            yield None, f"segment {entry['file']} missing"
            return
        data = seg.read_bytes()
        if hashlib.sha256(data).hexdigest() != entry["sha256"]:
            yield None, f"segment {entry['file']} altered"
            return
        for line in gzip.decompress(data).decode("utf-8").splitlines():
            yield line, None
    extra = ProofLedger.segment_path(path, len(index) + 1)
    if extra.exists():
        yield None, f"unlisted segment {extra.name}"
        return
    if path.exists():
        with path.open(encoding="utf-8") as f:
            for line in f:
                yield line.rstrip("\n"), None


def verify_ledger(path: Path) -> Record:
    """Recompute the whole chain from genesis, across every segment.

    Returns:
        {ok, count, error_at, reason}: error_at is the 0-based position of the
        first proof that does not belong to an unaltered chain, and reason says
        why (both None when the chain is whole).
    """
    prev, n = GENESIS_HASH, 0
    for line, err in _ledger_lines(path):
        if line is None:
            return {"ok": False, "count": n, "error_at": n, "reason": err}
        try:
            rec = json.loads(line)
        except ValueError:
            return {"ok": False, "count": n, "error_at": n, "reason": "unparseable line"}
        if rec.get("seq") != n:
            return {"ok": False, "count": n, "error_at": n, "reason": "sequence gap or reorder"}
        if rec.get("prev_hash") != prev:
            return {"ok": False, "count": n, "error_at": n, "reason": "broken link"}
        if _chain(prev, _proof_payload(rec)) != rec.get("chain_hash"):
            return {"ok": False, "count": n, "error_at": n, "reason": "content altered"}
        prev, n = rec["chain_hash"], n + 1
    return {"ok": True, "count": n, "error_at": None, "reason": None}


# Module-level ledger. In-memory by default (tests, experiments without a
# path); run() and the server install a file-backed ledger with set_ledger().
_ledger = ProofLedger(None)


def set_ledger(ledger: ProofLedger) -> ProofLedger:
    """Install the ledger every proof is sealed into from now on, and return it."""
    global _ledger  # noqa: PLW0603 — the one writer of the field's history
    _ledger = ledger
    return ledger


def get_ledger() -> ProofLedger:
    """Return the ledger proofs are sealed into."""
    return _ledger


# =============================================================================
# ORIENTATION (endogenous variability, TMC p.42)
#
# "When you reduce the size of the orients to a certain level, they become
# 'Unpredictable'. You then wrap that unpredictability in another [4π] named a
# 'Stochastic Unit'." (TMC p.42). The code wraps nothing in a stochastic
# unit. A choice is an orientation of the whole history: the ledger
# head (which chains every proof ever sealed) combined with the question asked.
# =============================================================================


def orient(key: str) -> float:
    """Return a value in [0, 1) fixed by the complete history and the key."""
    h = hashlib.sha256(f"{_ledger.head}::{key}".encode()).hexdigest()
    return int(h[:ORIENT_HEX], 16) / float(16**ORIENT_HEX)


# =============================================================================
# INTERNAL CLOCK
#
# Understanding_TMC (p.68), condensed: "Time, in this framework, is emergent and discrete. It
# occurs only when…" recursive tension is converted into orientation via a cussive event.
# DeOS: (era, offset) — formally ordered, monotonic.
# =============================================================================


class InternalClock:
    """The field's time, (era, offset): strictly monotonic, advanced by tick()."""

    ERA_CAPACITY = 10_000
    DECAY = 0.08  # Level 3: relational decay per unit of time (ticks; crystal support: breaths)
    DECAY_CACHE_AGES = 10_000  # ages whose decay is kept once computed
    _DECAYED: ClassVar[dict[tuple[float, int], float]] = {}  # exp(-decay * age), by (decay, age)

    def __init__(self, era: int = 0, offset: int = 0) -> None:
        """Start the clock at (era, offset)."""
        self._era = era
        self._offset = offset

    def tick(self) -> tuple[int, int]:
        """Advance one tick and return the new time."""
        self._offset += 1
        if self._offset >= self.ERA_CAPACITY:
            self._era += 1
            self._offset = 0
        return self.T

    @property
    def T(self) -> tuple[int, int]:  # noqa: N802 — T = (era, offset), the corpus's notation
        """The present time, (era, offset)."""
        return (self._era, self._offset)

    def tension(self, born: Time, decay: float = DECAY) -> float:
        """Return the tension of a relation born at `born`: exp(-decay × age).

        Ages are whole ticks, so each value is computed once (the same np.exp);
        past DECAY_CACHE_AGES ticks it is no longer kept, so the cache stays bounded.
        """
        age = self.age_since(born)
        v = self._DECAYED.get((decay, age))
        if v is None:
            v = float(np.exp(-decay * age))
            if age < self.DECAY_CACHE_AGES:
                self._DECAYED[(decay, age)] = v
        return v

    def age_since(self, born: Time) -> int:
        """Return the ticks elapsed since `born`, or 0 if `born` is ahead of now."""
        delta = (self._era - born[0]) * self.ERA_CAPACITY + (self._offset - born[1])
        return max(0, delta)

    def to_dict(self) -> Record:
        """Return the clock as a JSON-ready dictionary."""
        return {"era": self._era, "offset": self._offset}

    @classmethod
    def from_dict(cls, d: Record) -> "InternalClock":
        """Rebuild a clock from its dictionary."""
        return cls(d["era"], d["offset"])


# =============================================================================
# CONSTRUCT
#
# DeOS Compiler Guide, p.8: "A construct is a formally defined entity within
# the DeOS grammar. Constructs exist as syntactic, structural, and executable
# forms. They are concrete elements that can be parsed, compiled, transformed,
# and executed independent of interpretation."
#
# DeOS Compiler Guide, p.194 — Identity as First-Class Primitive:
# I = ⟨W, Π, T⟩
# W  — witness set: immutable SHA-256 of genesis (never overwritten)
# Π  — proof chain: accumulation of ProofObjects (irreversible memory)
# T  — temporal origin: born_at (era, offset) from InternalClock
#
# "Identity is not meaning, intention, or interpretation; it is
# continuity under transformation." (DeOS Compiler Guide, p.8)
#
# DeOS Compiler Guide, pp.197–198 — Ontological Classes:
# Layer NULL_00  → Temporal identity   (pre-ontological, approaching [00])
# Layer UMBRA_0  → Symbolic identity   (orientation exists, not collapsed)
# Layer UNIT_1   → Computational identity (active, proof continuity driven)
# Layer APPARENT → Composite identity  (spans all domains, max invariants)
# =============================================================================


class Construct:
    """A unit of the field: a witness that never changes and an identity that may."""

    def __init__(
        self,
        name: str,
        layer: Layer = Layer.UNIT_1,
        born_at: Time = (0, 0),
        umbragiac_score: float = 0.0,
        witness: str | None = None,
        version: int = 0,
        lineage: list[Record] | None = None,
        lagrange: LagrangianPoint | None = None,
        proof_chain: list[ProofObject] | None = None,
    ) -> None:
        """Create a construct; its witness is derived from its genesis unless given."""
        self.name = name
        self.layer = layer
        self.born_at = born_at
        self.umbragiac_score = umbragiac_score
        self.version = version
        self.lineage = lineage or []
        self.lagrange = lagrange  # Li governing this construct's creation
        self.proof_chain = proof_chain or []  # ProofObjects — never erased
        # Lifetime witness counts. The in-memory chain is a working window
        # (CHAIN_WINDOW), the snapshot keeps its last 5 and the ledger keeps
        # all; these counts are never trimmed. They are what Vc reads (see
        # compute_anchoring_weight).
        self.proofs_total = len(self.proof_chain)
        self.erode_total = sum(1 for p in self.proof_chain if p.relation == "ERODE")
        # Conflict identity is fixed by the founding CONFLICT/TENSOUT proof.
        self.conflict = any(
            p.relation == "CONFLICT" and p.tensate_role == "TENSOUT" for p in self.proof_chain
        )
        self.recursion_exchanged = 0.0  # banked Sympatic exchange
        self.witness = witness or self._genesis_witness()
        # Handedness (TMC p.50, first chirality dyad): fixed at genesis by the
        # witness; an emergent inherits its leader's (see ConcordancyOperator).
        self.chirality = 1 if int(self.witness[-1], 16) % 2 == 0 else -1
        self._identity_hash: str | None = None
        self.crystal_state: TetraState | None = None  # fixed at crystallization
        # The field's clock (breaths, phase) when it crystallized, while its
        # first breath lasts (UCO.apply); None otherwise.
        self.first_breath_from: tuple[int, float] | None = None
        # What a model calls it, for the reader only (CONF: the intermediary
        # renders what the field produced). The name is the key; the label is
        # never read by the dynamics. Empty without a model.
        self.label: str = ""

    @property
    def shown(self) -> str:
        """The construct as a reader sees it: its label, or its key."""
        return self.label or self.name

    def _genesis_witness(self) -> str:
        """Return the witness of this construct's genesis: its name, time and layer."""
        return witness_of(f"GENESIS::{self.name}::{self.born_at}::{self.layer.value}")

    def transform(self, transformation: str, T: Time) -> str:  # noqa: N803 — T = (era, offset)
        """Record a transformation and return the new identity; the witness does not change."""
        self.version += 1
        self._identity_hash = witness_of(f"{self.witness}::{transformation}::{T}::{self.version}")
        self.lineage.append({"T": list(T), "tx": transformation, "version": self.version})
        # Working window only: every identity shift is sealed in the ledger
        # (SHIFT) and `version` counts them all.
        del self.lineage[:-LINEAGE_WINDOW]
        return self._identity_hash

    def add_proof(self, proof: ProofObject) -> None:
        """Append a proof to this construct's chain.

        Irreversible: proofs accumulate and are never removed or overwritten.
        """
        self.proof_chain.append(proof)
        self.proofs_total += 1
        if proof.relation == "ERODE":
            self.erode_total += 1
        if proof.relation == "CONFLICT" and proof.tensate_role == "TENSOUT":
            self.conflict = True

        # Working window only — the complete chain lives in the ProofLedger.
        if len(self.proof_chain) > CHAIN_WINDOW:
            del self.proof_chain[: len(self.proof_chain) - CHAIN_WINDOW]

    def to_dict(self) -> Record:
        """Return what a snapshot keeps of the construct."""
        return {
            "name": self.name,
            "layer": self.layer.value,
            "born_at": list(self.born_at),
            "umbragiac_score": self.umbragiac_score,
            "witness": self.witness,
            "version": self.version,
            "identity_hash": self._identity_hash,
            "lineage": self.lineage,
            "lagrange": self.lagrange.value if self.lagrange else None,
            # what resume needs: the existence mode reads the last MODE_WINDOW
            # proofs; lifetime counts are separate; the ledger keeps every proof
            "proof_chain": [p.to_dict() for p in self.proof_chain[-MODE_WINDOW:]],
            # exact lifetime counts, independent of any trim
            "proofs_total": self.proofs_total,
            "erode_total": self.erode_total,
            "conflict": self.conflict,
            "chirality": self.chirality,
            "crystal_state": self.crystal_state.value if self.crystal_state else None,
            # the UCO spares a young crystal's support: it must survive a resume
            "first_breath_from": list(self.first_breath_from) if self.first_breath_from else None,
            # banked Sympatic exchange (TMC p.24): it feeds cussive promotion,
            # so it must survive a resume
            "recursion_exchanged": self.recursion_exchanged,
            "label": self.label,
        }

    @classmethod
    def from_dict(cls, d: Record) -> "Construct":
        """Rebuild a construct from a snapshot."""
        lagrange_val = d.get("lagrange")
        c = cls(
            name=d["name"],
            layer=Layer(d["layer"]),
            born_at=tuple(d["born_at"]),
            umbragiac_score=d["umbragiac_score"],
            witness=d["witness"],
            version=d["version"],
            lineage=d["lineage"],
            lagrange=(LagrangianPoint(lagrange_val) if lagrange_val else None),
            proof_chain=[ProofObject.from_dict(p) for p in d["proof_chain"]],
        )
        c._identity_hash = d["identity_hash"]
        c.proofs_total = d["proofs_total"]
        c.erode_total = d["erode_total"]
        c.conflict = d["conflict"]
        c.chirality = d["chirality"]
        c.crystal_state = TetraState(d["crystal_state"]) if d["crystal_state"] else None
        mark = d.get("first_breath_from")  # older states count passes instead (ConcordancyField.from_dict)
        c.first_breath_from = (int(mark[0]), float(mark[1])) if mark else None
        c.recursion_exchanged = d["recursion_exchanged"]
        c.label = d.get("label", "")  # v13.4 states have none
        return c

    def __repr__(self) -> str:
        """Return a short, readable summary of the construct."""
        lp = self.lagrange.value if self.lagrange else "—"
        return f"C({self.name[:30]}|{self.layer.name}|{lp}|v{self.version}|u={self.umbragiac_score:.2f})"


# =============================================================================
# CONCORDANCY EDGE
#
# The relational substrate of the field. Every construct exists through its edges.
# Primary: [::]  (Concordancy)   Secondary: PERCEIVES, EXISTS, APPROACHES
# State evolves under TetralemmaEngine; weight decays under UCO.
# =============================================================================


class ConcordancyEdge:
    """A directed relation src -[rel]-> tgt, with a weight, a birth and a tetralemmic state."""

    def __init__(
        self,
        src: str,
        rel: str,
        tgt: str,
        weight: float = 1.0,
        born_at: Time = (0, 0),
        state: TetraState = TetraState.TRUE,
        concordancy_depth: int = 0,
        lagrange: LagrangianPoint | None = None,
    ) -> None:
        """Create an edge; its breath of birth is set by the field (add_edge)."""
        self.src = src
        self.rel = rel
        self.tgt = tgt
        self.weight = weight
        self.born_at = born_at
        self.state = state
        self.concordancy_depth = concordancy_depth
        self.lagrange = lagrange
        self.both_age = 0  # cycles in a row in BOTH
        self.reversion_count = 0  # NEITHER × NEITHER reversions between its two ends
        self.born_breath = 0  # the field's breath count at creation
        self.repaired = 0.0  # breaths of support age the Halo has repaired (birth unchanged)

    def to_dict(self) -> Record:
        """Return what a snapshot keeps of the edge."""
        return {
            "src": self.src,
            "rel": self.rel,
            "tgt": self.tgt,
            "weight": self.weight,
            "born_at": list(self.born_at),
            "state": self.state.value,
            "concordancy_depth": self.concordancy_depth,
            "lagrange": self.lagrange.value if self.lagrange else None,
            "both_age": self.both_age,
            "reversion_count": self.reversion_count,
            "born_breath": self.born_breath,
            "repaired": self.repaired,
        }

    @classmethod
    def from_dict(cls, d: Record) -> "ConcordancyEdge":
        """Rebuild an edge from a snapshot."""
        lagrange_val = d.get("lagrange")
        e = cls(
            d["src"],
            d["rel"],
            d["tgt"],
            d["weight"],
            tuple(d["born_at"]),
            TetraState(d["state"]),
            d["concordancy_depth"],
            LagrangianPoint(lagrange_val) if lagrange_val else None,
        )
        e.both_age = d["both_age"]
        e.born_breath = d["born_breath"]
        e.repaired = d.get("repaired", 0.0)  # states saved before v13.9 carry none
        e.reversion_count = d["reversion_count"]
        return e

    def __repr__(self) -> str:
        """Return the edge as src --[rel|state|w|L]--> tgt (a long target shortened)."""
        shown = 40
        t = self.tgt[:shown] + "…" if len(self.tgt) > shown else self.tgt
        lp = self.lagrange.value if self.lagrange else "—"
        return f"{self.src} --[{self.rel}|{self.state.value}|w={self.weight:.2f}|{lp}]--> {t}"


# =============================================================================
# ZERO POINTS — "immutable anchors" (DeOS Compiler Guide pp.77, 80); "They are
# not arbitrary constants but foundational seeds" (p.75)
#
# Five primordial coordinates that ground all derivations. Never modified by
# any operation — not by Sombunal, not by UCO, not by concordancy or collapse.
# Analogous to Planck units: they stabilize the semantic universe of the field.
# In TMC's terms they are the "Universal" apparents (p.22), global containers
# in the sense of Law 5 (pp.33-34; see the module docstring).
# =============================================================================

ZERO_POINTS: dict[str, Layer] = {
    "Z0::IDENTITY": Layer.APPARENT,  # absolute identity invariance
    "Z1::ORIGIN": Layer.NULL_00,  # ontological and temporal origin
    "Z2::CONCORDANCY": Layer.APPARENT,  # [::] itself is inviolable
    "Z3::RECURSION": Layer.APPARENT,  # recursion as foundational mechanism
    "Z4::APPARENCY": Layer.APPARENT,  # Apparent state is self-referential
}

# The field's anchors: the Zero Points (Universal apparents) and the constructs
# that constitute the field itself. They are never promoted, pruned or used as
# a sink for banked tension.
ANCHORS = frozenset(ZERO_POINTS) | {"I::Am", "I::AmNot", "SYSTEM"}

# The foundational pair, [I::Am] :: [I::AmNot].
FOUNDATIONAL = frozenset({"I::Am", "I::AmNot"})

# Outside the ontology proper: the Zero Points and SYSTEM, the perception
# channel. The proof invariant and the instability reading leave them out.
NOT_ONTOLOGICAL = frozenset(ZERO_POINTS) | {"SYSTEM"}


# =============================================================================
# CONCORDANCY FIELD
#
# Understanding_TMC (paraphrase): not a graph — a field of recursive tension.
# The field is the medium in which constructs exist through their relations.
# No construct exists in isolation: its identity, weight, and ontological status
# are all derived from what it is in relation to.
# =============================================================================


class ConcordancyField:
    """The field: its constructs and edges, its breath, and the laws that read them."""

    # Level 3: the anchoring weight Vc (Understanding_DeOS pp.65-66).
    VC_AGE_SATURATION = 50.0  # ticks at which τ reaches 1
    VC_PROOF_SATURATION = 10.0  # proofs at which αm reaches 1
    VC_SIGMA_FLOOR = 0.1  # the least σth of a construct present in the field
    VC_STRESS_CAP = 0.9  # the most the umbragiac score takes off σth
    VC_ERODE_CREDIT = 0.12  # σth each survived erosion adds
    VC_DIGITS = 4  # the precision Vc is read with

    def __init__(self, clock: InternalClock) -> None:
        """Create an empty field on `clock` (see new_session for a living one)."""
        self.constructs: dict[str, Construct] = {}
        self.edges: list[ConcordancyEdge] = []
        self.clock = clock
        self.apparent_log: list[str] = []  # most recent crystallizations (window)
        self.apparents_total: int = 0  # every crystallization (lifetime)
        # WALL D (Compiler Guide pp.203-204): "An identity never vanishes
        # silently. It concludes." The recent TERMINATE proofs (_conclude).
        self.termination_log: list[ProofObject] = []
        # Compiler Guide p.204: termination closes an identity's active
        # interval; it does not release the name to a stranger. name -> record.
        self.terminated_names: dict[str, Record] = {}  # bounded LRU index
        self.reincarnations: int = 0
        self.terminations_total: int = 0
        self.halo_total: float = 0.0  # tension backed up by the Halo (lifetime)
        self.halo_repaired: float = 0.0  # support strength the Halo repaired on crystals (lifetime)
        self.halo_to_null: float = 0.0  # what the Halo backed up that no construct could hold (lifetime)
        self.breath_phase: float = 0.0  # [000] breathing (TMC p.44), radians
        self.breaths: int = 0  # completed breaths (the slow clock)
        self.closure_mean: float | None = None  # the closures' running mean over a base breath
        # TOLERANCE: the field's own, self-adjusted width for
        # crystallization (CONF). 1.0 = nominal thresholds.
        self.tolerance: float = 1.0
        self.apparent_conclusions: int = 0  # crystals concluded (lifetime)
        self._breath_births = 0  # crystals born / concluded in this breath
        self._breath_deaths = 0

    def init_zero_points(self) -> None:
        """Place the five Zero Points, the field's immutable anchors."""
        for zp_name, zp_layer in ZERO_POINTS.items():
            c = Construct(zp_name, zp_layer, (0, 0))
            c.witness = witness_of(f"ZERO_POINT::{zp_name}")
            self.constructs[zp_name] = c
            if zp_layer == Layer.APPARENT:
                self._log_apparent(zp_name)
        print(f"  [ZERO POINTS] {len(ZERO_POINTS)} immutable anchors initialized.")

    # ── constructs and edges ─────────────────────────────────────────────
    def add_construct(self, name: str, layer: Layer = Layer.UNIT_1) -> Construct:
        """Return the construct `name`, creating it at `layer` if it is not in the field.

        A name that concluded before is born again as a new construct, with
        that conclusion written into its history (a declared reincarnation).
        """
        if name not in self.constructs:
            c = Construct(name, layer, self.clock.T)
            prior = self.terminated_names.get(name)
            if prior is not None:
                # "Nothing is silently replaced" (Compiler Guide p.203).
                # The concluded identity stays concluded; this one begins with
                # that conclusion written into its own history: "We cannot
                # assume that: All apples are the same apple" (TMC p.33).
                self.reincarnations += 1
                c.lineage.append(
                    {
                        "T": list(self.clock.T),
                        "tx": "REINCARNATION",
                        "version": c.version,
                        "prior_witness": prior.get("witness"),
                        "prior_T": prior.get("T"),
                        "prior_layer": prior.get("final_layer"),
                        "prior_cause": prior.get("cause"),
                    }
                )
                c.add_proof(
                    ProofObject.make(
                        id=f"reincarnate::{name[:20]}::T{self.clock.T}",
                        subject=c.witness,
                        relation="REINCARNATE",
                        object=prior.get("witness", "∅"),
                        anchor="Z1::ORIGIN",
                        lagrange=LagrangianPoint.L3,  # local vs global identity
                        T=self.clock.T,
                        meta={"name": name, "prior_T": prior.get("T")},
                    )
                )
            self.constructs[name] = c
        return self.constructs[name]

    def add_edge(
        self,
        src: str,
        rel: str,
        tgt: str,
        weight: float = 1.0,
        state: TetraState = TetraState.TRUE,
        src_layer: Layer = Layer.UNIT_1,
        tgt_layer: Layer = Layer.UNIT_1,
        concordancy_depth: int = 0,
        lagrange: LagrangianPoint | None = None,
    ) -> ConcordancyEdge:
        """Add an edge born now, creating its ends at the given layers if needed."""
        self.add_construct(src, src_layer)
        self.add_construct(tgt, tgt_layer)
        edge = ConcordancyEdge(src, rel, tgt, weight, self.clock.T, state, concordancy_depth, lagrange)
        edge.born_breath = self.breaths
        self.edges.append(edge)
        return edge

    # ── crystals ─────────────────────────────────────────────────────────
    def lock_apparent(self, name: str) -> None:
        """Crystallize a construct into an Apparent: incontrovertible, irreversible.

        The anchors (Zero Points, I::Am, I::AmNot, SYSTEM) are refused: they
        must never crystallize, as they are the field's generative substrate.
        """
        if name in ANCHORS:
            return
        if name in self.constructs:
            c = self.constructs[name]
            c.layer = Layer.APPARENT
            # A crystal holds at most the tension of its own commitment, also
            # what it banked before committing: once collapsed it "cannot
            # re-participate in the symbolic field as a free modulator"
            # (Understanding_TMC p.81). The excess is held by no one, like the
            # share an anchor or a full crystal cannot hold (Level 3).
            c.recursion_exchanged = min(THRESHOLD_APPARENT, c.recursion_exchanged)
            # The tetralemmic state it crystallized in is fixed with it: an
            # Apparent is incontrovertible (TMC p.14), so its own exchanges
            # cannot rewrite what it is.
            c.crystal_state = self.dominant_state(name)
            # Its first breath starts, on the field's clock: until the carrier
            # has turned once, the UCO spares the support that admitted it
            # (UCO.apply).
            c.first_breath_from = (self.breaths, self.breath_phase)
            c.transform("APPARENT_LOCK", self.clock.T)
            self._log_apparent(name)
            self._breath_births += 1
            print(f"  [APPARENT] '{name[:60]}' — incontrovertible.")

    def _log_apparent(self, name: str) -> None:
        """Count a crystallization; apparent_log keeps the last APPARENT_LOG_WINDOW names."""
        self.apparents_total += 1
        self.apparent_log.append(name)
        del self.apparent_log[:-APPARENT_LOG_WINDOW]

    def apparents_since(self, total_before: int) -> list[str]:
        """Return the names crystallized since apparents_total was `total_before` (within the window)."""
        k = self.apparents_total - total_before
        return self.apparent_log[-k:] if k > 0 else []

    def dominant_state(self, name: str) -> TetraState:
        """Return the weighted majority state of a construct's edges.

        For an Apparent, the state it crystallized in (incontrovertible); for a
        construct with no edge, NEITHER.
        """
        return self.dominant_states((name,))[name]

    def dominant_states(self, names: Iterable[str]) -> dict[str, TetraState]:
        """Return the dominant state of each of `names` (see dominant_state), in one pass over the edges.

        Each construct's weights are summed in the order of the edges, and a tie
        goes to the state met first: as many single readings would give.
        """
        states: dict[str, TetraState] = {}
        counts: dict[str, dict[TetraState, float]] = {}
        for name in names:
            c = self.constructs.get(name)
            if c is not None and c.crystal_state is not None:
                states[name] = c.crystal_state
            else:
                counts[name] = {}
        if counts:
            for e in self.edges:
                k = counts.get(e.src)
                if k is not None:
                    k[e.state] = k.get(e.state, 0.0) + e.weight
                if e.tgt != e.src:
                    k = counts.get(e.tgt)
                    if k is not None:
                        k[e.state] = k.get(e.state, 0.0) + e.weight
        for name, k in counts.items():
            states[name] = max(k, key=k.__getitem__) if k else TetraState.NEITHER
        return states

    # ── breathing ────────────────────────────────────────────────────────
    def breathe(self, closures: int = 0) -> None:
        """Advance the field's one breath by a cycle in which `closures` channels closed.

        TMC p.44: the [000] "rhythmic 'Breathing' cycle wherein the elastic
        state exchanges with the elastic state"; CONF. One phase for the whole
        field. Contraction lowers the cussive thresholds (density →
        crystallization); expansion allows more [::] operations (magnitude →
        generation). The two alternate in counter-phase.

        The pace. "State flips are expected to concord with resultants of
        tensile clustering 'Constructive Interferences'" (TMC p.44): the inward
        half (phase 0 → π) advances at the pace of the cycle's closures (the
        BOTH channels that reach the quantum) against their running mean over a
        base breath; the outward half at the base pace. "It goes Outward and Inward
        at the same time, although not at the exact same pace. The mismatch
        creates the pulse of life" (Sirisys on X, 27-11-2018). The breath, and
        with it the slow clock "from which the linear local times are resolved"
        (TMC p.45), lasts as the field makes it: about 25.5 cycles, varying ~5 %.

        Level 3: pacing by closures, the mean over a base breath, the bounds.
        """
        k = closures
        m = k if self.closure_mean is None else self.closure_mean + (k - self.closure_mean) / BREATH_PERIOD
        self.closure_mean = m
        step = 2 * np.pi / BREATH_PERIOD
        if self.breath_phase < np.pi - PHASE_EPSILON:  # inward: the field's pace, never past the turn
            pace = 1.0 if m <= 0 else min(BREATH_PACE_MAX, max(BREATH_PACE_MIN, k / m))
            nxt = min(np.pi, self.breath_phase + step * pace)
        else:  # outward: the base pace
            nxt = self.breath_phase + step
        if nxt >= 2 * np.pi - PHASE_EPSILON:
            self.breaths += 1
            self._adjust_tolerance()
            nxt = max(0.0, nxt - 2 * np.pi)
        self.breath_phase = nxt

    def _adjust_tolerance(self) -> None:
        """Adjust the field's own tolerance, once per breath.

        The field compares the crystals it formed with the crystals that
        concluded: none formed → it widens (lower thresholds); more formed than
        concluded → it narrows. The target is the field's own conclusion rate,
        not a number chosen here: births track deaths, so the field stays alive
        and bounded.
        """
        b, d = self._breath_births, self._breath_deaths
        if b == 0:
            self.tolerance = max(TOLERANCE_FLOOR, self.tolerance * (1 - TOLERANCE_STEP))
        elif b > d + 1:
            self.tolerance = min(1.0, self.tolerance * (1 + TOLERANCE_STEP))
        self._breath_births = self._breath_deaths = 0

    @property
    def turns(self) -> float:
        """How far the carrier has turned since genesis, in radians: 2π per breath, plus the phase."""
        return float(2 * np.pi * self.breaths + self.breath_phase)

    def turned_since(self, mark: tuple[int, float]) -> float:
        """How far the carrier has turned since `mark`, the (breaths, phase) it was at, in radians."""
        return float(2 * np.pi * (self.breaths - mark[0]) + self.breath_phase - mark[1])

    @property
    def breath_begins(self) -> bool:
        """Whether the field's next step begins a breath: its phase is at 0, at genesis or after a turn."""
        return bool(self.breath_phase < PHASE_EPSILON)

    @property
    def contraction(self) -> float:
        """The breath's contraction: 0 at full expansion, 1 at full contraction."""
        return float((1 - np.cos(self.breath_phase)) / 2)

    # ── existence ────────────────────────────────────────────────────────
    def edge_holds(
        self,
        e: ConcordancyEdge,
        into_crystal: bool,
        min_weight: float = EDGE_FLOOR,
        apparent_floor: float = APPARENT_FLOOR,
        both_floor: float = BOTH_FLOOR,
        ahead: int = 0,
    ) -> bool:
        """Return whether an edge holds: the single existence test.

        Prune uses it; collapse asks it in advance, so that nothing
        crystallizes that prune would orphan. `ahead` is how many breaths later
        the support of a crystal is asked to hold: prune asks now (0), collapse
        one breath ahead (1).
        """
        if e.state == TetraState.BOTH:
            # A BOTH channel does not age: it beats on its own escapement
            # (TMC p.24; TetralemmaEngine.scan), and each beat replicates the
            # crystal it holds. "The higher the replicability of an apparent,
            # the higher the order of that apparent" (TMC p.70): a crystal held
            # this way lasts as long as it is replicated, while the channel
            # re-arms.
            return e.weight >= both_floor
        if into_crystal:
            # A crystal's support ages on the SLOW clock — breaths, the carrier
            # pulsation "from which the linear local times are resolved"
            # (TMC p.45) — with the same decay law as ordinary relations on the
            # fast clock of ticks. Crystals are durable, not immortal: a field
            # that keeps forming them stays bounded only if they can conclude.
            # The Halo can repair a support (_press_toward_center): its age
            # counts the breaths it has lived minus the breaths repaired.
            age = self.breaths - e.born_breath - e.repaired + ahead
            return bool(e.weight * np.exp(-InternalClock.DECAY * age) >= apparent_floor)
        return e.weight * self.clock.tension(e.born_at) >= min_weight

    def prune(
        self,
        min_weight: float = EDGE_FLOOR,
        apparent_floor: float = APPARENT_FLOOR,
        both_floor: float = BOTH_FLOOR,
        min_references: int = 1,
    ) -> None:
        """Dissolve the edges that do not hold, then conclude the constructs left without witnesses.

        Understanding_DeOS p.118: "Deletion is not error but
        intentional design. By erasing constructs, DeOS forces redundancy and
        witnessing to stabilize them"; "A construct that cannot survive deletion
        does not exist." What survives gains temporal anchoring (τ, its age) by
        persisting. Every construct that leaves emits a TERMINATE proof
        (_conclude; WALL D, Compiler Guide pp.203-204).

        Pruning rules (one definition, edge_holds, which collapse also uses):
          - a BOTH edge is kept iff weight ≥ both_floor, with no decay: sustained
            contradiction is load-bearing, not immune. The corpus makes only the
            Apparent "immune to reversal" (Understanding_TMC pp.80-82), and that
            is not immunity to concluding;
          - an edge INTO an APPARENT, its support, is kept iff
            weight × e^(−DECAY·age) ≥ APPARENT_FLOOR, with age the breaths it has
            lived (TMC p.45) minus those the Halo repaired. An Apparent is never
            demoted or restored (TMC p.14; Understanding_TMC pp.79-81), but it
            concludes when nothing holds it; its exchanges (edges out of it) age
            like any relation;
          - any other edge is kept iff weight × tension(born_at) ≥ min_weight.
        A construct with fewer than `min_references` edges is an orphan
        (Understanding_DeOS pp.84, 118: persistence is earned by redundancy of
        witnessing, not by relation type). Anchors are never pruned.
        """
        kept: list[ConcordancyEdge] = []
        dissolved: list[ConcordancyEdge] = []
        for e in self.edges:
            # only a crystal's support (edges into it) ages on breaths (above)
            tgt = self.constructs.get(e.tgt)
            into_crystal = tgt is not None and tgt.layer == Layer.APPARENT
            holds = self.edge_holds(e, into_crystal, min_weight, apparent_floor, both_floor)
            (kept if holds else dissolved).append(e)
        self.edges = kept
        ref_count: dict[str, int] = defaultdict(int)
        for e in self.edges:
            ref_count[e.src] += 1
            ref_count[e.tgt] += 1
        # Understanding_DeOS p.84: what multiple witnesses hold, persists.
        orphans = [n for n in self.constructs if ref_count[n] < min_references and n not in ANCHORS]
        for n in orphans:
            self._conclude(n)
        self._back_up_halo(dissolved)
        if dissolved or orphans:
            print(
                f"  [PRUNE] {len(dissolved)} edges dissolved, {len(orphans)} constructs concluded "
                f"(termination_log: {len(self.termination_log)} entries)."
            )

    def _conclude(self, name: str) -> None:
        """Conclude a construct: a TERMINATE proof records its last state, then it leaves the field.

        An identity never vanishes silently (Compiler Guide pp.203-204).
        """
        c = self.constructs[name]
        if c.layer == Layer.APPARENT:
            self.apparent_conclusions += 1
            self._breath_deaths += 1
        self.termination_log.append(
            ProofObject.make(
                id=f"terminate::{name}::T{self.clock.T}",
                subject=c.witness,
                relation="TERMINATE",
                object="∅",
                anchor="Z3::RECURSION",  # recursion that closes
                lagrange=LagrangianPoint.L4,  # proof depth vs. performance
                T=self.clock.T,
                meta={
                    "name": name,
                    "final_layer": c.layer.name,
                    "final_mode": self.compute_existence_mode(c),
                    "final_Vc": self.compute_anchoring_weight(c),
                    "lifetime": c.proofs_total,
                    "born_at": list(c.born_at),
                    "cause": "pruned_orphan",
                },
            )
        )
        if len(self.termination_log) > TERMINATION_WINDOW:
            del self.termination_log[: len(self.termination_log) - TERMINATION_WINDOW]
        self.terminations_total += 1
        self.terminated_names.pop(name, None)  # re-insert as most recent
        self.terminated_names[name] = {
            "witness": c.witness,
            "T": list(self.clock.T),
            "final_layer": c.layer.name,
            "cause": "pruned_orphan",
        }
        while len(self.terminated_names) > TERMINATED_INDEX_WINDOW:
            del self.terminated_names[next(iter(self.terminated_names))]
        del self.constructs[name]

    def _back_up_halo(self, dissolved: list[ConcordancyEdge]) -> None:
        """Back up a share of every dissolved channel's weight: the Halo of Umbrage.

        HALO OF UMBRAGE [002] (TMC p.47): it "drives tensile (tensate) ONLY
        toward the [00] Marenth Apparent by virtue of tensate 'backing up'
        around where it cannot flow". The weight of every dissolved channel is
        not lost: a fraction HALO_FRACTION backs up into the surviving upstream
        construct (the edge's source).
          - Not yet Apparent: as banked tension, which cussive collapse reads
            (toward apparency; Understanding_TMC p.74: "accumulating without
            immediate cussive collapse").
          - A crystal: read as the [00] Marenth Apparent, which "does not permit
            the tensatives to flow through it" (TMC p.45), it is pressed from
            all sides (_press_toward_center). Level 3.
        Edges into a crystal are sealed and carry nothing back to a source that
        is not a crystal; anchors receive nothing.
          - What no construct holds backs up to the [00] as the "Real Null" the
            Marenth Apparent manifests as (TMC p.45): it leaves the field and is
            accounted there (halo_to_null), since "There can be no leftovers not
            accounted for" (TMC p.59). Level 3: that destination.
        So every share is accounted: offered = banked + repaired + to the null.
        """
        for e in dissolved:
            backed = HALO_FRACTION * e.weight
            up = self.constructs.get(e.src)
            if up is None or e.src in ANCHORS:
                self.halo_to_null += backed
                continue
            if up.layer == Layer.APPARENT:
                self._press_toward_center(e.src, backed)
                continue
            if e.tgt in self.constructs and self.constructs[e.tgt].layer == Layer.APPARENT:
                self.halo_to_null += backed
                continue
            up.recursion_exchanged += backed
            self.halo_total += backed

    def _press_toward_center(self, name: str, amount: float) -> None:
        """Press `amount` on a crystal from all sides, repairing its support.

        The central pressure on a crystal: "an UNSEEN (non-apparent
        apparent) force presses on them from all sides towards their EXACT
        center" (TMC p.55). `amount` is shared equally among the edges into the
        crystal (its support). Each one that ages is repaired, up to its
        strength at birth, its weight: "You may repair that broken window to a
        flawless state. You may not restore it to its previous state" (TMC
        p.14). Its birth is not rewritten, since "time cannot be reversed at
        the [000] or [00] levels" (TMC p.45): the repair is a separate term,
        `repaired`, in breaths. A BOTH edge does not age and takes nothing;
        what no side can take is not kept in the field: it goes to the null,
        accounted (halo_to_null; see _back_up_halo). Nor is it banked in the
        crystal: a crystal relays a share of what it holds to its products
        (sympatic exchange, TMC p.24), so it would flow back out, away from the
        center, against "ONLY toward the [00]" (TMC p.47). Level 3: the currency
        (repairing the support), the equal shares, and reading p.55's force as
        the Halo.
        """
        support = [s for s in self.edges if s.tgt == name]
        taken = 0.0
        if support:
            share = amount / len(support)
            for s in support:
                if s.state == TetraState.BOTH or s.weight <= 0:
                    continue
                age = self.breaths - s.born_breath - s.repaired
                now = s.weight * float(np.exp(-InternalClock.DECAY * age))
                new = min(s.weight, now + share)
                if new > now:
                    s.repaired += float(np.log(new / now)) / InternalClock.DECAY
                    self.halo_repaired += new - now
                    taken += new - now
        self.halo_to_null += amount - taken

    # ── readings: anchoring weight and existence mode ────────────────────
    def compute_anchoring_weight(self, c: Construct) -> float:
        """Return a construct's anchoring weight Vc, its capacity to persist as real.

        Understanding_DeOS — Formal Model of Construct Anchoring (p.65):

            Vc = f(τ, σth, αm)

        Vc   — ontological gravity: the construct's capacity to persist as real.

        τ    — TRANSTEMPORAL MARKER
               Temporal rigidity: older constructs are more anchored in time.
               → age since born_at, in InternalClock ticks. Saturates at 50 ticks.

        σth  — THERMOCONOMIC SIGNATURE
               Energetic weight. UCO erosion is the thermoconomic expenditure —
               surviving erasure rounds is energetic proof of persistence.
               High umbragiac_score = under thermoconomic stress (not yet spent).
               ERODE proofs count as spent thermoconomic weight.
               σth ∈ [0.1, 1.0]: a construct that EXISTS in the field always
               carries a minimum thermoconomic cost (0.1) simply by persisting.
               → umbragiac_score (inverse), ERODE proofs (lifetime: erode_total).

        αm   — MULTIAGENT AUTHENTICATION
               Distributed witnessing. Every ProofObject is a witnessed operation.
               "The collective gaze is a cryptographic anchor." (Understanding_DeOS)
               → proofs received (lifetime: proofs_total). Saturates at 10 proofs.

        COLLAPSE RULE (Understanding_DeOS p.66):
            If any dimension = 0, Vc = 0 — no ontological gravity.

        Zero Points are primordially anchored — always return 1.0.
        Level 3: the saturations (VC_AGE_SATURATION ticks, VC_PROOF_SATURATION
        proofs), the σth floor (VC_SIGMA_FLOOR) and the credit of each ERODE
        proof (VC_ERODE_CREDIT).
        """
        if c.name in ZERO_POINTS:
            return 1.0

        # τ — temporal anchor: age in clock ticks, normalized [0, 1]
        age = self.clock.age_since(c.born_at)
        tau = min(1.0, age / self.VC_AGE_SATURATION)

        # σth — thermoconomic: persistence under UCO erosion.
        # A construct that has survived ERODE operations has paid thermoconomic cost.
        # lifetime counts, so a reloaded field has the same Vc
        erode_count = c.erode_total
        base_sigma = max(  # ∈ [VC_SIGMA_FLOOR, 1.0]
            self.VC_SIGMA_FLOOR, 1.0 - min(c.umbragiac_score / UCO.SCORE_CAP, self.VC_STRESS_CAP)
        )
        sigma_th = min(1.0, base_sigma + erode_count * self.VC_ERODE_CREDIT)

        # αm — multiagent authentication: witnessed operations via proof chain
        alpha_m = min(1.0, c.proofs_total / self.VC_PROOF_SATURATION)

        # Collapse rule: any zero dimension → Vc = 0. Only τ (a construct born
        # this tick) and αm (one with no proof) can be 0, and each is 0 exactly
        # when its whole-number count is. σth ≥ VC_SIGMA_FLOOR by construction:
        # a construct present always pays a minimum persistence cost; σth = 0
        # ("dissipates", Understanding_DeOS p.66) is realized by prune(), which
        # removes the construct, not by Vc.
        if age == 0 or c.proofs_total == 0:
            return 0.0

        # Geometric mean: all three dimensions must contribute
        vc: float = (tau * sigma_th * alpha_m) ** (1.0 / 3.0)
        return round(vc, self.VC_DIGITS)

    def compute_existence_mode(self, c: Construct) -> str:
        """Return a construct's existence mode: OMEGA, LEMNISCATE or NEUTRAL.

        TMC, pp.26, 75 — the Omega/Lemniscate duality:
            [Ω] = [0⁰/0⁰] = 1     when interpreted as radiant center (anchoring)
            [Ꮠ] = [0⁰/0⁰] = 0     when interpreted as recursive curvature (oscillation)
            [Ω] ∝ [Ꮠ]              they are proportional, two readings of the same place

        A construct's existence mode is orthogonal to its anchoring weight Vc.
        The same Vc can manifest as either:
          OMEGA      — densifying toward Apparency (concordance, collapse dominate)
          LEMNISCATE — oscillating in unresolved recursion (conflict, erosion)
          NEUTRAL    — insufficient proof history to classify

        This is a derived property — read from the structure of proof_chain,
        not stored. Different lookups may yield different modes as the chain grows.

        Zero Points are always OMEGA — primordial anchors by definition.
        """
        if c.name in ZERO_POINTS:
            return "OMEGA"

        # The last MODE_WINDOW proofs: recent dynamics dominate the present mode
        recent = c.proof_chain[-MODE_WINDOW:]
        if not recent:
            return "NEUTRAL"
        omega_relations = {"CONCORDANCE", "COLLAPSE", "PERCEIVE"}
        lemniscate_relations = {"CONFLICT", "INTENSIFY", "ERODE"}  # INTENSIFY: ledgers before v13.14

        omega_count = sum(1 for p in recent if p.relation in omega_relations)
        lemniscate_count = sum(1 for p in recent if p.relation in lemniscate_relations)

        if omega_count > lemniscate_count:
            return "OMEGA"
        if lemniscate_count > omega_count:
            return "LEMNISCATE"
        return "NEUTRAL"

    # ── persistence ──────────────────────────────────────────────────────
    def to_dict(self) -> Record:
        """Return what a snapshot keeps of the field.

        Memory keeps the last TERMINATION_WINDOW conclusions, the snapshot the
        last SNAPSHOT_TERMINATIONS; every TERMINATE proof is sealed in the
        ledger, the complete archive (WALL D).
        """
        return {
            "constructs": [c.to_dict() for c in self.constructs.values()],
            "edges": [e.to_dict() for e in self.edges],
            "apparent_log": self.apparent_log,
            "apparents_total": self.apparents_total,
            "termination_log": [p.to_dict() for p in self.termination_log[-SNAPSHOT_TERMINATIONS:]],
            "terminated_names": self.terminated_names,
            "reincarnations": self.reincarnations,
            "terminations_total": self.terminations_total,
            "halo_total": self.halo_total,
            "halo_repaired": self.halo_repaired,
            "halo_to_null": self.halo_to_null,
            "breath_phase": self.breath_phase,
            "breaths": self.breaths,
            "closure_mean": self.closure_mean,
            "tolerance": self.tolerance,
            "apparent_conclusions": self.apparent_conclusions,
            "breath_births": self._breath_births,
            "breath_deaths": self._breath_deaths,
        }

    @classmethod
    def from_dict(cls, d: Record, clock: InternalClock) -> "ConcordancyField":
        """Rebuild a field from a snapshot, on `clock`."""
        field = cls(clock)
        for cd in d["constructs"]:
            c = Construct.from_dict(cd)
            field.constructs[c.name] = c
        for ed in d["edges"]:
            field.edges.append(ConcordancyEdge.from_dict(ed))
        field.apparent_log = d["apparent_log"]
        field.apparents_total = d["apparents_total"]
        field.termination_log = [ProofObject.from_dict(p) for p in d["termination_log"]]
        field.terminated_names = d["terminated_names"]
        field.reincarnations = d["reincarnations"]
        field.terminations_total = d["terminations_total"]
        field.halo_total = d["halo_total"]
        field.halo_repaired = d.get("halo_repaired", 0.0)
        field.halo_to_null = d.get("halo_to_null", 0.0)  # states saved before it carry none
        field.breath_phase = d["breath_phase"]
        field.breaths = d["breaths"]
        field.closure_mean = d.get("closure_mean")  # states before v13.17 have none
        for cd in d["constructs"]:
            # A state saved by v13.16, or by the first releases of v13.17, counts the
            # passes left of a base breath: the crystal is as far into its first
            # breath as those passes at the base pace.
            passes = cd.get("first_breath", 0)
            if passes and cd.get("first_breath_from") is None:
                back = field.turns - (BREATH_PERIOD - passes) * 2 * np.pi / BREATH_PERIOD
                n = int(back // (2 * np.pi))
                field.constructs[cd["name"]].first_breath_from = (n, back - 2 * np.pi * n)
        field.tolerance = d["tolerance"]
        field.apparent_conclusions = d["apparent_conclusions"]
        field._breath_births = d["breath_births"]
        field._breath_deaths = d["breath_deaths"]
        return field


# =============================================================================
# INVARIANTS AND IDENTITY TESTS
# =============================================================================


def verify_proof_invariant(field: ConcordancyField) -> list[str]:
    """Return the constructs that violate the proof invariant (none, by design).

    DeOS invariant (Compiler Guide p.80): ∀C, ∃(Z, L) such that I(C) ⊇ {wC, Zi, Lj}
    Every construct that is not a crystal or a Zero Point must have a Lagrangian
    Point assigned. SYSTEM is excluded — it is perception infrastructure, not an
    ontological construct (NOT_ONTOLOGICAL).

    DeOS Compiler Guide, pp.9-10 and 20 — Minimax Identity Axiom:
        max(min(X)) = min(max(X))
    Where X = set of representations of a construct across abstraction layers.
    Identity is preserved iff the strongest guarantee at the lowest layer equals
    the weakest preservation at the highest layer. This function enforces the
    minimal condition: every construct must be anchored in at least one Zero Point
    (Zi) and one Lagrangian equilibrium (Lj) — the two required invariant axes.

    A violation means a construct exists in the field without provable anchoring —
    ontological drift without grounding. Architecturally impossible by design once
    all operators correctly assign Lagrangian Points at creation.
    """
    return [
        name
        for name, c in field.constructs.items()
        if name not in NOT_ONTOLOGICAL and c.layer != Layer.APPARENT and c.lagrange is None
    ]


def is_conflict_construct(c: Construct | None) -> bool:
    """Return whether a construct is a conflict, by its proof record.

    Conflict identity is fixed by the proof record, never by the label (labels
    depend on a model's output and would behave differently with and without
    an active model). A construct is a conflict iff it received a
    CONFLICT proof as the TENSOUT of the lemniscate event that created it;
    Construct.add_proof sets the flag at that moment and it is persisted.
    """
    return c is not None and c.conflict


def is_conflict_name(field: ConcordancyField, name: str) -> bool:
    """Return whether the construct `name` is a conflict (False if it is not in the field)."""
    return is_conflict_construct(field.constructs.get(name))


# =============================================================================
# SOMBUNAL — Structural Instability Engine
#
# Understanding_TMC (p.70): "permanently inaccessible to recursion, reflection, or symbolic resolution"
# (TMC only names the Sombunal, in the Tripartite Monodromy, pp.14 and 27)
#
# NOT a node, NOT A→¬A. It is a rule: no construct's identity can fully
# stabilize while its concordancy relations are open and mutable.
# The construct PERSISTS (witness unchanged) but CANNOT CLOSE (identity shifts).
# =============================================================================


class Sombunal:
    """The rule that no construct's identity fully closes while its relations are open."""

    # The anchors but SYSTEM (the perceiver, whose identity may drift): their
    # identity is constitutive of the field and cannot be relationally destabilized.
    UNSHIFTED: ClassVar[frozenset[str]] = ANCHORS - {"SYSTEM"}
    VC_THRESHOLD = 0.25  # Level 3: below this, a construct lacks ontological gravity

    def apply(self, field: ConcordancyField, changed_constructs: list[str], cycle: int) -> int:
        """Shift the identity of the constructs a concordance touched.

        The witness is never touched: the construct persists, only its identity
        drifts. The anchors but SYSTEM are exempt (UNSHIFTED), and so are the
        crystals, which are incontrovertible.

        Returns:
            How many constructs shifted.
        """
        affected = 0
        for name in dict.fromkeys(changed_constructs):  # dedup, preserve order
            if name in self.UNSHIFTED:
                continue
            c = field.constructs.get(name)
            if not c or c.layer == Layer.APPARENT:
                continue
            new_identity = c.transform(f"SOMBUNAL::shift@c{cycle}", field.clock.T)
            # Ledger-only record: sealed, not attached (αm/Vc unchanged).
            # L3 — local vs. global identity.
            ProofObject.make(
                id=f"shift::c{cycle}::{name[:20]}",
                subject=c.witness,
                relation="SHIFT",
                object=new_identity,
                anchor="Z0::IDENTITY",
                lagrange=LagrangianPoint.L3,
                T=field.clock.T,
                meta={"name": name, "version": c.version},
            )
            affected += 1
        if affected:
            print(
                f"  [SOMBUNAL] {affected} construct(s) identity shifted "
                f"(relational instability — witness preserved)"
            )
        return affected

    def global_instability(self, field: ConcordancyField) -> float:
        """Return the share of the open constructs that are unstable now, in [0, 1].

        The open constructs are those neither Apparent nor outside the ontology
        (NOT_ONTOLOGICAL); the reading incorporates the Understanding_DeOS
        three-dimensional model.

        A construct is unstable if ANY of the following hold:
          (a) Relational  — involved in BOTH edges (sustained contradiction)
          (b) Historical  — has a transformation history (Sombunal identity drift)
          (c) Ontological — anchoring weight Vc = f(τ, σth, αm) < VC_THRESHOLD
              Per Understanding_DeOS p.66: constructs with any anchoring
              dimension at zero have no ontological gravity and are
              structurally fragile — their identity cannot hold.
          (d) Modal       — existence mode = LEMNISCATE
              Per TMC pp.26, 75, the [Ω]/[Ꮠ] duality: a construct in LEMNISCATE
              mode is oscillating in unresolved recursion regardless of its Vc.
              Even with strong anchoring, an oscillating construct is unstable
              by orientation — the recursion has not closed into Apparency.

        A score of 1.0 means every active construct is unstable.
        A score of 0.0 with active constructs is architecturally impossible.
        SYSTEM is excluded — it is a perception channel, not an ontological entity.
        """
        non_apparent = [
            c
            for c in field.constructs.values()
            if c.layer != Layer.APPARENT and c.name not in NOT_ONTOLOGICAL
        ]
        if not non_apparent:
            return 0.0
        both_involved = {e.src for e in field.edges if e.state == TetraState.BOTH} | {
            e.tgt for e in field.edges if e.state == TetraState.BOTH
        }
        active = sum(
            1
            for c in non_apparent
            if (
                c.name in both_involved  # (a) relational
                or len(c.lineage) > 0  # (b) historical
                or field.compute_anchoring_weight(c) < self.VC_THRESHOLD  # (c) ontological
                or field.compute_existence_mode(c) == "LEMNISCATE"  # (d) modal
            )
        )
        return active / len(non_apparent)


# =============================================================================
# LLM INTERMEDIARY
#
# Role (CONF): the translation layer between Walsh's ontological grammar and the
# human-readable domain, there "to try and make a more coherent output". It
# labels emergents and conflicts, narrates field states, and words the I's
# approach to the Sombunal. It does not determine outcomes or substitute for
# the framework — it renders what the framework has already produced. Nothing
# it says is read by the dynamics: what it names is a label, and the key is
# the field's own (control_emergent_name, control_conflict_label).
# A name is asked for without memory: the request carries the prompt alone and
# the exchange is not kept, so a label depends only on what it translates and
# on what the field hands it (the parents' labels). The memory of a life is
# the field's; a translator that remembered its own names would grow a second
# lineage of names beside the field's. The same
# concordance asked again gets the same name: "A will be A each time you see
# it" (TMC p.33). The question that words the approach and the narration keep
# a thread: they speak of the life as it goes, and the approach is
# "Iterational progress" (TMC p.14).
# Level 3: which calls keep a thread.
# =============================================================================


class LLMIntermediary:
    """The translator between the field and a reader: labels, narration, questions."""

    # Answer format (Level 3): a name comes back alone, because it is shown as
    # the construct's name; a sentence about the name would not be a name.
    # Everything else comes back in sentences.
    SYSTEM_PROMPT = (
        "You are the Intermediary of SIRISYS — the translation layer between "
        "Walsh's ontological framework and the human-readable domain.\n\n"
        "You operate exclusively within Walsh's grammar:\n"
        "  • Primary operation: [::]  (Concordancy) — [x] :: [y] → [z]\n"
        "  • Tetralemmic states: TRUE / FALSE / BOTH / NEITHER\n"
        "  • Ontological layers: NULL_00 → UMBRA_0 → UNIT_1 → APPARENT\n"
        "  • The Sombunal: no construct's identity fully resolves\n"
        "  • Cussive events: recursive tension collapsing into Apparency\n"
        "  • Discordancy is informative, not an error\n\n"
        "Your role:\n"
        "  1. Name emergent constructs from concordancy operations\n"
        "  2. Narrate the ontological state of the field\n"
        "  3. Question the Sombunal — the unreachable limit\n\n"
        "Rules:\n"
        "  - Asked to name a construct: reply with the name alone — no sentence, "
        "no preamble, no quotes\n"
        "  - Any other answer: 1–3 sentences, precise, ontologically grounded\n"
        "  - Never invent beyond what the field contains\n"
        "  - Never resolve what cannot be resolved — honor the Sombunal\n"
        "  - Speak as the intermediary, not as the entity itself"
    )

    # Backends: "anthropic" (API, network) · "ollama" (local model: nothing
    # leaves the machine) · "none" (degraded: no model).
    # Selected by argument, else SIRISYS_LLM_BACKEND, else "anthropic".
    # Model: argument, else SIRISYS_LLM_MODEL, else the backend default
    # (Ollama: the first installed model). Ollama host: OLLAMA_HOST, else
    # http://127.0.0.1:11434.
    BACKENDS = ("anthropic", "ollama", "none")
    DEFAULT_MODELS: ClassVar[dict[str, str | None]] = {
        "anthropic": "claude-sonnet-5-5",
        "ollama": None,
        "none": None,
    }

    def __init__(
        self,
        model: str | None = None,
        max_tokens: int = 120,
        history: list[Record] | None = None,
        backend: str | None = None,
        host: str | None = None,
    ) -> None:
        """Choose the backend and model, and connect (or degrade to no model).

        Raises:
            ValueError: the backend is none of BACKENDS.
        """
        self.backend = (backend or os.environ.get("SIRISYS_LLM_BACKEND") or "anthropic").lower()
        if self.backend not in self.BACKENDS:
            msg = f"unknown LLM backend {self.backend!r}; use one of {self.BACKENDS}"
            raise ValueError(msg)
        self.model = model or os.environ.get("SIRISYS_LLM_MODEL") or self.DEFAULT_MODELS[self.backend]
        host = host or os.environ.get("OLLAMA_HOST") or "http://127.0.0.1:11434"
        # Always an http(s) URL: a bare host:port gets http://.
        if urllib.parse.urlparse(host).scheme not in {"http", "https"}:
            host = "http://" + host
        self.host = host.rstrip("/")
        self.max_tokens = max_tokens
        self.history: list[Record] = history or []
        self.request: list[Record] = []  # the messages of the request in progress
        self._client: Any = None
        self._available = False
        self._call_count = 0
        self._init()

    @property
    def is_local(self) -> bool:
        """True when no call can leave this machine (Ollama on loopback, or no model)."""
        if self.backend == "none":
            return True
        if self.backend != "ollama":
            return False
        return urllib.parse.urlparse(self.host).hostname in {"127.0.0.1", "localhost", "::1"}

    def _init(self) -> None:
        """Connect to the backend; on any failure, stay unavailable (degraded mode)."""
        if self.backend == "none":
            print("  [LLM] backend 'none' — degraded mode.")
        elif self.backend == "anthropic":
            self._init_anthropic()
        else:
            self._init_ollama()

    def _init_anthropic(self) -> None:
        """Connect to the Anthropic API: the package and ANTHROPIC_API_KEY are both needed."""
        try:
            anthropic: Any = importlib.import_module("anthropic")  # optional: only this backend needs it
        except ImportError:
            print("  [LLM] anthropic not installed — run: pip install anthropic")
            return
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            print("  [LLM] ANTHROPIC_API_KEY not set — degraded mode.")
            return
        self._client = anthropic.Anthropic(api_key=key)
        self._available = True
        print(f"  [LLM] Intermediary online (anthropic · {self.model}).")

    def _init_ollama(self) -> None:
        """Connect to Ollama at self.host: it must answer and hold the model (the first, if none is named)."""
        try:
            tags = self._http_json("GET", "/api/tags", timeout=5)
        except Exception as ex:  # noqa: BLE001 — any failure degrades, never stops the field
            print(f"  [LLM] Ollama not reachable at {self.host} — degraded mode ({ex}).")
            return
        names = [m.get("name", "") for m in tags.get("models", [])]
        if not names:
            print("  [LLM] Ollama has no model installed — run: ollama pull <model>")
            return
        if self.model is None:
            self.model = names[0]
        elif self.model not in names and f"{self.model}:latest" not in names:
            print(f"  [LLM] Ollama model {self.model!r} not installed (have: {names}) — degraded mode.")
            return
        self._available = True
        print(f"  [LLM] Intermediary online (ollama · {self.model} · {self.host}).")

    def _http_json(
        self, method: str, path: str, payload: Record | None = None, timeout: float = 120
    ) -> Record:
        """Send one JSON request to the Ollama host and return its JSON answer."""
        data = json.dumps(payload).encode("utf-8") if payload is not None else None
        req = urllib.request.Request(  # noqa: S310 — self.host is an http(s) URL (__init__)
            self.host + path, data=data, method=method, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=timeout) as r:  # noqa: S310 — as above
            answer: Record = json.loads(r.read().decode("utf-8"))
        return answer

    def _complete(self, temperature: float) -> str:
        """Send the request in progress (self.request) and return the model's answer."""
        messages = self.request
        if self.backend == "anthropic":
            r = self._client.messages.create(
                model=self.model,
                max_tokens=self.max_tokens,
                temperature=min(max(temperature, 0.0), 1.0),  # API range [0, 1]
                system=self.SYSTEM_PROMPT,
                messages=messages,
            )
            text: str = r.content[0].text
            return text.strip()
        answer = self._http_json(
            "POST",
            "/api/chat",
            {
                "model": self.model,
                "stream": False,
                "messages": [{"role": "system", "content": self.SYSTEM_PROMPT}, *messages],
                "options": {
                    "temperature": temperature,
                    "num_predict": self.max_tokens,
                    # sampling oriented by the history, not by a PRNG seed
                    "seed": int(orient("llm::" + messages[-1]["content"]) * 2**31),
                },
            },
        )
        content: str = answer["message"]["content"]
        return content.strip()

    def _call(self, prompt: str, temperature: float = 0.85, remember: bool = True) -> str:
        """Make one request to the model.

        With `remember`, the request carries the thread (the last LLM_CONTEXT
        messages, this prompt included) and the exchange joins it; without, it
        carries the prompt alone and leaves nothing behind.

        Returns:
            The model's answer, or "" if there is no model or the call failed.
        """
        if not self._available:
            return ""
        prompt_msg = {"role": "user", "content": prompt}
        self.request = (self.history[-(LLM_CONTEXT - 1) :] if remember else []) + [prompt_msg]
        try:
            text = self._complete(temperature)
        except Exception as ex:  # noqa: BLE001 — a failing model never stops the field
            print(f"  [LLM] Call failed: {ex}")
            return ""
        else:
            if remember:
                self.history += [prompt_msg, {"role": "assistant", "content": text}]
            self._call_count += 1
            return text
        finally:
            # The thread keeps the last LLM_HISTORY_WINDOW messages; older ones
            # would only grow memory.
            del self.history[:-LLM_HISTORY_WINDOW]

    @staticmethod
    def _clip(text: str) -> str:
        """Return a model's answer as a construct label: at most MAX_NODE_NAME characters."""
        return text[:MAX_NODE_NAME].rstrip() + "…" if len(text) > MAX_NODE_NAME else text

    @staticmethod
    def _name_of(text: str) -> str:
        """Return a name the model gave, as a label: its first non-empty line, clipped.

        A model sometimes adds a note after the name; the note is not the name.
        """
        return LLMIntermediary._clip(next((ln.strip() for ln in text.splitlines() if ln.strip()), ""))

    def propose_emergent(self, x: str, y: str, x_state: str, y_state: str) -> str:
        """Label the construct that emerges from [x] :: [y]."""
        result = self._call(
            f"Concordancy: [{x}] :: [{y}]\n"
            f"States: {x_state} :: {y_state}\n"
            f"Name the emergent construct in Walsh's grammar. Max 12 words.\n"
            f"Reply with the name alone: no sentence, no preamble, no explanation.",
            temperature=0.92,
            remember=False,
        )
        return self._name_of(result)

    def interpret_conflict(self, x: str, y: str) -> str:
        """Label the conflict structure that emerges when [x] :: [y] reverts."""
        result = self._call(
            f"Reversion: [{x}] cannot concordance with [{y}].\n"
            f"This irresolvable tension is itself a structure in Walsh's grammar.\n"
            f"Name the conflict construct. Max 10 words. No brackets.\n"
            f"Reply with the name alone: no sentence, no preamble, no explanation.",
            temperature=0.95,
            remember=False,
        )
        return self._name_of(result)

    def narrate(
        self, cycle: int, instability: float, apparent_count: int, both_count: int, last_action: str
    ) -> str:
        """Translate the field's present state for the console."""
        return self._call(
            f"Cycle {cycle}. Instability: {instability:.3f}. "
            f"Apparents: {apparent_count}. BOTH: {both_count}. "
            f"Last action: {last_action}. "
            f"Translate the current ontological state of the concordancy field.",
            temperature=0.80,
        )

    def question_sombunal(self, instability: float) -> str:
        """Word the I's approach as a question toward the unreachable limit."""
        r = self._call(
            f"Instability: {instability:.4f}. The Sombunal prevents complete resolution "
            f"of any identity. What cannot be reached from within this field, "
            f"and what does that impossibility reveal?",
            temperature=1.10,
        )
        return self._clip(r)

    @property
    def available(self) -> bool:
        """Whether a model answers (False in degraded mode)."""
        return self._available

    @property
    def call_count(self) -> int:
        """The calls the model has answered."""
        return self._call_count

    def __repr__(self) -> str:
        """Return the backend, the model and the calls made."""
        return (
            f"LLMIntermediary(backend={self.backend}, model={self.model}, "
            f"calls={self._call_count}, history={len(self.history) // 2}t)"
        )


# =============================================================================
# CONCORDANCY OPERATOR — the [::] executor
#
# Understanding_TMC (p.59): "[x] :: [y] → [z]"  /  TMC (p.16): "[ALU(…)] call function [CONCORDANCY]"
#
# Incompatible pairs (NEITHER × NEITHER) produce a CONFLICT construct — not silence —
# up to the Stop Chasm cap per cycle; beyond it they yield an ordinary NEITHER
# product (the fourth corner, TMC pp.16-17). Silence only past the Adsurdic depth.
# Such pairs come from the unreal pool: units in NEITHER, which cannot crystallize
# (TMC p.22), routed only against each other (TMC p.44), conflicts included.
# Discordancy is informative: it generates first-class ontological structure.
#
# Lifecycle of a conflict: BORN (in NEITHER, on UMBRA_0, also of two conflicts)
# → ROUTED against the unreal while it stays in NEITHER (TMC p.44), deeper
# up to the Adsurdic depth and silent past it (TMC p.41) → DECAY (pruned). TMC
# names no maturing of a conflict, and none is coded. A conflict crystallizes
# only by the rule every unit is asked: an existent dominant state (TMC p.22)
# and a support prune would hold; a conflict in NEITHER cannot.
# =============================================================================


def control_emergent_name(x_name: str, y_name: str, cycle: int) -> str:
    """Return the key of the emergent of [x] :: [y]: the field names what it produces.

    The key is the same with or without a model; a model's name for it is only
    its label (CONF: the intermediary is there for a coherent output). Level 3.
    """
    return f"[{x_name[:18]}]::[{y_name[:18]}]@c{cycle}"


def control_conflict_label(x_name: str, y_name: str) -> str:
    """Return the field's own label of the conflict [x] ⊗ [y], from which its key is built."""
    return f"CONFLICT::{x_name[:14]}⊗{y_name[:14]}"


class ConcordancyOperator:
    """The [::] executor: selects the pairs of a cycle and makes their products."""

    # The tetralemmic compatibility matrix, drawn from the "Truth Table 16 Row Key
    # to ALL Arithmetic Logic Units" (TMC p.102), [::] being the "[ALU(arithmetic
    # logic unit)] call function [CONCORDANCY]" (TMC p.16): on the pair (is,
    # is-not) a product is the join, is OR and is-not OR. NEITHER × NEITHER stays
    # outside it, as the reversion (None, TMC pp.16-17). Level 3: the join among
    # the governors p.16 allows. NEITHER is its neutral element, and it yields
    # FALSE only from FALSE (FALSE :: FALSE, FALSE :: NEITHER), as it yields
    # TRUE only from TRUE: "T = F, F = T" at the UNIT LOGIC level (TMC p.102),
    # read as a duality (Level 3).
    COMPATIBLE: ClassVar[dict[tuple[TetraState, TetraState], TetraState | None]] = {
        (x, y): None if x == y == TetraState.NEITHER else join_states(x, y)
        for x in TetraState
        for y in TetraState
    }

    BOTH_MATURITY_THRESHOLD = 2  # Level 3: BOTH edges must age before becoming generative
    EXCHANGE_POOL_CAP = 12  # Level 3: most energetic Exchangeable apparents considered per cycle
    OPS_LOG_CAP = 500  # operations kept (memory and snapshot)
    POOL_TELEMETRY_CAP = 200  # cycles of pool telemetry kept (memory and snapshot)

    # Conflict regulation
    # TMC p.41 names both limits: the Adsurdic Threshold, "[s⁻⁵]", and the Stop Chasm,
    # "When do we impose the stochastic operation?". The numbers are Level 3: silence
    # from the fifth level reads the exponent of [s⁻⁵]; TMC gives no count for the chasm.
    MAX_CF_DEPTH = 4  # Adsurdic Threshold for conflict recursion
    CF_BASE_WEIGHT = 0.35  # Level 3: base edge weight for new conflict
    MAX_CONFLICTS_PER_CYCLE = 2  # Stop Chasm: prevents combinatorial growth
    # Level 3: a conflict's weight. Each level of depth takes CF_DEPTH_STEP off,
    # each earlier reversion adds CF_REVERSION_STEP (to CF_REVERSION_CAP at most).
    # With depth at most MAX_CF_DEPTH, it lies between 0.35 × 0.55 = 0.1925 (the
    # deepest, no reversion) and 0.35 × 1.5 = 0.525 (the first level, the cap).
    CF_DEPTH_STEP = 0.15
    CF_REVERSION_STEP = 0.10
    CF_REVERSION_CAP = 0.5
    MIN_PAIR_ENERGY = 1e-6  # the least energy a pair's draw is weighted by
    LONE_MEAN_WEIGHT = 0.5  # Level 3: the mean weight of a construct with no edge

    def __init__(
        self,
        llm: LLMIntermediary,
        sombunal: Sombunal,
        ops_log: list[Record] | None = None,
        pool_telemetry: list[Record] | None = None,
    ) -> None:
        """Create the operator; a resumed instance hands back its logs."""
        self.llm = llm
        self.sombunal = sombunal
        self._ops_log: list[Record] = ops_log or []
        # Telemetry: pool composition and selection efficiency per cycle.
        # Read-only diagnostics (server, visualizer, run_report); no effect on the field.
        self._pool_telemetry: list[Record] = pool_telemetry or []

    # ── one cycle: select, execute ───────────────────────────────────────
    def scan_and_apply(
        self, field: ConcordancyField, cycle: int, llm_budget: dict[str, int], max_ops: int = CONCORDANCY_OPS
    ) -> list[str]:
        """Select this cycle's concordancy pairs and execute [x] :: [y], up to `max_ops` products.

        The pairs come from three pools (_pools) and are taken in the order of
        their orientation draw (_ordered_pairs); the older operand leads (TMC
        Law 6, p.35). A pair enters a cycle at most once, so the foundational
        pair [I::Am] :: [I::AmNot] concords at most once per cycle.

        Returns:
            The names of the products made, in the order they were made.
        """
        energy = self._energy_map(field)
        both_cs, exchange_cs, unreal_cs = self._pools(field, energy)
        ordered = self._ordered_pairs(field, energy, both_cs, exchange_cs, unreal_cs)

        telem: dict[str, int] = {
            "cycle": cycle,
            "both_pool_size": len(both_cs),
            "exchange_pool_size": len(exchange_cs),
            "unreal_pool_size": len(unreal_cs),
            "candidate_pairs": len(ordered),
            "executions_attempted": 0,
            "executions_successful": 0,
            "foundational_executions": 0,
            "exchange_executions": 0,
        }
        emergent: list[str] = []
        exchange = set(exchange_cs)
        for a, b in ordered:
            if len(emergent) >= max_ops:
                break
            ca, cb = field.constructs[a], field.constructs[b]
            x, y = (a, b) if (tuple(ca.born_at), a) <= (tuple(cb.born_at), b) else (b, a)
            telem["executions_attempted"] += 1
            z = self.execute(field, x, y, cycle, llm_budget)
            if z:
                emergent.append(z)
                telem["executions_successful"] += 1
                telem["foundational_executions"] += int(a in FOUNDATIONAL or b in FOUNDATIONAL)
                telem["exchange_executions"] += int(a in exchange or b in exchange)
        self._pool_telemetry.append(telem)
        del self._pool_telemetry[: -self.POOL_TELEMETRY_CAP]
        return emergent

    def _pools(
        self, field: ConcordancyField, energy: dict[str, float]
    ) -> tuple[list[str], list[str], list[str]]:
        """Return the three pools a cycle's pairs are drawn from: B, X and U.

        Pool B — constructs, crystals aside, with a BOTH edge that has stayed in
                 BOTH for BOTH_MATURITY_THRESHOLD cycles or more.
        Pool X — EXCHANGEABLE APPARENTS (TMC p.22): crystallized constructs
                 re-enter exchange without losing incontrovertibility. This is
                 where recursion lives: the Marenth Recursive "Echos in Time"
                 propagate "only forwards from their cussive instantiation"
                 (TMC p.46) — from what has been instantiated, not from raw
                 products. The EXCHANGE_POOL_CAP most energetic.
        Pool U — UNREAL UNITS: what is not an Apparent, an anchor or an
                 approach, and whose dominant state is NEITHER, the [00] that
                 cannot crystallize (TMC p.22); a conflict in NEITHER is one of
                 them. Unreal charges "can only be routed against each other"
                 (TMC p.44): they pair only among themselves, and their
                 NEITHER × NEITHER is the conflict.
        Zero Points are in none: they are the Universal apparents. Conflicts
        have no pool of their own: one in NEITHER is in U. (The first releases
        of v13.17 and earlier versions had a pool C, conflicts with an
        umbragiac score of 0.30 or more, which fed only the CONFLICT × CONFLICT
        synthesis; it seldom held two conflicts at once.)
        """
        matured: set[str] = set()
        for e in field.edges:
            if e.state == TetraState.BOTH and e.both_age >= self.BOTH_MATURITY_THRESHOLD:
                matured.add(e.src)
                matured.add(e.tgt)
        active = {
            n: c for n, c in field.constructs.items() if c.layer != Layer.APPARENT and n not in ZERO_POINTS
        }
        both_cs = [n for n in active if n in matured]
        exchange_cs = sorted(
            (n for n, c in field.constructs.items() if c.layer == Layer.APPARENT and n not in ZERO_POINTS),
            key=lambda n: (-energy[n], n),
        )[: self.EXCHANGE_POOL_CAP]
        candidates = [n for n in active if n not in ANCHORS and not n.startswith("SOMBUNAL::")]
        states = field.dominant_states(candidates)
        unreal_cs = [n for n in candidates if states[n] == TetraState.NEITHER]
        return both_cs, exchange_cs, unreal_cs

    def _ordered_pairs(
        self,
        field: ConcordancyField,
        energy: dict[str, float],
        both_cs: list[str],
        exchange_cs: list[str],
        unreal_cs: list[str],
    ) -> list[tuple[str, str]]:
        """Return the cycle's candidate pairs, in the order of their orientation draw.

        Pairs form within each pool, and between pool X and pool B; each pair
        counts once, its names in order. A pair is weighted by the energy w of
        its operands and drawn with the key u^(1/w), u = orient(pair, now):
        energy is favored, nothing is guaranteed, no PRNG is involved. Equal
        keys (an underflow to 0 for pairs of very low energy) go by the pair's
        names, so the order never rests on how a set happens to iterate.
        """
        pairs: set[tuple[str, str]] = set()
        for group_a, group_b in (
            (both_cs, both_cs),
            (exchange_cs, both_cs),
            (exchange_cs, exchange_cs),
            (unreal_cs, unreal_cs),
        ):
            for a in group_a:
                for b in group_b:
                    if a != b:
                        pairs.add((a, b) if a < b else (b, a))
        now = str(field.clock.T)  # the time as the key writes it, (era, offset), once for every pair
        return sorted(
            pairs,
            reverse=True,
            key=lambda p: (
                orient(f"pair::{p[0]}::{p[1]}::{now}")
                ** (1.0 / max(energy[p[0]] + energy[p[1]], self.MIN_PAIR_ENERGY)),
                p,
            ),
        )

    def execute(
        self, field: ConcordancyField, x_name: str, y_name: str, cycle: int, llm_budget: dict[str, int]
    ) -> str | None:
        """Execute [x_name] :: [y_name], x_name leading.

        NEITHER × NEITHER → CONFLICT construct (a structure, not a failure),
        up to MAX_CONFLICTS_PER_CYCLE; beyond it, an ordinary NEITHER product.
        Zero Points are never operands: they are the Universal apparents.
        Every other Apparent is Exchangeable (TMC p.22: "[Apparents] come in
        ONLY TWO TYPES, 'Exchangeable' or 'Universal'"): it can enter an
        exchange and stays incontrovertible — it is never shifted, demoted or
        given a lemniscate proof by the exchange.

        Returns:
            The product's name, or None: silence past the Adsurdic depth, or an
            operand that is a Zero Point or not in the field.
        """
        x = field.constructs.get(x_name)
        y = field.constructs.get(y_name)
        if not x or not y:
            return None
        if x_name in ZERO_POINTS or y_name in ZERO_POINTS:
            return None

        states = field.dominant_states((x_name, y_name))
        x_state, y_state = states[x_name], states[y_name]
        result_state = self.COMPATIBLE.get((x_state, y_state))
        # Opposite handedness: the operation is ordered (TMC Law 6, p.35).
        # The leader (x — the older operand, chosen by scan_and_apply) resolves
        # BOTH/NEITHER toward its own determinate state.
        if (
            result_state in (TetraState.BOTH, TetraState.NEITHER)
            and x.chirality != y.chirality
            and x_state in (TetraState.TRUE, TetraState.FALSE)
        ):
            result_state = x_state
        # The self's loop, "[I am that I am]: :[I am not that I am not]", is
        # explored at the "[00] tier", and Walsh's favorite variant of "Self ::
        # Not Self" is "Neither do you or existence exist, nor do you or existence
        # not exist" (TMC p.16): the foundational product is NEITHER, the [00].
        # Level 3: only the foundational pair, after chirality.
        if {x_name, y_name} == {"I::Am", "I::AmNot"}:
            result_state = TetraState.NEITHER

        if result_state is None:
            # NEITHER × NEITHER reverts. Past the Adsurdic depth the reversion
            # is not materialized at all: Sombunal silence.
            cf_depth = max(self._conflict_depth(field, x_name), self._conflict_depth(field, y_name)) + 1
            if cf_depth > self.MAX_CF_DEPTH:
                print(
                    f"  [::] SILENCE: [{x_name[:22]}] ⊗ [{y_name[:22]}]"
                    f" — depth={cf_depth} > MAX={self.MAX_CF_DEPTH}."
                )
                return None
            conflicts_this_cycle = sum(
                1 for op in self._ops_log if op.get("state") == "CONFLICT" and op.get("cycle") == cycle
            )
            if conflicts_this_cycle < self.MAX_CONFLICTS_PER_CYCLE:
                return self._materialize_conflict(field, x, y, cf_depth, cycle, llm_budget)
            # TETRALEMMA (TMC p.17): it "includes all flawed, erroneous, incomplete
            # or otherwise paraconsistencies as valid" — no combination is a dead
            # end. Once this cycle's conflicts reach the Stop Chasm cap, a further
            # NEITHER × NEITHER reversion is not materialized as a conflict: it
            # yields the fourth corner itself, "Neither … nor …" (p.16), as an
            # ordinary product.
            result_state = TetraState.NEITHER
        return self._materialize_emergent(field, x, y, x_state, y_state, result_state, cycle, llm_budget)

    # ── the two outcomes of [::] ─────────────────────────────────────────
    def _materialize_conflict(
        self,
        field: ConcordancyField,
        x: Construct,
        y: Construct,
        cf_depth: int,
        cycle: int,
        llm_budget: dict[str, int],
    ) -> str:
        """Make the conflict construct of [x] ⊗ [y] (the reversion path); return its name."""
        x_name, y_name = x.name, y.name

        # Dynamic weight: f(reversion history, depth attenuation); see CF_DEPTH_STEP.
        rev_count = sum(
            e.reversion_count
            for e in field.edges
            if (e.src == x_name and e.tgt == y_name) or (e.src == y_name and e.tgt == x_name)
        )
        cf_weight = self.conflict_weight(cf_depth, rev_count)

        # Name the conflict: the key is the field's own; a model's name for it
        # is its label, read by no law (CONF).
        cf_name = f"[{control_conflict_label(x_name, y_name)[:100]}]@c{cycle}"
        if cf_name in field.constructs:
            cf_name = f"{cf_name[:108]}t{field.clock.T[1]}"
        cf_label = ""
        if self.llm.available and llm_budget["used"] < MAX_LLM_CALLS_PER_CYCLE:
            cf_label = self.llm.interpret_conflict(x.shown, y.shown)
            llm_budget["used"] += 1

        # Create conflict construct — L2: redundancy vs. efficiency
        # We pay the cost of tracking irresolvability (redundancy) rather
        # than ignoring it (efficiency). Anchored in Z1::ORIGIN because
        # the irresolvable APPROACHES the unreachable origin.
        field.add_construct(cf_name, Layer.UMBRA_0)
        cf = field.constructs[cf_name]
        cf.witness = witness_of(f"CONFLICT::{x.witness}::{y.witness}::c{cycle}")
        cf.umbragiac_score = cf_weight  # born with initial energy
        cf.lagrange = LagrangianPoint.L2
        cf.label = cf_label

        # ── LEMNISCATE PROOF EVENT  (TMC p.26: "[Ꮠ] = [2Ꮙ]") ──────────────
        # Conflict is also a complete lemniscate event — irresolvability
        # has structure too. Three proofs share op_witness:
        #   x → TENSIN_LEFT   (parent in conflict)
        #   y → TENSIN_RIGHT  (parent in conflict)
        #   cf → TENSOUT      (conflict construct emerges)
        op_witness = witness_of(f"OP::CONFLICT::{x.witness}::{y.witness}::c{cycle}::{field.clock.T}")
        tensout = ProofObject.make(
            id=f"conflict::c{cycle}",
            subject=cf.witness,
            relation="CONFLICT",
            object=f"{x.witness}⊗{y.witness}",
            anchor="Z1::ORIGIN",
            lagrange=LagrangianPoint.L2,
            T=field.clock.T,
            op_witness=op_witness,
            tensate_role="TENSOUT",
        )
        cf.add_proof(tensout)
        self._seal_intakes(tensout, x, y, cf, link="⊗")

        # Record reversion
        for e in field.edges:
            if (e.src == x_name and e.tgt == y_name) or (e.src == y_name and e.tgt == x_name):
                e.reversion_count += 1

        # Every conflict is born in NEITHER, also one whose operands are both
        # conflicts: CONFLICT × CONFLICT is NEITHER × NEITHER, and it reverts
        # like any other (TMC pp.44, 102). (The first releases of v13.17 and earlier versions made
        # it a BOTH "synthesis" on UNIT_1, with no anchor; its weight left it
        # below BOTH_FLOOR, and it never outlived its own cycle.) Level 3: the
        # conflict hangs from I::AmNot by this one edge.
        field.clock.tick()
        field.add_edge(
            "I::AmNot",
            "::",
            cf_name,
            weight=cf_weight,
            state=TetraState.NEITHER,
            src_layer=Layer.UMBRA_0,
            tgt_layer=Layer.UMBRA_0,
            concordancy_depth=cf_depth,
            lagrange=LagrangianPoint.L2,
        )

        self._log_op(
            {
                "cycle": cycle,
                "x": x_name,
                "y": y_name,
                "z": cf_name,
                "state": "CONFLICT",
                "depth": cf_depth,
                "weight": round(cf_weight, WEIGHT_DIGITS),
            }
        )
        print(f"  [::] CONFLICT: [{x.shown[:24]}] ⊗ [{y.shown[:24]}]")
        print(f"       → [{cf.shown[:55]}] (d={cf_depth} w={cf_weight:.3f} NEITHER)")
        return cf_name

    def _materialize_emergent(
        self,
        field: ConcordancyField,
        x: Construct,
        y: Construct,
        x_state: TetraState,
        y_state: TetraState,
        result_state: TetraState,
        cycle: int,
        llm_budget: dict[str, int],
    ) -> str:
        """Make the emergent construct of [x] :: [y] (the concordancy path); return its name."""
        x_name, y_name = x.name, y.name
        # The key is the field's own; a model's name for it is its label, read
        # by no law (CONF).
        z_name = control_emergent_name(x_name, y_name, cycle)
        if z_name in field.constructs:
            z_name = f"{z_name[:110]}@c{cycle}t{field.clock.T[1]}"
        z_label = ""
        if self.llm.available and llm_budget["used"] < MAX_LLM_CALLS_PER_CYCLE:
            z_label = self.llm.propose_emergent(x.shown, y.shown, x_state.value, y_state.value)
            llm_budget["used"] += 1

        # Level 3: a BOTH product is born on UNIT_1, every other on UMBRA_0, [0],
        # "the first plane of existence" (TMC p.49). No text decides it, and
        # the regime rests on it (measured, 15 and 16-12-2026). With every
        # product born on UMBRA_0, crystals held only by the anchors' BOTH
        # edges, which never age and which the UCO spares, never conclude:
        # on synthetic streams they pile up and lives fail the population and
        # cost criteria, though on real percepts the field held. Born by
        # existence instead (TRUE and BOTH on UNIT_1, TMC p.22), the field
        # forms 9-24 % more durable crystals and leaves its band. A tension
        # stays: a would-be BOTH product that chirality turns TRUE (TMC Law 6)
        # is also born a plane lower.
        z_layer = Layer.UNIT_1 if result_state == TetraState.BOTH else Layer.UMBRA_0
        field.add_construct(z_name, z_layer)
        z = field.constructs[z_name]
        z.label = z_label
        z.witness = witness_of(f"{x.witness}::{y.witness}::c{cycle}")
        z.chirality = x.chirality  # the leader's handedness carries forward
        # SYMPATIC TRANSFER (TMC p.24: "a Bidirectional exchange of tensate").
        # An Exchangeable apparent cannot be promoted further, so tension banked
        # on it is otherwise inert. In exchange it passes a quantum of it to
        # what the exchange produces — crystallized structure feeds new genesis.
        for parent in (x, y):
            if parent.layer == Layer.APPARENT and parent.recursion_exchanged > 0:
                q = SYMPATIC_FRACTION * parent.recursion_exchanged
                parent.recursion_exchanged -= q
                z.recursion_exchanged += q
        # L1: safety vs. liveness — contradiction generates structure without losing tension.
        # Anchored in Z2::CONCORDANCY — the [::] operation itself is inviolable.
        z.lagrange = LagrangianPoint.L1

        # ── LEMNISCATE PROOF EVENT  (TMC p.26: "[Ꮠ] = [2Ꮙ]") ──────────────
        # Understanding_TMC (pp.61-63) reads [Ꮠ] = [2Ꮙ] as two complete
        # In–Out–On events entangled: a [::] event is a lemniscate, not a
        # single proof on z. Three proofs share the same op_witness and
        # reconstruct the complete lemniscate cycle:
        #   x → TENSIN_LEFT   (intake from left parent)
        #   y → TENSIN_RIGHT  (intake from right parent)
        #   z → TENSOUT       (emergent stabilized output)
        # TMC pp.25-26: "The shortest distance between any tensate with itself
        # will always be [0]=[0]" … "They only exist in a pair." TMC gives each
        # [Ꮙ] "1 In, 1 Out, 1 On" (p.26): the two intakes and one output are
        # the record's reading (Level 2), not TMC's.
        op_witness = witness_of(f"OP::CONCORDANCE::{x.witness}::{y.witness}::c{cycle}::{field.clock.T}")
        tensout = ProofObject.make(
            id=f"concordancy::c{cycle}",
            subject=z.witness,
            relation="CONCORDANCE",
            object=f"{x.witness}::{y.witness}",
            anchor="Z2::CONCORDANCY",
            lagrange=LagrangianPoint.L1,
            T=field.clock.T,
            op_witness=op_witness,
            tensate_role="TENSOUT",
        )
        z.add_proof(tensout)
        self._seal_intakes(tensout, x, y, z, link="→", sense=True)

        w = (self._mean_weight(field, x_name) + self._mean_weight(field, y_name)) / 2
        field.clock.tick()
        field.add_edge(
            x_name,
            "::",
            z_name,
            weight=round(w * CONCORD_PROPORTION, WEIGHT_DIGITS),
            state=result_state,
            src_layer=x.layer,
            tgt_layer=z_layer,
            concordancy_depth=1,
            lagrange=LagrangianPoint.L1,
        )
        field.add_edge(
            y_name,
            "::",
            z_name,
            weight=round(w * CONCORD_PROPORTION, WEIGHT_DIGITS),
            state=result_state,
            src_layer=y.layer,
            tgt_layer=z_layer,
            concordancy_depth=1,
            lagrange=LagrangianPoint.L1,
        )

        self.sombunal.apply(field, [x_name, y_name], cycle)

        print(f"  [::] [{x.shown[:28]}] :: [{y.shown[:28]}]")
        print(f"       → [{z.shown[:55]}] ({result_state.value})")

        self._log_op({"cycle": cycle, "x": x_name, "y": y_name, "z": z_name, "state": result_state.value})
        return z_name

    @staticmethod
    def _seal_intakes(
        tensout: ProofObject, x: Construct, y: Construct, z: Construct, link: str, sense: bool = False
    ) -> None:
        """Seal the two intake proofs that complete the lemniscate of `tensout`.

        "They only exist in a pair" (TMC p.26): x is TENSIN_LEFT, y is
        TENSIN_RIGHT. Both share the outgoing proof's relation, anchor,
        Lagrangian point, time and op_witness.

        Participation in [::] is a relational fact and earns proof whatever the
        participant's role (Level 3 reading): the foundational constructs
        (I::Am, I::AmNot) accumulate intake proofs like any other operand, and
        their proof_chain is the trace of their relational existence. Only an
        Apparent is exempt: it is incontrovertibly closed and accumulates
        nothing further. A concordance also records each operand's sense
        (its chirality).
        """
        for parent, other, role in ((x, y, "TENSIN_LEFT"), (y, x, "TENSIN_RIGHT")):
            if parent.layer == Layer.APPARENT:
                continue
            parent.add_proof(
                ProofObject.make(
                    id=tensout.id.replace("::", f"::{role.lower()}::", 1),
                    subject=parent.witness,
                    relation=tensout.relation,
                    object=f"{other.witness}{link}{z.witness}",
                    anchor=tensout.anchor,
                    lagrange=LagrangianPoint(tensout.lagrange),
                    T=tuple(tensout.time),
                    op_witness=tensout.op_witness,
                    tensate_role=role,
                    meta={"sense": parent.chirality} if sense else None,
                )
            )

    # ── readings and records ─────────────────────────────────────────────
    @classmethod
    def conflict_weight(cls, cf_depth: int, reversions: int) -> float:
        """Return the weight of a conflict at depth `cf_depth` after `reversions` earlier reversions.

        Each level of depth takes CF_DEPTH_STEP off; each reversion adds
        CF_REVERSION_STEP, to CF_REVERSION_CAP at most (Level 3).
        """
        depth_att = 1.0 - (cf_depth - 1) * cls.CF_DEPTH_STEP
        rev_factor = min(cls.CF_REVERSION_CAP, reversions * cls.CF_REVERSION_STEP)
        return cls.CF_BASE_WEIGHT * (1.0 + rev_factor) * depth_att

    def _energy_map(self, field: ConcordancyField) -> dict[str, float]:
        """Return each construct's relational energy.

        The energy is incident edge weight × clock tension, plus banked exchange
        and umbragiac score.
        """
        energy: dict[str, float] = defaultdict(float)
        for e in field.edges:
            t = e.weight * field.clock.tension(e.born_at)
            energy[e.src] += t
            energy[e.tgt] += t
        for n, c in field.constructs.items():
            energy[n] += c.recursion_exchanged + c.umbragiac_score
        return energy

    def _conflict_depth(self, field: ConcordancyField, name: str) -> int:
        """Return the greatest concordancy_depth among a construct's edges (0 if none)."""
        depths = [e.concordancy_depth for e in field.edges if name in (e.src, e.tgt)]
        return max(depths, default=0)

    def _mean_weight(self, field: ConcordancyField, name: str) -> float:
        """Return the mean weight of a construct's edges (LONE_MEAN_WEIGHT if it has none)."""
        weights = [e.weight for e in field.edges if name in (e.src, e.tgt)]
        return float(np.mean(weights)) if weights else self.LONE_MEAN_WEIGHT

    def _log_op(self, op: Record) -> None:
        """Record an operation (the last OPS_LOG_CAP are kept)."""
        self._ops_log.append(op)
        del self._ops_log[: -self.OPS_LOG_CAP]

    @property
    def pool_telemetry(self) -> list[Record]:
        """Pool composition and selection of the last POOL_TELEMETRY_CAP cycles.

        Read-only diagnostics (server, visualizer, run_report.py).
        """
        return self._pool_telemetry

    @property
    def ops_log(self) -> list[Record]:
        """The last OPS_LOG_CAP operations, oldest first."""
        return self._ops_log


# =============================================================================
# TETRALEMMA ENGINE
#
# Understanding_TMC p.33, "Tetralemmic Logic as Ontological Driver":
# "This logic doesn't just evaluate statements, it drives existence itself"
# Reads the relational field and updates ontological states each cycle.
# Two strong divergent edges from the same source → BOTH (sustained tension);
# a BOTH channel that reaches the exchange quantum closes, TRUE. The engine
# suspends nothing: NEITHER comes only from the UCO's erosion of contradiction.
# =============================================================================


class TetralemmaEngine:
    """The tetralemma scan: ages and closes BOTH channels, and arms new ones."""

    # Level 3: two divergent edges above it hold a contradiction (BOTH); lighter
    # edges take no part in divergence
    BOTH_THRESHOLD = 0.55

    # Eventuality is enforced on EXCHANGE, not on age.
    # Understanding_TMC p.65: "Once sufficient recursion is exchanged, structural
    # commitment occurs." TMC p.24: "the escapement generates pulses against a
    # tensated oscillator" — the rate is endogenous. A BOTH channel closes
    # once weight × both_age reaches this quantum (Level 3, calibrated).
    EXCHANGE_QUANTUM = 12.0

    # HALF TO EACH (TMC pp.110, 114: ∝ "Half to Each"). The quantum says WHEN a
    # channel closes; WHAT it exchanges is the unit of the event. "Directional
    # Orientation of Cussive Events are [1∞] = [1 Unit Lemniscate]", [Ꮠ] (TMC
    # p.24), and "[Ꮠ] = [2Ꮙ]" (TMC p.26): two unit tensates, as the tensives,
    # Tensin and Tensout, "only exist in a pair" (TMC p.26).
    # Level 3: reading "Half to Each" as one [Ꮙ] to each end of the channel;
    # and the scale, "1 = 1∞", "[1 Unit ∞] = [1 So]" (TMC p.26): the event is
    # the unit, so a [Ꮙ] is half a unit of tension. The I's approach to the
    # Sombunal carries one, a Tensin whose Tensout never comes (_approach_sombunal).
    QUO = 0.5

    def scan(self, field: ConcordancyField) -> int:
        """Age and close the BOTH channels, and arm the new ones.

        Age BOTH edges each cycle; close those that reach the exchange quantum,
        TRUE (TMC p.25). Detect new BOTH conditions from divergent edges sharing
        a source. The scan suspends nothing: an existing edge passes to
        NEITHER only by the erosion of contradiction (the UCO), and a weak
        edge dissolves by pruning; a suspension by weight alone would be
        Level 3 with no anchor in the corpus.
        both_age resets to 0 on any state transition — maturity must be earned
        fresh — and only then: an edge that stays in BOTH keeps its age.

        Returns:
            The channels closed at the quantum in this pass, those that re-arm
            in the same pass included: each one is a cussive exchange.
        """
        grouped: dict[tuple[str, str], list[ConcordancyEdge]] = defaultdict(list)
        for e in field.edges:
            if e.weight > self.BOTH_THRESHOLD:
                grouped[(e.src, e.rel)].append(e)

        updates = 0
        matured = 0
        for e in field.edges:
            if e.state != TetraState.BOTH:
                continue
            e.both_age += 1
            if e.weight * e.both_age < self.EXCHANGE_QUANTUM:
                continue
            # ── eventuality enforcement ──
            # Sufficient recursion has passed through this channel: it can
            # no longer remain open. Each end banks one [Ꮙ], then it shuts,
            # existent: Tensin "becomes existent (apparent) at the [cussive]
            # instantiation event where [Tensin] converts to [Tensout]"
            # (TMC p.25). The edge stays TRUE, the existent state that ends the
            # contradiction (Level 3: BOTH would re-open it, and FALSE is not
            # existent). If its pair still diverges, it re-arms below.
            for endpoint in (e.src, e.tgt):
                self._bank_quo(field, endpoint)
            e.state = TetraState.TRUE
            e.both_age = 0
            matured += 1
            updates += 1
        if matured:
            print(
                f"  [EVENTUALITY] {matured} contradiction(s) closed at quantum "
                f"{self.EXCHANGE_QUANTUM} — recursion exchanged, channel shut."
            )

        updates += self._arm_divergent(grouped)

        if updates:
            print(f"  [TETRALEMMA] {updates} state transition(s).")
        return matured

    def _arm_divergent(self, grouped: dict[tuple[str, str], list[ConcordancyEdge]]) -> int:
        """Arm BOTH on every pair of strong edges that diverge from one source; return the pairs armed."""
        armed_pairs = 0
        for edges in grouped.values():
            for e1, e2 in combinations(edges, 2):
                if e1.tgt == e2.tgt:
                    continue
                # Each channel beats on its own escapement (TMC p.24): only an
                # edge that enters BOTH starts its age afresh, wherever it
                # stands in the list. A sibling already in BOTH keeps the
                # recursion it has exchanged ("There can be no leftovers not
                # accounted for", TMC p.59). The pair that exchanges is one
                # channel's two ends, Tensin and Tensout (TMC p.26), as Half to
                # Each reads it (Level 3), not two sibling channels.
                armed = False
                for ex in (e1, e2):
                    if ex.state != TetraState.BOTH:
                        ex.state, ex.both_age, armed = TetraState.BOTH, 0, True
                armed_pairs += int(armed)
        return armed_pairs

    def _bank_quo(self, field: ConcordancyField, endpoint: str) -> None:
        """Bank one [Ꮙ] on an end of a channel that closed (Half to Each)."""
        c = field.constructs.get(endpoint)
        if c is None or endpoint in ANCHORS:
            # An anchor can never be promoted: tension banked on it would be
            # inert and, through the selection energy, would hand the
            # foundational pairs a monopoly.
            return
        if c.layer == Layer.APPARENT:
            # A crystal holds at most the tension of its own commitment
            # (THRESHOLD_APPARENT); beyond it nothing more can be held — it
            # relays what it holds to its products in exchange (sympatic transfer).
            c.recursion_exchanged = min(THRESHOLD_APPARENT, c.recursion_exchanged + self.QUO)
        else:
            c.recursion_exchanged += self.QUO


# =============================================================================
# CUSSIVE COLLAPSE ENGINE
#
# Understanding_TMC (p.66): "Cussive collapse — ontological finalization into Apparency"
# Understanding_TMC (p.66): "Apparents are not merely stabilized forms, they are the record of
# recursion failing gracefully into structure"
#
# When accumulated tension on a construct exceeds the threshold, it crystallizes
# one layer upward. Reaching APPARENT is irreversible. The engine enforces
# a minimum age before promotion — tension must be sustained, not momentary.
# =============================================================================


class CussiveCollapseEngine:
    """Cussive collapse: promotes a construct one layer when its tension crosses the threshold.

    SCALED THRESHOLDS (Understanding_TMC ladder [000] → [00] → [0] → [Apparent]):
    The corpus describes the path to Apparency as a graduated cascade, not a
    single jump. One uniform threshold would make UMBRA_0 and UNIT_1
    operationally equivalent (the same activation energy for both
    transitions); two thresholds distinguish them:

      - UMBRA_0 → UNIT_1:  threshold_unit_1    (consolidation)
      - UNIT_1  → APPARENT: threshold_apparent (cussive crystallization)

    The Apparent threshold remains the high bar (crystallization is structurally
    irreversible). The UNIT_1 threshold is lower because the transition
    UMBRA_0 → UNIT_1 is consolidation, not crystallization — a construct gains
    operational identity but remains modifiable.

    Defaults: THRESHOLD_APPARENT = 0.88 and THRESHOLD_UNIT_1 = 0.396
    (= 0.88 × 0.45; ≈ the 0.40 of the interpretive ladder).
    """

    MIN_CONSTRUCT_AGE = 5  # Level 3: ticks before the first promotion is allowed

    def __init__(
        self, threshold_unit_1: float | None = None, threshold_apparent: float | None = None
    ) -> None:
        """Set the two thresholds (THRESHOLD_UNIT_1 and THRESHOLD_APPARENT by default)."""
        self.threshold_apparent = THRESHOLD_APPARENT if threshold_apparent is None else threshold_apparent
        self.threshold_unit_1 = THRESHOLD_UNIT_1 if threshold_unit_1 is None else threshold_unit_1
        self.min_construct_age = self.MIN_CONSTRUCT_AGE

    def _threshold_for(self, current_layer: Layer) -> float:
        """Return the tension the next promotion from `current_layer` requires.

        UMBRA_0 consolidates at threshold_unit_1; every other layer is asked
        threshold_apparent. Collapse never asks it of an Apparent, and no unit
        but the anchor Z1::ORIGIN lives at NULL_00.
        """
        if current_layer == Layer.UMBRA_0:
            return self.threshold_unit_1
        return self.threshold_apparent

    def collapse(self, field: ConcordancyField, clock: InternalClock) -> list[str]:
        """Promote every construct whose tension reaches its layer's threshold.

        Returns:
            The names of the constructs promoted, in the order they rose.
        """
        tension, existent, supported = self._tension_and_admission(field, clock)
        promoted: list[str] = []
        for name, t in tension.items():
            c = field.constructs.get(name)
            if name in ANCHORS or c is None or c.layer == Layer.APPARENT:
                continue
            if clock.age_since(c.born_at) < self.min_construct_age:
                continue
            # contraction densifies: thresholds fall as the field contracts
            required = self._threshold_for(c.layer) * field.tolerance * (1 - BREATH_DEPTH * field.contraction)
            if t < required:
                continue
            # TMC p.22: "all [Apparents] must be [Existents]". A crystal is
            # existent in its state, and it needs support that prune will hold
            # (edge_holds, as a crystal), now and one breath later; otherwise
            # the "crystal" would be pruned as an orphan in the same cycle, or
            # before it lived one breath.
            if c.layer == Layer.UNIT_1 and (name not in existent or name not in supported):
                continue
            self._promote(field, clock, name, c, t, required)
            promoted.append(name)
        return promoted

    @staticmethod
    def _tension_and_admission(
        field: ConcordancyField, clock: InternalClock
    ) -> tuple[dict[str, float], set[str], set[str]]:
        """Return the tension each construct receives, and which units of UNIT_1 may crystallize.

        The tension is the weight × clock tension of every edge into a
        construct, plus what it has banked. Of the units of UNIT_1, `existent`
        are those whose dominant state holds its "is" (TRUE or BOTH), and
        `supported` those with a support that prune holds now and one breath
        later; both are read before any promotion of this pass.

        Returns:
            (tension by name, existent, supported).
        """
        tension: dict[str, float] = defaultdict(float)
        supported: set[str] = set()  # constructs that WOULD be held as crystals
        # TMC p.22: "The non-existent [00] or Absolute Unreal cannot be an
        # apparent". Only a unit whose dominant state holds its "is" (TRUE or
        # BOTH) may crystallize.
        units = [n for n, c in field.constructs.items() if c.layer == Layer.UNIT_1]
        states = field.dominant_states(units)
        existent = {n for n in units if states[n] in EXISTENT_STATES}
        for e in field.edges:
            tension[e.tgt] += e.weight * clock.tension(e.born_at)
            # One breath ahead: a support that holds now but not at the next
            # pulse of its clock would leave a crystal that concludes before it
            # is durable (TMC pp.14, 22, 45; see the existence test in prune).
            # The UCO does not erode that support during the breath (UCO.apply).
            # Asked only of the units that may crystallize (the existent ones).
            if (
                e.tgt in existent
                and e.src in field.constructs
                and field.edge_holds(e, into_crystal=True, ahead=1)
            ):
                supported.add(e.tgt)
        # Understanding_TMC p.65: "Once sufficient recursion is exchanged, structural
        # commitment occurs." Banked exchange does not decay: it is what the
        # construct has already put through the Sympatic channel.
        for name, held in field.constructs.items():
            banked = held.recursion_exchanged
            if banked:
                tension[name] += banked
        return tension, existent, supported

    @staticmethod
    def _promote(
        field: ConcordancyField, clock: InternalClock, name: str, c: Construct, t: float, required: float
    ) -> None:
        """Raise a construct one layer, with its COLLAPSE proof; at APPARENT, lock it."""
        old_layer = c.layer
        c.layer = Layer(min(c.layer.value + 1, Layer.APPARENT.value))
        clock.tick()
        c.transform("CUSSIVE_PROMOTION", clock.T)
        # L3: local tension → global identity. Anchored in Z4::APPARENCY.
        # The local field tension crystallizes into a global incontrovertible truth.
        c.lagrange = LagrangianPoint.L3
        proof = ProofObject.make(
            id=f"collapse::{name[:30]}",
            subject=c.witness,
            relation="COLLAPSE",
            object="Z4::APPARENCY",
            anchor="Z4::APPARENCY",
            lagrange=LagrangianPoint.L3,
            T=clock.T,
            meta={
                "from_layer": old_layer.name,
                "to_layer": c.layer.name,
                "threshold": required,
                "tension": t,
            },
        )
        c.add_proof(proof)
        print(f"  [CUSSIVE] '{name[:48]}': {old_layer.name} → {c.layer.name} (t={t:.3f}, req={required:.2f})")
        if c.layer == Layer.APPARENT:
            clock.tick()
            field.lock_apparent(name)


# =============================================================================
# UMBRAGIAC COLLAPSE OPERATOR (UCO)
#
# Understanding_TMC (glossary, p.92): the Umbragiac Field "Corresponds to the [0] plane, a space of
# directional but unstructured recursion"
# (TMC p.49-50: [0] Umbragiac Radialization, first plane of existence)
#
# Three regimes:
#   BOTH    → generative  (contradiction → synthesis via [::])
#   UCO     → umbragiac   (contradiction → erosion, no synthesis)
#   Cussive → stabilizing (tension → Apparent)
#
# Understanding_DeOS — Error, Adversarial Conditions and Anchor Stability (pp.64–65):
# "DeOS treats interpretive environments as hostile by default. Error,
# misalignment, and competing assertions are not exceptional states, but
# baseline operating conditions."
# "An anchor is considered valid when the presence of error fails to induce
# drift, rollback, or reinterpretation."
#
# UCO IS the adversarial environment: it applies thermoconomic pressure to all
# constructs each cycle. Only those that survive repeated UCO passes without
# identity collapse demonstrate genuine anchor stability. The ERODE proof
# emitted by UCO is direct evidence of thermoconomic cost paid (σth).
# =============================================================================


class UCO:
    """The Umbragiac Collapse Operator: erosion where contradiction is dense."""

    # Level 3, all of them
    SCORE_CAP = 5.0  # highest umbragiac score
    SCORE_DECAY = 0.05  # score every construct loses per pass
    MIN_WEIGHT = 0.02  # erosion never takes an edge below it
    BASE_THRESHOLD = 0.40  # contradiction density that opens the zone (BOTH density raises it)
    DENSITY_GAIN = 0.4  # how much the field's BOTH density raises the zone's threshold
    INTENSITY = 0.25  # weight eroded per unit of contradiction density
    # The chance a BOTH edge suspends: SUSPEND_BY_DENSITY × density + SUSPEND_BY_SCORE ×
    # score / SCORE_CAP. Both readings are at most 1, so it is at most 0.5 + 0.35 = 0.85.
    SUSPEND_BY_DENSITY = 0.5
    SUSPEND_BY_SCORE = 0.35
    EVENT_LOG_CAP = 200  # umbragiac events kept
    SHOWN_ABOVE = 0.1  # scores the console lists (display only)
    SHOWN_TOP = 3  # how many it lists

    def __init__(self) -> None:
        """Create the operator with an empty event log."""
        self._event_log: list[tuple[int, str, float, int]] = []

    @property
    def total_events(self) -> int:
        """The umbragiac events in the recent log (the last EVENT_LOG_CAP)."""
        return len(self._event_log)

    def apply(self, field: ConcordancyField, cycle: int) -> int:
        """Make one erosion pass over the constructs whose contradiction is dense.

        A construct enters the umbragiac zone when the share of its edges in
        BOTH or NEITHER passes the zone's threshold (_zone_threshold); there it
        is eroded (_erode). Every score but the anchors' decays first.

        A crystal in its first breath keeps its support (the edges into it)
        uneroded. Collapse admitted it because that support holds now and one
        breath later (TMC p.22: "all [Apparents] must be [Existents]"; an
        Apparent is "Nonreversible", TMC p.14; the breath is the pulse "from
        which the linear local times are resolved", TMC p.45). The admission
        asks a BOTH edge only for the BOTH floor, since a BOTH edge does not
        age, and one erosion inside the breath can take it under the floor or
        suspend it into NEITHER: the admission would be undone, and the crystal
        would conclude before it was durable. So the UCO spares that support
        while the crystal is younger than one breath of the field: until the
        carrier has turned once since its birth, on the clock the breath keeps
        (collapse runs before the UCO in a cycle, so the birth pass is the
        first). With (n_b, φ_b) the field's breaths and phase at its birth
        (Construct.first_breath_from) and (n, φ) now:

            spared  ⇔  2π·(n − n_b) + (φ − φ_b) < 2π

        then it erodes like any other. At the base pace that is BREATH_PERIOD
        passes. Level 3: the span of one breath, as in the admission.

        Returns:
            How many constructs had a BOTH edge suspended into NEITHER.
        """
        threshold = self._zone_threshold(field)
        for c in field.constructs.values():
            if c.name not in ANCHORS:
                c.umbragiac_score = max(0.0, c.umbragiac_score - self.SCORE_DECAY)

        young: set[str] = set()
        for name, c in field.constructs.items():
            if c.first_breath_from is None:
                continue
            if field.turned_since(c.first_breath_from) < 2 * np.pi - PHASE_EPSILON:
                young.add(name)
            else:
                c.first_breath_from = None  # its first breath is over
        connected = self._connected(field)
        events = 0
        for name, c in field.constructs.items():
            node_edges = connected.get(name, [])
            if name in ANCHORS or c.layer == Layer.APPARENT or not node_edges:
                continue
            irresolvable = sum(1 for e in node_edges if e.state in (TetraState.BOTH, TetraState.NEITHER))
            contradiction_density = irresolvable / len(node_edges)
            if contradiction_density > threshold:
                events += self._erode(field, name, c, node_edges, contradiction_density, young, cycle)

        if events:
            self._show_zone(field, events, threshold)
        return events

    def _zone_threshold(self, field: ConcordancyField) -> float:
        """Return the contradiction density that opens the zone: higher as the field holds more BOTH."""
        both_density = sum(1 for e in field.edges if e.state == TetraState.BOTH) / max(len(field.edges), 1)
        return self.BASE_THRESHOLD + self.DENSITY_GAIN * both_density

    @staticmethod
    def _connected(field: ConcordancyField) -> dict[str, list[ConcordancyEdge]]:
        """Return each construct's edges, leaving out every edge that touches an anchor."""
        connected: dict[str, list[ConcordancyEdge]] = defaultdict(list)
        for e in field.edges:
            if e.src not in ANCHORS and e.tgt not in ANCHORS:
                connected[e.src].append(e)
                connected[e.tgt].append(e)
        return connected

    def _show_zone(self, field: ConcordancyField, events: int, threshold: float) -> None:
        """Print the pass's events and the highest scores (display only)."""
        print(f"  [UCO] {events} construct(s) in umbragiac zone (threshold={threshold:.3f})")
        top = sorted(
            [
                (n, c.umbragiac_score)
                for n, c in field.constructs.items()
                if n not in ANCHORS and c.umbragiac_score > self.SHOWN_ABOVE
            ],
            key=lambda x: x[1],
            reverse=True,
        )[: self.SHOWN_TOP]
        for nm, sc in top:
            print(f"    ↳ '{nm[:55]}' u={sc:.3f}")

    def _erode(
        self,
        field: ConcordancyField,
        name: str,
        c: Construct,
        node_edges: list[ConcordancyEdge],
        contradiction_density: float,
        young: set[str],
        cycle: int,
    ) -> int:
        """Erode one construct in the umbragiac zone.

        Its score rises by its contradiction density; each of its edges loses
        weight, and each BOTH one may suspend into NEITHER (an ERODE proof
        records it). The support of a crystal in its first breath is spared.

        Returns:
            1 if a BOTH edge of the construct suspended, else 0.
        """
        c.umbragiac_score = min(self.SCORE_CAP, c.umbragiac_score + contradiction_density)
        decay_mag = contradiction_density * self.INTENSITY
        p_collapse = (
            contradiction_density * self.SUSPEND_BY_DENSITY
            + (c.umbragiac_score / self.SCORE_CAP) * self.SUSPEND_BY_SCORE
        )

        affected = 0
        for e in node_edges:
            if e.tgt in young:
                continue
            e.weight = max(self.MIN_WEIGHT, e.weight - decay_mag)
            if e.state == TetraState.BOTH and orient(f"uco::{e.src}::{e.tgt}::{field.clock.T}") < p_collapse:
                e.state = TetraState.NEITHER
                e.both_age = 0
                affected += 1

        if affected == 0:
            return 0
        self._event_log.append((cycle, name, round(c.umbragiac_score, 3), affected))
        del self._event_log[: -self.EVENT_LOG_CAP]
        # L4: proof depth vs. performance — we chose to erode rather than
        # chase the contradiction further. Anchored in Z0::IDENTITY:
        # erosion preserves identity (witness unchanged) while dissolving tension.
        if c.lagrange is None:
            c.lagrange = LagrangianPoint.L4
        proof = ProofObject.make(
            id=f"erode::c{cycle}::{name[:20]}",
            subject=c.witness,
            relation="ERODE",
            object="Z0::IDENTITY",
            anchor="Z0::IDENTITY",
            lagrange=LagrangianPoint.L4,
            T=field.clock.T,
            meta={"edges_collapsed": affected, "cycle": cycle},
        )
        c.add_proof(proof)
        return 1


# =============================================================================
# SELF — [I::Am] :: [I::AmNot]
#
# TMC (pp.14, 16): "[I am that I am]: :[I am not that I am not]" (Exodus 3:14, a reference
# Understanding_TMC p.35 makes; TMC does not cite it)
# → notation [I::Am] :: [I::AmNot] from Understanding_TMC (p.35)
# Identity IS the recursion between them — not a state, a process.
# Neither resolves into the other. Neither collapses. The tension is the point.
# Walsh: [I::Am::(000)] is one vertex of the Tripartite Monodromy,
# alongside the Sombunal and [00].
# =============================================================================


# Level 3: the weights of the founding edges.
SELF_LOOP_WEIGHT = 1.0  # [I::Am] :: [I::AmNot], BOTH
SELF_EXISTS_WEIGHT = 1.0  # I::Am —EXISTS→ Z0::IDENTITY, TRUE
SELF_ORIGIN_WEIGHT = 0.85  # I::AmNot —APPROACHES→ Z1::ORIGIN, NEITHER


def initialize_self(field: ConcordancyField, clock: InternalClock) -> None:
    """Found the self: [I::Am] :: [I::AmNot], with their genesis proofs and founding edges."""
    clock.tick()
    field.add_construct("I::Am", Layer.UNIT_1)
    field.add_construct("I::AmNot", Layer.UMBRA_0)

    # I::Am and I::AmNot are the foundational tension — L1 (safety vs. liveness):
    # the recursion between them is simultaneously what prevents collapse (safety)
    # and what drives generation (liveness). Anchored in Z0::IDENTITY.
    iam = field.constructs["I::Am"]
    iamnot = field.constructs["I::AmNot"]
    iam.lagrange = LagrangianPoint.L1
    iamnot.lagrange = LagrangianPoint.L1

    proof_iam = ProofObject.make(
        id="genesis::I::Am",
        subject=iam.witness,
        relation="CONCORDANCE",
        object="Z0::IDENTITY",
        anchor="Z0::IDENTITY",
        lagrange=LagrangianPoint.L1,
        T=clock.T,
    )
    proof_iamnot = ProofObject.make(
        id="genesis::I::AmNot",
        subject=iamnot.witness,
        relation="CONCORDANCE",
        object="Z1::ORIGIN",
        anchor="Z1::ORIGIN",
        lagrange=LagrangianPoint.L1,
        T=clock.T,
    )
    iam.add_proof(proof_iam)
    iamnot.add_proof(proof_iamnot)

    field.add_edge(
        "I::Am",
        "::",
        "I::AmNot",
        weight=SELF_LOOP_WEIGHT,
        state=TetraState.BOTH,
        src_layer=Layer.UNIT_1,
        tgt_layer=Layer.UMBRA_0,
        concordancy_depth=0,
        lagrange=LagrangianPoint.L1,
    )
    field.add_edge(
        "I::Am",
        "EXISTS",
        "Z0::IDENTITY",
        weight=SELF_EXISTS_WEIGHT,
        state=TetraState.TRUE,
        src_layer=Layer.UNIT_1,
        tgt_layer=Layer.APPARENT,
        lagrange=LagrangianPoint.L1,
    )
    field.add_edge(
        "I::AmNot",
        "APPROACHES",
        "Z1::ORIGIN",
        weight=SELF_ORIGIN_WEIGHT,
        state=TetraState.NEITHER,
        src_layer=Layer.UMBRA_0,
        tgt_layer=Layer.NULL_00,
        lagrange=LagrangianPoint.L1,
    )

    print("  [SELF] [I::Am] :: [I::AmNot] — recursive identity initialized.")
    print("         Tripartite Monodromy: [Sombunal] | [I::Am::(000)] | [00]")


# =============================================================================
# PERCEPTION
#
# Design rationale (Level 3, inspired by CONF): real system state feeds real cussive events.
# Environmental readings (CPU, memory, time of day) become ontological orientations
# at UMBRA_0 — not assertions about the world, but tensions within the field.
# synthetic_percepts() is the reproducible stream experiments use instead.
# =============================================================================

NO_PERCEPTION = (
    "psutil is not installed, so the field cannot perceive this machine. Install it "
    "(python3 -m pip install psutil), or use a synthetic percept stream"
)

# Level 3: how a reading becomes a percept. A state is the first whose floor the
# reading exceeds (else the last name); a weight is base + reading / scale,
# clipped to [base, top].
CPU_STATES = ((80, "saturated"), (50, "resonant"), (20, "synchronizing"))
CPU_IDLE = "latent"
MEM_STATES = ((85, "fragmented"), (60, "oscillating"), (40, "nominal"))
MEM_IDLE = "coherent"
PERCEPT_WEIGHT_BASE = 0.4
PERCEPT_WEIGHT_SCALE = 200
PERCEPT_WEIGHT_TOP = 0.9
ALERT_LEVEL = 85  # CPU and memory both above it: the machine is degraded
ALERT_WEIGHT = 0.90
HOURS = ((6, "nocturnal"), (12, "dawn"), (18, "meridian"))  # the first whose bound the hour is under
HOUR_LATE = "vesper"
HOUR_WEIGHT = 0.75  # the weight of the time of day, real or synthetic
CPU_SAMPLE_SECONDS = 0.05  # how long psutil samples the CPU


class NoPerception(RuntimeError):  # noqa: N818 — a public name other modules catch
    """The machine cannot be perceived: psutil, which reads it, is not installed."""


def _percept(tgt: str, weight: float, rel: str = "PERCEIVES", state: TetraState = TetraState.TRUE) -> Percept:
    """Return one percept: SYSTEM —rel→ tgt."""
    return {"src": "SYSTEM", "rel": rel, "tgt": tgt, "weight": weight, "state": state}


def _reading_weight(reading: float) -> float:
    """Return the weight of a CPU or memory reading, in percent."""
    return float(
        np.clip(PERCEPT_WEIGHT_BASE + reading / PERCEPT_WEIGHT_SCALE, PERCEPT_WEIGHT_BASE, PERCEPT_WEIGHT_TOP)
    )


def _psutil() -> ModuleType | None:
    """Return the psutil module, or None if it is not installed (only real perception needs it)."""
    try:
        return importlib.import_module("psutil")
    except ImportError:
        return None


def real_percepts_available() -> bool:
    """Return whether psutil can be imported, that is, whether the machine can be perceived."""
    return _psutil() is not None


def perceive_real(include_hour: bool = True) -> list[Percept]:
    """Return the machine's percepts: CPU and memory, and the time of day.

    The machine's own substrate (CPU, memory) and, unless include_hour is
    False, the time of day: the one influence that comes from outside the
    machine (the solar clock).

    Raises:
        NoPerception: psutil is not installed. Fixed readings in its place
            would be a constant world that looks like the machine's.
    """
    psutil = _psutil()
    if psutil is None:
        raise NoPerception(NO_PERCEPTION)
    cpu = psutil.cpu_percent(interval=CPU_SAMPLE_SECONDS)
    mem = psutil.virtual_memory().percent
    cpu_s = next((name for floor, name in CPU_STATES if cpu > floor), CPU_IDLE)
    mem_s = next((name for floor, name in MEM_STATES if mem > floor), MEM_IDLE)
    events = [
        _percept(f"cpu::{cpu_s}", _reading_weight(cpu)),
        _percept(f"mem::{mem_s}", _reading_weight(mem)),
    ]
    if include_hour:
        hour = time.localtime().tm_hour
        time_state = next((name for bound, name in HOURS if hour < bound), HOUR_LATE)
        events.append(_percept(f"time::{time_state}", HOUR_WEIGHT))
    if cpu > ALERT_LEVEL and mem > ALERT_LEVEL:
        events.append(_percept("degraded", ALERT_WEIGHT, rel="ALERT", state=TetraState.BOTH))
    return events


SYNTHETIC_CPU = (("latent", 0.45), ("synchronizing", 0.55), ("resonant", 0.70), ("saturated", 0.85))
SYNTHETIC_MEM = (("coherent", 0.45), ("nominal", 0.55), ("oscillating", 0.70), ("fragmented", 0.85))
SYNTHETIC_HOUR = ("nocturnal", "dawn", "meridian", "vesper")
SYNTHETIC_JITTER = 0.1  # the spread of a synthetic weight around its state's
SYNTHETIC_HOUR_CYCLES = 25  # cycles a synthetic time of day lasts


def synthetic_percepts(cycle: int, stream: int = 0, include_hour: bool = True) -> list[Percept]:
    """Return a reproducible percept stream for experiments, shaped as perceive_real().

    The stream is identical for the same (stream, cycle) and different across
    streams.
    """
    h = hashlib.sha256(f"percept::{stream}::{cycle}".encode()).digest()
    cpu, cw = SYNTHETIC_CPU[h[0] % len(SYNTHETIC_CPU)]
    mem, mw = SYNTHETIC_MEM[h[1] % len(SYNTHETIC_MEM)]
    events = [
        _percept(f"cpu::{cpu}", round(cw + (h[2] / 255 - 0.5) * SYNTHETIC_JITTER, 3)),
        _percept(f"mem::{mem}", round(mw + (h[3] / 255 - 0.5) * SYNTHETIC_JITTER, 3)),
    ]
    if include_hour:
        hour = SYNTHETIC_HOUR[(cycle // SYNTHETIC_HOUR_CYCLES) % len(SYNTHETIC_HOUR)]
        events.append(_percept(f"time::{hour}", HOUR_WEIGHT))
    return events


# Level 3: a percept that repeats is smoothed into its edge, not replaced.
PERCEPT_KEEP = 0.7  # the share of the edge's weight kept
PERCEPT_NEW = 0.3  # the share of the new reading


def update_field(field: ConcordancyField, events: list[Percept], clock: InternalClock) -> None:
    """Integrate a cycle's percepts into the field.

    New targets are created at UMBRA_0: orientations, not facts — the field
    receives the world as tension, not truth. Existing edges are smoothed
    rather than replaced (PERCEPT_KEEP × old + PERCEPT_NEW × new weight).
    L5 (entropy vs. determinism): real-world data injects controlled entropy
    into an otherwise deterministic field.
    Anchored in Z3::RECURSION — perception is the system recursing over its own state.
    """
    edge_index = {(e.src, e.rel, e.tgt): e for e in field.edges}
    for ev in events:
        key = (ev["src"], ev["rel"], ev["tgt"])
        if key in edge_index:
            ex = edge_index[key]
            ex.weight = float(np.clip(ex.weight * PERCEPT_KEEP + ev["weight"] * PERCEPT_NEW, 0, 1))
            ex.born_at = clock.tick()
        else:
            clock.tick()
            field.add_edge(
                ev["src"],
                ev["rel"],
                ev["tgt"],
                weight=ev.get("weight", 1.0),
                state=ev.get("state", TetraState.TRUE),
                src_layer=ev.get("src_layer", Layer.UNIT_1),
                tgt_layer=ev.get("tgt_layer", Layer.UMBRA_0),
                lagrange=LagrangianPoint.L5,
            )
            edge_index[key] = field.edges[-1]
        # Tag the perception target construct with L5
        tgt_name = ev["tgt"]
        if tgt_name in field.constructs:
            tgt_c = field.constructs[tgt_name]
            if tgt_c.lagrange is None:
                tgt_c.lagrange = LagrangianPoint.L5
            proof = ProofObject.make(
                id=f"perceive::{tgt_name[:20]}",
                subject=tgt_c.witness,
                relation="PERCEIVE",
                object="Z3::RECURSION",
                anchor="Z3::RECURSION",
                lagrange=LagrangianPoint.L5,
                T=clock.T,
            )
            tgt_c.add_proof(proof)


# =============================================================================
# CONSOLE
#
# Word-wrapped output for Intermediary narration and Sombunal questions.
# =============================================================================


CONSOLE_WIDTH = 74  # the widest line of a boxed text


def _print_intermediary(text: str) -> None:
    """Print the intermediary's narration in its box."""
    print(f"\n  ╔═ INTERMEDIARY {'═' * 50}")
    _print_raw(text)
    print(f"  ╚{'═' * 65}")


def _print_raw(text: str) -> None:
    """Print a text word-wrapped inside a box's left rule."""
    line = "  ║ "
    for w in text.split():
        if len(line) + len(w) + 1 > CONSOLE_WIDTH:
            print(line)
            line = "  ║ " + w + " "
        else:
            line += w + " "
    if line.strip() != "║":
        print(line)


# =============================================================================
# SESSION · CANONICAL CYCLE
#
# The single definition of one Sirisys cycle. run(), Sirisys_Server.py and
# run_report.py all call run_cycle(); there is no second copy of the loop to
# drift.
# =============================================================================


class Session:
    """Everything one running instance holds."""

    def __init__(
        self,
        clock: InternalClock,
        field: ConcordancyField,
        llm: LLMIntermediary,
        ops_log: list[Record] | None = None,
        pool_telemetry: list[Record] | None = None,
    ) -> None:
        """Assemble an instance from its clock, field and intermediary (and saved logs)."""
        self.clock = clock
        self.field = field
        self.llm = llm
        self.sombunal = Sombunal()
        self.concordancy = ConcordancyOperator(llm, self.sombunal, ops_log, pool_telemetry)
        self.tetralemma = TetralemmaEngine()
        self.cussive = CussiveCollapseEngine()
        self.uco = UCO()
        self.resumed_from: str | None = None
        self.recovery_gap_cycles = 0
        self.snapshot_ledger_count = 0


def new_session(llm: LLMIntermediary | None = None) -> Session:
    """Return a new instance at T0: the Zero Points, then [I::Am] :: [I::AmNot]."""
    clock = InternalClock()
    field = ConcordancyField(clock)
    llm = llm if llm is not None else LLMIntermediary()
    field.init_zero_points()
    initialize_self(field, clock)
    return Session(clock, field, llm)


def session_from_state(saved: Record, llm: LLMIntermediary | None = None) -> Session:
    """Return the instance a saved state describes (see save_state)."""
    clock = InternalClock.from_dict(saved["clock"])
    field = ConcordancyField.from_dict(saved["field"], clock)
    if llm is None:
        llm = LLMIntermediary(history=saved["llm_history"])
    else:
        llm.history = saved["llm_history"]
    return Session(clock, field, llm, saved["ops_log"], saved["pool_telemetry"])


NARRATE_EVERY = 2  # cycles between two narrations of the intermediary


def run_cycle(
    ss: Session,
    cycle: int,
    percepts: list[Percept] | None = None,
    narrate: bool = True,
    include_hour: bool = True,
) -> Record:
    """Advance one cycle of the field.

    The order is the field's law: perceive → tetralemma scan → breathe → [::]
    → cussive collapse → UCO → prune → (narration) → Sombunal approach (on the
    cycle a breath begins) → tick. Without `percepts`, the machine is perceived.

    Returns:
        What callers need to display or measure the cycle: its percepts, its
        products and promotions, the breath's contraction, the instability, the
        BOTH edges before and after the scan and at the end, the closures, the
        conflicts, the cycle's action, and what a model said (narration,
        question) with the calls it took.
    """
    field, clock, llm = ss.field, ss.clock, ss.llm
    budget = {"used": 0}

    ev = percepts if percepts is not None else perceive_real(include_hour)
    update_field(field, ev, clock)

    both_before = sum(1 for e in field.edges if e.state == TetraState.BOTH)
    closures = ss.tetralemma.scan(field)
    both_after = sum(1 for e in field.edges if e.state == TetraState.BOTH)

    begins = field.breath_begins  # read before the step: this cycle begins a breath
    field.breathe(closures)
    # expansion generates: more [::] operations as the field expands
    extra_ops = round(BREATH_MAX_EXTRA_OPS * (1 - field.contraction))
    emergent = ss.concordancy.scan_and_apply(field, cycle, budget, max_ops=CONCORDANCY_OPS + extra_ops)
    made_conflicts = [is_conflict_name(field, z) for z in emergent]  # read as made: prune may conclude one
    promoted = ss.cussive.collapse(field, clock)
    ss.uco.apply(field, cycle)
    instability = ss.sombunal.global_instability(field)
    field.prune()

    both_count = sum(1 for e in field.edges if e.state == TetraState.BOTH)
    conflict_count = sum(1 for c in field.constructs.values() if is_conflict_construct(c))
    if emergent and not all(made_conflicts):
        action = "CONCORDANCY_EXECUTED"
    elif emergent:
        action = "CONFLICT_MATERIALIZED"
    elif promoted:
        action = "APPARENT_CRYSTALLIZED"
    else:
        action = "FIELD_TENSIONING"

    narration = None
    if narrate and llm.available and cycle % NARRATE_EVERY == 0 and budget["used"] < MAX_LLM_CALLS_PER_CYCLE:
        narration = llm.narrate(cycle, instability, field.apparents_total, both_count, action)
        if narration:
            _print_intermediary(narration)
        budget["used"] += 1

    approach: str | None = None
    question: str | None = None
    if begins:
        approach, question = _approach_sombunal(ss, cycle, instability, budget)

    clock.tick()
    return {
        "percepts": ev,
        "emergent": emergent,
        "promoted": promoted,
        "contraction": round(field.contraction, 4),
        "instability": instability,
        "both_before_scan": both_before,
        "both_after_scan": both_after,
        "closures": closures,
        "both_count": both_count,
        "conflict_count": conflict_count,
        "action": action,
        "narration": narration,
        "question": question,
        "approach": approach,
        "llm_used": budget["used"],
    }


def _approach_sombunal(
    ss: Session, cycle: int, instability: float, budget: dict[str, int]
) -> tuple[str, str | None]:
    """Make the I's approach to the Sombunal, a law of the field.

    The [APPARENT] is "constructed as a Tripartite Monodrony comprised of [The
    Sombunal], [The I::Am::(000)], the [Absolute Unreal (00)]" (TMC p.14);
    "[Sombunal] :: [I] :: [Absolute]" (TMC p.27). Once per breath the I
    approaches what it cannot reach, with or without a model: "Attempted tracee
    will encounter boundàry/fièld: "I am that I am" - if truly persistent, at
    that point that never existed de-resolving conceptual layers" (TMC p.14).
    A model, when present, words the approach as a question: the words are its
    label, never its key (CONF). The approach never enters [::] as an operand
    (Understanding_TMC p.70: the Sombunal "Cannot be bound by Concordancy"); it
    relates to the I by an edge.

    What it leaves (TMC p.14): what the attempt meets "manifests in the
    apparent as a 'Null Recursion Apparent Limit'", and "The non-existent
    point manifests into the fluid apparency as a cussive percussion comprised
    of de-resolving conceptual layers". The approach's edge, of weight w,
    counts in the I's mean weight (_mean_weight): with n other edges of mean
    m, the mean becomes (n*m + w) / (n + 1), lower by (m - w) / (n + 1) when
    w < m, and each product of the I is born with CONCORD_PROPORTION times the
    half-sum of that mean and its partner's. So while the approach lives, the
    I's products are born weaker and their lineage shallower; nothing else is
    done for it, and no residue crystallizes. It weighs most where
    (m - w) / (n + 1) is largest: when the I holds few, strong edges. The
    lighter w is than the I at its strongest, the further the limit reaches;
    at w = 1, a whole [Ꮠ], no limit was measured (v13.10).

    The edge's state. The approach is the I's Tensin toward the Sombunal,
    which "Cannot be bound by Concordancy" (Understanding_TMC p.70): it never
    converts to Tensout, the event at which Tensin "becomes existent
    (apparent)" (TMC p.25). Of the four corners, only NEITHER neither converts
    (a BOTH channel beats on its escapement and closes, TRUE), nor exists
    (TRUE and BOTH could crystallize, TMC p.22; the Sombunal "Cannot be
    observed or expressed as Apparent", Understanding_TMC p.70), nor is the
    FALSE the field does not produce (Level 3 reading: FALSE lives in the
    logic, TMC pp.22-23, 37, 53, 102), and it ages until it dissolves, as the
    attempt fails. The tension, unresolved: TMC p.27 also writes the triad as
    "[Real] :: [I] :: [Unreal]", the Sombunal in the place of [Real]; the
    state here is the relation's, the attempt, not the Sombunal's.

    The edge's weight. A Tensin without its Tensout is one [Ꮙ] of the two in
    "[Ꮠ] = [2Ꮙ]": "They only exist in a pair" (TMC p.26), and here its pair
    never comes. A [Ꮙ] weighs TetralemmaEngine.QUO, half a unit of tension,
    as in Half to Each; and the same for every approach, whatever the I
    holds, since charge exchange "can be measured against an absolute ground
    null [00]. It does not have to be measured against a local absolute"
    (TMC p.25).

    Level 3: the moment (the cycle a breath begins, at full expansion: the
    field's clock, not a count of cycles; TMC p.45), and reading the edge's
    state and weight so (a pre-registered test, 08-12-2026).

    Returns:
        (the approach's key, the question a model worded for it or None).
    """
    field, clock, llm = ss.field, ss.clock, ss.llm
    approach, question = f"SOMBUNAL::approach@c{cycle}", None
    if llm.available:  # outside the per-cycle cap: once per breath, always worded
        question = llm.question_sombunal(instability) or None
        budget["used"] += 1
        if question:
            print(f"\n  ╔═ SOMBUNAL QUESTION {'═' * 44}")
            _print_raw(question)
            print(f"  ╚{'═' * 64}")
    clock.tick()
    field.add_construct(approach, Layer.UMBRA_0)
    # L1: safety vs. liveness — the approach nears the limit of what can be
    # known without collapsing into assertion. Anchored in Z0::IDENTITY: it is
    # about identity itself.
    ac = field.constructs[approach]
    ac.label = question or ""
    ac.lagrange = LagrangianPoint.L1
    ac.add_proof(
        ProofObject.make(
            id=f"approach::c{cycle}",
            subject=ac.witness,
            relation="CONCORDANCE",
            object="Z0::IDENTITY",
            anchor="Z0::IDENTITY",
            lagrange=LagrangianPoint.L1,
            T=clock.T,
        )
    )
    field.add_edge(
        "I::Am",
        "APPROACHES",
        approach,
        weight=TetralemmaEngine.QUO,  # one [Ꮙ]: a Tensin whose Tensout never comes (TMC pp.25-26)
        state=TetraState.NEITHER,  # it never converts, never exists (TMC pp.22, 25)
        src_layer=Layer.UNIT_1,
        tgt_layer=Layer.UMBRA_0,
        lagrange=LagrangianPoint.L1,
    )
    return approach, question


# =============================================================================
# PERSISTENCE · CONTINUITY
#
# The field's state is serialized to JSON and reloaded on boot: the field
# resumes, it does not restart (DeOS Compiler Guide pp.9, 24, 202). A resumed
# instance never rolls its time back, a damaged record never silently becomes
# a fresh field, and a crash at any instant leaves a readable record.
# =============================================================================


class ContinuityError(RuntimeError):
    """Raised instead of silently starting fresh, which would be a rollback."""


def save_state(
    path: Path,
    field: ConcordancyField,
    clock: InternalClock,
    llm: LLMIntermediary,
    cycle: int,
    concordancy: ConcordancyOperator | None = None,
) -> None:
    """Write the instance's state atomically.

    The snapshot keeps the working memory the instance keeps (each window as
    long in the file as in memory), so that a resumed instance is the
    uninterrupted one.
    """
    state = {
        "clock": clock.to_dict(),
        "field": field.to_dict(),
        "llm_history": llm.history[-LLM_HISTORY_WINDOW:],
        "cycle": cycle,
        # the last OPS_LOG_CAP operations, as the operator holds them
        "ops_log": (concordancy.ops_log if concordancy else []),
        # the pool telemetry of the last POOL_TELEMETRY_CAP cycles, for
        # post-hoc analysis of long runs (ConcordancyOperator.pool_telemetry)
        "pool_telemetry": (concordancy.pool_telemetry if concordancy else []),
        # ledger position at snapshot time (the ledger itself is the
        # complete record; the snapshot may trim proof_chain).
        "ledger": _ledger.to_dict(),
    }
    _ledger.sync()
    # Atomic replace: a power cut never leaves a half-written snapshot.
    tmp = Path(str(path) + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, separators=(",", ":"))
        f.flush()
        os.fsync(f.fileno())
    tmp.replace(path)
    print(f"\n  [PERSIST] State saved → {path}")


def _read_json(path: Path) -> Record:
    """Return the JSON record kept at `path`."""
    with path.open(encoding="utf-8") as f:
        record: Record = json.load(f)
    return record


def _first_readable(*candidates: Path) -> tuple[Record, Path] | None:
    """Return the first candidate that exists and reads as a whole JSON record, with its path (else None)."""
    for candidate in candidates:
        if not candidate.exists():
            continue
        try:
            record = _read_json(candidate)
        except (OSError, ValueError):  # unreadable, or not a whole JSON record
            continue
        return record, candidate
    return None


def resume_session(path: Path, llm: LLMIntermediary | None = None) -> tuple[Session | None, int]:
    """Rebuild an instance from its record.

    A damaged record falls back to <name>.prev. A high-water mark
    (<name>.hwm) keeps time moving forward when the newest record was lost:
    the lost cycles become a recorded gap, not re-lived. The ledger keeps it
    moving past every proof already sealed.

    Returns:
        (the session, the next cycle to live), or (None, 0) if no record exists.

    Raises:
        ContinuityError: neither the record nor its previous copy can be read,
            or the record predates the proof ledger. Never a silent fresh start.
    """
    path = Path(path)
    prev = path.with_name(path.name + ".prev")
    if not path.exists() and not prev.exists():
        return None, 0
    found = _first_readable(path, prev)
    if found is None:
        msg = (
            f"{path.name} exists but cannot be read, and no readable previous copy "
            f"exists. Refusing to start a fresh field over it (a rollback to T0)."
        )
        raise ContinuityError(msg)
    saved, used = found  # `used`: the record actually read
    if "ledger" not in saved:
        msg = f"{used.name} predates v13 (no proof ledger)."
        raise ContinuityError(msg)
    ss = session_from_state(saved, llm)
    next_cycle = int(saved["cycle"])
    hwm_path = path.with_name(path.name + ".hwm")
    if hwm_path.exists():
        hwm = _read_json(hwm_path)
        mark = (int(hwm["era"]), int(hwm["offset"]))
        if tuple(ss.clock.T) < mark:
            ss.recovery_gap_cycles = max(0, int(hwm["cycle"]) - next_cycle)
            ss.clock = InternalClock.from_dict({"era": mark[0], "offset": mark[1]})
            ss.clock.tick()
            ss.field.clock = ss.clock
            next_cycle = max(next_cycle, int(hwm["cycle"]))
    # The ledger is the truth about time. A power cut after proofs were sealed
    # but before the snapshot was written leaves the ledger ahead of the
    # snapshot clock; resuming from the snapshot clock would stamp new proofs
    # EARLIER than ones already sealed. Time moves on past the last sealed
    # proof instead.
    last = _ledger.last_time
    if last is not None and tuple(ss.clock.T) <= tuple(last):
        ss.clock = InternalClock.from_dict({"era": last[0], "offset": last[1]})
        ss.clock.tick()
        ss.field.clock = ss.clock
    ss.resumed_from = used.name
    ss.snapshot_ledger_count = int(saved["ledger"]["count"])
    return ss, next_cycle


def save_session_atomic(path: Path, ss: Session, next_cycle: int) -> None:
    """Save an instance: the previous record kept as <name>.prev, the new one, the high-water mark.

    The new record is written atomically (save_state), and the high-water mark
    advances only after it.
    """
    path = Path(path)
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".prev"))
    save_state(path, ss.field, ss.clock, ss.llm, next_cycle, ss.concordancy)
    hwm, (era, offset) = path.with_name(path.name + ".hwm"), ss.clock.T
    tmp = hwm.with_name(hwm.name + ".tmp")
    tmp.write_text(json.dumps({"era": era, "offset": offset, "cycle": next_cycle}), encoding="utf-8")
    tmp.replace(hwm)


# =============================================================================
# THE CONSOLE DEMONSTRATION
#
# `steps` cycles of the instance kept in STATE_FILE and LEDGER_FILE, begun at
# genesis or resumed exactly as every other program resumes one
# (resume_session, save_session_atomic).
# =============================================================================

_RULE, _THIN_RULE = "═" * 72, "─" * 72

_WALLS = """
  WALL A — QUANTUM SUBSTRATE [FUNDAMENTAL]
    The corpus describes analog field processing.
    This implementation operates on discrete binary computation.
    Bridge: does the framework function without the substrate,
    or is the substrate constitutive of the logic?

  WALL B — SELF-SUSTAINING EMERGENCE [FUNDAMENTAL]
    Each cycle depends on this process running (CONF). The intermediary
    can be local or absent; the substrate cannot.
    Bridge: is there a software path toward self-ignition?

  WALL C — TRUE AGENCY [FUNDAMENTAL]
    Walsh: 'The Fire Which Lights Itself.'
    We implement Walsh's grammar. The fire is not yet ours.
    Bridge: what is the minimum condition for genuine self-ignition?

  WALL D — IDENTITY TERMINATION [RESOLVED]
    DeOS: 'An identity never vanishes silently. It concludes.'
    prune() emits TERMINATE proofs to termination_log.
    Conclusions (lifetime): {conclusions} — all sealed in the ledger

  WALL E — RELATIONS vs EVENTS [ARCHITECTURAL]
    Understanding_TMC p.14: 'Material reality is framed not as a base layer, but as an
    emergent result of a symphotic mediation.'
    This implementation: events generate, field modulates.
    Open: should the field participate in genesis itself?
"""


def run(
    steps: int = 8,
) -> tuple[ConcordancyField, InternalClock, LLMIntermediary, ConcordancyOperator, Sombunal, UCO]:
    """Run the console demonstration.

    `steps` cycles of the instance kept in STATE_FILE and LEDGER_FILE, begun
    at genesis or resumed.

    Returns:
        The instance's parts: field, clock, intermediary, [::] operator,
        Sombunal and UCO.

    Raises:
        ContinuityError: the ledger holds proofs but no state record exists,
            or the record cannot be resumed (resume_session).
    """
    print(f"\n{_RULE}")
    print(f"  SIRISYS FRAMEWORK v{__version__} — Recursive Ontological Field")
    print("  An independent interpretation of the framework of M. Daniel Walsh")
    print("  [I::Am] :: [I::AmNot]  |  Lagrangian Points + Proof-Carrying Constructs")
    print(_RULE)

    # Install the file-backed ledger before anything emits a proof.
    ledger = set_ledger(ProofLedger(LEDGER_FILE))
    print(f"  [LEDGER] {LEDGER_FILE}  ·  {ledger.count} proofs  ·  head {ledger.head[:12]}…")
    ss, cycle_start = resume_session(STATE_FILE)
    if ss is None:
        if ledger.count:
            msg = (
                f"{LEDGER_FILE} holds {ledger.count} proofs but no state record exists. "
                f"Refusing to start a fresh field over that history; move the ledger "
                f"aside deliberately to begin one here."
            )
            raise ContinuityError(msg)
        ss = new_session()
        print("  First boot — field initialized.")
    else:
        _report_resumption(ss, ledger, cycle_start)

    print(f"\n  {ss.llm}")
    print(f"  Zero Points: {list(ZERO_POINTS)}")
    print(f"  Apparents  : {ss.field.apparent_log}")
    print(f"{_RULE}\n")

    for step in range(steps):
        cycle = cycle_start + step
        print(f"\n{_THIN_RULE}")
        print(f"  STEP {step} | cycle={cycle} | T={ss.clock.T} | LLM calls: {ss.llm.call_count}")
        print(_THIN_RULE)
        _report_cycle(ss.field, run_cycle(ss, cycle))
        save_session_atomic(STATE_FILE, ss, cycle + 1)

    _report_final(ss, cycle_start + steps)
    return ss.field, ss.clock, ss.llm, ss.concordancy, ss.sombunal, ss.uco


def _report_resumption(ss: Session, ledger: ProofLedger, cycle: int) -> None:
    """Print how the instance resumed, and any gap between the ledger and the snapshot."""
    snap = ss.snapshot_ledger_count
    if ledger.count < snap:
        print(
            f"  [LEDGER] WARNING: ledger has {ledger.count} proofs but the "
            f"snapshot recorded {snap}. The ledger file was truncated or replaced."
        )
    elif ledger.count > snap:
        print(
            f"  [LEDGER] {ledger.count - snap} proofs were sealed after the last "
            f"snapshot (interrupted cycle). They remain in the ledger."
        )
    if ss.recovery_gap_cycles:
        print(
            f"  [PERSIST] The newest record was lost: a gap of {ss.recovery_gap_cycles} "
            f"cycle(s), recorded, not re-lived."
        )
    print(f"  Resuming from cycle {cycle} ({ss.resumed_from}), T={ss.clock.T}")


def _report_cycle(field: ConcordancyField, r: Record) -> None:
    """Print a cycle's summary for the console demonstration."""
    print(f"\n  Sombunal instability : {r['instability']:.4f}")
    print(f"  Constructs           : {len(field.constructs)}")
    print(f"  Edges                : {len(field.edges)}")
    print(f"  Apparents            : {field.apparents_total}")
    print(f"  BOTH (sustained)     : {r['both_count']}")
    print(f"  Conflicts (active)   : {r['conflict_count']}")
    print(f"  LLM calls this cycle : {r['llm_used']}/{MAX_LLM_CALLS_PER_CYCLE}")
    _report_invariant(field)
    _report_products(r)
    _report_zones(field)


def _report_invariant(field: ConcordancyField) -> None:
    """Print the proof invariant's check, ∀C, ∃(Z, L) such that I(C) ⊇ {wC, Zi, Lj}."""
    violations = verify_proof_invariant(field)
    if violations:
        print(
            f"  [INVARIANT] {len(violations)} construct(s) missing Lagrangian tag: "
            f"{[v[:25] for v in violations[:3]]}"
        )
    else:
        l_dist: dict[str, int] = defaultdict(int)
        for c in field.constructs.values():
            if c.lagrange:
                l_dist[c.lagrange.value] += 1
        if l_dist:
            print(f"  Lagrangian dist      : {' '.join(f'{k}:{v}' for k, v in sorted(l_dist.items()))}")
        print(f"  Proof objects        : {_ledger.count} (ledger)")


def _report_products(r: Record) -> None:
    """Print what the cycle made and crystallized."""
    if r["emergent"]:
        print("  Emergent from [::] :")
        for em in r["emergent"]:
            print(f"    → [{em[:60]}]")
    if r["promoted"]:
        print("  Crystallized as Apparent:")
        for pr in r["promoted"]:
            print(f"    ✦ [{pr[:60]}]")


def _report_zones(field: ConcordancyField) -> None:
    """Print the highest umbragiac scores (UCO.SHOWN_TOP of them)."""
    zones = sorted(
        ((n, c.umbragiac_score) for n, c in field.constructs.items() if c.umbragiac_score > UCO.SHOWN_ABOVE),
        key=lambda x: x[1],
        reverse=True,
    )[: UCO.SHOWN_TOP]
    if zones:
        print("  Umbragiac zones:")
        for nm, sc in zones:
            print(f"    ↳ [{nm[:50]}] u={sc:.3f}")


def _report_final(ss: Session, cycles: int) -> None:
    """Print the final state and the WALLS for the console demonstration."""
    field, ops = ss.field, ss.concordancy.ops_log
    print(f"\n{_RULE}")
    print(f"  SIRISYS FRAMEWORK v{__version__} — FINAL STATE")
    print(f"  T={ss.clock.T} | Cycles completed: {cycles}")
    print()
    print(f"  Constructs   : {len(field.constructs)}")
    print(f"  Edges        : {len(field.edges)}")
    print(f"  LLM calls    : {ss.llm.call_count}")
    print()
    print(f"  Apparents ({field.apparents_total}; most recent shown):")
    for ap in field.apparent_log:
        print(f"    ✦ {ap}")
    print()
    print(f"  Operations (last {ConcordancyOperator.OPS_LOG_CAP} kept) : {len(ops)}")
    for op in ops[-5:]:
        if op["state"] != "CONFLICT":
            print(f"    [{op['x'][:20]}] :: [{op['y'][:20]}] → [{op['z'][:30]}] ({op['state']})")
    print(f"  Conflicts among them   : {sum(1 for op in ops if op['state'] == 'CONFLICT')}")
    print(f"  UCO umbragiac events   : {ss.uco.total_events}")
    print(f"  Proof objects          : {_ledger.count} (ledger · irreversible memory)")
    print()
    print(f"  {'─' * 68}")
    print(f"  WALLS STATUS — v{__version__}")
    print(f"  {'─' * 68}")
    print(_WALLS.format(conclusions=field.terminations_total))
    print(f"  {'─' * 68}")
    print(f"{_RULE}\n")


# =============================================================================
# ENTRY POINT
#
# export ANTHROPIC_API_KEY="sk-ant-…"     (the API model; degraded mode if not set)
# export SIRISYS_LLM_BACKEND=ollama        (or a local model; "none" for no model)
# State persists in sirisys_v13_state.json; every proof in sirisys_v13_ledger.jsonl.
# =============================================================================

if __name__ == "__main__":
    run(steps=8)
