# Capture benchmark: direct against mss (3 Dec 2026)

R9, R13, R15 and R16 in `docs/research/CAPTURE_REQUIREMENTS.md`, screen channels only (the camera
arm is blocked). Same pictures through both channels: the local simulator's tables, the hero
playing the true table's instruction.

Command (Linux session, Xvfb, text reader rapidocr):

```bash
.venv/bin/python tools/capture_diag.py --channels direct,screen:mss --hands 6 --seed 1 --stability 1 --out <dir>
```

12 layouts, 6 hands each, 6 players, seed 1: 840 pictures per channel. Files: `report.md` (the
tool's full report), `frames_direct.jsonl`, `frames_screen_mss.jsonl` (one line per picture). The
example pictures the report names (4 MB) are not committed; the command above rebuilds them.

## Results

| | direct | mss |
| --- | ---: | ---: |
| fields checked | 25644 | 25644 |
| correct | 99.30% | 99.30% |
| incorrect | 2 (0.01%) | 2 (0.01%) |
| missing | 177 (0.69%) | 177 (0.69%) |
| complete states (every field correct) | 778/840 (92.62%) | 778/840 (92.62%) |
| acquire (show, grab until fresh), median / p95 ms | none | 22.4 / 30.5 |
| read, median / p95 / p99 ms | 821 / 1150 / 2088 | 850 / 1192 / 1597 |
| end to end, median / p95 / p99 ms | 821 / 1150 / 2088 | 874 / 1217 / 1619 |
| CPU per picture (capture and read), median ms | 2810 | 2934 |

mss against the picture as drawn, field by field: 0 worse, 0 better, 25644 the same. 840 grabs,
0 stale grabs, every grab fresh in time, pixel scale 1.000 x 1.000. Peak memory of the whole
process: 668 MB.

Where the 179 wrong or missing fields per channel start (the same on both):

| Source | fields per channel |
| --- | ---: |
| capture | 0 |
| layout | 4 |
| character recognition | 0 |
| parsing / assembly | 0 |
| card recognition | 0 |
| hero card not learned yet (a guess shown as such) | 150 |
| reader, not isolated (bet 6, position 5, pot 4, acting seat 10) | 25 |

## What it shows

- mss adds nothing wrong: the same fields fail as on the picture handed over directly, and the
  failures start in the reader, never in capture. Capture costs about 22 ms median, 31 ms p95.
- The complete-state figure (92.6%) is held down mostly by the hero's cards on a layout's first
  hands, before their templates are learned (150 of 179 per channel). These are reported as
  guesses, not as wrong values.
- Of the rest, 25 are in the reader with the stage not isolated: acting seat (10), bet (6),
  position (5), pot (4). Examples are in the report.
- End to end is dominated by the reader's OCR step (median about 630 ms of about 850 ms).
- Stability (one extra read of each mss picture): 1417 of 25354 fields differ (bet 1228, pot 189).
  As built, the extra read runs without the hand memory while the first read has it, so this
  measures how much bet and pot lean on the memory, not capture noise (the grab itself matched
  the drawn picture on every field). Not yet a clean frame-stability figure.

## Recommendations from the measured failures

1. Keep mss as the screen backend (R1): no loss against direct, low capture time.
2. Reader work, not capture work, moves the complete-state figure: first the hero cards before
   learning (150 of 179), then the 25 unisolated reader misses (acting seat first).
3. OCR time is the latency to cut, not capture.
4. Make the stability read compare like with like (both reads with or both without the hand
   memory) before using it as the R9 frame-stability figure.

Not measured here: the camera arm (blocked), and Apple Vision on the Mac (this ran rapidocr on
Linux).
