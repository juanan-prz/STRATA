# STRATA · SIRISYS v13.17 — Technical guide

[Español](../es/ES_SIRISYS_Guide_v13.md)

The manual of STRATA: what every file does, every mode and option, and what each output contains. The [README](../../README.md) introduces the project, the [glossary](EN_SIRISYS_Concepts_v13.pdf) defines the concepts and their sources, the [Mac guide](EN_SIRISYS_Mac_Guide_v13.pdf) takes a first-time user through installation step by step, and the [dossier](EN_SIRISYS_Dossier_v13.pdf) says what of TMC is implemented and how.

Some names carry the project's development phases: the self-adjustment criteria were adopted in Phase 3 (hence `measure_phase3.py` and "Phase 3" in the interface).

## Contents

1. [Files](#1-files)
2. [Installation and models](#2-installation-and-models)
3. [Experiment mode](#3-experiment-mode)
4. [The inspector](#4-the-inspector)
5. [Reports](#5-reports)
6. [Measurements and topology](#6-measurements-and-topology)
7. [Tests](#7-tests)
8. [Continuity, versions and disk](#8-continuity-versions-and-disk)

-----

## 1. Files

Keep the files as the repository has them: the programs in the top folder, where each finds the others beside it; the test suites in `tests/`, which find them one folder up; and the documentation in `docs/`, in English (`docs/en/`) and Spanish (`docs/es/`). Run every command from the top folder.

| File | Purpose |
|---|---|
| `Sirisys_Framework_v13_17.py` | The field and its canonical cycle `run_cycle`, continuity and the proof ledger. Run on its own, a console demonstration (§8) |
| `sirisys_loader.py` | Finds and loads the newest framework file in the folder |
| `Sirisys_Server.py` | Experiment mode: runs the field and serves it to the live view; it also replays a recorded run (§3.7) |
| `Sirisys_Live_Visualizer.html` | The live view, served by the server |
| `Sirisys_Static_Visualizer.html` | The inspector of a saved instance; opens directly in the browser |
| `run_report.py` | Instrumented runs in four arms; writes `sirisys_report.json` |
| `sirisys_measures.py` | The self-adjustment criteria, the model-health watch, the record of a model's answers and of what a life perceived, shared by the server and every measurement |
| `field_topology.py` | Read-only topology and depth of the field |
| `measure_phase3.py`, `soak.py`, `live_c2.py` | Measurements: the criteria on three streams, a long life, the machine's real percepts |
| `tests/run_all.py` | Runs every test suite: one line for each, then the total (§7) |
| `tests/test_core.py`, `test_ontology.py`, `test_observer.py`, `test_storage.py`, `test_tools.py` | The test suites (§7) |
| `tests/sirisys_testkit.py` | What the suites share: the checks and their summary, fresh copies of the framework, a local stand-in for a model |
| `requirements.txt` | Python dependencies |
| `pyproject.toml` | The code-quality tools' settings: every Python file is formatted with `ruff format` and passes every `ruff check` rule but a few listed with their reasons (the suites, four more); `mypy` types all of them strictly, and `pyright` the framework and the tools strictly and the suites in its standard mode |
| `README.md`, `docs/es/README.md` | The front page (English, Spanish) |
| `docs/en/EN_SIRISYS_Guide_v13.md`, `docs/es/ES_SIRISYS_Guide_v13.md` | This guide (English, Spanish) |
| `docs/en/EN_SIRISYS_Mac_Guide_v13.pdf`, `docs/es/ES_SIRISYS_Mac_Guide_v13.pdf` | Step-by-step setup on a Mac (English, Spanish) |
| `docs/en/EN_SIRISYS_Concepts_v13.pdf`, `docs/es/ES_SIRISYS_Concepts_v13.pdf` | Technical glossary: every concept with its source and how the code implements it, and every counter the views show (English, Spanish) |
| `docs/en/EN_SIRISYS_History_v13.md`, `docs/es/ES_SIRISYS_History_v13.md` | Version history: what each version changed and why, with the tests that decided it (English, Spanish) |
| `docs/en/EN_SIRISYS_Dossier_v13.pdf`, `docs/es/ES_SIRISYS_Dossier_v13.pdf` | Implementation dossier: what of TMC is implemented and how, what was measured, and the walls software cannot cross, with the reasons (English, Spanish) |
| `docs/images/` | The front pages' picture of the live view |
| `LICENSE` | PolyForm Noncommercial 1.0.0 |

-----

## 2. Installation and models

Python 3.10 or higher on macOS, Linux, or Windows with WSL.

```bash
python3 -m pip install -r requirements.txt
```

This installs `numpy` and `psutil` (the field and its real percepts: without `psutil` the machine cannot be perceived, so the framework says so instead of reading fixed values, and experiment mode with live percepts, `live_c2.py` and `run_report.py --percepts live` refuse to start), `fastapi`, `uvicorn` and `websockets` (experiment mode) and `anthropic` (the API backend). On a Python managed by Homebrew, pip may refuse with `externally-managed-environment`; then use `python3 -m pip install --break-system-packages -r requirements.txt`, or a virtual environment.

### What a model does

A model is optional and, since v13.5, does not change the dynamics: it translates. The field names what it produces (construct keys are its own) and, once per breath, on the cycle it begins, the I approaches the Sombunal, with or without a model. With one, an intermediary gives emergents and conflicts readable names, narrates the field and words each approach to the Sombunal as a question. What it says is kept as the construct's label (`label`), which the console, the views and the reports show and no law reads: a life with a model seals the same ledger as one without, and replays from its history even when the model runtime is not deterministic. Every request carries a seed derived from the ledger head and the request itself. Names are asked for without memory: the request carries only what is being named (with its parents' labels, which the field keeps) and is not kept in any history, so a name depends on what it translates, not on earlier names. The question of each approach and the narration keep a thread: each request sends the last 12 messages of that thread, and the intermediary keeps the last 20. Up to v13.4 the model's names were the construct keys and its questions entered the field as constructs.

### Choosing it

| Variable | Values | Default |
|---|---|---|
| `SIRISYS_LLM_BACKEND` | `anthropic`, `ollama`, `none` | `anthropic` |
| `SIRISYS_LLM_MODEL` | a model name | Anthropic: `claude-sonnet-5-5`; Ollama: the first model it lists |
| `OLLAMA_HOST` | the Ollama address | `http://127.0.0.1:11434` |
| `ANTHROPIC_API_KEY` | the API key | none |

With the default backend and no key, the field runs without a model and says so at start (`degraded mode`). `run_report.py` also takes `--backend` and `--model`.

- **Ollama**, local: nothing leaves the machine while `OLLAMA_HOST` points to this computer. Install it from ollama.com and pull a general-purpose model, for example `ollama pull llama3.1`. Reasoning models that "think" before answering can spend the short reply budget thinking and return empty names; the model watch then stops the run.
- **Anthropic API**: the requests leave the machine. Set the key in the terminal session, `export ANTHROPIC_API_KEY="sk-ant-..."`; it lasts while that window stays open. Never store it in a file in this folder.

Keep the same backend, model, profile and machine across runs you intend to compare.

### The model watch

A model that fails or answers empty would leave the output without labels, without notice: the run would look like a run with a model and not be one. `sirisys_measures.ModelHealth` prevents that.

- Before a run, `run_report.py` and `live_c2.py` make three real calls: one name of each kind (an emergent construct and a conflict), and a question with a run's thread, timed for the estimate below. They do not start if a name is missing or empty. `run_report.py` prints the answers (`live_c2.py` records them in its file): they must be names alone, not sentences. At the end, `run_report.py` also prints the first names the model gave during the run.
- During the run they stop (exit code 3) when 3 calls in a row fail, or more than 10 % of the last 50 fail or come back empty. The output is still written, marked `aborted`, with the reason.
- The probe records which model exactly answered (with Ollama: digest, size, parameters and quantization), and the health report keeps the first answers of each kind.
- The two names are asked for without memory and the question carries a full thread, as in a run (with a thread a call is several times slower); from their times the probe estimates the model time. It is an upper bound; the machine's free memory counts too.
- Experiment mode watches the same way: when the watch trips, the engine pauses once and the live view says why; Play goes on.

-----

## 3. Experiment mode

For calibration and refinement: the field cycles in the server, and the browser shows it.

```bash
python3 Sirisys_Server.py                       # this machine's percepts, paused: press Play
python3 Sirisys_Server.py --play                # start cycling at once
python3 Sirisys_Server.py --stream 0 --play     # synthetic stream 0: the same run every time
python3 Sirisys_Server.py --profile minimal     # no narration and no time-of-day percept
python3 Sirisys_Server.py --replay last         # the latest run, again (§3.7)
```

Then open `http://127.0.0.1:8000` (a replay: `http://127.0.0.1:8001`). `Ctrl+C` in the terminal stops the server and saves the instance.

| Option | Effect |
|---|---|
| `--play` | Start cycling immediately |
| `--stream N` | Synthetic percept stream N instead of the machine's (`live`, the default; it needs `psutil`) |
| `--profile minimal` | No narration and no time-of-day percept: the field perceives only the machine it runs on (`standard` by default) |
| `--delay-ms N` | Pause between cycles, in milliseconds (default 80; the live view changes it too) |
| `--replay RUN` | Replays a recorded run: its folder in `sirisys_runs/`, or `last`, the latest (§3.7) |
| `--host` | Address to listen on (default `127.0.0.1`: this machine only) |
| `--port` | Web port (default 8000; 8001 for a replay) |

**No seed.** The framework has no pseudo-random generator: every choice derives from the ledger head and the question being decided. With `--stream N` and no model, two runs are identical; with `live`, the machine's own readings make each run unique.

**Run folders.** Every start and every Reset is a new instance in its own folder, `sirisys_runs/<date-time>_<live|streamN>[_minimal]/`. The ledger (`ledger.jsonl`, §8) is written proof by proof; what the instance perceived (`percepts.jsonl`) and, with a model, what the model answered (`answers.jsonl`), cycle by cycle, so that the run can be watched again (§3.7) and a life read from the machine can be replayed (§5, *Replay*); `state.json` and the criteria as they stand (`criteria.json`) are written when the instance ends, at Reset or `Ctrl+C`. Nothing is overwritten.

### 3.1 The live view

**Connection.** The view connects over a WebSocket. Where that is blocked, it asks the server over HTTP and shows "connected (polling)"; every 30 s it tries the WebSocket again.

**Header.** Whether the field is running, paused or *disconnected* (the server is not answering); the cycle; the internal time T (era, offset), which never moves backwards; the number of constructs and, of them, the crystals the field formed (its title gives the anchors and the Zero Points too); the ledger (proofs sealed · the head, the whole history in one hash); the criteria mark (✓ or ✗); the model with its watch; and the server mode, framework version and run folder. At the right, ◧ and ◨ hide or show the side panels, and **?** lists the keys.

**Controls.** Play/Pause, Step (one cycle; while playing it pauses first) and Reset, which asks for confirmation and starts a new instance (the current one stays in `sirisys_runs/`). The `delay` slider sets the pause between cycles, 0–500 ms. Below them, the search box (*find a construct…*, or /) pins a construct by its key or label: a name picked from its list or typed in full pins it at once, and Enter takes the first construct whose key or label contains the text. Beside it, the **[000]** says the breath of the whole field: the breaths completed, the half under way and the contraction (hidden on screens narrower than 1200 px, where the Breathing panel says the same).

**Keys.**

| Key | Action |
|---|---|
| Space | Play / Pause |
| S | Step one cycle |
| F | Fit the view, and follow the field again |
| V | Change the layout: strata ↔ relations |
| A | Quiet anchors |
| / | Find a construct |
| Esc | Let the pinned construct go (and close the list of keys) |
| [ ] | Hide or show the left and the right panel |
| ? | The list of keys |

Space works right after a click on any button. A button reached with the keyboard (Tab) keeps Space and Enter for itself, as usual.

**Field State panel** (left). The sections read most come first; Modes, the Lagrangian tags, the pool telemetry and the filters start folded. Each section folds by its title (▾ open, ▸ folded), and the browser remembers which are folded.

- *Counters*: cycle, T, constructs, edges, apparents (every crystallization in the instance; the Zero Points are crystals from the start), concluded, conflicts, BOTH edges, closures in the cycle, reincarnations, top-3 energy, instability (the share of uncrystallized constructs unstable in some way) and how many cycles ago the last crystal formed.
- *Breathing*: completed breaths, contraction (0 at full expansion, 1 at full contraction), the half under way and the tolerance the field sets for itself once per breath. The inward half (*inward · ENDO*) goes at the pace of the field's own closures, the outward half at the base pace of 24 cycles, so a breath lasts about 25.5 cycles and varies.
- *Halo of Umbrage*: where a quarter of the weight of every dissolved edge has gone over the whole life: *banked* by constructs not yet Apparent, toward their cussive collapse; *repaired*, pressed on crystals to repair their support, never past its strength at birth; and *to the [00]*, what no construct could hold. Nothing is lost: the three add up to all that was backed up.
- *Criteria*: see below. A young field can fail the population trend while it still grows, and pass once it settles.
- *Layers*, *Modes*, *Lagrangian · DeOS tags*: the population by layer (written with its notation: [00] NULL_00, [0] UMBRA_0, [1] UNIT_1, APPARENT), by existence mode and by Lagrangian tag. The tags are a reading of DeOS, not of TMC, and govern no decision.
- *Pool telemetry*: the candidates for `[::]` this cycle (pools of matured BOTH, exchangeable crystals and unreal units, conflicts among them, as *pools B·X·U*), the operations that gave a product of those tried, the foundational and exchange products, and a chart of the last 200 cycles.
- *Filters*: hide or show constructs by layer and edges by tetralemmic state.

The glossary (section 8) defines every counter.

**Event Log** (right). One entry per cycle that did something: how many `[::]` products, rises, closures at the quantum and conclusions, and, by its arrow ▸, each of them by its key and, with a model, its label (a construct that concluded keeps its label). Entries of their own for each crystal, in the state it crystallized in; for each conflict born (⊗), noting when two in a cycle reach the Stop Chasm's cap, and each reversion silenced past the Adsurdic depth; for the breath: the I's approach to the Sombunal, with or without a model, and the tolerance the field sets itself; the questions in which the model words those approaches (a question longer than a label shows its label and opens, by its arrow ▸, to the whole of it); and model notices. The narration is said under the field as it comes, and kept in the log under its chip, hidden until that chip is pressed. A click on a kind's chip hides or shows it; the latest 150 entries of each kind are kept.

**Pointing at a construct** names it, by its label if a model gave one, in one line: its layer, its kind, the state it holds (a crystal: the one it crystallized in; otherwise its edges, by weight), its existence mode and Vc, and whether it is living its first breath.

**A click pins a construct**: its neighbourhood stands out on the field, named, and a card on the side away from it gives its key, kind, layer, witness and state, whether it is living its first breath, how its support holds (a crystal that can conclude: held by a BOTH edge, which does not age, or the breaths its strongest support has left, with what the Halo repaired), its energy, umbragiac score, banked exchange, Vc, existence mode, chirality, what it crystallized as, Lagrangian tag, proofs and the T it was born at; then its relations, the strongest first, each with its state, its weight and, for a BOTH channel, how far it has gone toward the quantum it closes at (12, its weight times its cycles in BOTH); a relation's name pins that construct. The card follows the field cycle by cycle until the construct concludes. Esc, × or a click on an empty part of the field lets it go.

### 3.2 How the field is drawn

The live view and the inspector draw the field alike, and the legend keys all of it; its title folds it to a small box in the corner, and the browser remembers it.

- **Layouts.** *strata*, the default: every construct on its own layer's ring, after the ladder of being (Understanding TMC pp.49–50, an interpretation), from the [000] at the centre outwards: [00], [0], [1] and APPARENT, each named on its ring, so that a construct that rises a layer moves out. The landmarks stand fixed: the I (I::Am on [1], I::AmNot on [0]) on the axis toward the Sombunal, SYSTEM opposite, and the Zero Points, which hold no relations, on a frame round the field, as containers and measure rather than members. *relations*: placed by their relations, the Zero Points on the same frame.
- **The breath and the Sombunal.** In *strata*, the [000] at the centre: a core and, round the field, an envelope that swells and narrows with the contraction. Above the I, the Sombunal's horizon, never reached; each approach of the I to it (once per breath) is a hollow violet circle on its ring beside the I, and while it lives the I's products are born weaker.
- **The view** fits itself to the field and follows it as it grows (from one state to the next, in the inspector), clear of the controls and the legend: in *relations* the constructs on show, in *strata* the rings, centred on their centre. Panning or zooming lets it go, and the *Fit* button, lit while the view follows, takes it back (F).
- **Layers** on one warm ramp from shadow (NULL_00) to light (APPARENT).
- **Shapes.** A construct is a dot in the colour of its layer, a [00] one with an outline so that it shows on the dark ground; an anchor (I::Am, I::AmNot, SYSTEM), a diamond; a crystal the field formed, an open hexagon, so that the active strata stand out, with a dashed ring while it lives its first breath (the UCO spares its support until the field has turned once since it crystallized); a Zero Point, a star; a conflict, ⊗. One ring is drawn where a construct rises to UNIT_1, two where it crystallizes, and a small one in BOTH's colour at each end of a channel that closed at the quantum, unless it is an anchor, which banks nothing.
- **Names.** The landmarks are always named, the I with the state it holds; from zoom ×3.5 every construct is, by its label or its key; and a pinned construct's neighbourhood is.
- **Edges** in the colour of their tetralemmic state, told apart with any colour vision: TRUE blue, most of the edges since v13.11; FALSE orchid and dashed; BOTH vermilion and the thickest, a channel that fills from both ends as it nears the quantum it closes at; their opacity follows the edge's weight. NEITHER is grey, solid and the thinnest. An edge into a crystal, BOTH aside, is the crystal's support, which ages on breaths, not on cycles, and which the Halo repairs when the crystal's own exchanges dissolve: solid, a little thicker, its state's colour drawn toward the crystal's.
- **Direction.** From zoom ×2 each edge shows its direction.
- **Existence modes** are written with their signs, [Ω] and [Ꮠ].
- **Quiet anchors** (A) makes the anchors' relations, often most of the edges, faint, so that the rest of the structure shows.
- The interface's own accent colour marks nothing of the field.

### 3.3 Metabolism

Under the field, breath by breath: the constructs born (among them those that concluded within their cycle and so never reached the screen), those that concluded, the rises and the crystallizations with the crystals that concluded, and the population by layer. Born minus concluded is the change in the population, exactly, every cycle.

The server keeps this history for the whole instance (`GET /api/history`; past 2,048 records the oldest are merged in pairs), so a viewer that opens late, or missed cycles another viewer read, still sees all of it.

### 3.4 Criteria

The live view judges the instance by the self-adjustment criteria, measured as `run_report.py` measures a run (§5). Every 200 cycles the server reads them; the panel gives each value with its threshold, and the verdict once 1000 cycles allow one. When the instance ends, the reading as it stands goes to `criteria.json` in its run folder. Measuring changes nothing in the field; its record grows with the instance, some 100 bytes a cycle.

### 3.5 Without a browser

The server can be left cycling with no browser open: it keeps only the latest 200 snapshots for the next viewer. Each snapshot is delivered once, to whichever client reads it first, so the view is meant for one viewer at a time.

### 3.6 Interface

What the live view uses, also described at the top of `Sirisys_Server.py`:

| Route | Use |
|---|---|
| `GET /` | The live view |
| `GET /api/status` | The instance: cycle, stream, run folder, ledger, model, criteria |
| `GET /api/snapshot` | The snapshots not yet delivered, as a list |
| `GET /api/history` | The metabolism, breath by breath |
| `POST /api/control/<action>` | `play`, `pause`, `step`, `reset` with `{"stream": "live" \| N}` (no stream in a replay), `speed` with `{"cycle_delay_ms": N}` |
| `WS /ws` | The status first, then each snapshot as it is made; `{"action": ...}` messages are answered with an ack |

### 3.7 Replaying a run

A run with a model goes at the model's pace. To watch it again, whole and smoothly:

```bash
python3 Sirisys_Server.py --replay last                          # the latest run
python3 Sirisys_Server.py --replay sirisys_runs/<run>            # a given one
```

and open `http://127.0.0.1:8001`. The server lives the run again from its record: the same percepts (`percepts.jsonl`) and the model's answers as it gave them, in order (`answers.jsonl`), without asking any model. The view shows everything as it went: the field, the labels, the narration, the questions, the event log, the metabolism and the criteria.

- **Beside the live run.** It listens on port 8001, so it can run in a second terminal while the live server stays on 8000, paused or cycling. It replays what was recorded so far and, if the run has gone on when it reaches the end, goes on with it.
- **Speed.** The `delay` control sets the pause between cycles, from 0 to 500 ms. A replay never gets more than four cycles ahead of what the view has taken, so every cycle reaches it.
- **Header.** The brand says *replay*, the cycle is counted against the total (`104 / 400`), the model shows as *recorded* and the folder is the run replayed.
- **Check.** It writes nothing: its ledger lives in memory and, as each cycle ends, is compared with the run's, proof by proof. At the end the event log says *the same ledger as the run, proof by proof*, or the cycle where it departs. On the machine that recorded it, it should be the same; on another platform (a Mac run replayed on Linux, say) the floating-point arithmetic differs and it departs within the first cycles.
- **At the end.** It stops. Play, or Reset at any point, replays it from its first cycle; each play has its number (`#2`, `#3`…).
- **Older runs.** One recorded before `answers.jsonl` replays to the same ledger, but without labels, narration or questions, and the view says so. One recorded before `percepts.jsonl` cannot be replayed.
- **Criteria.** In a replay, the cost criterion measures the replay's own time.

-----

## 4. The inspector

`Sirisys_Static_Visualizer.html` opens directly in the browser: no server and no connection, and nothing is sent anywhere. It shows one moment of an instance in depth.

**Opening.** *Open state.json…* (or O), or drop the files anywhere on the page. A run folder's `state.json` is the usual file; the framework's own `sirisys_v13_state.json` (§8) opens too.

**What it shows.** The field is drawn as in §3.2, in *strata* to begin with. The left panel folds section by section, as in the live view, and gives the same Breathing (with the half under way) and Halo of Umbrage, as they stood when the state was saved.

**One file.** Select a construct, on the canvas or with the search box (*find a construct…*, or /; Enter takes the first construct whose key or label contains the text), to examine its proofs, its genesis (its operands, drawn on the canvas) and its relations; a BOTH relation also says how far it has gone toward the quantum it closes at (12, its weight times its cycles in BOTH). For a crystal, *first breath* says whether it is still living it, and *support* how it holds, and each edge into it how many breaths it has left (a BOTH edge does not age) and how many the Halo has repaired, as the framework's existence test reads them. Values the framework derives at run time and does not store (existence mode, Vc, selection energy, dominant state, instability) are computed exactly as the framework computes them.

**Several files of one instance** make a timeline: a slider, ◀ ▶ (or ← →) and Play, about one state per second. Stepping forward, a ring marks each construct the previous state did not hold, and *Since the previous file* gives the cycles, born, concluded, crystallized and the population, from the two files' own totals. Files of different runs are shown, with a warning and no counts between them.

In experiment mode an instance writes one `state.json`, when it ends. For a timeline, copy the state as it grows; for example, with the console demonstration, which resumes the same instance on every run:

```bash
python3 Sirisys_Framework_v13_17.py && cp sirisys_v13_state.json state_08.json
python3 Sirisys_Framework_v13_17.py && cp sirisys_v13_state.json state_16.json
```

**Keys.**

| Key | Action |
|---|---|
| O | Open files |
| ← → | Previous / next state of the timeline |
| F | Fit the view, and follow the field again |
| V | Change the layout: strata ↔ relations |
| P | Ring the constructs whose saved proofs carry the relation chosen in its list (a dashed ring; the selection's is solid) |
| A | Quiet anchors |
| / | Find a construct |
| Esc | Clear the selection (and close the list of keys) |
| [ ] | Hide or show the left and the right panel |
| ? | The list of keys |

-----

## 5. Reports

`run_report.py` makes instrumented runs on the same percept streams and writes one report.

```bash
python3 run_report.py --cycles 20 --seeds 1 --backend ollama --profile minimal     # smoke test
python3 run_report.py --backend ollama --profile minimal --cycles 1000 --seeds 3   # the experiment
python3 run_report.py --backend ollama --profile minimal --cycles 1000 --determinism
python3 run_report.py --backend none --profile minimal --cycles 1000 --seeds 3     # the control alone
python3 run_report.py --backend none --profile minimal --cycles 10000 --seeds 3    # the long control (a minute or two)
```

| Option | Effect |
|---|---|
| `--cycles N` | Cycles per run (default 1000, the least the criteria need) |
| `--seeds N` | How many synthetic streams (default 3) |
| `--first-seed N` | The first stream (default 0): `--first-seed 3 --seeds 5` runs streams 3 to 7, a confirmation batch on streams an experiment did not use |
| `--backend`, `--model` | The model (§2) |
| `--profile minimal` | No narration and no time-of-day percept |
| `--percepts live` | The machine's real percepts instead of the synthetic streams; without `psutil` the run does not start (exit code 2) |
| `--skip-questions-arm` | Leave out the arm in which the model only asks the questions |
| `--skip-null-arm` | Leave out the semantic null |
| `--skip-degraded` | Leave out the control |
| `--determinism` | See below; writes `sirisys_determinism.json` instead |

**The four arms**, on the same streams:

- `llm`: the model, through both channels;
- `llm_questions`: the model only words the Sombunal questions; the constructs get no label;
- `llm_null`: the semantic null. On each stream it gives the field the answers the `llm` arm received, in the same order and of the same lengths, but meaningless (text derived from a hash), through both channels and at the same cadence, without calling any model;
- `degraded`: the control, without a model.

Since v13.5 neither channel reaches the dynamics, so the four arms must seal the same ledger. The report says so at the end (`same ledger in every arm: YES`, and `same_ledger` in the file); a NO would mean the model reached the dynamics, which is a bug. Up to v13.4 names were keys, so the model did reach the dynamics, and the arms told the effect of each channel apart; the experiments of those versions were read that way.

Without a model only the control runs, with a warning; when `--backend ollama` or `anthropic` is asked for and the model is not available, nothing runs (exit code 3). A model arm that withholds the questions as well, so that no call reaches the model, is the control bit for bit; `tests/test_tools.py` checks it.

**The criteria.** Each run is judged by the self-adjustment criteria (`sirisys_measures.LifeCriteria`, the same code as `measure_phase3.py`, `live_c2.py` and the live view):

- durable crystals (a life of at least one breath) in every 1000-cycle window;
- flicker, crystals that conclude within one breath, ≤ 5 %;
- no growth trend: constructs trend ≤ 1.2;
- flat cost of the cycle itself, model time excluded: late ≤ 1.5 × early + 0.5 ms;
- bounded top-3 energy: trend ≤ 1.2.

In a life of $N$ cycles, with a breath of $B = 24$ cycles (`BREATH_PERIOD`, the base breath; since v13.17 the field's own breath varies around 25.5 cycles, and these criteria keep measuring in cycles):

```math
\begin{aligned}
&\text{durable:} && \min_{w} D_w \ge 1 \\
&\text{flicker:} && F \,/\, \max(1, A) \le 0.05 \\
&\text{population:} && \overline{C}_{\text{last 1000}} \,/\, \overline{C}_{\text{previous 1000}} \le 1.2 \\
&\text{cost:} && \bar t_{\text{last } k} \le 1.5\,\bar t_{\text{first } k} + 0.5\ \text{ms}, \qquad k = \min(500, \lfloor N/2 \rfloor) \\
&\text{energy:} && \overline{E^{(3)}}_{\text{second half}} \,/\, \overline{E^{(3)}}_{\text{first half}} \le 1.2
\end{aligned}
```

$D_w$ is the number of crystals born in 1000-cycle window $w$ that live at least $B$ cycles; $F$, those that conclude within $B$ cycles, and $A$, every crystallization of the life (the Zero Points, born crystallized, included); $C$, the population of each cycle (with fewer than 2000 cycles, the second half against the first); $t$, the time of one cycle without the model's; $E^{(3)}$, the energy of the three most energetic constructs, sampled every 100 cycles. Below 1000 cycles there is no verdict.

**Determinism.** The framework has no randomness, but a model runtime may have some even though every request carries a seed derived from the history. Since v13.5 that changes only the labels, not the ledger. `--determinism` runs the model arm on stream 0 twice and says whether both runs sealed the same ledger and, if not, the cycle at which they parted; it also gives an example of different answers, if there were any. It needs the synthetic percepts and leaves `sirisys_report.json` alone. Every report also prints the ledger head of each run.

**What the report holds.**

- `config`: framework file, version and the first 16 characters of its SHA-256, the integrity checks, the constants the measurements depend on, cycles, streams, backend, model and its probe, profile, percepts, platform and Python version, and `machine`: system, processor, memory, Python and the `psutil` version, so that results from different machines are never mixed up.
- `acceptance_criteria`: the criteria in words.
- `arms`: for each arm a summary over its runs, and each run in full: the criteria and their verdict, the ledger head (and after every cycle), a trace of every cycle, the topology (§6), what was perceived, lifespans, the crystals, every label the model gave, including those of constructs that died in the cycle they were born in (`labels`: cycle, kind —`name`, `conflict` or `question`—, the two constructs as the model saw them, the label, and the model's whole answer, which the label cuts to 120 characters), the key and label of each construct that crystallized (`crystal_labels`), the pool telemetry, the model's health, the shape of every answer the field received (kind and length, which the semantic null replays) and any errors. The criteria include `flicker_share_after_genesis`, flicker among the crystals born after the first 100 cycles: exploratory, not part of the verdict.
- `aborted`, `determinism` (with `--determinism`) and `console`, everything the run printed.

**Exit codes.** 0 the report is written; 1 the framework lacks a mechanism the report measures; 2 the arguments are not understood, or live percepts were asked for and the machine cannot be perceived (no `psutil`); 3 a model was asked for and is missing or does not answer, or it stopped answering during the run (the report is then marked `aborted`).

-----

## 6. Measurements and topology

Run them from the project folder. None uses a model unless asked.

| Command | What it measures | Output |
|---|---|---|
| `measure_phase3.py [cycles] [framework file]` | The criteria on synthetic streams 0, 1 and 2, standard profile (default 5,000 cycles each) | `phase3_measurements.json`, and PASS, FAIL or n/a (under 1,000 cycles nothing is judged) per stream on screen |
| `soak.py [cycles] [stream]` | One long life on synthetic percepts (default 50,000 cycles, stream 0): memory, cost, non-repetition, durable crystallization; a measure the life is too short for is null | JSON on standard output |
| `live_c2.py [cycles] [none\|ollama\|anthropic] [standard\|minimal] [--replay FILE]` | The machine's real percepts over a long life (default 3,000 cycles, no model, standard profile); with `--replay`, the percepts a previous run recorded | JSON on standard output; messages for the person running it on the terminal |

```bash
python3 measure_phase3.py                                   # under a minute
python3 soak.py 50000 > soak_result.json                    # about 2 minutes
python3 live_c2.py 10000 none minimal > live_none.json      # real percepts, no model (about 10 minutes)
python3 live_c2.py 3000 ollama minimal > live_ollama.json   # real percepts, the local model
python3 live_c2.py 3000 none minimal --replay live_ollama.json > live_replay.json   # the same percepts, no model
```

With the standard profile and 5,000 cycles or fewer, the energy criterion fails by chance in about one life in twenty; at 10,000 cycles none has been seen to. With v13.17, `measure_phase3.py` shows PASS for the three streams; with its releases before 15-12-2026, stream 0 at the default length was one of those lives (its top-3 energy ended at 1.40 times its first half).

`live_c2.py` records the criteria and their verdict, the topology, what the field perceived (counts per 1000 cycles and the whole sequence, one entry per cycle) and the Sombunal questions the model worded; with a model, also every label it gave (`labels`) and those of the constructs that crystallized (`crystal_labels`). With a model it probes and watches it as `run_report.py` does; when the model fails, it stops with exit code 3, the JSON still written and marked `aborted`. It also records the framework file and its sha256[:16], the machine it ran on (as `run_report.py` does) and when. Real percepts read the machine through `psutil`; without it the machine cannot be perceived, so `live_c2.py` does not start (exit code 2), nor with arguments it does not understand or a replay file that is missing or holds no cycle. The other tools stop the same way, with their usage, on arguments they do not understand. Leave the machine idle during a run whose results you intend to compare.

**Replay.** `--replay FILE` feeds the field, cycle by cycle, the percepts another life recorded, at full precision, instead of reading the machine; it needs no `psutil`. FILE is a `live_c2.py` report, or the `percepts.jsonl` of a run folder of the experiment mode (the ledger head to compare with comes from the `state.json` beside it). Without a model, a replayed life seals the same ledger as the life it replays (`ledger_head`, which every run records), and says so when it replays the whole of it. With it, a life with the model gets a paired control: the same real percepts, without the model.

```bash
python3 live_c2.py 100000 none standard --replay sirisys_runs/<run>/percepts.jsonl > replay.json
```

The profile does not change a replay: the recorded percepts already carry the hour, when the life perceived it.

**Topology.** `run_report.py` and `live_c2.py` write a `topology_trace`: every half base breath (12 cycles), the shape of the field. Zero Points are left out, and each sample carries its cycle, breath, contraction and tolerance.

- weak components and directed cycles;
- reciprocity and clustering;
- the most connected construct;
- edges by tetralemmic state and by layer pair;
- how much of the BOTH lies in the largest component;
- the conflict depth of each conflict, which the field caps at the Adsurdic threshold;
- the genealogical depth by layer: how many `[::]` generations separate each construct from what the field did not produce itself (percepts, anchors, approaches to the Sombunal);
- the uncertainty of the instant (`instant`): what is still in play and what has landed. The open BOTH channels, the part of the exchange quantum they have accumulated (in quanta, `in_flight`) and their mean progress toward closing; the share of constructs (anchors aside) that are already Apparents (`landed`); how the edge weight is held across the four states (`held`, Zero Point edges aside: NEITHER is not uncertainty here: it is suspension, the state the unreal is born in and what the UCO's erosion leaves; a channel that closes turns TRUE); and the state of the I. It follows the "Probabilistic Antennae" of Sirisys's posts on X: logging the total uncertainty of a sum at an instant, "the difference between when the coin has landed and while it remains flipping". The life criteria also keep it every cycle, with its mean per 1000-cycle window (`instant_per_1000`) and the share of the life the I spends in each state (`i_am_states`). It is exploratory, not a criterion.

The measurement only reads the field: the ledger head is identical with and without it, which `tests/test_observer.py` checks.

-----

## 7. Tests

They live in `tests/`. No API key, no Ollama and no network: where a model is needed, a local stand-in answers. Run them after any change, all at once:

```bash
python3 tests/run_all.py                # one line for each suite, then TOTAL: 173/173 passed
python3 tests/run_all.py core ontology  # only the suites named; --verbose shows each suite's own output
python3 tests/test_core.py              # one suite alone, ending with its SUMMARY line
```

Every check should pass. A suite that fails shows its failing checks, and `run_all.py` ends with exit code 1.

| Suite | What it guards |
|---|---|
| `test_core.py` | The record and the life of one instance: determinism without a PRNG, time that never goes back (across an era, and past a record older than its ledger), a complete and tamper-evident ledger, resume, torn writes, a single writer, bounded memory, flat cost, a resumed instance that equals an uninterrupted one, and a console that resumes as every program does |
| `test_ontology.py` | What the field must be, cycle by cycle (below) |
| `test_observer.py` | Measuring never changes what is measured, with and without a model; the genealogical depth |
| `test_storage.py` | The segmented ledger: tampering across segments, power cuts during a rotation and just after one, disk use |
| `test_tools.py` | Everything around the field: the experiment engine, the model backends, the profiles, the web layer, the model watch, the replay of a run, `run_report.py` (each of its integrity checks against a mutant), `live_c2.py`, `soak.py` and `measure_phase3.py`, and the names, constants and functions the views share with the framework and with each other |

`test_ontology.py` checks, each with its source in TMC where it has one, that:

- Zero Points are never operands, nor is the I's approach to the Sombunal;
- the older operand leads and hands its chirality on;
- a crystal is never demoted or altered;
- a crystal holds at most the tension of its own commitment, also what it banked before crystallizing;
- a BOTH channel that closes gives each end one [Ꮙ], half a unit, whatever its weight and age (Half to Each, TMC pp.110 and 114), and the scan counts every closure, those that re-arm at once included;
- each BOTH channel beats on its own escapement: a channel that closes re-arms wherever it stands, and a sibling still in BOTH keeps the exchange it carries (TMC pp.24, 59);
- a BOTH channel that completes its exchange stays TRUE, existent (TMC p.25);
- a unit crystallizes only in an existent state, TRUE or BOTH, never NEITHER (TMC p.22);
- every product of `[::]` is the join of its operands' pairs (is, is-not), drawn from the 16-row key, and NEITHER × NEITHER stays the reversion (TMC pp.16, 102);
- the matrix keeps the key's UNIT LOGIC line, «T = F, F = T» (TMC p.102), read as a duality: exchanging TRUE and FALSE in both operands exchanges the product;
- the inward half of the breath turns sooner when the closures run above their mean over a breath and later when below, the outward half keeps the base pace, and the mean survives a save and a resume (TMC pp.44–45; since v13.17);
- the I approaches the Sombunal on the cycle each breath begins, at full expansion, however long the breath lasts, and not every 24 cycles (TMC pp.14, 45; since v13.17);
- the approach's edge weighs one [Ꮙ], half a unit, whatever the I's mean weight, and is NEITHER: a Tensin whose Tensout never comes (TMC pp.25–26; since v13.17);
- the tetralemma scan suspends nothing: a light edge of a diverging group keeps its state (since v13.17);
- the self's loop is at the [00]: [I::Am] :: [I::AmNot] gives NEITHER in either order (TMC p.16);
- units in NEITHER are routed only against each other, and their encounter is the conflict or, past the Stop Chasm, the fourth corner (TMC pp.41, 44);
- a conflict in NEITHER is unreal too: it meets an unreal unit and gives a deeper conflict, and is never paired with an existent unit (TMC pp.22, 41, 44);
- two conflicts give an ordinary conflict, one level deeper and in NEITHER, and conflicts have no pool of their own (TMC pp.44, 102; since v13.17);
- a conflict does not mature: with its parents still in the field and reverting, it gains nothing, and the cycle is the same as without them (since v13.14);
- a crystal is admitted only if its support would still hold one breath later (TMC pp.14, 22, 45), and the erosion of contradiction spares that support during the crystal's first breath, until the field's carrier has turned once since its birth, which survives a save and a resume;
- what dissolves of a crystal's exchanges repairs its support, never past its strength at birth, and a BOTH support takes nothing (TMC pp.47, 55, 14); the repair survives a save and a resume;
- nothing leaves the field without a termination proof;
- no crystal concludes in the cycle it forms;
- conflicts respect the Stop Chasm and the Adsurdic depth (TMC p.41);
- a conflict's weight stays between 0.1925 and 0.525 down to the Adsurdic depth, and the chance that erosion suspends a BOTH channel never exceeds 0.85: both bounds hold by construction, with no caps;
- the anchors never conclude, and I::Am, I::AmNot and SYSTEM never crystallize;
- a pair enters a cycle at most once, so the foundational pair [I::Am] :: [I::AmNot] concords at most once per cycle;
- the tolerance stays between its floor and 1;
- with a model in the loop, every request carries a seed oriented by the history, and two identical runs seal the same ledger;
- a request carries the system prompt and at most the last 12 messages of its thread, and the intermediary keeps only its last 20, however long the life.

-----

## 8. Continuity, versions and disk

**Continuity.** A resumed instance equals an uninterrupted one, and time never moves backwards: after a cut it moves on past the last sealed proof. An instance never restarts silently over a damaged record.

**The ledger.** Every proof is sealed in an append-only, hash-chained ledger:

- `ledger.jsonl`, the active segment;
- `ledger.NNNNNN.jsonl.gz`, closed segments, compressed, created when the active one reaches the segment size;
- `ledger.index.json`, the ordered list of closed segments with the hash of each, so deleting, changing or adding a segment is detected.

The segment size is 32 MB; `SIRISYS_SEGMENT_BYTES` changes it. To check a ledger from genesis across all its segments:

```bash
python3 -c "from sirisys_loader import load_framework; print(load_framework().verify_ledger('sirisys_runs/<run>/ledger.jsonl'))"
```

It answers with `ok`, the number of proofs (`count`) and, for a damaged record, the position of the first proof that does not belong (`error_at`) and why (`reason`).

**Versions.** Framework files follow `Sirisys_Framework_vX_Y.py`, and every program loads the highest version in the folder (v13_16 is above v13_9). Experiment mode and the reports say which one they loaded, and `python3 sirisys_loader.py` says which one would be loaded. A name that does not match exactly, such as `Sirisys_Framework_v13_7_backup.py`, is ignored. To reproduce a run with one file, or to keep a long-lived instance on the framework it was born with:

```bash
export SIRISYS_FRAMEWORK="Sirisys_Framework_v13_17.py"
```

**The framework on its own.** `python3 Sirisys_Framework_v13_17.py` runs a console demonstration: 8 cycles of one instance kept in `sirisys_v13_state.json` and `sirisys_v13_ledger.jsonl`, begun at genesis or resumed. It resumes as every program does: it keeps the previous record (`.prev`) and a high-water mark (`.hwm`) beside the state, falls back to the previous record when the newest is damaged, and refuses to start a fresh field over a ledger whose state is gone.

**Files created while running.**

| Path | Written by |
|---|---|
| `sirisys_runs/` | Experiment mode, one folder per instance |
| `sirisys_report.json`, `sirisys_determinism.json` | `run_report.py` |
| `phase3_measurements.json` | `measure_phase3.py` |
| `sirisys_v13_state.json*`, `sirisys_v13_ledger*` | The framework run on its own |

None of these belong in the repository; `.gitignore` excludes them, together with the outputs of `soak.py` and `live_c2.py` when they are named as in these examples (`soak_result.json`, `live_none.json`, `live_ollama.json`).
