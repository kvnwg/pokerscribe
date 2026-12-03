# Stage S3: the normalization steps and the gate, measured apart (pre-registration)

`docs/research/CAPTURE_REQUIREMENTS.md`, section 9, S3: "Geometry alone, then the tone table,
then the gate, each measured against the one before. Each step earns its place: it lowers
confident errors or raises correct fields, paired; a step that doesn't is switched off."
Synthetic dataset A only; real photos re-check the verdict at S4. $0, this container.

Written in two parts, each before the runs it covers: part 1 before the pilot, part 2 after the
pilot and before the measured run. Nothing in part 1 changes after the pilot is seen.

## Part 1: design and pilot (written 3 Dec 2026, before the pilot)

**Code.** Branch `claude/camera-blur-s3` at `26e532b`; sha256 of the files that decide the
pictures, the steps and the statistics:

| File | sha256 |
| --- | --- |
| `app/tests/data/camera_profiles.json` | `af79d66d803c433b33bd299dd0ee451588c318f069791709ee3c6d9b16a3c64c` |
| `app/tests/camera_sim.py` | `16fdb4f88fe39ef46f340a3a4b6fce484018bcc166f2bbba9f70cb39c76306c4` |
| `app/capture/normalize.py` | `3343deaafd0489765ebf17c5558c4a3ce0e708098ce95217f606f5f7ae2dfeb8` |
| `tools/capture_channels.py` | `599a3f293059f4a7141e4fba150c9d7cabc6939b611896699392a9a5e9bf13aa` |
| `tools/capture_diag.py` | `dbb321f01e1ecaec4db8524fb1357df3d549667faea550dfcfe648ca9db79f27` |
| `tools/capture_stats.py` | `9b90a410aabebc34c712796a18de264cae01e40c20e4e503ff5947f628afa71b` |

**Arms.** Four, on the very same camera frames (same rig seed and frame numbers;
`test_s3_arms_see_the_same_frames_and_differ_only_by_their_step`):

| Arm | Channel | What the reader gets |
| --- | --- | --- |
| A | `camera:PROFILE:raw` | The camera's frame cut to the table's box: no straightening |
| G | `camera:PROFILE:geom` | Straightened from the chart's corners; no tone table; gate open |
| T | `camera:PROFILE:tone` | G with the chart's tone table; gate open |
| B | `camera:PROFILE` | T with the quality gate at its current thresholds |

Gate thresholds, frozen here (the `QualityGate` defaults, set at Stage 1): blur at most 3.0
screen pixels, glare share at most 0.02, exposure 0.03 to 0.85, corner residual at most 1.5,
age at most 1.0 s. Choosing thresholds on the risk-coverage curve is S2's work; S3 judges these.

**Profiles.** `phone-nominal` and `phone-hard`: all four arms. `bad` (every frame spoilt): T and B
only, for the gate. The HDMI/UVC profiles are left out: their geometry is a plain resize and they
have no tone table.

**Comparisons.** G against A, T against G, B against T, on each phone profile; B against T on
`bad`. Rates over all submitted fields (a refused picture is an empty read), paired by deal:
the difference in the incorrect rate (confident errors) and in the correct rate; the missing
rate reported.

**Sessions and deals.** A session is one seed: the deals (`--seed`) and the camera rig
(`--camera-seed`). Layouts rotate (`run_sessions.sh`): session i gets 3 of the 12 layouts,
numbers i, i + 4 and i + 8 (mod 12), so every 4 sessions cover all 12. A deal is one hand of one
layout. Every session runs every channel (`run_sessions.sh`), `--stability 0`, rapidocr.

**Pilot.** Seeds 1,308,001 to 1,308,012 (allocation `capture-s3-pilot`, development seeds):
12 sessions, 1 hand per layout, 3 layouts each (36 deals, about 540 pictures). Its use: the
variance components of every comparison (`tools/capture_stats.py --plan`), to size the measured
run; and a look at the gate's refusals. It decides nothing about the steps, and none of its
sessions is reused in the measured run.

**The verdict rule** (fixed now; applied in part 2 to the measured run only):

- *Geometry (G against A) and the tone table (T against G).* A step earns its place when both:
  - **benefit**, on at least one of the two phone profiles: the upper 98.75% bound of the
    difference in the incorrect rate is below 0, or the lower 98.75% bound of the difference in
    the correct rate is above 0 (98.75%: one-sided 95% shared over 2 profiles and 2 measures);
  - **no harm**, on both phone profiles: the upper 95% bound of the difference in the incorrect
    rate is at most +0.1 point, and the lower 95% bound of the difference in the correct rate is
    at least -0.5 point.
- *The gate (B against T).* It earns its place when all of:
  - **benefit**: on at least one of `phone-nominal`, `phone-hard` and `bad`, the upper 98.33%
    bound of the difference in the incorrect rate is below 0 (one-sided 95% over 3 profiles);
  - **no harm**: it refuses at most 5% of `phone-nominal`'s pictures (criterion 4), and on both
    phone profiles the upper 95% bound of the difference in the incorrect rate is at most +0.1
    point;
  - **coverage rule**: on every profile where it refuses at least 1% of the pictures, the
    pictures it refused carry a higher incorrect rate through T than the ones it accepted.
- A step that doesn't earn its place is switched off for synthetic dataset A, at these
  thresholds; S4 checks the verdict on real photos before anything in the app changes.

**Estimator.** `tools/capture_stats.py`: the cluster bootstrap over sessions, 10,000 resamples,
seed 1, the spread scaled by sqrt(S / (S - 1)); at least 10 sessions.

**Sizing rule for part 2.** From the pilot's variance components, the fewest sessions (rotating
as above, the same hands per layout) such that every no-harm comparison's planned SE is at most
0.04 point for the incorrect rate and 0.2 point for the correct rate (power 0.8 against the
0.1 and 0.5 tolerances when the true difference is 0), with at most 60 sessions (the
allocation). If that isn't reachable within 60 sessions, part 2 says which comparisons fall
short and what power they have.

### Amendment, 3 Dec 2026, before any pilot result was analysed

The first pilot launch was stopped after 2 of its 12 sessions. Checking those two showed that the
number of fields scored on a picture differs between arms: some fields exist only because
something was read (a false positive: an extra seat or an acting seat where none is; or a bet read
on `compact`, the one layout that doesn't draw bets). Rates over those counts would have different
denominators in the two arms of a pair, and `capture_stats` refused to pair them. The rates are
now per **truth field**: the fields an empty read is scored on (`tools/fieldscore.py`
`truth_keys`), the same on every channel. Correct and missing count those fields; incorrect counts
every confident error, false positives included. `capture_diag` writes each picture's truth fields
(`base`) and how many were correct (`correct_base`).

Nothing else changes: arms, profiles, seeds, rotation, verdict rule, estimator and sizing rule
are as above. The stopped launch's outputs are not used. New sha256:

| File | sha256 |
| --- | --- |
| `tools/capture_diag.py` | `1c34d08a6e5e3b484fbab49dc0c6f59ba9cbd549c9ec8afa48677bdd63a452bf` |
| `tools/capture_stats.py` | `760190405738e50a605841b46d663ef75f27683d8b52b05b09084f6c7a1a8ca3` |
| `tools/fieldscore.py` | `a083c64e099ce42941de4742bf0b49eda31ec853682b24724c1edb09259562f5` |

Seen in passing in those two sessions' summaries, and recorded so it can't be said to have shaped
the rule after the fact: on `phone-hard` the tone table lowered the correct share sharply. The
cause, from one frame: the chart's dark patches come back crushed together (the room's black level
and the lamp's veil), so the table stretches the dark end steeply and amplifies the noise in the
dark seat plates. The rule above was written before; it stands.

## Part 2: the measured run

Written after the pilot, before the measured run.
