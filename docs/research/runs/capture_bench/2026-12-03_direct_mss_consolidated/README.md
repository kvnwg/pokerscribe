# Direct against mss, rerun on the consolidated branch (3 Dec 2026)

The regression check for the camera consolidation (`CONSOLIDATION.md`): the same command as
`../2026-12-03_direct_mss/` (left unchanged), run on `claude/camera-consolidation` after the
camera channels, refused-picture scoring and the button row were added to `tools/capture_diag.py`
and `tools/fieldscore.py`. Same container type, Linux, Python 3.13.18, rapidocr.

```bash
xvfb-run -a python tools/capture_diag.py --channels direct,screen:mss --hands 6 --seed 1 --stability 1 --ocr rapidocr --out <dir>
```

Files: `report.md` (the tool's full report), `frames_direct.jsonl`, `frames_screen_mss.jsonl`.
The example pictures (4 MB) are not committed.

## Result: the finding holds

mss against the picture as drawn, field by field: **0 worse, 0 better, 25644 the same**, as in
the original. Matching the two channels' per-picture records: 0 of 840 pictures differ.

| | original, direct = mss | rerun, direct = mss |
| --- | ---: | ---: |
| fields checked | 25644 | 25644 |
| correct | 25465 (99.30%) | 25456 (99.27%) |
| incorrect | 2 | 2 |
| missing | 177 | 186 |
| complete states | 778/840 | 776/840 |
| mss acquire, median / p95 ms | 22.4 / 30.5 | 20.7 / 28.7 |
| stale grabs, pixel scale | 0, 1.000 x 1.000 | 0, 1.000 x 1.000 |

The new report lines (refused pictures, the button row) say nothing for screen channels except
the button row: 768 button fields per channel, 767 correct, 1 missing.

## The absolute figures moved by 9 missing fields

Against the original run, the same pictures (matched by layout and hand) differ in 10 of 840 on
both channels alike, all in fields that were or became **missing**; no field moved to or from
incorrect:

- unconfirmed hero cards ("not learned yet": the reader waits for the user to confirm a deck):
  pictures 291, 315 (tags), 421, 439 (avatars), 682 (levels), 752 (eight), 822 (lvtext);
- the pot not read: pictures 284, 295, 300 (tags).

Nothing that reads changed between the two runs: `app/recognition`, `app/vision`, `app/state`,
`app/poker`, `app/capture/grabber.py` and `app/tests/demo_table.py` are identical to the original
run's commit (40909b2). Each run uses a fresh folder for learned cards. Within each run the two
channels agree on every field, so whatever moves is fixed for a process and varies between
processes.

## Run-to-run variation: the machine, not the code

Checked on the first five layouts (wireframe to tags, 350 pictures, direct channel, the same
flags), where the original's first differences are:

| run in this container | pictures differing from this rerun | from the original file |
| --- | ---: | ---: |
| this branch, `PYTHONHASHSEED=0` | 0 | 5 |
| this branch, `PYTHONHASHSEED=0` again | 0 | 5 |
| this branch, `PYTHONHASHSEED=1` | 0 | 5 |
| the original run's own commit (40909b2) | 0 | 5 |

- On one machine the reader is deterministic: the same output with different hash seeds and on
  repeated runs.
- The original's own code, run here, gives this rerun's reads, not the committed original's.
  So the consolidation changed no read; the 9 fields come from the container the original ran
  in. This one: Intel Xeon @ 2.10GHz, 4 cores, rapidocr_onnxruntime 1.2.3, onnxruntime 1.29.0.
  The original did not record its CPU or package versions, so the exact cause (most likely the
  OCR model's floating-point results on a different CPU) can't be confirmed.
- The size: 9 of 25644 fields (0.04 pp), all between correct and missing, none incorrect, the
  same on both channels.

For the benchmark (R9, `CAPTURE_REQUIREMENTS.md`): a figure compared across runs needs the
machine and package versions recorded with it, and differences of this size between machines are
not a regression. Paired comparisons inside one run, as here, are unaffected.
