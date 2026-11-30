# pokerscribe_vision changelog

Versions follow semantic versioning (`pokerscribe_vision/version.py`). The frame format has
its own version, `pokerscribe.vision.frame/1`, which changes only when the JSON shape breaks.

## 0.3.0 (1 Dec 2026)

- Interface profiles (`profiles.py`, `vision/profiles/`): crop, resize (a factor or `auto` by
  text size), ignore regions, a seat limit and thresholds per client, applied around any backend;
  boxes come back in the original picture's pixels. `create_engine(..., profile=...)`,
  `--profile` on the benchmark and the viewer. `python -m pokerscribe_vision calibrate` chooses a
  profile's scale and thresholds on labeled pictures and records its score.
- Labeled fixtures and accuracy per interface (`fixtures.py`): `save_fixture`, and
  `python -m pokerscribe_vision report` (ACCURACY.md and a history file beside the pictures).
- Viewer: import a folder (list, PgUp and PgDown), choose an interface profile, correct the read
  on the Correct tab and save picture and truth as a fixture, run the accuracy report.
- `evaluation.truth_from_frame`: a read as a draft truth for a person to correct.
- Benchmark suites `scaled` (0.5x to 2x) and `wild` (reproductions of failures on outside
  screenshots).
- Reader fixes (classic backend and the app's reader): 11 and more seats are read (positions
  named UTG, UTG+1 ... MP, LJ, HJ, CO) instead of failing the whole picture; action tags under a
  plate or over a picture are read as that seat's action (SMALL BLIND and BIG BLIND as in the
  hand); a coloured tag is no card back and no turn timer; a tag paired with the bet under it is
  no seat; a seat that acted or posted is in the hand even with no backs seen; chips in front no
  longer mean in the hand (a blind who folded leaves them there).

## 0.2.0 (30 Nov 2026)

- Derived elements `betting_round` (from the board-card count) and `position` per seat (from the
  dealer button and the occupied seats); `derive=False` in the config turns them off. Scored
  against the truth as two new categories.
- `FrameResult.summary()`: the documented flat view for integration (round, hero cards, board,
  pot, blinds, dealer, acting seat, buttons, seats with position, unknowns, errors).
- Test window: `python -m pokerscribe_vision view [picture-or-recording] [--truth t.json]` and
  `vision/viewer.sh`. Shows the frame with boxed detections beside the read, with confidence,
  errors, checks, timings, a score when a truth is given, and the JSON. Files only, offline.

- Backend `vlm`: a vision-language model (Claude, through Anthropic's API) reads the table and
  answers in a fixed JSON shape; values it marks unsure stay guesses, bad card codes are
  unreadable. Counts tokens and cost. Optional extra `vlm` (`anthropic`). Offline tests with a
  stand-in client (`vision/tests/test_vision_vlm.py`).
- Benchmark: `--backend-opt KEY=VALUE` (e.g. `model=claude-haiku-5-5`), `--max-pictures`, API
  use and cost in the report for a paid backend.

## 0.1.0 (29 Nov 2026)

First version, inside the PokerScribe repository.

- Public API: `VisionEngine`, `create_engine`, `VisionConfig`, the `Backend` protocol and
  `BackendOutput`, `FrameResult`, `Detection`, `BBox`, `Check`, `ElementType`, `Status`.
- JSON Schema for a frame: `pokerscribe_vision/schemas/frame.schema.json`.
- Engine policies: input checks, confidence thresholds (global and per element type), unknown
  instead of guessed values, ids, timestamps, per-stage timing, backend errors returned, not raised.
- Consistency checks: card codes, a card read twice, card counts, amounts, seat references, one
  value per seat, single table elements, your turn against the buttons, total pot against the bets.
- Backends: `classic` (PokerScribe's current reader behind the API), `mock`, `failing`.
- Scoring against the truth per category (correct, incorrect, missed, false positive), a latency,
  CPU and memory timer, a diagnostic HTML report, a command line.
- Synthetic benchmark (`vision/bench/`): base, unseen and degraded suites. Baseline in
  `docs/research/runs/vision/baseline.md`.
