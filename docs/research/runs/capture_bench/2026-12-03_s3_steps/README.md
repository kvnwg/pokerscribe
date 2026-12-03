# Stage S3: the normalization steps and the gate, measured apart (results)

Pre-registration: `PREREG.md` (part 1 before the pilot, part 2 before this run). Synthetic
dataset A only, $0, this container. `docs/research/CAPTURE_REQUIREMENTS.md`, section 9, S3.

## Verdict, by the pre-registered rule

| Step | Verdict | What decided it |
| --- | --- | --- |
| Geometry (G against A) | **Does not earn its place**, by lack of precision | Clear benefit on `phone-hard` (+3.09 points correct, lower 98.75% bound +1.98). Fails one no-harm bound: on `phone-nominal` the upper 95% bound of the incorrect rate's difference is +0.12 point against +0.10, with the estimate itself at -0.01 (SE 0.08). Not harm: the run can't rule out a rise of 0.1 point. Part 2 foresaw this (power 0.13 at the pilot's SE) |
| Tone table (T against G) | **Does not earn its place**: harm | No benefit anywhere. Correct fields fall by 5.08 points on `phone-nominal` (95% bounds -6.73 to -3.36) and by 23.63 on `phone-hard` (-27.19 to -20.10); confident errors rise by 0.51 point on `phone-nominal` (+0.26 to +0.76) |
| Quality gate (B against T) | **Earns its place** | On `bad` it removes every confident error (-0.96 point, upper 98.33% bound -0.67); it refuses no picture on either phone profile, so it changes nothing there; the pictures it refuses on `bad` carry more errors through T than the ones it accepts (0.96% against 0.00%) |

Each condition with its bound: `measure/verdict.md` (from `verdict.py`, written and committed
before this run was analysed, tested on the pilot only). Full tables, with the variance
components: `measure/stats.md`, `measure/stats.json`.

The rule says a step that doesn't earn its place is switched off for synthetic dataset A at these
thresholds, and S4 checks the verdict on real photos before anything in the app changes. Nothing
in the app changes here.

## The run

Seeds 1,308,101 to 1,308,136 (`capture-s3-measure`), 36 sessions, 3 layouts each rotating over
all 12, 1 hand per layout: 108 deals, 1,325 pictures per channel, 44,194 truth fields per
channel, ten channels. The command and the analysis are part 2's, unchanged; the sha256 of every
file part 2 lists matched before the analysis.

Paired differences, first arm minus second, in points (bootstrap SE over sessions):

| Comparison | correct | incorrect | missing |
| --- | ---: | ---: | ---: |
| `phone-nominal`, G against A | +0.20 (0.35) | -0.01 (0.08) | -0.18 (0.33) |
| `phone-nominal`, T against G | -5.08 (1.03) | +0.51 (0.15) | +4.59 (0.95) |
| `phone-nominal`, B against T | 0 (no picture refused) | 0 | 0 |
| `phone-hard`, G against A | +3.09 (0.50) | -0.32 (0.19) | -2.75 (0.55) |
| `phone-hard`, T against G | -23.63 (2.16) | -0.07 (0.27) | +23.73 (2.25) |
| `phone-hard`, B against T | 0 (no picture refused) | 0 | 0 |
| `bad`, B against T | -10.69 (0.46; 1,311 of 1,325 refused) | -0.96 (0.13) | +11.64 (0.50) |

The rates themselves (correct / incorrect / missing, percent of truth fields):

| Profile | A, raw | G, geometry | T, geometry and tone | B, full |
| --- | --- | --- | --- | --- |
| `phone-nominal` | 94.33 / 1.29 / 4.43 | 94.52 / 1.27 / 4.25 | 89.44 / 1.79 / 8.85 | 89.44 / 1.79 / 8.85 |
| `phone-hard` | 70.44 / 3.32 / 26.27 | 73.52 / 2.99 / 23.52 | 49.89 / 2.92 / 47.25 | 49.89 / 2.92 / 47.25 |
| `bad` | | | 24.78 / 0.96 / 74.26 | 14.09 / 0.00 / 85.91 |

(On `bad` the full path's 14.09% correct is the fields an empty read gets right: no bet, not the
hero's turn.)

**Interruption.** The container restarted at 11:38 UTC with 12 sessions done; the same command
resumed at 15:08 (`run_sessions.sh` skips finished sessions and redoes the rest from scratch: the
three in flight, 1,308,112, 1,308,114 and 1,308,115, ran again in full). Every session ran on one
machine from start to end, so every paired difference is within one machine; the 12 sessions
before the restart and the 24 after may have run on different hosts of the same type. Nothing
was looked at between the two.

**Records.** `measure/session_*/`: each session's report and its per-picture records
(`frames_*.jsonl.gz`); `measure/sessions.txt`, the layouts each session drew. Recomputing the
statistics from these committed records gives the same JSON, figure for figure.

## What it means

**The tone table hurts**, on both phone profiles, and a lot on `phone-hard`. The cause, seen in
the pilot and unchanged: the chart's dark patches come back crushed together (the room's black
level and the lamp's veil), so the table, fitted through them, stretches the dark end steeply and
turns the noise in the dark seat plates into misreads and unreadable plates. The missing rate
carries most of the loss (+23.7 points on `phone-hard`). Candidate fix, for a later run with its
own pre-registration: a tone table whose slope is capped (or fitted only where the chart's patches
are separated by more than the noise), checked against G the same way.

**Geometry helps where the camera is tilted** (`phone-hard`: +3.09 correct, -0.32 confident
errors) and does nothing measurable square on (`phone-nominal`: +0.20 correct, -0.01 confident
errors). It fails the rule only because the no-harm bound on `phone-nominal`'s confident errors
is 0.02 point too wide. To decide it on precision alone (power 0.8 if the true difference is 0)
the SE would have to be about 0.04 point: about 160 sessions at this run's spread, roughly 27
hours of this container. Whether to apply the rule as written for dataset A, run that
confirmation, or accept geometry on this evidence is the manager's and Kevin's call.
Deferred (3 Dec 2026): Kevin suspended camera and OCR development the same day to focus on the
engine, so there is no confirmation run, and the geometry decision waits until the track is
reactivated.

**The gate does its job on spoilt frames and nothing else.** At the frozen thresholds it refuses
none of the phone profiles' 2,650 pictures and 99% of `bad`'s. On `bad` it trades 10.7 points of
correct fields for the last 0.96 point of confident errors; whether a lower bar buys a better
trade is S2's risk-coverage work, which chooses the thresholds.

**Where the remaining errors are.** With geometry alone, `phone-nominal` reads 94.5% of fields
correctly with 1.3% confident errors; `phone-hard` 73.5% with 3.0%. Geometry moves the confident
errors by a third of a point at most and the gate not at all on the phone profiles, so most of
them come from the reader on degraded pictures, not from normalization: S2's per-field tables (`session_*/report.md`) are the place to find them.

## The pilot

`pilot/`: 12 sessions on development seeds, which sized this run and decided nothing (PREREG,
part 2). Its estimates agree with this run's in sign and rough size, with one exception: the tone
table's effect on `phone-hard`'s confident errors (+0.88, SE 0.35, in the pilot; -0.07, SE 0.27,
here); its incorrect-rate SEs were wider than this run's (0.27 against 0.08 for G against A on
`phone-nominal`), so part 2's power figures were pessimistic.
