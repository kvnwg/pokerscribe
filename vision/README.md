# pokerscribe_vision

Reads a picture of a poker table and returns what is on it as typed detections: each with a
type, a value, a box, a confidence, a timestamp, a validation status and its errors. Version
0.1.0, frame format `pokerscribe.vision.frame/1`.

The package reads only the pictures it is handed. It captures no screen, clicks nothing and
sends nothing anywhere; where pictures come from, and whether reading them is allowed, is
decided by the program that calls it (PokerScribe's rule 4, `docs/research/README.md`: recordings of finished sessions with the player's consent and within the platform's terms; never a live table that doesn't authorize it). It
has no dependency on the strategy side of PokerScribe (advice, solvers, the Rust engine), and
its core needs only numpy.

The design, the audit it came from and the roadmap: `docs/research/VISION_ENGINE.md`.

## Use

Quickest try, from any folder (sets PokerScribe up first if needed, then opens the report):

```bash
./vision/try_vision.sh
```

```python
import cv2
from pokerscribe_vision import VisionConfig, create_engine

engine = create_engine("classic", VisionConfig(min_confidence=0.70))
frame = engine.recognize(cv2.imread("table.png"), source={"kind": "fixture", "name": "table.png"})

frame.value("pot")                 # 30.0, or None when unknown
frame.values("board_card")         # ["2c", "7d", "Js"]
frame.value("stack", seat=1)       # chips behind seat 1
frame.valid                        # every consistency check passed
frame.to_dict()                    # JSON, see pokerscribe_vision/schemas/frame.schema.json
```

From the command line (run from `vision/`, or with `vision/` on `PYTHONPATH`; the classic
backend also needs the repository root on it):

```bash
python -m pokerscribe_vision read table.png
```

```bash
python -m pokerscribe_vision diagnose table.png --out report/ --truth truth.json
```

```bash
python -m pokerscribe_vision schema
```

## Test window

```
./vision/viewer.sh [picture-or-recording] [--truth truth.json]
python -m pokerscribe_vision view picture.png --truth truth.json --backend classic
```

The frame sits on the left with every detection boxed (green read, orange low confidence, grey
unreadable, red failed a check; click a box to jump to its row). On the right: **Table** (round,
pot, blinds, dealer, acting seat, hero and board cards, buttons), **Seats** (name, position,
stack, bet, state, last action, each with its confidence), **Detections**, **Problems** (errors,
failed checks, untrusted values, and with a truth every mistake), **Score** and **JSON**. A
recording opens with a slider; each frame is read when you stop. It reads files only: no screen
capture, no live feed, no input to any program, no coaching or strategy (rule 4b).

- **Import folder** (Ctrl+I, or drop a folder): every picture and recording in it is listed on
  the left (a tick when a truth file sits beside it); PgUp and PgDown step through them.
- **Interface**: pick a profile (below) from the toolbar; the read is redone with it.
- **Correct** tab: the read drafted as a truth, editable (cards, board, pot, blinds, dealer,
  acting seat, your turn, buttons, hand id, and per seat name, stack, bet, state). **Save as
  fixture** (Ctrl+Shift+S) writes the picture (for a recording, that frame) and the corrected
  truth, marked checked by a person, to `~/Documents/PokerScribe fixtures/<interface>/`
  (`POKERSCRIBE_FIXTURES` to change it). From then on that picture is scored against it.
- **Accuracy report** (Ctrl+Shift+R): scores every interface folder and shows the report.

## Interface profiles

A profile (`pokerscribe_vision/profiles.py`, JSON files in `vision/profiles/`) holds what is
specific to one client, so a new client needs a profile, not a change to the reader:

| Key | Meaning |
| --- | --- |
| `crop` | the table inside a bigger frame (a recording with a desktop around it), fractions [x0, y0, x1, y1] |
| `scale` | resize before reading: a factor, `"auto"` (read, and if the text is far from the 24 px the reader works best at, resize and read again), or null |
| `ignore` | regions whose detections are dropped (a chat box, a rewards bar), fractions |
| `max_seats` | seats beyond this are dropped, with a warning |
| `min_confidence`, `type_thresholds` | thresholds for this client |
| `verified` | written by `calibrate` only: pictures, date, precision, recall, wrong values |

All places are fractions of the picture, so one profile serves every window size. Use one with
`create_engine("classic", profile="demo-tables-autoscale")`, `--profile` on the benchmark and the
viewer, or the Interface menu in the viewer.

```bash
python -m pokerscribe_vision calibrate FOLDER --name my-client [--base vision/profiles/demo-tables.json]
python -m pokerscribe_vision report [ROOT]
```

`calibrate` reads a folder of pictures with truth files at several scales, keeps the scale with
the fewest wrong values (then the most right), then raises each category's threshold only where
that removes wrong values on those pictures, and writes the profile with its score. The score is
on the calibration pictures themselves: judge it on other pictures of the same client.

`report` scores every interface folder under the fixture root and rewrites `ACCURACY.md` there
(per interface and per category, with the wrong values listed and the last ten runs), appending
each run to `accuracy_history.jsonl`. The report lives with the pictures, outside this
repository; copy the numbers into `docs/research/runs/vision/` when they are worth keeping.

## Data interface for integration

`frame.summary()` is the flat dictionary a later program (the retrospective coaching engine,
`docs/research/RETROSPECTIVE.md`) reads; the full typed result is `frame.to_dict()` (schema
`pokerscribe.vision.frame/1`). Keys: `betting_round`, `hero_cards`, `board`, `shown_cards`, `pot`
(`amount`, `includes_bets`), `blinds`, `dealer_seat`, `acting_seat`, `hero_to_act`, `buttons`,
`hand_id`, `seats` (each: `seat`, `is_hero`, `name`, `position`, `stack`, `bet`, `state`,
`last_action`), `unknown` (what could not be read), `valid`, `errors`. A value that did not pass
the confidence threshold is `null`, never a guess.

## Public API

Everything listed here is stable within a major version; anything else is internal.

| Name | What it is |
| --- | --- |
| `create_engine(backend="classic", config=None, **kw)` | An engine on a backend given by name or as an object |
| `VisionEngine(backend, config=None, clock=time.time)` | `recognize(image, frame_id=None, source=None) -> FrameResult`. Never raises for a bad picture or a failing backend: `frame.errors` says what happened |
| `VisionConfig` | `min_confidence` (0.70), `type_thresholds` (per element type; raw text 0, names 0.5), `include_text`, `debug`, `validate`, `ocr_engine`, `learned_cards_dir`, `backend_options`. `load`/`save` JSON |
| `Backend` (protocol) | `name`, `version`, `detect(image, config) -> BackendOutput`. Any object with these works |
| `BackendOutput` | `detections`, `timings`, `warnings`, `debug`, `native` |
| `FrameResult` | `detections`, `image_size`, `frame_id`, `timestamp`, `backend`, `backend_version`, `engine_version`, `schema_version`, `timings`, `checks`, `warnings`, `errors`, `source`, `debug`, `native` (the backend's own result, not serialised). Queries: `of_type`, `for_seat`, `value`, `values`, `seats`, `valid`. `to_dict` / `from_dict` |
| `Detection` | `type`, `value`, `confidence` (0 to 1), `bbox`, `status`, `seat`, `guess`, `errors`, `attributes`, `source`, `timestamp`, `id`; `known` |
| `ElementType` | `text`, `hero_card`, `board_card`, `shown_card`, `seat`, `player_name`, `stack`, `bet`, `seat_state`, `last_action`, `pot`, `blinds`, `dealer_button`, `acting_seat`, `hero_to_act`, `action_button`, `hand_id`, `player_picture` |
| `Status` | `valid`, `low_confidence` (value None, guess kept), `unreadable` (value None), `invalid` (a check failed; value kept for inspection) |
| `score_frame(frame, truth)`, `score_frames(pairs)` | Correct, incorrect, missed and false positives per category, with precision and recall |
| `SCHEMA_PATH`, `SCHEMA_VERSION`, `__version__` | The JSON Schema file and the versions |

Values by type: cards are codes like `"As"`; `stack`, `bet` and `pot` are numbers as drawn on
the table (no unit conversion); `seat`, `dealer_button` and `acting_seat` are seat indices
(your seat first, then clockwise, as read); `blinds` is `[small, big]`; actions are
`{"kind", "amount"}`; `pot.attributes.includes_bets` says whether the bets in front are in it.

Rules every backend's output goes through (`engine.py`, `validation.py`):

- a value below its threshold is not a value: it becomes `None`, status `low_confidence`, the
  best guess kept in `guess` for a person to look at;
- nothing read means `None` and `unreadable`, never a filled-in value; hidden cards are never
  inferred;
- a failed consistency check marks the detections it concerns `invalid` and says why.

## Backends

- `classic`: PokerScribe's current reader (`app/vision`, `app/recognition`: card templates,
  OCR, layout analysis) behind this API. `frame.native` is the reader's own
  `RecognitionResult`, so the app gets its `GameState` from the same read.
- `vlm`: a vision-language model reads the picture (Claude through Anthropic's API, model
  `claude-opus-5-5` by default; `create_engine("vlm", model="claude-haiku-5-5")`). It reads
  layouts no rule was written for, at a cost per picture (an API call, about 1 to 3 seconds).
  Needs `pip install anthropic` and an API key in `ANTHROPIC_API_KEY`. Sending a picture to the
  API is the caller's decision, under the same rules as reading it. Benchmark it with
  `python vision/bench/run.py --backend vlm --backend-opt model=claude-haiku-5-5 --frames 1 --out ...`.
- `mock`: returns given detections, or replays an exported `frame.json`
  (`MockBackend.from_frame`). `FailingBackend` always raises. For tests of anything that
  consumes frames: no OpenCV, OCR or app needed.
- Your own: any object with `name`, `version` and `detect`, passed to `create_engine`, or
  registered by name with `pokerscribe_vision.backends.register("name", "module:Class")`.

## Tests and benchmark

```bash
python -m pytest vision/tests
```

Unit tests on mock backends (schema, engine, checks, scoring, report, command line), a check
in a fresh interpreter that the core loads without the app or OpenCV and that the classic
backend loads nothing of the strategy side, and integration tests of the classic backend on
our own demo table, including that its values equal the app's `GameState` from the same read.

```bash
python vision/bench/run.py --out docs/research/runs/vision/NAME --examples 4
```

Draws synthetic tables with their truth (`vision/bench/corpus.py`, from the app's demo table)
in five suites, `base`, `unseen` (layouts never used in reader development), `degraded`
(low contrast, blur, noise, heavy JPEG), `scaled` (shown at 0.5x, 0.75x, 1.5x and 2x: window
sizes and display scaling) and `wild` (reproductions of failures on outside screenshots: action
tags, no card backs, a points bar, 11 seats; tuned on, not held out), and writes accuracy per category, latency (mean, p95),
CPU and memory to `NAME.json` and `NAME.md`. Same seed, same pictures. The baseline:
`docs/research/runs/vision/baseline.md`.

## Extraction

The package is laid out to move to its own repository: `vision/` has its own
`pyproject.toml`, version, changelog, tests and benchmark. What still ties it to PokerScribe:

1. The classic backend imports the reader from `app/vision` and `app/recognition` (and
   `app/state` for the reader's data types). To extract, those modules move in behind
   `backends/classic.py`, which already isolates them; nothing else changes.
2. The benchmark's corpus draws with `app/tests/demo_table.py` and `app/tests/synthetic.py`;
   they would move with it, or the corpus would be exported once as files.
3. The integration tests read the app's `GameState` to check backward compatibility; that
   check stays in PokerScribe.
