# Capture requirements (R1 to R16) and the camera plan

> **SUSPENDED (Kevin, 3 Dec 2026).** Camera, OCR and image-recognition development is paused while
> the project focuses on the strategy engine (`ROADMAP.md`). This plan, the code, the committed
> test results, the research findings and every operating safeguard (rule 4, the permanent
> restrictions, the sandbox safeguards in section 11, and `AUTHORIZATION.md`) are preserved as a
> legacy reference. Nothing here is deleted, and the recognizer stays decoupled from the engine.
> Inactive milestones are archived in place. Resume only if Kevin reactivates the track.

This is the one authoritative plan for camera capture: a phone camera or an HDMI/UVC device
feeding the reader PokerScribe already has. Two camera branches were consolidated into it on
3 Dec 2026 (Kevin approved; the audit is `runs/capture_bench/CONSOLIDATION.md`). `CAMERA.md` is
now a pointer here.

Contents:
1. Kevin's requirements R1 to R16, with their status.
2. Scope and authorization: what is open now, and what waits.
3. The design: one pipeline, one scorer.
4. Datasets, configurations and the degradation set.
5. The input types compared.
6. Metrics.
7. Statistics.
8. Acceptance criteria, and the rule for accuracy against coverage.
9. The stages, each with its go/no-go.
10. The regression list.
11. Sandbox safeguards, for the approved environment.
12. Blockers, and next steps by priority.
13. The standalone live camera OCR diagnostic (C1 to C6, A1 to A4).

Status words: completed, partially completed, in progress, blocked, unimplemented. A blocked
requirement stays here as written; its reason is given once.

## 1. Kevin's requirements (3 Dec 2026)

Kevin's requirements for an iPhone (Continuity Camera) capture backend and its benchmark, kept
as written. The status was updated at the consolidation: live camera work on our own demo table
and 247 Free Poker is no longer blocked (section 2).

| # | Requirement | Status | Notes |
| --- | --- | --- | --- |
| R1 | Preserve mss as an alternative capture backend | completed | `app/capture/grabber.py` and `ScreenSource` unchanged, and still the default (`Settings.capture_backend = "screen"`). The benchmark's screen channel uses it (`tools/capture_channels.py`) |
| R2 | Investigate Continuity Camera compatibility with the Python architecture | partially completed | Finding: it is a standard AVFoundation video device, which OpenCV and PyObjC can open. `UvcBackend` (`app/capture/camera.py`) opens such a device through `cv2.VideoCapture`; tested with a stand-in device, not yet on the iPhone. `tools/camera_ocr` has opened the iPhone through Continuity Camera on Kevin's Mac |
| R3 | Continuous frame acquisition (camera) | in progress | `CameraSource` with `UvcBackend` (a device), `FileBackend` (saved images, video) and `ArrayBackend` (memory); the app's watch mode reads it when `Settings.capture_backend` is `camera` or `file`. Not yet run on a real device; `tools/camera_ocr`'s newest-frame slot is the pattern for a live loop |
| R4 | Account for perspective, glare, moiré, exposure, focus | in progress | `FrameNormalizer` (`app/capture/normalize.py`): screen corners from the calibration chart, a homography warp, a per-channel tone table. Moiré, glare and focus are measured and gated, not corrected. Each modelled in `app/tests/camera_sim.py`. Measured on synthetic images only; the reader itself is not changed for the camera (R13, R14) |
| R5 | Camera calibration and frame health checks | in progress | Calibration: the chart shown full screen once gives the corners (sub-pixel) and the tone table (`Calibration`), now saved to `camera_calibration_path()` with metadata (schema version, timestamp, desktop size, rig/table id) and `Calibration.validate(frame)` (size mismatch, residual, staleness). `check_camera_moved` re-fits the screen and flags a nudge (tolerance 6 px, chosen on development seeds). Several tables each calibrated independently (`CalibrationStore`, `camera_sim.calibrate_tables`). Health: `FrameQuality` (blur width, glare share, exposure, corner residual, age) on every frame. Screen channel: pixel scale and a frame code for freshness. Thresholds are Stage 1's; frozen at Stage 2's pre-registration. Calibration accuracy, before/after recognition and latency: `runs/capture_bench/2026-12-03_calibration/` |
| R6 | Reject unreliable frames rather than guess | partially completed | Camera frames: `QualityGate` refuses blurred, glared, too dark or bright, badly fitted or old frames; the reader never sees them ("Camera frame unusable: blurred"). Screen channel: stale grabs never read. Saved photos: used only with exactly one fixture's four markers, fitting. Thresholds not yet set on measurement. In every benchmark a refused picture still counts (section 8) |
| R7 | Handle camera disconnections gracefully | in progress | No device, or a failed read, raises `CameraUnavailable` (a `CaptureError`): the app shows it and keeps the last state; tested with no device and a stand-in device. Reconnecting after a loss is not built or tested on a device |
| R8 | Capture layer independent of recognition | completed | Channels and sources return pictures only; scoring and reading are separate. A test asserts the import directions both ways (`app/tests/test_camera.py`) |
| R9 | Benchmark: full-state accuracy, field accuracy, end-to-end latency, frame stability, CPU and memory | in progress | `tools/capture_diag.py` for every channel (direct, mss, simulated cameras); run of 3 Dec 2026 for direct and mss (`runs/capture_bench/2026-12-03_direct_mss/`). Saved photos: `tools/camera_bench.py`. Frame stability not yet clean (the extra read lacks the hand memory). On a real camera: not yet measured |
| R10 | Inspect the repo: reuse, changes, dependencies | completed | No new dependencies. Reused: `tools/selftest.py` simulator and reader, `app/capture` |
| R11 | Architecture, plan and risks before code | completed | Given in the session before coding; this file now holds the plan |
| R12 | Proof of concept with a diagnostic interface | in progress | `tools/capture_diag.py --gui`: channels and screens, picture, values, expected, confidence, outcome, latency, cumulative accuracy; camera channels included. Camera device list: `tools/camera_ocr --list`. A live device feed in the diagnostic is not built |
| R13 | Same cases through mss and the camera | in progress | mss: identical to direct on all 25,644 fields. Simulated camera: the same pictures through `camera:PROFILE` channels and `camera_bench synth`, read and scored exactly as screen pictures. Saved marker-framed images: `tools/camera_bench.py`. Free-form saved photos (no markers): `tools/camera_photo_bench.py` with a manual ground-truth label per image (`tools/camera_labels.py`), the R13 fields scored by the one scorer before vs on normalization and by glare/blur bucket; a committed example set from our own demo table runs in CI. Waiting for the first iPhone run |
| R14 | Don't modify the OCR engine before a camera baseline | completed | The OCR engine and the reader are untouched |
| R15 | Find where failures start | in progress | Capture, layout, character recognition, parsing, card recognition; other fields "not isolated" (`capture_diag`). Saved photos: each camera failure split into right through mss (capture) or also wrong through mss |
| R16 | Benchmark report with recommendations from measured failures | in progress | Direct and mss: `runs/capture_bench/2026-12-03_direct_mss/README.md`. Calibration (corner error, before/after recognition, latency): `runs/capture_bench/2026-12-03_calibration/README.md`. Camera paired runs: after Stage S2 and the first iPhone run |

Separate deliverable, not counted toward R1 to R16: a recorded-video benchmark (empirical optical
samples of the local simulator replayed offline), proposed 3 Dec 2026, not started.

## 2. Scope and authorization

The record is `AUTHORIZATION.md`. Its status decides what is open; this section applies it to
camera work without widening it.

Two kinds of camera work are kept apart (Kevin, 3 Dec 2026):
- **Saved-image recognition benchmarking**: camera images saved first, imported afterwards by a
  standalone benchmark utility and read by the unchanged reader beside the mss reference
  (`tools/camera_bench.py`).
- **Live camera integration**: PokerScribe (or a tool for it) opening the camera and feeding its
  frames to the reader continuously (`CameraSource`, the app's watch mode, `tools/camera_ocr`).

Both are open now on the inputs below; the restrictions after them apply to both.

- **Open now: generic camera research.** Building and measuring the camera path on our own demo
  table, on 247 Free Poker, and on saved images of them: synthetic images, phone photos and
  videos, HDMI/UVC recordings, and live camera capture of those tables. These are rule 4's
  authorized test inputs (`docs/research/README.md`) and are not operator-specific. The earlier
  "blocked: an assistant restriction" on live camera acquisition is withdrawn: live capture of
  our own demo table and of 247 is the same kind of input as the screen capture the project
  already uses.
- **Restricted until `AUTHORIZATION.md` is operative** (verified, credentials and environment
  issued). These wait, and nothing else does:
  - **R-a.** Capturing the GGPoker client in any form (camera, HDMI, still pictures), on any
    account.
  - **R-b.** Calibrating to GGPoker's interface: layout geometry, card and font templates, and
    `pot_includes_bets` and other site settings learned from its pictures.
  - **R-c.** The values in the sandbox's local profile (the designated test-account names, the
    environment's identity).
  - **R-d.** End-to-end evaluation inside the approved environment (Stage S7's second half).
- **Always out of scope (permanent operating restrictions, never conditional):** public
  real-money games and any live decision advice on hands where real third-party money is at stake;
  acting in any poker client (clicks or keys; `app/interact/` keeps no system pointer or keyboard
  backend); anything that hides the tool or evades detection; new OCR engines, models or services,
  or a camera-only fork of recognition.
- **Two kinds of limit, kept apart (3 Dec 2026).** R-a to R-d are *conditional* deliverables, not
  inherent prohibitions: they are ordinary engineering (capturing an interface, learning its
  templates, storing profile values, end-to-end eval) whose single dependency is access to the
  GGPoker client, which is gated on `AUTHORIZATION.md` being operative. They are recorded as
  required project deliverables with that dependency named, not as forbidden activities. The
  permanent list above is different: it holds regardless of any verification. Each activity is
  judged by its own inputs and outputs, so restrictions on one do not extend to unrelated ones:
  calibration, perspective normalization, OCR and offline benchmarking **on our own tables / 247 /
  synthetic** carry none of the R-a to R-d or permanent restrictions.
- **What proceeds now toward R-b and R-c (site-neutral scaffolding).** The generic, GGPoker-free
  parts are open and built on our own fixtures: the site-profile *mechanism* (section 11), the
  calibration and template-learning *tooling* validated against our own demo table as a stand-in
  interface, the operator-profile *schema and loader*, and operator-integration *documentation*
  (how a profile is built, loaded and gated). Only the population of a profile from GGPoker's own
  pictures and the GGPoker-specific values (R-b templates, R-c account/environment identity) wait
  on R-a. The operative flip that unlocks R-a is tracked in `AUTHORIZATION.md`.
- **Operator-provided offline research dataset (a distinct deliverable, 3 Dec 2026).** A static,
  officially released labeled image dataset is assessed separately from live-environment
  authorization and does **not** require the operative record or any live-environment verification
  (it never interacts with an environment). It may be used for offline recognition evaluation when
  all of the following hold:
  1. **Verifiable official release.** Published or distributed by the operator (GGPoker / NSUS)
     through a channel this session can independently locate and attribute: an official operator
     domain, or a recognized dataset/academic host that names the operator as the publisher. Not a
     private handoff of files asserted to be official (that is the unverifiable-provenance problem,
     and collapses back to R-a).
  2. **A readable license / terms** that permit the use made of it: offline research evaluation;
     model training only if the license permits it and only if OCR-training scope is separately
     opened (R14, section 2).
  3. **No unresolved third-party personal data.** It is the operator's to release, and other
     players' personal / account data is covered by that license.
  4. **Static and self-contained.** Images and labels only; no live component.
  Such a dataset is not R-a: R-a is this project capturing the client; an operator's own release is
  not our capture. Restrictions that still apply: no live capture, gameplay or strategic advice
  using it; external-validity reporting (its accuracy is for that dataset's domain only); license
  compliance; and the data, and any operator-identifying or personal content, are not committed to
  this public repo (large data stays outside the repo).
- **Environment identity can't be established from pixels.** A hero name read from the table
  that matches a designated test account is necessary, not sufficient: the same name, a copy of
  the client or a recording all look the same to a camera. The software can't verify where it
  is. So a live session with an operator profile also needs Kevin's written attestation for
  that session (date, environment, accounts), recorded in the local sandbox profile, outside
  the repository (section 11).
- **Nothing stays blocked for a reason of the engineering side's own.** One line for Kevin: the
  camera path gets no permission the screen path lacks, so on 247 it stands exactly where the
  screen path stands today under rule 4.

## 3. The design: one pipeline, one scorer

```
camera device / saved images / video / simulated camera
   |
   v
CameraSource (app/capture/camera.py)          capture: knows cameras and pictures, nothing about poker
   -> FrameNormalizer (app/capture/normalize.py): chart corners, homography warp, tone table
   -> FrameQuality and QualityGate: blur, glare, exposure, corner residual, age; refuse or pass
   |
   v
TableRecognizer (unchanged: the same CardRecognizer, the same OCR from app/vision/ocr.create_engine)
   -> tracker -> advice (unchanged)
```

ScreenSource (mss) is unchanged and stays the default. The benchmark side:

| Tool | What it does |
| --- | --- |
| `tools/capture_channels.py` | How a drawn picture reaches the reader: `direct`, `screen:mss`, `camera:PROFILE` (configuration B), `camera:PROFILE:raw` (configuration A) |
| `tools/fieldscore.py` | The one scorer: every field correct, incorrect (confident and wrong) or missing; false positives apart; a picture nobody read is an empty read; the button reported |
| `tools/selftest.py [--camera PROFILE]` | The self-test's tables through any channel, with its own mistake counts and the instruction check |
| `tools/capture_diag.py` | Each channel paired with the read as drawn, picture by picture; where failures start; latency, CPU, memory, stability |
| `tools/camera_bench.py` | Saved photos: fixtures framed by markers, the mss reference, the import, four sources; `synth` makes simulated photos that go through the identical import |
| `tools/camera_photo_bench.py` | Free-form saved photos (no markers): a manual ground-truth label per image (`tools/camera_labels.py`), read through the identical normalizer and reader, scored before vs on normalization and by glare/blur bucket. `generate` makes a committed example set from our own demo table |
| `tools/calibration_bench.py` | The calibration acceptance check (`check`: does the reader still read a normalized table?) and the calibration report (`report`: corner error, before/after accuracy, per-step latency) |
| `app/tests/camera_sim.py` | The simulated cameras; profiles in `app/tests/data/camera_profiles.json`; `calibrate_tables` for several tables at once |
| `app/capture/calibration_store.py` | A `Calibration` per table/screen id, with `validate` and the camera-moved check (`app/capture/normalize.check_camera_moved`) |

Simulated and real images go through the same `TableRecognizer`, the same settings and the same
scorer. Outcome names: "correct, incorrect, missing" everywhere. (`CAMERA.md` called them
"right, wrong, UNKNOWN": the same things.)

## 4. Datasets, configurations and the degradation set

**Datasets.** Kept apart, each with its job:

| Dataset | What | Used for | Never used for |
| --- | --- | --- | --- |
| A, synthetic | The self-test's tables through `camera_sim` (channels, or `camera_bench synth`), seeded. Development seeds and measurement seeds are separate blocks in `seeds.json` | Thresholds and the power pilot (development seeds); the paired gate (measurement seeds) | Tuning on measurement seeds |
| B, real photos | iPhone photos and videos of `camera_bench` fixtures shown on the Mac (`runs/capture_bench/CAMERA_IMAGES.md`); later HDMI/UVC recordings where the client runs on another device; 247 with hand labels | The synthetic-to-real gap; tuning, if it is ever needed | The held-out verdict |
| C, held out | Real photos from a separate session (another day, mount and light), fixtures from a seed never used before | Stage S6's verdict, once | Anything before S6 |

**Configurations.**
- **A, unmodified.** The camera's own pixels, cut to the table's box. `camera:PROFILE:raw`;
  `camera (cropped)` in `camera_bench`.
- **B, normalized.** Geometry flattened (chart corners or markers), the tone table, the quality
  gate. `camera:PROFILE`; `camera (straightened)` in `camera_bench` (markers, no tone table).
- **C, camera-adapted.** Changes inside the shared reader for camera pictures. Built only if A
  and B show it is needed (Stage S5), and only under the no-regression rule. Not built.

**The degradation set, smaller first.** Modelled now: perspective (yaw, pitch, roll, offset,
stand jitter), lens (radial distortion), blur (defocus, motion), noise (shot and read), exposure
(and flicker), white balance (colour cast), glare (a lamp's reflection), JPEG and MJPEG (with
4:2:2 and 4:2:0 chroma for HDMI/UVC), moiré (sub-pixel stripes), vignetting. **Not yet
modelled: spatially varying blur** (focus falling off across a tilted screen); it is added
before S2's pre-registration. Added only when the measured synthetic-to-real gap points to
them: rolling shutter, refresh banding, finer sub-pixel effects, phone sharpening and
denoising, occlusion, unseen combinations. Every fixture's seed and drawn parameters are
recorded (`CaptureInfo.params`, `params.jsonl` from `synth`, the profiles file's sha256).

## 5. The input types compared

| Input | When it matters | What it adds over mss |
| --- | --- | --- |
| mss (screen capture) | PokerScribe runs on the machine that shows the client | The reference: the exact pixels (identical to the picture as drawn on 25,644 fields) |
| HDMI/UVC device | Only when the client runs on a different device than PokerScribe | Nothing on the same Mac: the same pixels, scaled, chroma-subsampled and compressed. Only losses |
| Phone camera | When the client runs on a device PokerScribe can't capture (another computer, a tablet, a locked-down environment) | Optics, geometry and compression losses; the only option there |

The development order follows measurement: synthetic first (done), then phone photos of the
demo table (dataset B), then HDMI/UVC only if a different-device setup is the target.

## 6. Metrics

Every figure is over **all submitted pictures**, not only accepted ones; a picture that wasn't
read is an empty read. Reported per field, per category and overall, by profile and by
degradation type and severity:
- correct; **incorrect (confident wrong)** and **missing**, counted apart; false positives
  apart from misreads;
- acceptance and refusal rates, refusals by reason;
- full-state accuracy (every field correct);
- calibration: the reader's confidence on correct against incorrect fields (reliability and
  whether confidence separates them);
- latency (capture, each camera step, the read, end to end; p50, p95), CPU and memory;
- the decision engine against the fixture truth: the instruction from the camera's read against
  the instruction from the true table (the self-test's "same instruction as from the true
  table"), and against the screen path's. The engine is not modified to raise agreement.

**The R13 field list** and where each is scored (`fieldscore`): hero cards (`hero rank`, `hero
suit`), board (`board rank`, `board suit`, `board count`), ranks and suits apart, stacks, bets,
pot, button (the button seat's `position`, its own row), positions, acting seat, whose turn
(`hero to act`), and the amount to call.

**External validity (the domain gap), 3 Dec 2026.** Every accuracy figure in this plan is valid
only for the domains it is measured on: our own demo table, 247 Free Poker, and the synthetic
`camera_sim` set. These do not reproduce the full visual complexity of commercial poker clients
(rendering variants, themes, anti-aliasing, animations, overlays, motion), so a benchmark here is
**not** evidence of recognition accuracy on any commercial client, GGPoker included. Reports state
this limit explicitly and never present success on our own data as commercial-client accuracy.
Measuring commercial-client accuracy requires authorized commercial-client data (gated: R-a and
the `AUTHORIZATION.md` record); until such data is authorized and available, commercial-client
external validity is **unmeasured** and is reported as a known limitation, not extrapolated from
the synthetic-to-real gap on our own tables. This is a dataset/external-validity question (what the
numbers generalize to) and is assessed separately from operational deployment, whose restrictions
are the permanent list and R-a to R-d in section 2; the two are different risks and are not
conflated.

## 7. Statistics

- **The unit is the deal.** Pictures in a hand share cards, stacks and the reader's hand
  memory, and fields in a picture share its quality, so neither pictures nor fields are
  independent. Clusters, outermost first: session (a camera rig seed, or a real recording
  session), deal, picture. Field counts are summed per deal.
- **Pairing at the deal level.** Every deal is read through the screen path and the camera path;
  the statistic is the per-deal difference (camera minus screen) in each rate, weighted by the
  deal's field count.
- **Estimator.** A two-stage cluster bootstrap (sessions, then deals within them), 10,000
  resamples, percentile intervals; one-sided 95% bounds for the criteria. When the camera's
  extra confident errors are zero, the bound is the rule of three on the effective sample
  (fields divided by the design effect measured in the pilot).
- **Power analysis first.** A pilot on development seeds estimates the variance components
  (between sessions, between deals) of each paired difference. The pre-registration then fixes
  the number of sessions and deals so that, if the true difference is zero, each bound clears
  its tolerance with power 0.8. For the 0.1-point confident-wrong tolerance this needs the
  standard error of the paired difference at or below 0.04 points (0.1 / (1.645 + 0.842)). The
  2,000 pictures `CAMERA.md` proposed is a floor, not the answer.
- **Pre-registration** before every measured run, in `experiments.md`: seeds (registered in
  `seeds.json`), profiles and the profiles file's sha256, gate thresholds, estimator, criteria.
  Thresholds are never moved after results are seen.
- **Real photos** (datasets B and C) get their own confident-wrong tolerance, looser than the
  synthetic one, set by a power analysis on dataset B before the held-out run: a phone session
  yields hundreds of fixtures, not thousands.

## 8. Acceptance criteria, and accuracy against coverage

One set, reconciling `CAMERA.md`'s pass marks with R1 to R16. Thresholds as proposed; each is
fixed in the pre-registration of the run it judges.

1. **No new confident errors.** Synthetic, `uvc-clean` and `phone-nominal`: the upper 95% bound
   of the paired difference in the incorrect rate (camera minus screen), over all submitted
   pictures, is at most +0.1 percentage point, with the deals the power analysis asks for. Real
   photos: their own tolerance (section 7).
2. **Accuracy.** The lower 95% bound of the paired difference in the correct rate, over all
   submitted fields: at least -0.5 points on `uvc-clean`, -2.0 on `phone-nominal`. `uvc-mjpeg`
   and `phone-hard` are reported, not gated.
3. **The instruction.** Over all submitted hero decisions (a refused picture on the hero's turn
   counts as no match), the camera path's instruction equals the screen path's on at least 99%
   on `uvc-clean` and 97% on `phone-nominal`, the interval reported. Every mismatch is saved
   with both pictures.
4. **The quality gate.** It refuses at most 5% of `phone-nominal` pictures and at least 95% of
   the `bad` profile's. On the pictures it accepts, criterion 1 holds.
5. **No recognition regressions.** Any change to `app/recognition/` or `app/vision/` leaves the
   screen-path self-test's per-field counts unchanged or better, every existing test passing,
   `tools/replay_reads.py` giving the same instructions, and the direct-against-mss result
   identical (section 10).
6. **Latency.** Normalization p95 at most 50 ms for a 1080p frame on Kevin's M3; the camera
   path's frame-to-instruction p95 at most the screen path's plus 100 ms. Measured, not
   estimated; the container's figures are a proxy.
7. **Saved real photos.** The same report; criteria 1 to 3 met on the demo-table photos with
   the real-photo tolerance; 247 reported (its labels are few).

**The rule for accuracy against coverage.** Coverage (the share of submitted pictures read) and
accuracy (correct over all submitted fields) are reported together, never accuracy over the
accepted pictures alone; that figure is given beside, for diagnosis. A refusal counts as
missing, so a path can't pass by refusing. The gate may refuse a class of frames only if, on the
development seeds, those frames carry more confident errors than the accepted ones: refusing
must buy fewer confident errors, not a better-looking figure. Its thresholds are chosen on the
development seeds' risk-coverage curve (confident errors on accepted pictures against coverage)
as the highest coverage at which criterion 1 holds, then frozen.

## 9. The stages, each with its go/no-go

| Stage | What | Go when | Status |
| --- | --- | --- | --- |
| S0, audit | Both branches compared, one plan | `CONSOLIDATION.md`; one scorer, one plan | Done |
| S1, generator | `camera_sim`, five profiles, `synth`, channels | Unit tests pass; every fixture seeded and its parameters recorded; the smaller degradation set complete | Built; spatially varying blur missing |
| S2, paired benchmarks | Dataset A: power pilot (development seeds), pre-registration, the paired run on measurement seeds, configurations A and B | Criteria 1 to 4 on synthetic; criterion 6 measured | Not started |
| S3, normalization and quality apart | Geometry alone, then the tone table, then the gate, each measured against the one before | Each step earns its place: it lowers confident errors or raises correct fields, paired; a step that doesn't is switched off | Not started |
| S4, the synthetic-to-real gap | Dataset B against synthetic at the matched profile, field by field | The gap is measured and explained; extra degradations added only where it points | Waiting for the iPhone run |
| S5, adaptation, only if needed | Configuration C inside the shared pipeline | A and B fail on real photos, the gap points to a reader change, and the change passes the no-regression rule | Not needed yet |
| S6, held-out validation | Dataset C, once, pre-registered, with the real-photo tolerance set beforehand | Criteria 1 to 3 and 7 | Not started |
| S7, sandbox readiness | The generic site-profile mechanism and the sandbox gate (section 11); then R-a to R-d when operative | Every refusal case tested; no site-specific values in the repository; then the record operative | Generic part not started; operator part restricted |

A stage that fails stops the next one; the report says which field or profile failed and why,
and the fix goes into the shared pipeline under criterion 5, or the stage is reported to the
manager.

## 10. The regression list

Every change to capture, recognition or the benchmark tools passes all of these:
- the full Python suite as `python.yml` runs it (Xvfb, the Qt libraries, Tesseract, the fonts,
  the Rust engine built), nothing skipped;
- the Rust tests when anything in `engine/` changes;
- `tools/selftest.py --layouts wireframe,green --hands 12 --seed 1` on the screen path: the same
  counts as on `main`;
- `tools/replay_reads.py` over the saved-read fixtures: the same instructions;
- `tools/capture_diag.py --channels direct,screen:mss --hands 6 --seed 1`: mss identical to
  direct on every field (25,644 at 3 Dec 2026);
- the import-direction test (`app/tests/test_camera.py`): recognition never imports the camera,
  capture never imports recognition, strategy, the UI or `app/interact`;
- mss stays the default (`Settings` test).

## 11. Sandbox safeguards, for the approved environment

Moved here from `CAMERA.md` (Stage 3 there). Generic, site-neutral code, tested on our own
fixtures; the operator-specific values wait for R-c.

- **A site-profile mechanism.** Per-site settings in a data file the recognizer loads; no site's
  name in code. Today's behaviour becomes the "generic" profile, bit for bit, which the
  regression list checks. A GGPoker profile is written only under R-b.
- **The sandbox gate** (`app/capture/sandbox.py`, not built):
  1. **Off by default.** Live camera mode for an operator profile runs only when a local file
     outside the repository, `~/.config/pokerscribe/sandbox.toml`, names the profile, the
     designated test-account names, an expiry date, and **Kevin's written attestation for the
     session** (date, environment, accounts). No file, past expiry, or no attestation for the
     session: the camera works only with saved images and the generic profile.
  2. **An account match on every decision.** The hero's name read from the table must match a
     designated test account. If it doesn't, or isn't read, no instruction is shown ("not a
     designated testing account") and the frame isn't stored. The match is necessary, not
     sufficient (section 2).
  3. **A session banner and an audit log.** A visible "Testing environment session" banner, and
     a local log of each session: start, end, profile, frames read, instructions shown, gate
     refusals, the attestation's reference. It never contains credentials.
  4. **Nothing that acts or hides.** No input backend (the existing test enforces it); nothing
     that hides the tool or its window; a test asserts the camera mode has no window-hiding
     path. The screen path's `hide_window_on_capture` keeps our own window out of our own
     capture, and the camera never needs it.
  5. **The record comes first.** The gate's documentation and error text point to
     `AUTHORIZATION.md`; widening a profile's scope needs new written authorization recorded
     there first.
- **Acceptance for the generic part:** with no profile, today's results bit for bit; every
  refusal case tested (wrong account, expiry, no attestation); the import-direction test; no
  site-specific values in the repository.
- **The end-to-end evaluation (R-d), planned now, run only once operative.** Ground truth from
  the environment's own hand histories for the test accounts if it provides them, joined to
  frames by time; otherwise hand labels on a sample. Pre-registered: profile and rig, at least
  the decisions and frames the power analysis asks for, metrics and thresholds. Proposed: wrong
  rates per field at most 0.5%, instruction agreement with the true-state instruction at least
  97%, frame-to-instruction p95 at most 1 s, and no instruction ever shown on an account that
  isn't a designated testing account. Results under `runs/capture_bench/` with no credentials
  and no account names; Kevin informs the GGPoker contact of significant findings, as Email 2
  asks.

## 12. Blockers, and next steps by priority

**Technical blockers** (ours to remove):
- spatially varying blur isn't in the generator (S1);
- `UvcBackend` and reconnection haven't run on a real device (R3, R7);
- 247 can't carry markers, so its photos need hand labels and a labels format (dataset B's 247
  part).

**Administrative** (not ours; recorded once):
- iPhone photo runs need Kevin's Mac and phone; the manager schedules them
  (`runs/capture_bench/CAMERA_IMAGES.md`);
- R-a to R-d wait for `AUTHORIZATION.md` to be operative (verification, credentials, environment
  access);
- a live operator session needs Kevin's per-session attestation.

**Next steps, by priority:**
1. The first iPhone run of `camera_bench` (Kevin, scheduled by the manager): dataset B's first
   numbers, configurations A and B on real photos.
2. Spatially varying blur in `camera_sim` (S1 complete).
3. The power pilot on development seeds, then S2's pre-registration (seeds in `seeds.json`,
   thresholds frozen) and the paired synthetic run.
4. S3: normalization steps and the gate measured apart.
5. S4: the synthetic-to-real gap from step 1's photos.
6. The latency brief on Kevin's M3 (criterion 6).
7. S7's generic part: the site-profile mechanism and the sandbox gate.

## 13. Standalone live camera OCR diagnostic (requested 3 Dec 2026)

A separate deliverable, `tools/camera_ocr/`: generic text and numbers on a test display, no poker
program or decision engine. Not counted toward R1 to R16.

| # | Requirement | Status | Notes |
| --- | --- | --- | --- |
| C1 | Process camera frames continuously | completed | Camera thread into a newest-frame slot. On device (iPhone, mounted, fullscreen on the whole monitor, 3 Dec 2026): 29.9 fps, 3605 frames, 0 read failures |
| C2 | OCR in real time | completed | OCR thread always takes the newest frame. On device: OCR median 157 ms, p95 180 ms, 6.3 results/s |
| C3 | Show recognized text, confidence, latency | completed | Diagnostic window |
| C4 | Frames in memory only; no recording, screenshots or temporary files | completed | Test checks no file appears in the temp folder |
| C5 | Nothing sent to external services | completed | Local text readers only |
| C6 | No poker client or decision engine | completed | Imports only `app/vision/ocr.py` |
| A1 | Recognition updates continuously as the display changes | completed | On device: display change to its ID read median 329 ms, p95 1863 ms (n 37) |
| A2 | No prerecorded video or file imports | completed | |
| A3 | Closing releases the camera and drops frames | completed | Tested on the simulated camera |
| A4 | Accuracy and latency against known values | completed | Pattern IDs tie frames to the truth. On device, mounted: 619 frames scored, 63.6% correct, 12.4% incorrect, 24.1% missing; framing a smaller window: 481 frames, 72.1% correct, 14.8% incorrect, 13.2% missing, focus not controllable (`runs/camera_ocr/2026-12-03_iphone.md`) |
