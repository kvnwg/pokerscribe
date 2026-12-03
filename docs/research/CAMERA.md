# Camera capture into the existing reader: the staged plan (3 Dec 2026)

Kevin asked for this plan on 3 Dec 2026, under the platform authorization in
`AUTHORIZATION.md`. It connects frames from an external camera (a phone or an HDMI/UVC capture
device) to the reader PokerScribe already has. There is no second OCR system and no second
recognizer.

## 0. Scope notes (each stated once)

- **R13 isn't defined anywhere in the repository**: not in the docs, the PRs, the issues or
  the branches. This plan therefore sets Stage 1's scope explicitly (section 3). If R13 meant
  something else, it is a rename of that stage, not a block.
- **"Controlled evaluation of OCR-assisted interactions"** isn't one of the activities in
  `AUTHORIZATION.md`. The record lists capture, OCR, integration with the decision engine, and
  evaluation of recognition accuracy, latency and engine performance. This plan reads
  "interactions" as the instruction PokerScribe shows the tester, evaluated inside the approved
  environment. Acting in the poker client (clicks or keys) stays out of scope, as the record
  says. The record isn't widened here.
- **"GGPoker Testing Hub"** is Kevin's name for the approved testing environment. The emails
  call it "designated testing accounts and approved testing environments".

## 1. What exists, and what is reused unchanged

| Layer | Code | Role in this plan |
| --- | --- | --- |
| Capture | `app/capture/sources.py`: `CaptureSource`, with `ScreenSource` (mss, via `ScreenGrabber`) and `ImageSource` | A camera becomes a third `CaptureSource`. `ScreenSource` and mss stay as they are and stay the default |
| Recognition | `app/recognition/recognizer.py`: `TableRecognizer(CardRecognizer, OcrEngine)`, then `layout.analyse`, then `GameState` | Unchanged entry point: `recognize(image: BGR ndarray)`. The same `CardRecognizer` and the same `OcrEngine` from `app/vision/ocr.create_engine` |
| Tracking | `app/recognition/tracker.py`, `hand.py` | Unchanged |
| Strategy | `app/poker/advice.py` (and whatever engine the app uses when this lands) | Unchanged. It sees only `GameState` |
| Truth and checks | `app/tests/demo_table.py` (drawn tables with truth), `app/tests/synthetic.py`, `tools/selftest.py`, `tools/replay_reads.py` | The benchmark harness. Camera frames are measured against the same truth |

The contract between the layers is the one that exists today: capture hands the recognizer a
BGR uint8 picture of the table, and the recognizer hands strategy a `GameState`. The camera
path adds one step on the capture side.

## 2. The design

```
camera device / saved camera images / video
        |
        v
CameraSource (capture)  --->  FrameNormalizer (capture)  --->  TableRecognizer (unchanged)  --->  tracker  --->  advice (unchanged)
  - UvcBackend: cv2.VideoCapture                - screen quad: found, or set by 4 clicks             same CardRecognizer
    (AVFoundation on macOS; HDMI/UVC                and remembered                                    same OcrEngine
    dongles and phones that present              - homography warp to the table's
    as cameras)                                     on-screen pixel size
  - FileBackend: saved images, video           - optional: deblur-free scaling, exposure
  ScreenSource (mss) unchanged, default           normalisation (no OCR, no recognition)
                                                 - FrameQuality: sharpness, glare share,
                                                    exposure, quad residual, age
```

- **`CameraSource(CaptureSource)`** lives in `app/capture/camera.py`. `full_image()` returns
  the newest frame after normalisation; `region_image(rect)` crops it, as `ImageSource` does.
  It has two backends behind one interface:
  - `UvcBackend` (`cv2.VideoCapture`, already a dependency through opencv-python);
  - `FileBackend`, for folders of saved camera images and for video files. This makes every
    test and benchmark reproducible.
- **`FrameNormalizer`** lives in `app/capture/normalize.py`. It is geometry and photometry
  only:
  - it finds the screen's four corners in the frame, or uses four corners set once by the
    user and saved;
  - it warps the screen to a flat picture at a target size, the table's width in screen
    pixels;
  - it can normalise exposure.

  For HDMI/UVC capture it is a crop and scale. It never reads text or cards: that stays in
  `TableRecognizer`.
- **`FrameQuality`** goes with each frame, computed on the capture side:
  - sharpness (variance of the Laplacian);
  - glare share (clipped pixels in the table area);
  - mean exposure;
  - the corner fit's residual;
  - the frame's age.

  A frame below the thresholds is never passed to the recognizer: the reader shows "camera
  frame unusable" instead, and the tracker keeps the last good state. That separates "the
  picture was bad" from "the reader was wrong" in every measurement.
- **Separation.**
  - capture: `app/capture/` knows cameras and pictures, nothing about poker;
  - recognition: `app/recognition/` and `app/vision/` get pictures, never cameras;
  - strategy: `app/poker/` gets `GameState`.

  A test asserts the import directions: nothing in recognition imports `app/capture/camera`,
  and nothing in capture imports recognition or strategy.
- **The backend choice** goes in `Settings`, with `capture_backend` one of `screen` (default,
  mss), `camera` or `file`. The UI's source picker gains "Camera" next to the screens.
- **Changes to the recognizer.** If camera pictures need one, it goes into the existing
  pipeline and must leave every screen fixture's result unchanged or better (Stage 2's
  regression gate). Never a camera-only fork of OCR or card reading.

## 3. The stages

### Stage 1: the camera path on synthetic fixtures and saved camera images (can start now, $0)

Build:
1. `CameraSource` with `UvcBackend` and `FileBackend`, plus `FrameNormalizer` and
   `FrameQuality`, as above, with unit tests:
   - corner finding on drawn quads;
   - the warp's round trip on a checkerboard, under 1 px error;
   - each quality metric on pictures made to pass and to fail;
   - `FileBackend` frame order;
   - `UvcBackend` failing cleanly when no device is present.
2. **Synthetic camera fixtures from the same truth.** `app/tests/camera_sim.py` takes a
   `demo_table.render` picture with its truth and applies a seeded, parametrised camera model:
   - perspective (tilt and yaw up to a stated limit);
   - lens distortion;
   - defocus and motion blur;
   - sensor noise;
   - exposure and colour cast;
   - moiré from the screen's pixel grid;
   - a glare patch;
   - JPEG or MJPEG compression.

   For HDMI/UVC: scaling, 4:2:0 chroma subsampling and MJPEG.

   The profiles are named and their parameters committed:
   - `uvc-clean`;
   - `uvc-mjpeg`;
   - `phone-nominal`, a phone on a stand about square to the screen;
   - `phone-hard`, the stated limits.

   Every fixture exists twice, as the screen picture and as its camera version, so each
   comparison is paired: the same deal, the same truth.
3. **Saved camera images, from authorized sources only.** Phone photos and short videos, and
   HDMI/UVC recordings, of:
   - our own demo table (`tools/selftest.py`'s pictures shown full screen on a monitor);
   - 247 Free Poker.

   Ground truth for the demo table comes from its own record. For 247, it comes from labels
   in a small JSON file per folder, written by hand. They are stored like saved reads (a
   folder with `reads.jsonl`), so `tools/replay_reads.py` replays them unchanged. Anything
   recorded on Kevin's Mac comes back as a zip.
4. **`tools/selftest.py --camera <profile>`**: the self-test runs its drawn table through
   `camera_sim` and the whole camera path. It counts what it counts today, field by field,
   and adds the quality gate's rejections as their own category.

Acceptance criteria for Stage 1:
- every new unit test passes in CI, with no test skipped;
- `selftest --camera uvc-clean` and `--camera phone-nominal` run end to end on two layouts, and
  their reports are written to `runs/camera/`;
- the existing screen-path selftest output, the existing tests and the mss path are unchanged:
  same numbers, same seeds.

### Stage 2: the camera path judged against the existing reader (can start now, $0)

What is measured, always paired with the screen picture of the same deal:
- **Per-field accuracy**: cards, board, stacks, bets, pot, button, whose turn, the amount to
  call. Each field counts as right, UNKNOWN (below the confidence threshold) or wrong
  (confident and wrong).
- **The instruction**: whether the camera path's instruction equals the screen path's.
- **Image quality**: the quality metrics against accuracy, which also sets the quality gate's
  thresholds from Stage 1's fixtures.
- **Latency**: capture, normalisation and recognition, each p50 and p95, on this container as
  a proxy and on Kevin's M3 through a short Mac brief.

Acceptance criteria. The thresholds are proposed here and fixed in the pre-registration
before the run:
1. **No new confident errors.** On `uvc-clean` and `phone-nominal`, the camera path's wrong
   rate per field is at most the screen path's plus 0.1 percentage point, paired, over at least
   2,000 table pictures. Misreads must become UNKNOWN, not wrong.
2. **Accuracy.**
   - `uvc-clean`: right per field within 0.5 points of the screen path.
   - `phone-nominal`: within 2 points.
   - `phone-hard` is reported, not gated.
3. **The instruction.** It matches the screen path's on at least 99% of hero decisions on
   `uvc-clean` and 97% on `phone-nominal`. Every mismatch is saved with its two pictures.
4. **The quality gate.** It rejects at most 5% of `phone-nominal` frames, and at least 95%
   of frames from a deliberately bad profile (heavy blur or glare). On the frames it passes,
   criterion 1 holds.
5. **No recognition regressions.**
   - Any change to `app/recognition/` or `app/vision/` made for the camera leaves the
     screen-path selftest's per-field counts unchanged or better.
   - Every existing reader test passes.
   - `tools/replay_reads.py` over the saved-read fixtures gives the same instructions.
6. **Latency.**
   - Normalisation p95 at most 50 ms for a 1080p frame on Kevin's M3.
   - The camera path's frame-to-instruction p95 at most the screen path's plus 100 ms.
   - Both measured, not estimated, and reported beside the decision-latency harness's figures
     (`kvnwg/pokerscribe#119`) when that lands.
7. **On saved camera images**, the same report, with criteria 1 to 3 met on the demo-table
   recordings. The 247 recordings are reported, as their labels are few.

If a criterion fails, the report says which field or profile fails it and why, and the fix
goes into the shared pipeline under criterion 5.

### Stage 3: the integration for the approved environment (design now; build only what isn't restricted)

**Restricted until `AUTHORIZATION.md` is operative** (verified, credentials and environment
issued). These wait, and nothing else does:
- (R-a) capturing the GGPoker client in any form, including camera, HDMI and still pictures,
  and on any account;
- (R-b) calibrating to GGPoker's interface: layout geometry, card and font templates, and
  `pot_includes_bets` and other site settings learned from its pictures;
- (R-c) the values in the sandbox gate's local profile (the designated test-account names, the
  environment's identity);
- (R-d) all of Stage 4.

**Buildable now, as generic, site-neutral code tested on our own fixtures:**
- **A site profile mechanism.** Per-site settings live in a data file loaded by the
  recognizer, no site's name in code. The existing behaviour becomes the "generic" profile,
  bit for bit, which the regression gate checks. The GGPoker profile's file is written only
  under R-b.
- **The sandbox gate** (`app/capture/sandbox.py`), safeguards against operator-specific live
  testing outside the approved environment:
  1. **Off by default.** Live camera mode for an operator profile runs only when a local file
     outside the repository, `~/.config/pokerscribe/sandbox.toml`, names the profile, the
     designated test-account names and an expiry date. No file, or past expiry: the camera
     works only with `FileBackend` and with the generic profile.
  2. **An account match on every decision.** The hero's name read from the table must match
     a designated test account. If it doesn't, or isn't read, no instruction is shown ("not a
     designated testing account"), and the frame isn't stored.
  3. **A session banner and an audit log.** A visible "Testing environment session" banner,
     and a local log of each session: start, end, profile, frames read, instructions shown
     and gate refusals. Kevin can share the log; it never contains credentials.
  4. **Nothing that acts or hides.**
     - No input backend: `app/interact/` keeps no system pointer or keyboard backend, and the
       existing test enforces it.
     - Nothing that hides the tool or its window, and nothing that evades detection: a test
       asserts the camera mode has no window-hiding path. The screen path's
       `hide_window_on_capture` is about keeping our own window out of our capture, and the
       camera never needs it.
  5. **The record comes first.** The gate's documentation and its error text point to
     `AUTHORIZATION.md`. Widening a profile's scope means a new written authorization recorded
     there first.

  The gate is tested with fake profiles and drawn tables, including refusal on a wrong
  account name and on expiry.
- **A capture rig note** for Kevin's setup. It covers:
  - phone on a stand, square to the screen, at a stated distance;
  - room light, with no lamp reflected in the screen;
  - for HDMI: the capture device's resolution and frame rate, and MJPEG against raw.

  Stage 2's measurements turn these into numbers: which profile the rig must stay inside.

Acceptance criteria for Stage 3's buildable part:
- with no profile, the generic profile reproduces today's results bit for bit;
- every gate refusal case is tested;
- the import-direction test passes;
- no site-specific values are in the repository.

### Stage 4: end-to-end evaluation inside the approved environment (restricted: R-d)

Planned now, run only once the record is operative.
- **Ground truth.**
  - The best source: the environment's own hand histories for the test accounts, if the
    environment provides them. These give exact stacks, bets, cards and actions, joined to
    frames by time.
  - The fallback: hand labels on a sample of frames.
- **Protocol.** Pre-registered in `experiments.md` before the first session:
  - the profile and rig;
  - the number of hands: at least 500 hero decisions for the instruction criterion, and
    2,000 frames for the field criteria;
  - the metrics and thresholds.
- **Measured.**
  - Stage 2's per-field right, UNKNOWN and wrong rates and the quality gate's rejections, now
    on the real client.
  - Frame-to-instruction latency p50 and p95, on the Mac in use.
  - Engine performance: the instruction from camera-read states against the instruction from
    the hand history's true state (same engine, so a difference is reading). Decision-time
    p95.
- **Proposed acceptance**, fixed at pre-registration:
  - wrong rates per field at most 0.5%;
  - instruction agreement with the true-state instruction at least 97%;
  - frame-to-instruction p95 at most 1 s;
  - zero gate failures: no instruction shown on an account that isn't a designated testing
    account.
- **Reporting.** A results file under `runs/camera/stage4/` with no credentials and no
  account names. Kevin informs the GGPoker contact of the significant findings, as Email 2
  asks.

## 4. Order of work, and who

1. Stage 1, then Stage 2, in a cloud session ($0). Effort high, xhigh for the corner finding
   and the paired measurement design. One PR per stage. Each logs in `experiments.md` and
   registers its seeds.
2. The buildable part of Stage 3, after Stage 2's criteria pass or are reported.
3. A short Mac brief, plain Terminal steps:
   - record the demo table and 247 with Kevin's phone and capture device;
   - run Stage 2's latency measurement on the M3.

   It is scheduled when the Mac is free of the Mark 3 and limp jobs.
4. Stage 3's restricted parts and Stage 4 start when Kevin records the authorization as
   operative.

## 5. Not done, on purpose

- No new OCR engine, model or service, and no recognizer fork for the camera. The benchmark is
  the existing reader.
- No capture of any GGPoker client, and no GGPoker-specific values, before the record is
  operative.
- No input automation, and nothing that hides the tool.
