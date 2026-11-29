# pokerscribe_vision changelog

Versions follow semantic versioning (`pokerscribe_vision/version.py`). The frame format has
its own version, `pokerscribe.vision.frame/1`, which changes only when the JSON shape breaks.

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
