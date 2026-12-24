# STRATA · SIRISYS v13.17 — Technical guide

[Español](../es/ES_SIRISYS_Guide_v13.md)

The manual of STRATA: what every file does, every mode and option, and what each output contains. The [README](../../README.md) introduces the project, the [glossary](EN_SIRISYS_Concepts_v13.pdf) defines the concepts and their sources, the [Mac guide](EN_SIRISYS_Mac_Guide_v13.pdf) takes a first-time user through installation step by step, and the [dossier](EN_SIRISYS_Dossier_v13.pdf) says what of TMC is implemented and how.

Some names carry the project's development phases: the self-adjustment criteria were adopted in Phase 3 (hence `measure_phase3.py`).

## Contents

1. [Files](#1-files)
2. [Installation and models](#2-installation-and-models)
3. [Experiment mode](#3-experiment-mode)
4. [The visualizer](#4-the-visualizer)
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
| `Sirisys_Server.py` | Experiment mode: runs the field and serves it to the visualizer; it also lives a recorded run again (§3.3) |
| `Sirisys_Visualizer.html` | The visualizer: the life in progress, served by the server, and the saved ones, also opened directly in the browser (§4) |
| `sirisys_view.py` | What the visualizer shows of a life: reads the field after each cycle and records it (§4.6) |
| `reference_lives.py` | Writes in the visualizer the control lives its measures are read against (§4.5) |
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
| `docs/en/EN_SIRISYS_Concepts_v13.pdf`, `docs/es/ES_SIRISYS_Concepts_v13.pdf` | Technical glossary: every concept with its source and how the code implements it, and what the visualizer shows (English, Spanish) |
| `docs/en/EN_SIRISYS_History_v13.md`, `docs/es/ES_SIRISYS_History_v13.md` | Version history: what each version changed and why, with the tests that decided it (English, Spanish) |
| `docs/en/EN_SIRISYS_Dossier_v13.pdf`, `docs/es/ES_SIRISYS_Dossier_v13.pdf` | Implementation dossier: what of TMC is implemented and how, what was measured, and the walls software cannot cross, with the reasons (English, Spanish) |
| `docs/images/` | The front pages' picture of the visualizer |
| `LICENSE` | PolyForm Noncommercial 1.0.0 |

-----

## 2. Installation and models

Python 3.10 or higher on macOS, Linux, or Windows with WSL.

```bash
python3 -m pip install -r requirements.txt
```

This installs `numpy` and `psutil` (the field and its real percepts: without `psutil` the machine cannot be perceived, so the framework says so instead of reading fixed values, and experiment mode with live percepts, `live_c2.py` and `run_report.py --percepts live` refuse to start), `fastapi`, `uvicorn` and `websockets` (experiment mode) and `anthropic` (the API backend). On a Python managed by Homebrew, pip may refuse with `externally-managed-environment`; then use `python3 -m pip install --break-system-packages -r requirements.txt`, or a virtual environment.

### What a model does

A model is optional and, since v13.5, does not change the dynamics: it translates. The field names what it produces (construct keys are its own) and, once per breath, on the cycle it begins, the I approaches the Sombunal, with or without a model. With one, an intermediary gives emergents and conflicts readable names, narrates the field and words each approach to the Sombunal as a question. What it says is kept as the construct's label (`label`), which the console, the visualizer and the reports show and no law reads: a life with a model seals the same ledger as one without, and replays from its history even when the model runtime is not deterministic. Every request carries a seed derived from the ledger head and the request itself. Names are asked for without memory: the request carries only what is being named (with its parents' labels, which the field keeps) and is not kept in any history, so a name depends on what it translates, not on earlier names. The question of each approach and the narration keep a thread: each request sends the last 12 messages of that thread, and the intermediary keeps the last 20. Up to v13.4 the model's names were the construct keys and its questions entered the field as constructs.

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
- Experiment mode watches the same way: when the watch trips, the engine holds the life once, and the visualizer and the terminal say why; Resume goes on.

-----

## 3. Experiment mode

For calibration and refinement: the field cycles in the server, and the browser shows it.

```bash
python3 Sirisys_Server.py                       # this machine's percepts, held: press Begin in the browser
python3 Sirisys_Server.py --play                # start cycling at once
python3 Sirisys_Server.py --stream 0 --play     # synthetic stream 0: the same run every time
python3 Sirisys_Server.py --profile minimal     # no narration and no time-of-day percept
python3 Sirisys_Server.py --replay last         # the latest run, lived again (§3.3)
```

Then open `http://127.0.0.1:8000` (a replay: `http://127.0.0.1:8001`). `Ctrl+C` in the terminal stops the server and saves the instance.

| Option | Effect |
|---|---|
| `--play` | Start cycling immediately |
| `--stream N` | Synthetic percept stream N instead of the machine's (`live`, the default; it needs `psutil`) |
| `--profile minimal` | No narration and no time-of-day percept: the field perceives only the machine it runs on (`standard` by default) |
| `--delay-ms N` | Pause between cycles, in milliseconds (default 80; none in a replay) |
| `--replay RUN` | Lives a recorded run again and compares its ledger: its folder in `sirisys_runs/`, `last`, the latest, or a report of `live_c2.py` (§3.3) |
| `--host` | Address to listen on (default `127.0.0.1`: this machine only). The pages of other sites open in the same browser cannot give it orders |
| `--port` | Web port (default 8000; 8001 for a replay) |

**No seed.** The framework has no pseudo-random generator: every choice derives from the ledger head and the question being decided. With `--stream N` and no model, two runs are identical; with `live`, the machine's own readings make each run unique.

**Run folders.** Every start, and every other life begun from the browser, is a new instance in its own folder, `sirisys_runs/<date-time>_<live|streamN>[_minimal]/`. Nothing is overwritten.

| File | What it holds | When it is written |
|---|---|---|
| `ledger.jsonl` | Every proof (§8) | As it is sealed |
| `percepts.jsonl` | What the instance perceived, so that it can be lived again (§3.3, §5) | Each cycle |
| `answers.jsonl` | With a model, what it answered | Each cycle |
| `view.json`, `view.NNNNNN.jsonl.gz` | The recording: what the visualizer shows of the life, some 0.5 MB per 1000 cycles (§4.6) | Every 1000 cycles, and at the end |
| `state.json`, `criteria.json` | The instance and its criteria as they stand | When it ends |

**Without a browser.** The server can be left cycling with none open: watching changes nothing in the field, and the recording is made all the same. Any number of browsers can watch at once, each from where it is.

### 3.1 Criteria

The server judges the instance by the self-adjustment criteria, measured as `run_report.py` measures a run (§5), and reads them every 200 cycles. The verdict needs 1000. When the instance ends, the reading as it stands goes to `criteria.json`. Measuring changes nothing in the field; its record grows with the instance, some 100 bytes a cycle.

### 3.2 Interface

What the visualizer uses, also described at the top of `Sirisys_Server.py`:

| Route | Use |
|---|---|
| `GET /` | The visualizer |
| `GET /api/status` | The instance: cycle, stream, run folder, ledger, model; in a replay, how it stands |
| `GET /api/life` | The life so far: its header, its summary and the model's words |
| `GET /api/life/<j>` | Its cycles, a thousand at a time, compressed; the last stretch, as far as it goes |
| `GET /api/since/<cycle>?run=<run>` | The messages of the cycles after one, where the WebSocket is blocked |
| `GET /api/proofs/<id>` | The last proofs of a construct in the field |
| `GET /api/runs`, `GET /api/runs/<run>/<file>` | The saved runs, and the files of one that a view reads: no other file of the machine can be asked for |
| `POST /api/control/<action>` | `play`, `pause`, `step`, `reset` with `{"stream": "live" \| N}` (not in a replay), `speed` with `{"cycle_delay_ms": N}` |
| `WS /ws` | The status first, and again when the engine starts or stops. After `{"action": "follow", "run": <run>, "from": <cycle>}`, the message of every cycle after that one, as it is lived; `{"type": "stale"}` if they are no longer kept (the last 1000 are). Any other `{"action": ...}` is a control, answered with an ack |

### 3.3 Replaying a run

To watch a run again no replay is needed: the visualizer opens its recording. A replay *lives* it again, from its record, and says whether it is the same life:

```bash
python3 Sirisys_Server.py --replay last                          # the latest run
python3 Sirisys_Server.py --replay sirisys_runs/<run>            # a given one
python3 Sirisys_Server.py --replay live_ollama.json              # the life of a live_c2.py report (§5)
```

and open `http://127.0.0.1:8001`. The server feeds the field the same percepts and gives it the model's answers as it gave them, in order, without asking any model.

- **The check.** As each cycle ends, its ledger is compared with the run's, proof by proof. At the end the visualizer says *replayed: the same ledger*, or the cycle where it departs. On the machine that recorded the run it should be the same; on another platform the floating-point arithmetic differs, and it departs within the first cycles.
- **What it leaves.** Nothing, but for one case: if the run has no recording, because it is from before STRATA made them, and the ledger is the same to the end, the replay leaves it one. From then on the run is seen whole.
- **A report of `live_c2.py`** holds the percepts and the answers, but only the head of its ledger, so only the end says whether it is the same. If it is, the life takes its place in `sirisys_runs/`, with its ledger and its recording; if not, nothing is left. It asks for the framework that lived it.
- **Beside the live run.** It listens on port 8001, so it can run in a second terminal while the server stays on 8000.
- **Older runs.** One recorded before `answers.jsonl` replays to the same ledger, but without labels, narration or questions. One recorded before `percepts.jsonl` cannot be replayed.
- **Criteria.** In a replay, the cost criterion measures the replay's own time.

-----

## 4. The visualizer

`Sirisys_Visualizer.html` shows a life of the field: to see it, to be in it, and to measure it. It is one file, without libraries or connections of its own, and it opens in two ways:

- **Served** by `Sirisys_Server.py`, it shows the life in progress, and the runs the server keeps.
- **As a file**, with a double click and no server, it opens the lives you give it. Nothing is sent anywhere.

It needs a browser from 2023 or later (Safari 16.4 or higher), with WebGL for Field and Inside; without it, Life and Measures work the same.

### 4.1 The lives

The name at the top left (or O) opens the panel of the lives.

**The life in progress.** The view goes with it, *live*. Pausing, going back or changing view does not stop it: it is the view that pauses, and a button by the name of the life brings it *back to now*. The orders that do touch the life are apart, in this panel: hold or resume it, live one cycle, or begin another, on this machine's percepts or on a synthetic stream; the present one ends there, and stays saved. If the server stops answering, the view says since when, and what has come can still be seen.

**The saved ones.** What each opens to depends on what it holds:

| What you open | Field and Inside | Life | Measures |
|---|---|---|---|
| A run with its recording, from the server's list or its folder; or a life saved from here, in one file | Every cycle | Whole | All |
| `ledger.jsonl` and `state.json`, without a recording | The last instant | The crystals in lanes, and what the field required | All but the I in BOTH |
| `ledger.jsonl` alone | — | The same | The same |
| `state.json` alone | That instant | — | A count |
| A report of `live_c2.py` | — | — | The criteria, the durable crystals and the words |

Choose the files, choose the folder or drop them anywhere: each file is told by what is in it, not by its name. What a life does not bring is said where it would be, and never drawn as if it were known.

**The chain.** When it reads a ledger, the page makes the whole chain of proofs again, and says that it is whole or which proof fails. A run seen from its recording offers the same check in Measures, *Check its ledger*, which also brings each construct's proofs to its card.

### 4.2 The four views

The page is in three places, each for one question. Above, **what** is seen: the life, its moment if it is in progress, and the view. On the scene, **how** it is looked at: the legend at the left, the zoom and the framing at the right. Below, **when**: from event to event, from cycle to cycle, the speed and the timeline.

| View | What it is for |
|---|---|
| **Field** | To see it whole, inside its limit |
| **Inside** | To go in the place of the I: the gaze follows its turn around the center, and its negative is always on the other side |
| **Life** | To see every crystal along the cycles, by the breaths it has left, over the tension of what has not crystallized. With another life chosen, both on the same axis |
| **Measures** | To judge a life, compare it and know where to look (§4.5) |

Under the scene, the timeline: in magenta, what the field requires to crystallize, cycle by cycle; below it, a mark for each crystal. A life begins with its genesis, step by step, from the [000] to the [1].

### 4.3 How the field is drawn

The framework has no space, only tensions. Where a construct is drawn is the view's reading of them (a design decision, worked out in `sirisys_view.py`): **the stronger a concordance, the closer its two constructs**, after «Distance is a function of concordancy strength between Apparents» (Understanding TMC p.44, an interpretation). The same life is always drawn in the same places.

- **The medium** is an elastic body, a net that shows only where something tenses it (TMC pp.44, 51 and 55). It has no axes, only inward and outward: ribs that leave the center and rings that cross them, after the plate of the Umbragiac Radialization (TMC p.51). Its skins are not the layers of the field. The whole draws in and out with the breath.
- **The center** is the Sombunal's, and nothing is drawn there; nothing crosses it either: what would, goes around. The I and its negative circle it, one turn a breath, always on opposite sides (TMC pp.4, 14 and 27). Once a breath a light leaves the I toward it and goes out before arriving.
- **The force**, in blue, is a torus around the I's loop, which goes out and in at once (TMC p.98).
- **The limit** is [1], the circle with sixteen marks (TMC pp.8 and 78–81): a light goes round it once a breath, and each crystal leaves an amber mark at the phase it formed in.
- **A construct** in [0] is a light in smoke; in [1], the same light open; a crystal, a cut amber (TMC p.70). It has more faces the more it has been an operand, spins by its handedness, and dims with the breaths it has left; one that a BOTH holds does not age, and glows white. One that concludes turns into its own negative and opens a gap in the medium that closes.
- **A conflict** is two fronts that push each other and do not join.
- **A concordance** has the colour and the sign of its state: TRUE + cyan, FALSE − maroon, BOTH ± white, NEITHER ○ grey. A BOTH fills from its two ends toward the center as it nears the quantum it closes at; then half goes to each end.
- **The Zero Points** are not drawn: they are containers and measure, not constructs of the field.

The **Legend** (L) names each thing and counts it in the cycle in view; pressed, a thing is left alone in the scene.

### 4.4 Handling

Drag to turn, use the wheel or pinch to zoom, press a construct to choose it. Its card says what it is, the state it holds, the tension it has against what its layer asks or, for a crystal, the breaths it has left, how often it has been an operand and what it has given; its concordances, the strongest first; its parents; and buttons to see it born, crystallize or conclude. The line under the scene tells the latest crystal or conclusion, and the outer arrows of the controls go from event to event.

| Key | Action |
|---|---|
| Space | Pause the view, or let it go on |
| ← → | A cycle back or forward; with Shift, a breath |
| W A S D | Turn |
| + − | Zoom; 0, back to the framing |
| 1 2 3 4 | Field, Inside, Life, Measures |
| Q E | The event before, the next |
| N | The next crystal (Shift+N, the one before) |
| / | Find a crystal by its name or key |
| O | The lives |
| F | Full screen |
| Esc | Let go: the panels, the chosen construct, what the legend isolates, full screen |
| L | The legend |
| ? | The keys and the gestures; at their foot, *Measure the frame rate* |

With a model, what the I asks as it approaches the Sombunal appears under the field for some cycles, and constructs go by the names it gave; the field's key stays on the card.

### 4.5 Measures

A figure alone says nothing. Each is read against **24 control lives** without a model, of the same profile and version, cut where the life in view ends; the band is the usual range, where nine of every ten of them are. They are written in the page by `reference_lives.py`, which is run again for a version that changes the dynamics (some half an hour).

| Question | What answers it |
|---|---|
| Is it an ordinary life? | Nine measures against the control lives: durable crystals, their half-life, the tolerance, the population, conflicts, generations, the I in BOTH, the phase in which crystals form, the cycles of low tolerance |
| Does it last? | From 2000 cycles, the durable crystals of every 1000; from 10,000, the last three thousands against the three before |
| Does it hold? | The self-adjustment criteria (§3.1), with their limits. Under 1000 cycles, a count and no verdict |
| How long do its crystals live? | Their survival (Kaplan–Meier: one still held counts only as far as it has been seen), and where the Halo of Umbrage has taken what dissolved |
| When do they form? | By eighth of the breath, against how long the field stays in each |
| What is there in this cycle? | A count of the cycle in view |
| Where to look first | Up to eleven moments, each a press away: the first crystal, the longest drought, the first conflict… |
| Its crystals | The whole list, with a search |
| What did the model say? | Its questions and its narration, whole |
| Where does it come from? | Version, machine, percepts, proofs and head, and the check of the chain |

The tables can be copied to a spreadsheet, and a life with its recording saved in one file, which opens in the same page on any machine. Two lives alone do not prove a difference, and the page says so when it compares them.

### 4.6 The recording

`sirisys_view.py` reads the field after each cycle, seals no proof and changes nothing: a life served and recorded seals the same ledger as the bare cycle. `view.json` holds the header, a summary of the whole life (every crystal; and for every cycle the tolerance, the breath, the population and what the I holds) and the model's words; each `view.NNNNNN.jsonl.gz`, 1000 cycles: the constructs in them, then a row per cycle. A crash loses at most the last thousand of the recording, and nothing of the ledger. The format is described at the top of the module.

The recording is derived: the ledger is the life's record, and the recording can be made again, on the machine that lived it, with a replay (§3.3).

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

**The criteria.** Each run is judged by the self-adjustment criteria (`sirisys_measures.LifeCriteria`, the same code as `measure_phase3.py`, `live_c2.py` and the server):

- durable crystals (a life of at least one breath) in every whole window of 1000 cycles;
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

$D_w$ is the number of crystals born in 1000-cycle window $w$ that live at least $B$ cycles; $F$, those that conclude within $B$ cycles, and $A$, every crystallization of the life (not the Zero Points, crystals before its first cycle); $C$, the population of each cycle (with fewer than 2000 cycles, the second half against the first); $t$, the time of one cycle without the model's; $E^{(3)}$, the energy of the three most energetic constructs, sampled every 100 cycles. Below 1000 cycles there is no verdict.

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

**Replay.** `--replay FILE` feeds the field, cycle by cycle, the percepts another life recorded, at full precision, instead of reading the machine; it needs no `psutil`. FILE is a `live_c2.py` report, or the `percepts.jsonl` of a run folder of the experiment mode (the ledger head to compare with comes from the `state.json` beside it). Without a model, a replayed life seals the same ledger as the life it replays (`ledger_head`, which every run records), and says so when it replays the whole of it. With it, a life with the model gets a paired control: the same real percepts, without the model. To *see* the life of a report, give it to the server's replay (§3.3).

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
python3 tests/run_all.py                # one line for each suite, then TOTAL: 175/175 passed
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
| `test_tools.py` | Everything around the field: the experiment engine, the model backends, the profiles, the web layer, the model watch, the replay of a run, `run_report.py` (each of its integrity checks against a mutant), `live_c2.py`, `soak.py` and `measure_phase3.py`, what the visualizer is given of a life (the places, the strengths, the operations, the recording), the names and constants it shares with the framework, its control lives and, where Node.js is installed, its ledger reader (without it, one check fewer) |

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
