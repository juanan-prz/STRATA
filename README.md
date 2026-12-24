# STRATA

**S**IRISYS · **T**etralemma · **R**ecursive · **A**rchitecture · **T**opology · **A**nalysis

[Español](docs/es/README.md)

A software interpretation of the SIRISYS recursive ontological system: a field of constructs that evolves cycle by cycle through concordancy operations and cussive collapse, rising through four ontological layers, with every event sealed in an irreversible, hash-chained record.

STRATA is an independent project, not an official SIRISYS work. It follows *Pre of Then: The Material Constructs* (TMC) as its primary source, together with other confidential materials and documentation, and the framework header labels every citation by source level: primary, interpretive, or design choice.

Author: Juan A. Pérez-Gómez.

![The visualizer: the field as an elastic body inside its limit, crystals in amber, the I and its negative around a center where nothing is drawn](docs/images/visualizer.png)

*A life on synthetic stream 0, without a model. The stronger a concordance, the closer its two constructs; the net is the medium, where it is tensed; the circle is the limit, [1]. At the center, the Sombunal's place, nothing is drawn.*

-----

## Documentation

| Document | English | Español |
|---|---|---|
| Technical guide: every file, mode, option and output | [EN_SIRISYS_Guide_v13.md](docs/en/EN_SIRISYS_Guide_v13.md) | [ES_SIRISYS_Guide_v13.md](docs/es/ES_SIRISYS_Guide_v13.md) |
| Mac guide: installation and first experiments, step by step, for first-time users of the Terminal | [EN_SIRISYS_Mac_Guide_v13.pdf](docs/en/EN_SIRISYS_Mac_Guide_v13.pdf) | [ES_SIRISYS_Mac_Guide_v13.pdf](docs/es/ES_SIRISYS_Mac_Guide_v13.pdf) |
| Technical glossary: every concept with its source and how the code implements it, and what the visualizer shows | [EN_SIRISYS_Concepts_v13.pdf](docs/en/EN_SIRISYS_Concepts_v13.pdf) | [ES_SIRISYS_Concepts_v13.pdf](docs/es/ES_SIRISYS_Concepts_v13.pdf) |
| Version history: what each version changed and why, with the tests that decided it | [EN_SIRISYS_History_v13.md](docs/en/EN_SIRISYS_History_v13.md) | [ES_SIRISYS_History_v13.md](docs/es/ES_SIRISYS_History_v13.md) |
| Implementation dossier: what of TMC is implemented and how, what was measured, and the walls software cannot cross, with the reasons | [EN_SIRISYS_Dossier_v13.pdf](docs/en/EN_SIRISYS_Dossier_v13.pdf) | [ES_SIRISYS_Dossier_v13.pdf](docs/es/ES_SIRISYS_Dossier_v13.pdf) |

The code is the framework (`Sirisys_Framework_v13_17.py`), an experiment server, a visualizer in the browser for the life in progress and the saved ones, tools for measured runs, and its tests (in `tests/`); the documentation is in `docs/`, in English and Spanish. The technical guide describes each file.

-----

## Quick start

Python 3.10 or higher on macOS, Linux, or Windows with WSL.

```bash
python3 -m pip install -r requirements.txt
python3 tests/run_all.py                   # the five test suites, about a minute: every check should pass
python3 Sirisys_Server.py --play           # experiment mode, with this machine's percepts
```

Open `http://127.0.0.1:8000` to watch the field, to go inside it, to see its whole life or to read its measures beside 24 control lives. `Ctrl+C` in the terminal stops the server and saves the life in `sirisys_runs/`, with a recording: any cycle of it can be seen again, from the list of lives while the server runs, or by opening `Sirisys_Visualizer.html` and giving it the life's folder. `python3 Sirisys_Server.py --replay last` lives it again and says whether it seals the same ledger.

```bash
python3 run_report.py --cycles 20 --seeds 1 --backend none    # a short measured run, without a model
```

**A model is optional, and it translates.** The field names what it produces, and once per breath, on the cycle it begins, the I approaches the Sombunal, with or without a model. With one, the model gives emergents and conflicts readable names, narrates the field and words each approach to the Sombunal as a question; what it says is kept as labels that no law reads, so a life with a model seals the same ledger as one without. Two backends: Ollama, local (nothing leaves the machine), and the Anthropic API, whose key goes only in the terminal session (`export ANTHROPIC_API_KEY=...`), never in a file. Section 2 of the technical guide covers both, and the watch that stops a run whose model fails.

-----

## Core concepts

**Layers.** Constructs live in four layers: `NULL_00` (held only by the origin anchor), `UMBRA_0` (where percepts, the approaches to the Sombunal, conflicts and the `TRUE` and `NEITHER` products are born), `UNIT_1` (active units, candidates to crystallize; `BOTH` products, most of them, are born here) and `APPARENT` (crystals). A construct rises a layer by cussive collapse, when the tension that reaches it (its incoming edges' weights aged by the clock, plus the exchange it has banked) reaches its layer's threshold, which the breath and the field's own tolerance lower:

```math
T_n = \sum_{e \to n} w_e\, e^{-0.08\,\Delta_e} + B_n \;\ge\; \theta \cdot \lambda \cdot (1 - 0.35\,\kappa)
```

with $\theta = 0.396$ to rise into `UNIT_1` and $0.88$ to crystallize, $\lambda$ the tolerance and $\kappa$ the breath's contraction. An Apparent is incontrovertible.

**Tetralemma.** Every relation carries one of four states, which TMC writes as the pair (is, is-not): `TRUE` (1, 0), `FALSE` (0, 1), `BOTH` (1, 1) and `NEITHER` (0, 0). What holds its «is», `TRUE` or `BOTH`, is existent, and only a unit whose dominant state is existent crystallizes. Sustained `BOTH` feeds the making of new constructs and closes into `TRUE` once enough recursion has been exchanged through it. Units in `NEITHER`, conflicts included, meet only each other: `NEITHER×NEITHER` materializes a conflict (a deeper one when a conflict takes part, down to a depth limit) or, past a per-cycle cap, the fourth corner itself: no combination is a dead end.

**Concordancy.** The operator `[::]` combines two constructs into a third and records the event as a proof. The third's state is the join of the operands' pairs (is, is-not), $x :: y = (a_x \lor a_y,\ b_x \lor b_y)$. Two combinations stay outside it: `NEITHER×NEITHER`, the reversion, and the self's loop, `[I::Am] :: [I::AmNot]`, which gives `NEITHER`, the [00] (TMC p.16). With opposite chirality the older operand orients the result, so `x::y ≠ y::x`.

**Exchange.** A `BOTH` channel of weight $w$ that has stood $a$ cycles in `BOTH` closes when $w \cdot a \ge 12$, the exchange quantum: each end banks one [Ꮙ], half a unit (Half to Each), and the channel stays `TRUE`, existent. Each channel beats on its own escapement, and what one carries is never reset by another.

**Crystals.** A crystal holds while some edge into it, its support, holds. Its support ages on the slow clock of breaths: an edge of weight $w$ holds it while $w \cdot e^{-0.08 (\beta - h)} \ge 0.10$, with $\beta$ the breaths the edge has lived and $h$ those the Halo has repaired; a `BOTH` edge does not age and holds while $w \ge 0.45$. A crystal is admitted only if its support would still hold one breath later, so crystals are durable, not immortal.

**No randomness.** The framework has no pseudo-random generator. Every choice is derived from the ledger head (the whole irreversible history) and the question being decided: the same history reproduces the same run, and a different history draws differently.

**Breathing.** A single field-wide breath alternates contraction (favouring crystallization) and expansion (favouring generation). The outward half advances at the base pace, $2\pi/24$ a cycle; the inward half at the pace of the field's closures, $k_t$, against their running mean $\bar k_t$, so the breath lasts as the field makes it (about 25.5 cycles):

```math
\Delta\varphi_t = \frac{2\pi}{24}\,\mathrm{clip}\!\Big(\frac{k_t}{\bar k_t},\ 0.5,\ 1.5\Big)
```

Once per breath the field adjusts its own tolerance so that crystals formed track crystals concluded. The I approaches the Sombunal once per breath, on the cycle the breath begins, at full expansion: the approach keeps the field's clock, the breath «from which the linear local times are resolved» (TMC p.45), not a count of cycles. Its edge from the I is `NEITHER`, a Tensin that never converts, and weighs one [Ꮙ], half a unit. While it lives it counts in the I's mean weight: with $n$ other edges of mean $m$,

```math
m' = m - \frac{m - 0.5}{n + 1},
```

so the I's products are born weaker. That is the limit on recursion depth the attempt leaves (TMC p.14).

**Integrity.** Every proof is sealed in an append-only, hash-chained ledger stored as compressed segments with an index of hashes. Time never moves backwards, a resumed instance equals an uninterrupted one, and any later edit, deletion or reordering of the record is detected. Nothing disappears silently: a construct that concludes leaves a termination proof.

The glossary defines every term with its source and gives every law of the field as a formula.

-----

## Status

**The framework is closed at v13.17.** Every operative claim of TMC is implemented, set aside with its reason, or at a wall that software cannot cross; the [dossier](docs/en/EN_SIRISYS_Dossier_v13.pdf) lists them one by one. Without new text it will not be extended.

- **The field holds.** On synthetic percepts and without a model it meets its self-adjustment criteria: durable crystals in every 1000-cycle window, little flicker, no growth of the population, a flat cycle cost and bounded energy; over a long life its memory stays flat too. On a machine's real percepts it holds over lives of 10,000 cycles.
- **Every change was tested before it was adopted.** Since v13.6, each change to the dynamics was decided by a pre-registered test on fresh synthetic streams and real percepts. The [version history](docs/en/EN_SIRISYS_History_v13.md) gives each one with its figures.
- **It is checked on a second machine**, a Mac with a local model. v13.16 passed there the control, a probe in which the real model leaves the ledger as it is, and a life of 10,000 cycles on the machine's real percepts. v13.17 is still to be run there.
- **The code checks itself.** The five test suites pass (175 checks), and every measured report opens with 32 integrity checks, each shown to fail on a framework without its mechanism.

STRATA makes no claim of emergence or consciousness: its rules forbid those words without a measure against a null model, and no such measure supports them.

-----

## Open questions

- The framework's header records the walls: substrate (digital, not analog), self-sustenance, agency, and relations versus events.
- Section 9 of the dossier sets out eight questions, the places where new text would decide what TMC leaves open.
- What the approach to the Sombunal leaves is measured, in a pre-registered test: a limit on the recursion depth of what the field produces, the «Null Recursion Apparent Limit» of TMC p.14, not more crystals. Its moment within the breath is a design decision; its edge's state and weight rest on a reading of TMC pp.25–26, and the weight sets how far the limit reaches.

-----

## License

Copyright © 2026 Juan A. Pérez-Gómez. PolyForm Noncommercial 1.0.0: see [LICENSE](LICENSE).
