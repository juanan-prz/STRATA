# STRATA

**S**IRISYS · **T**etralemma · **R**ecursive · **A**rchitecture · **T**opology · **A**nalysis

[Español](docs/es/README.md)

A software interpretation of the SIRISYS recursive ontological system: a field of constructs that evolves cycle by cycle through concordancy operations, cussive collapse and stratified emergence across four ontological layers, with every event sealed in an irreversible, hash-chained record.

STRATA is an independent project, not an official SIRISYS work. It follows *Pre of Then: The Material Constructs* (TMC) as its primary source, together with other confidential materials and documentation, and the framework header labels every citation by source level: primary, interpretive, or design choice.

Author: Juan A. Pérez-Gómez.

-----

## Documentation

| Document | English | Español |
|---|---|---|
| Technical guide: every file, mode, option and output | [EN_SIRISYS_Guide_v13.md](docs/en/EN_SIRISYS_Guide_v13.md) | [ES_SIRISYS_Guide_v13.md](docs/es/ES_SIRISYS_Guide_v13.md) |
| Mac guide: installation and first experiments, step by step, for first-time users of the Terminal | [EN_SIRISYS_Mac_Guide_v13.pdf](docs/en/EN_SIRISYS_Mac_Guide_v13.pdf) | [ES_SIRISYS_Mac_Guide_v13.pdf](docs/es/ES_SIRISYS_Mac_Guide_v13.pdf) |
| Technical glossary: every concept with its source and how the code implements it, and every counter the views show | [EN_SIRISYS_Concepts_v13.pdf](docs/en/EN_SIRISYS_Concepts_v13.pdf) | [ES_SIRISYS_Concepts_v13.pdf](docs/es/ES_SIRISYS_Concepts_v13.pdf) |
| Implementation dossier: what of TMC is implemented and how, what was measured, and the walls software cannot cross, with the reasons | [EN_SIRISYS_Dossier_v13.pdf](docs/en/EN_SIRISYS_Dossier_v13.pdf) | [ES_SIRISYS_Dossier_v13.pdf](docs/es/ES_SIRISYS_Dossier_v13.pdf) |

The code is the framework (`Sirisys_Framework_v13_17.py`), an experiment server with a live view in the browser, an inspector for saved instances, tools for measured runs, and its tests (in `tests/`); the documentation is in `docs/`, in English and Spanish. The technical guide describes each file.

-----

## Quick start

Python 3.10 or higher on macOS, Linux, or Windows with WSL.

```bash
python3 -m pip install -r requirements.txt
python3 tests/run_all.py                   # the five test suites, about a minute: every check should pass
python3 Sirisys_Server.py --play           # experiment mode, with this machine's percepts
```

Open `http://127.0.0.1:8000` to watch the field. `Ctrl+C` in the terminal stops the server and saves the instance in `sirisys_runs/`; to examine it afterwards, open its `state.json` in `Sirisys_Static_Visualizer.html`, or watch the whole run again, smoothly, with `python3 Sirisys_Server.py --replay last` at `http://127.0.0.1:8001`.

```bash
python3 run_report.py --cycles 20 --seeds 1 --backend none    # a short measured run, without a model
```

**A model is optional, and it translates.** The field names what it produces, and once per breath, on the cycle it begins, the I approaches the Sombunal, with or without a model. With one, the model gives emergents and conflicts readable names, narrates the field and words each approach to the Sombunal as a question; what it says is kept as labels that no law reads, so a life with a model seals the same ledger as one without. Two backends: Ollama, local (nothing leaves the machine), and the Anthropic API, whose key goes only in the terminal session (`export ANTHROPIC_API_KEY=...`), never in a file. Section 2 of the technical guide covers both, and the watch that stops a run whose model fails.

-----

## Core concepts

**Layers.** Constructs live in four layers: `NULL_00` (held only by the origin anchor), `UMBRA_0` (where percepts, the approaches to the Sombunal, conflicts and the `TRUE` and `NEITHER` products are born), `UNIT_1` (active units, candidates to crystallize; `BOTH` products, most of them, are born here) and `APPARENT` (crystals). A construct rises a layer by cussive collapse, when the tension that reaches it (its incoming edges' weights aged by the clock, plus the exchange it has banked) reaches its layer's threshold, which the breath and the field's own tolerance lower:

$$T_n = \sum_{e \to n} w_e\, e^{-0.08\,\Delta_e} + B_n \;\ge\; \theta \cdot \lambda \cdot (1 - 0.35\,\kappa)$$

with $\theta = 0.396$ to rise into `UNIT_1` and $0.88$ to crystallize, $\lambda$ the tolerance and $\kappa$ the breath's contraction. An Apparent is incontrovertible.

**Tetralemma.** Every relation carries one of four states, which TMC writes as the pair (is, is-not): `TRUE` (1, 0), `FALSE` (0, 1), `BOTH` (1, 1) and `NEITHER` (0, 0). What keeps its «is», `TRUE` or `BOTH`, is existent, and only a unit whose dominant state is existent crystallizes. Sustained `BOTH` drives emergence and closes into `TRUE` once enough recursion has been exchanged through it. Units in `NEITHER`, conflicts included, meet only each other: `NEITHER×NEITHER` materializes a conflict (a deeper one when a conflict takes part, down to a depth limit) or, past a per-cycle cap, the fourth corner itself: no combination is a dead end.

**Concordancy.** The operator `[::]` combines two constructs into a third and records the event as a proof. The third's state is the join of the operands' pairs (is, is-not), $x :: y = (a_x \lor a_y,\ b_x \lor b_y)$. Two combinations stay outside it: `NEITHER×NEITHER`, the reversion, and the self's loop, `[I::Am] :: [I::AmNot]`, which gives `NEITHER`, the [00] (TMC p.16). With opposite chirality the older operand orients the result, so `x::y ≠ y::x`.

**Exchange.** A `BOTH` channel of weight $w$ that has stood $a$ cycles in `BOTH` closes when $w\,a \ge 12$, the exchange quantum: each end banks one [Ꮙ], half a unit (Half to Each), and the channel stays `TRUE`, existent. Each channel beats on its own escapement, and what one carries is never reset by another.

**Crystals.** A crystal holds while some edge into it, its support, holds. Its support ages on the slow clock of breaths: an edge of weight $w$ holds it while $w\,e^{-0.08\,(\beta - h)} \ge 0.10$, with $\beta$ the breaths the edge has lived and $h$ those the Halo has repaired; a `BOTH` edge does not age and holds while $w \ge 0.45$. A crystal is admitted only if its support would still hold one breath later, so crystals are durable, not immortal.

**No randomness.** The framework has no pseudo-random generator. Every choice is derived from the ledger head (the whole irreversible history) and the question being decided: the same history reproduces the same run, and different histories never draw alike.

**Breathing.** A single field-wide breath alternates contraction (favouring crystallization) and expansion (favouring generation). The outward half advances at the base pace, $2\pi/24$ a cycle; the inward half at the pace of the field's closures, $k_t$, against their running mean $\bar k_t$, so the breath lasts as the field makes it (about 25.5 cycles):

$$\Delta\varphi_t = \frac{2\pi}{24}\,\operatorname{clip}\!\Big(\frac{k_t}{\bar k_t},\ 0.5,\ 1.5\Big)$$

Once per breath the field adjusts its own tolerance so that crystals formed track crystals concluded. The I approaches the Sombunal once per breath, on the cycle the breath begins, at full expansion: the approach keeps the field's clock, the breath «from which the linear local times are resolved» (TMC p.45), not a count of cycles. Its edge from the I is `NEITHER`, a Tensin that never converts, and weighs one [Ꮙ], half a unit. While it lives it counts in the I's mean weight: with $n$ other edges of mean $m$,

$$m' = m - \frac{m - 0.5}{n + 1},$$

so the I's products are born weaker. That is the limit on recursion depth the attempt leaves (TMC p.14).

**Integrity.** Every proof is sealed in an append-only, hash-chained ledger stored as compressed segments with an index of hashes. Time never moves backwards, a resumed instance equals an uninterrupted one, and any later edit, deletion or reordering of the record is detected. Nothing disappears silently: a construct that concludes leaves a termination proof.

The glossary defines every term with its source and gives every law of the field as a formula.

-----

## Status

Research project under active development. The current framework is v13.17.

- On synthetic percepts and without a model, the field meets its self-adjustment criteria: durable crystals in every 1000-cycle window, little flicker, no growth of the population, a flat cycle cost and bounded energy; over a long life its memory stays flat too. On a machine's real percepts it holds over lives of 10,000 cycles.
- Every change to the dynamics is decided by a pre-registered test on fresh synthetic streams and real percepts, and each version that changes the dynamics is then run again on the execution machine, a Mac with a local model. v13.16 passed there: the control, a probe in which the real model leaves the ledger as it is, and a life of 10,000 cycles on the machine's real percepts. v13.17 is still to be run there.
- The five test suites pass, and the report opens with 32 integrity checks, each shown to fail on a framework without its mechanism.

-----

## What each version changed

From the oldest.

- With a local model (llama3.1, v13.4) the field met its criteria, and the model's meaning made no measurable difference to the dynamics. Since v13.5 the model only translates: its names are labels, and the approach to the Sombunal is a law of the field. On a Mac with v13.5 and real percepts, the field met its criteria over 10,000 cycles, and a life with the model (363 calls), replayed without it, sealed the same ledger.
- Since v13.6 a crystal holds at most the tension of its own commitment, also what it banked before committing; until then a construct that banked exchanges before crystallizing could hold up to about two exchange quanta (24.8, against a commitment of 0.88) and pass on tens of times what any other crystal can, by the order of the steps alone. In a pre-registered test on fresh synthetic streams and real percepts, the field kept its criteria and flickered less, at 9 % fewer durable crystals in long lives.
- Since v13.7 a BOTH channel that closes exchanges one unit, half to each end: «Half to Each» (TMC pp.110 and 114), with the event's unit [Ꮠ] (p.24) and «[Ꮠ] = [2Ꮙ]» (p.26). Until then each end banked the channel's weight × age, 12 or more, against the thresholds a construct must reach to rise a layer, 0.396 and 0.88: past about 0.75 the amount made no difference, and 96 % of the exchange was held by no one. Now 40 % is held. In a pre-registered non-inferiority test on fresh synthetic streams and real percepts, the field kept its criteria, with 1.5 % fewer durable crystals in long lives (within the noise) and a costlier genesis (9 % fewer in the first 1000 cycles).
- Since v13.9 two changes, each tested with its own pre-registration on fresh data. **Admission over one breath:** a crystal is admitted only if its support would still hold one breath later, the pulse of the clock it ages on: «all [Apparents] must be [Existents]» (TMC p.22), and progress is measured in «Quantifiable Nonreversible Apparents» (p.14). Until then a support admitted at the edge of existence concluded at the next breath; that was all the flicker after the genesis in long lives (89 crystals in 20 lives), and it fell to 1, with the same durable and living crystals. **The Halo toward the Apparent:** the Halo of Umbrage drives tensate «ONLY toward the [00] Marenth Apparent» (p.47), and what dissolves of a crystal's exchanges now presses on it «from all sides towards their EXACT center» (p.55): it repairs the crystal's support, never past its strength at birth («You may repair that broken window to a flawless state. You may not restore it to its previous state», p.14). With real percepts there are 20 % more living crystals, and a crystal's life comes to depend on how much it takes part in exchanges (Spearman's ρ +0.21, against about 0 before and −0.24 when support simply ages more slowly). Tested alone on v13.7, this second change doubled the flicker of long synthetic lives; the cause was the admission at the edge, and on top of the new admission it no longer does.
- Since v13.10 each BOTH channel beats on its own escapement (TMC p.24: «the escapement generates pulses against a tensated oscillator»). When a channel closes and re-arms, a sibling still in BOTH keeps the exchange it carries: «There can be no leftovers not accounted for» (p.59). Until then the re-arm set the sibling's age back to zero, and between a third and over half of the recursion through the anchors' channels was lost unaccounted; some channels never closed and held their crystals without ever beating. Now every crystal a BOTH channel holds is replicated at each beat, which TMC calls a higher order: «The higher the replicability of an apparent, the higher the order of that apparent» (p.70). In a pre-registered non-inferiority test on fresh synthetic streams and real percepts, the field kept its criteria, with 5 % fewer living crystals in long lives (6.5 % with real percepts), two or three more crystals held by the anchors, and the I::Am more of its time in BOTH.
- Since v13.11 only the existent crystallizes. TMC writes the tetralemma with two symbols, A and its negation (p.17), a «binary quadratic» (p.18) in which [y] becomes «the “Non-Existent” operator» (p.20): a state is the pair (is, is-not), and what holds its «is», TRUE or BOTH, is existent. «By setting the truth table in this way, “The non-existent [00] or Absolute Unreal cannot be an apparent”» (p.22): a unit in NEITHER no longer crystallizes. And a BOTH channel that completes its exchange stays TRUE, not NEITHER, since Tensin «becomes existent (apparent) at the [cussive] instantiation event» (p.25). Until then between 39 % and 59 % of crystals were born in NEITHER, most of them downstream of channels closing into it. In a pre-registered test on fresh synthetic streams and real percepts, the field kept its criteria, with about 12 % more living crystals in long lives (10 % with real percepts) and deeper lineages.
- Since v13.12 the unreal meets the unreal, and the `[::]` matrix comes from TMC's key. With v13.11 a unit in NEITHER could no longer crystallize, and no conflict was born any more: NEITHER × NEITHER had no operands. Unreal charges «can only be routed against each other» (TMC p.44): units in NEITHER now form a pool of their own and meet only each other, and their encounter is the conflict or, past the per-cycle cap, the fourth corner. And `[::]`, «the [ALU(arithmetic logic unit)] call function [CONCORDANCY]» (p.16), now draws its states from the «Truth Table 16 Row Key to ALL Arithmetic Logic Units» (p.102): on the pair (is, is-not), a product is the join, is OR and is-not OR, outside the NEITHER × NEITHER reversion. The join is a design choice among the governors p.16 allows; on the cells the field lives in, it is what the matrix already did. In a pre-registered non-inferiority test on fresh synthetic streams and real percepts, the field kept its criteria: conflicts came back (between 6 and 11 per 100 cycles), living crystals moved by about 2 %, within the noise, and the lineages of short lives deepened, close to the margin. The new matrix did not change a single life of the test.
- Since v13.13 a conflict is unreal too. With v13.12 a conflict was born but did not live: it lasted about three cycles and was never an operand, never deepened and never met another conflict. Its dominant state is `NEITHER`, the [00] (TMC p.22), so it is an unreal charge, and unreal charges «can only be routed against each other» (p.44): it now joins the unreal pool. Its encounters give deeper conflicts, `CONFLICT × CONFLICT` syntheses in `BOTH` and, past the Adsurdic depth, silence (p.41), which v13.12 never reached. In a pre-registered test on fresh synthetic streams and real percepts, with a check of the conflict's own life, the field kept its criteria: living crystals moved by 0.5 % to 2 %, within the noise, and lineage depth did not rise. Two paths written in the code still do not occur: a conflict gaining energy while its parents keep reverting, and a conflict crystallizing.
- Since v13.14 a conflict does not mature. A rule from the project's early versions, with no anchor in TMC, made a conflict gain energy each cycle while its parents kept reverting, like scar tissue. Since v13.12 it acted almost never: once in a measured genesis, and in none of 350 lives on fresh synthetic streams and real percepts. TMC bounds the conflict (the Stop Chasm and the Adsurdic depth, p.41) but names no maturing, so the rule was retired. In a pre-registered test the field sealed the same ledger with and without it in all 50 units. A conflict crystallizes only by the rule every unit is asked, and none has.
- Since v13.15 the self's loop is at the [00]. TMC explores the [SELF(unit)] «as a binary procedural loop: [I am that I am]: :[I am not that I am not]», at «[00] tier self exploration», and of the variants of «Self :: Not Self» the author's favourite is «Neither do you or existence exist, nor do you or existence not exist» (p.16). The product of the foundational pair [I::Am] :: [I::AmNot] is now born NEITHER, the [00]: while it stays there it cannot be an apparent (p.22), and it is routed with the unreal (p.44); the join still answers every other concordance. Until then the join answered it with BOTH. In a pre-registered test on fresh synthetic streams, the field kept its criteria: all 475 products of the self's loop were born in NEITHER and no crystal was, living crystals in long lives moved by about 1 %, within the noise, and lineage depth did not rise. It raised the flicker of the genesis in short lives, within the margin; v13.16 removes it. On real percepts, in eight lives of 10,000 cycles, every life held, and all 209 products of the self's loop were born in NEITHER.
- Since v13.16 a crystal lives its first breath. The admission over one breath (v13.9) admits a crystal only if its support holds now and one breath later, but it asks a BOTH edge only for the BOTH floor, since a BOTH edge does not age. The erosion of contradiction spared that support only in the cycle the crystal was born: one erosion after it could take a BOTH edge under the floor or suspend it into NEITHER, and the crystal concluded two cycles later. That was the flicker of the genesis, and v13.15 made it more frequent. Now the support is spared while the crystal is younger than a breath, so no erosion undoes the admission: «all [Apparents] must be [Existents]» (TMC p.22), in «Quantifiable Nonreversible Apparents» (p.14). In a pre-registered test on fresh synthetic streams, against v13.14, the field kept its criteria with more short lives passing (28 of 30, against 26), no flicker in any of the 42 lives, durable and living crystals within the noise in long lives, and no deeper lineages; on real percepts, eight lives of 10,000 cycles held, none of them with any flicker.
- Since v13.17 the breath goes at the field's pace, the approach to the Sombunal keeps it, and the scan suspends nothing. The inward half of the breath (contraction) advances at the pace of the cycle's closures against their running mean over a base breath, between half and one and a half times the base pace; the outward half keeps the base pace (the formula is under *Breathing*, above). «It goes Outward and Inward at the same time, although not at the exact same pace. The mismatch creates the pulse of life» (Sirisys's posts on X, 27-11-2018), and TMC p.44 expects the breathing's «State flips … to concord with resultants of tensile clustering “Constructive Interferences”». The breath, and the slow clock with it, now lasts about 25.5 cycles and varies by about 5 %; per breath the field forms the same durable crystals, per cycle about 7 % fewer. The approach to the Sombunal follows the breath: once per breath, on the cycle it begins, as when every breath lasted 24 cycles. So does a crystal's first breath: the erosion of contradiction spares a new crystal's support until the field's carrier has turned once since its birth. The tetralemma scan no longer suspends a light edge of a diverging group into NEITHER: that rule had no anchor and reached only some edges; an existing edge passes to NEITHER only by the erosion of contradiction, and a weak edge dissolves by pruning. Each change was tested with a pre-registration on fresh data, real percepts included, and the readings of a single life were confirmed again with this version.

-----

## Code and documentation reviews

After its release, v13.17 was reviewed four times, and none of the reviews touched the dynamics: each kept every control head, and the same lives sealed the same ledger.

- **The framework.** It is formatted, linted and strictly typed by the tools `pyproject.toml` sets, every function and class is documented, and the design constants that were written inline are named. The ledger now reopens after a power cut in the middle of the first proof written after a segment rotation, which used to stop it (`tests/test_storage.py` checks it).
- **The framework, a second time.** Every rule of the linter is on but a few, each with its reason, and a second strict type checker joins the first. The order of the pair draw no longer depends on how Python happens to iterate a set, two branches no life can reach are gone, and new checks cover the clock's era, a record older than its ledger, every backend's locality, the anchors that never crystallize and the foundational pair's single concordance per cycle.
- **The rest of the code.** The server, the measurement tools, the test suites and the two views meet the same standard. The review found an integrity check of `run_report.py` that the formatter's double quotes had left blind, a reset that ran a pending step on the new instance, a drawing function that differed between the two views while a check said they agreed, and tools that stopped with a traceback on a short life or on an argument they did not understand. Each now has its check (`tests/test_tools.py`), and every one of the report's integrity checks is shown to fail on a framework without its mechanism.
- **The documentation.** Every document was checked against the code, and every figure it gives for v13.17 was measured again on the control lives. The review found that the approach to the Sombunal, described as once per breath, had kept the count of the base breath, every 24 cycles, when the breath began to vary, so it fell at any phase of it.

**After the reviews: the approach and a crystal's first breath keep the breath.** What the review found was not a decision: the first release of v13.17 changed the breath and left the approach on the count of cycles. TMC times the field by its breath, the pulsation «from which the linear local times are resolved» (p.45), and until the breath began to vary the approach had always fallen once per breath, on the cycle a breath begins. So the approach returned to the breath, with the version number unchanged. With the breath held at the base pace, the new law and the old one seal the same ledger. With the field's own breath, a pre-registered test on fresh synthetic streams and real percepts found every effect within the noise: with about 6 % fewer approaches, lineage depth did not rise. The readings of a single life were confirmed again. A crystal's first breath had the same gap: the erosion of contradiction spared a new crystal's support for 24 cycles, the base breath, while the crystal's admission, the ageing of its support and the field's tolerance already kept the field's breath. It is now spared until the carrier has turned once since the crystal's birth, which at the base pace is the same. In the same kind of test no crystal concluded inside its first breath under either law; long lives and real percepts stayed within the noise, and in short lives the genesis formed about 3 % more crystals. The readings of a single life were confirmed once more. Each of these two changes of the dynamics gave the control new heads.

**Then the approach's edge: one [Ꮙ], in `NEITHER`.** Its state and weight had been design choices, `NEITHER` and 0.35. TMC p.25 says a Tensin «becomes existent (apparent) at the [cussive] instantiation event where [Tensin] converts to [Tensout]», and the approach is a Tensin that never converts, because the Sombunal cannot be bound by `[::]`. Of the four states, only `NEITHER` neither converts, nor exists, nor is the `FALSE` the field does not produce, and it ages until it dissolves, as the attempt fails. An exploration showed what the others would do: in `BOTH` the approach becomes an operand and a crystal, in `TRUE` it could crystallize, and `FALSE` seals the same ledger as `NEITHER`. So the state stays, now for a reason. The weight is now one [Ꮙ], half a unit of tension, the scale the field already uses for Half to Each: the half of «[Ꮠ] = [2Ꮙ]» whose pair never comes (p.26), the same for every approach, since charge exchange «does not have to be measured against a local absolute» (p.25). In a pre-registered test on fresh synthetic streams and real percepts, the limit the approach leaves held in every set, between 15 % and 41 % weaker; long lives and real percepts stayed within the noise, and more short lives met their criteria (28 of 30, against 23). The version number is unchanged, and the control has new heads.

**Then two conflicts: an ordinary conflict.** Since early versions, when the two operands of a `NEITHER × NEITHER` reversion were both conflicts, the new conflict was born in `BOTH`, a layer up: a «synthesis» with no anchor in TMC and no design label. It went against the matrix it lives in: a conflict's state is `NEITHER`, the join of two `NEITHER`s in TMC's key is `NEITHER` (p.102), and unreal charges «can only be routed against each other» (p.44). And it never lived: its weight left it under the `BOTH` floor, and none of more than a thousand measured outlived its own cycle. A pool of energetic conflicts fed only that synthesis, and seldom held two conflicts at once. Both are gone: two conflicts now give an ordinary conflict, one level deeper and in `NEITHER`, and conflicts meet in the unreal pool like every other unit in `NEITHER`. In a pre-registered test on fresh synthetic streams and real percepts, the field kept its criteria within the margins in every set, and lineage depth did not rise. The readings of a single life held over the real percepts of two confirmations, though the first alone fell one unit short. The version number is unchanged, and the control has new heads.

-----

## Open questions

- The framework header records them as WALLS: substrate (digital, not analog), self-sustenance, agency, and relations versus events.
- What the approach to the Sombunal leaves is measured, in a pre-registered test: a limit on the recursion depth of what the field produces, the «Null Recursion Apparent Limit» of TMC p.14, not more crystals. Its moment within the breath remains a design decision; its edge's state and weight rest on a reading of TMC pp.25–26 (above), and the weight sets how far the limit reaches.
- The Lagrangian points tag constructs and proofs but do not yet govern any decision.

-----

## License

PolyForm Noncommercial 1.0.0: see [LICENSE](LICENSE).
