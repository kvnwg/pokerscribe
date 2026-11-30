# The vision engine: audit, design and roadmap

Kevin asked on 29 Nov 2026 for the OCR and computer vision to become a package of its own
inside this repository: its own API, configuration, tests, documentation and version, no
dependency on the strategy engine, extractable later without a redesign. This file is the
audit he asked for first, the design that came out of it, the baseline measured before any
change, and the roadmap. The package is `vision/` (`vision/README.md`); version 0.1.0 wraps
the reader that exists and changes nothing in it.

Scope stays under rule 4 (`docs/research/README.md`, as revised 30 Nov 2026): the package reads
only pictures it is handed (our own synthetic tables, fixtures, saved reads from authorized
tables, and recordings of finished sessions that meet rule 4a: the player's consent, the
platform's terms). It captures nothing and sends no input.

## 1. Current architecture

The reader is 4,114 lines in two packages, called once per capture by the app
(`app/ui/main_window.py`, `TableRecognizer.recognize`), by the self-test and by the replay tools.

| Stage | Module | What it does | Lines |
| --- | --- | --- | ---: |
| Card faces | `app/vision/cards.py` | Bright, low-saturation, card-shaped regions; splits overlapping cards; corner rank and suit glyphs; ink colour | 417 |
| Card classes | `app/vision/card_recognizer.py`, `glyphs.py` | Glyph templates from about 25 fonts plus learned shapes; shape cues (holes, profiles); tilted cards straightened and read three times | 873 |
| Text | `app/vision/ocr.py` | RapidOCR (default), Apple Vision, Tesseract behind one interface, with fallback | 354 |
| Amounts | `app/recognition/amounts.py` | Numbers, currencies, K/M, OCR letter repairs, blinds lines | 164 |
| Layout | `app/recognition/layout.py` | Board and your cards, seats from name and stack text, bets toward the middle, pot, blinds, hand number, dealer disc, card backs, round pictures, timer bar or ring, action buttons | 1,263 |
| Assembly | `app/recognition/recognizer.py` | Runs the above, re-reads every amount (two reads must agree), builds the `GameState` with a confidence per value | 466 |
| Between reads | `app/recognition/tracker.py`, `hand.py` | Bets from stack changes, new hand or same hand. Game memory, not vision | 575 |

No site coordinates anywhere: seats, bets and the pot are found from text and shapes, which is
why the same reader works on all twelve demo layouts.

## 2. Dependency map

```
app/vision (cards, card_recognizer, glyphs, ocr)      numpy, OpenCV, RapidOCR | Apple Vision | Tesseract
      ^                                               (imports nothing else from the app)
app/recognition/layout, amounts                       + app.state.model (Action)
      ^
app/recognition/recognizer                            + app.state.model (GameState, Field, Player),
      ^                                                 app.state.positions (positions, posted blinds)
app/ui, tools/selftest, tools/replay_reads, tests     the strategy side (app/poker, app/solver)
                                                      reads the GameState; never the other way
```

`app/state/model.py` imports `app.recognition.amounts` inside `Action.parse`, the one cycle.
`app/vision` itself is already clean. The vision package (`vision/pokerscribe_vision`) adds one
edge: its `classic` backend imports `app.recognition.recognizer` (and through it the modules
above). A test in a fresh interpreter (`vision/tests/test_vision_independence.py`) checks that
this loads nothing from `app.poker`, `app.solver`, `app.ai`, `app.ui`, `app.interact`,
`app.capture` or the Rust engine, and that the package core loads neither the app nor OpenCV.

## 3. What it recognises now

| Element | How | Notes |
| --- | --- | --- |
| Your cards, the board, cards shown at showdown | Card faces and glyph templates | Fanned and overlapping hole cards; four-colour decks; learned decks with Exact cards |
| Text and numbers | OCR, then a second read of each amount | Currency before or after, K/M, OCR repairs, hand numbers never amounts |
| Names, stacks, bets, pot, total pot | Layout from text positions | Badges, levels, countdowns, clocks and corner counters are never amounts |
| Blinds | Labelled lines only, or the chips posted before the flop | |
| Dealer button | Bright round disc with a D, and other forms | |
| Whose turn | Your buttons; timer bar; glow ring; ring round a picture | |
| Folded, all in, sitting out | Card backs by colour or shape; status text | |
| Last action tags | Plate text | |
| Round player pictures | Circle finders checked on the outline | |
| Not done | A "BTN" or "Dealer" tag on a plate as the button; side pots; chip-stack counting without printed amounts | `SCREEN_READING.md`, "Next" |

## 4. Baseline accuracy

Measured 29 Nov 2026 on the reader as it was (commit f0be7e2), before any change, with
`python vision/bench/run.py --frames 8 --seed 1`. 384 synthetic pictures drawn by our own demo
table with their truth, every element scored. Cards are read cold: no learned deck and Exact
cards off, so these card numbers are the first read on a new deck, not the self-test's
(which teaches each deck once). Full tables: `docs/research/runs/vision/baseline.md`. Run three
times: the scores were identical every time (latency varied by about 4%).

| Suite | Pictures | Correct | Wrong value | Missed | False positive | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base: the 12 demo layouts | 96 | 3,315 | 2 | 45 | 2 | 99.9% | 98.6% |
| unseen: 12 layouts never developed on | 96 | 3,225 | 27 | 144 | 1 | 99.1% | 95.0% |
| degraded: low contrast, blur, noise, JPEG 40 | 192 | 6,383 | 91 | 199 | 6 | 98.5% | 95.7% |

By element, recall on base / unseen / degraded:

| Element | Base | Unseen | Degraded | Wrong values (all suites) |
| --- | ---: | ---: | ---: | ---: |
| Seats found | 100% | 100% | 99.8% | 0 |
| Stacks | 99.7% | 99.8% | 100% | 0 |
| Pot | 100% | 100% | 99.4% | 0 |
| Blinds, action buttons | 100%, 97.9% | 100%, 100% | 100%, 100% | 0 |
| Dealer button | 100% | 93.8% | 100% | 0 |
| Bets | 97.7% | 96.8% | 90.9% | 5 (and 1 false) |
| Your cards | 96.4% | 77.1% | 84.9% | 14 |
| Board cards | 94.1% | 84.6% | 84.0% | 25 |
| Folded or in hand | 100% | 96.8% | 95.7% | 34 |
| Seat acting | 98.8% | 78.0% | 87.7% | 0 |
| Your turn (yes or no) | 83.3% | 77.1% | 83.9% | 0 |
| Names | 99.6% | 96.9% | 98.3% | 38 |
| Hand number | 100% | 100% | 96.9% | 4 |

## 5. Weaknesses found

From the baseline, worst first (wrong values before misses: a wrong value reaches the advice,
a miss only asks again):

1. **Wrong cards on blurred or compressed pictures.** 39 wrong cards, none on the demo layouts
   as drawn: 15 a club read as a spade or the other way ("Qc" as "Qs"), 11 the wrong rank ("3s"
   as "8s"), 13 both ("9d" as "Jc"). 18 of them on two cases: blurred avatars (9) and JPEG 40 on
   the wide layout (9); the other 21 spread over JPEG 40 and two unseen layouts. Cards are also
   the most missed element off the demo layouts (recall 77 to 85%): the demo layouts are where
   the thresholds were set.
2. **Folded players read as still in, and back** (34 wrong): 16 on the portrait layout at low
   contrast (its grey card backs), 8 on avatars at JPEG 40, the rest spread out.
3. **Bets losing digits on the phone layout** (400 read as 4, 2,400 as 2): all 5 wrong bets are
   on the portrait layout (2 unseen, 3 at JPEG 40). Rare but the costliest kind of mistake.
4. **Whose turn is the weakest signal off the demo layouts**: the acting seat is missed on 22%
   of unseen pictures (the ring and bar finders were tuned on the demo colours), and "your turn:
   no" is only known when another seat's timer is seen, so it is missed whenever that is.
   No wrong value here: only unknowns.
5. **Showdown cards where there are none** (7 false positives, 6 on the portrait layout): cards
   read as another player's face-up cards. Cause not looked at yet.
6. **Hand number with a digit added**: 4 of 128 on degraded pictures, all JPEG 40 on wireframe.
7. **Names**: 38 wrong, 29 on the portrait layout, whose names are cut short ("Anthonystar.."
   read as "Anthonys") or in capitals ("YOU" as "YQU"). Names don't reach the advice.
8. **Latency is mostly OCR**: 598 of 795 ms per picture (75%), with 3.5 cores busy; layout
   176 ms; cards 21 ms. 540 to 650 MB resident. p95 1.05 to 1.27 s. The first read after
   starting takes 1.1 s (models load).
9. **Structural**: the reader returns one `GameState` with game logic mixed in (positions, to
   call, blinds from posted chips), no boxes on most values, and no per-element accuracy was
   measured before this. The package fixes the interface and the measurement; not the reader.

## 6. Package structure

The structure Kevin outlined (`vision/`, `schemas/`, `engine/`, `integration/`, `coaching/`,
`tests/`), adapted to what is here rather than moving working code:

| Outlined | Here | Why |
| --- | --- | --- |
| `vision/` | `vision/pokerscribe_vision/` (new), wrapping `app/vision` + `app/recognition` | The readers stay where the app imports them; the package fronts them |
| `schemas/` | `vision/pokerscribe_vision/schema.py` and `schemas/frame.schema.json` | The contract belongs to the package that produces it, so it travels with it |
| `engine/` | `engine/` (Rust) and `app/poker`, `app/solver` | Already exists; "engine" in this repo is the Rust core |
| `integration/` | `vision/pokerscribe_vision/backends/classic.py`; `frame.native` | The one place the package touches the app |
| `coaching/` | `app/poker/advice.py`, `app/ui/` | Already exists |
| `tests/` | `vision/tests/` (the package's own), `app/tests/` | Each package tests itself |

```
vision/
  pyproject.toml            pokerscribe-vision, its own version and dependencies (numpy; opencv and OCR optional)
  README.md, CHANGELOG.md   API and changes
  pokerscribe_vision/
    __init__.py             public API
    version.py              0.1.0, frame format pokerscribe.vision.frame/1
    schema.py               ElementType, Status, BBox, Detection, Check, FrameResult (to_dict, from_dict)
    schemas/frame.schema.json   the JSON Schema (draft 2020-12)
    config.py               VisionConfig, JSON load and save
    interfaces.py           the Backend protocol, BackendOutput
    engine.py               VisionEngine: input checks, thresholds, ids, timestamps, timing, errors
    validation.py           consistency checks
    evaluation.py           scoring against the truth per category
    benchmark.py            latency, CPU, memory
    diagnostics.py          annotated pictures and the HTML report
    __main__.py             read, diagnose, schema, version
    backends/               classic (the current reader), mock, failing; a registry by name
  bench/
    corpus.py               synthetic pictures with their truth: base, unseen, degraded
    run.py                  the benchmark
  tests/                    68 tests
```

## 7. Public API

`vision/README.md`, "Public API", is the specification. In short: `create_engine(backend,
config)` gives a `VisionEngine`; `recognize(image)` returns a `FrameResult` of `Detection`s,
each with type, value, box, confidence, timestamp, status and errors; the JSON shape is pinned
by `frame.schema.json` and checked in the tests. Backends are injected (any object with
`name`, `version`, `detect`), so the engine, its consumers and each backend test apart. Three
policies hold for every backend: below the threshold a value is `None` (the guess kept apart),
nothing read is `None`, a failed check marks the detection `invalid`.

## 8. Integration and compatibility

- **The app is unchanged.** It still calls `TableRecognizer` directly. Nothing it imports moved.
- **Same read, same values.** The classic backend runs `TableRecognizer.recognize` and hands its
  `RecognitionResult` through as `frame.native`, so a caller can take the `GameState` from the
  same read. `test_vision_classic.py` checks that the frame's cards, pot, stacks and bets
  equal the `GameState`'s (same 0.70 threshold).
- **What the frame leaves out on purpose:** positions, the amount to call and blinds worked out
  from posted chips. These are game logic built on what is seen; they stay in
  `app/recognition/recognizer.py` and `app/state`.
- **The strategy engine is not needed for the vision tests**, and is not loaded by them (tested).
- **Authorization.** Rule 4 is enforced by what the code cannot do, not by a runtime check: there
  is no screen capture or input backend in the package (none in `app/interact` either), and
  capture stays in `app/capture`, the app's boundary. Where a frame came from (a recording's
  `source`, with its consent record) is the caller's to state; `docs/research/RETROSPECTIVE.md`
  says how the coaching side refuses a session that is still active. Every frame carries a `source` record from
  its caller (the benchmark marks its pictures `{"kind": "synthetic"}`), so a consumer can tell
  where a read came from. End-to-end tests run on our own demo table only.
- **Migration path for the app**, when wanted: replace `self.recognizer().recognize(img)` with
  `engine.recognize(img)` and read `frame.native.state`; then move consumers to the frame's
  detections one by one. Not done in 0.1.0: no behaviour change was asked for.

## 9. Performance baseline

Same run, nothing else on the machine (4 CPUs, Python 3.13, RapidOCR 1.2.3). Wall time per
picture, CPU over all threads of the process, peak resident memory:

| Suite | Mean | p95 | Max | CPU per picture | Cores busy | OCR | Layout | Cards | Peak memory |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base | 795 ms | 1,050 ms | 1,325 ms | 2,763 ms | 3.5 | 598 ms | 176 ms | 21 ms | 537 MB |
| unseen | 952 ms | 1,270 ms | 1,573 ms | 3,221 ms | 3.4 | 686 ms | 242 ms | 24 ms | 650 MB |
| degraded | 937 ms | 1,244 ms | 1,451 ms | 3,135 ms | 3.3 | 654 ms | 257 ms | 25 ms | 650 MB |

No picture failed (0 errors); 0%, 1.0% and 5.7% of frames failed a consistency check (the
detections concerned are marked invalid instead of passed on). The previous run of the same
pictures gave 764, 924 and 903 ms means: treat differences under 5% as noise.
The unseen suite is slower because some of its windows are drawn 1.15 to 1.3 times bigger.

## 10. Roadmap

Each step is measured on the benchmark at the same seed before and after, and on a fresh seed
(the CLAUDE.md rule for promotions: an improvement counts only if it repeats). Reader fixes keep
their regression test, and `tools/selftest.py` is rerun after any reader change.

Done in 0.1.0 (this change): the package, the contract and schema, the engine's policies, the
checks, the scoring, the benchmark and its baseline, the diagnostic report, 68 tests.

Done in 0.2.0 (30 Nov 2026): derived betting round and positions, `FrameResult.summary()`, the
test viewer. Done in 0.3.0 (1 Dec 2026): interface profiles and calibration, labeled fixtures from
the viewer's Correct tab, the per-interface accuracy report, the `scaled` and `wild` suites, and
the fixes for 11 seats and action tags (VISION_PLAN.md B1 and B2, the tag part of B3). Numbers:
`docs/research/runs/vision/phase2.md`.

Next, in order:

1. **Wrong cards on blurred and compressed pictures** (weakness 1). Start from the 18 on blurred
   avatars and JPEG wide: diagnostic reports (`--examples`), then why the confidence was above
   0.70 on a wrong card. Likely directions: the big centre pip as a second suit vote, a lower
   confidence when the glyph is blurred (edge sharpness), a separate club/spade margin. Target: no
   wrong card on the benchmark, recall not lower.
2. **Card backs on washed-out pictures** (weakness 2): the grey backs on portrait at low contrast
   first; judge backs against the felt around the seat, and leave the seat unknown when the
   contrast is too low to tell.
3. **Bets that lose digits** (weakness 3): the five portrait cases, a regression test each.
4. **A text accuracy category**: record every string the demo table draws (a recording
   ImageDraw) so raw OCR can be scored too, not only what layout makes of it.
5. **Occlusion and overlap**: a suite that draws a box over random parts of the table (truth
   updated: what is covered is not visible), to check covered values come back unknown.
6. **Latency**: OCR is 75%. Try OCR on regions only (the second read already crops), the
   detection model run once at a smaller scale, and the RapidOCR version with the fastest CPU
   inference; measure p95 and accuracy together.
7. **The app on the package** (no behaviour change): `main_window.py` calls the engine and reads
   `frame.native.state`, so every capture also gets a validated frame and the saved reads carry
   `frame.json` for the diagnostic report.
8. **Extraction** when wanted: move `app/vision` and `app/recognition/{layout,amounts}` in behind
   the classic backend; move the demo table with the benchmark (`vision/README.md`, "Extraction").
9. **A learned detector** (object detection for cards, chips, discs, buttons) only if steps 1 to 3
   leave a gap that templates can't close: it costs a model file, a training set we draw
   ourselves, and CPU. Judged on the same benchmark against the template backend, as a second
   backend behind the same API.
10. **A model reader for tables no rule covers** (started 29 Nov 2026, Kevin: "it needs to be
    able to understand any UI"). Rules and templates only cover the tables they were written for;
    a vision-language model reads a new layout without per-site work. The `vlm` backend
    (`backends/vlm.py`) sends the picture to Claude and maps its JSON answer to detections. It
    costs about $0.001 (Haiku 5.5) to $0.03 (Opus 5.5) per picture by estimate, and 1 to 3 s.
    Plan: benchmark Haiku, Sonnet and Opus on the same seed against classic, then a hybrid (the
    classic read first, the model only when a value is unknown or the table is new, and a value
    shown only when the two agree where both read it), judged by the same targets
    (`VISION_TRAINING.md`). No run yet: it needs an API key.
