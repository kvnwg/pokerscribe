# Retrospective coaching from recordings: design (not implemented)

Written 30 Nov 2026 for rule 4f. **This is a design.** This phase builds only the reader and its
test viewer (rule 4b); nothing below exists as code yet except the reader and its data interface.

## Principle

Coaching works on **finished** sessions only. The reader turns files into data; a separate
coaching engine (later, `docs/research/README.md` roadmap) turns that data into feedback after the
session has ended. The two are connected by files, never by a live path.

```
recording / screenshots  ->  reader (vision/)  ->  frame JSON  ->  hand reconstruction  ->  coaching
      (files only)            offline, no network     (schema)       (after the session)   (gated)
```

## The reader's output (exists)

`FrameResult` (`pokerscribe.vision.frame/1`): typed detections with confidence and status, plus
`FrameResult.summary()` with betting round, hero cards, board, pot, blinds, dealer seat, acting
seat, buttons and one entry per seat (name, position, stack, bet, state, last action), and the
errors and unknowns. Documented in `vision/README.md`. Values below the confidence threshold are
unknown, never guessed.

## What retrospective ingestion adds (to build later)

1. **Consent record** per recording: who, source platform, date, that the player consents, the
   terms check from `PLATFORMS.md`. Ingestion refuses a recording without one (rule 4a).
2. **Session-ended check**: the recording is a finished file (not a growing file, not a live
   stream or a window capture). Ingestion takes paths, never a screen, a window or a camera.
3. **Hand reconstruction**: sequence of frames to hands (new hand when hole cards and board reset),
   actions inferred from bet and stack changes, every inference carrying the confidence of the
   readings it came from, unknowns kept as unknowns.
4. **Coaching gate**: the coaching engine refuses to run while any session of that player is marked
   active, and its outputs are not written anywhere a live program reads. Observed play is an
   observation, not a label of correct play (CLAUDE.md).
5. **Separation tests**: ingestion code imports nothing from `app/interact` or the live app;
   coaching has no import path to capture; a test fails if either appears.

## Tests to write when this is built

- ingestion refuses a recording with no consent record;
- ingestion refuses a path that is a device, a stream URL or a file still being written;
- coaching refuses while a session is active, and works after it ends;
- the import-boundary test above.

## Out of scope (rule 4e, always)

Live capture of a running client, real-time suggestions, automated play or wagering, input to
another program, anything built to avoid a platform's detection.
