# Camera work: the consolidation audit (3 Dec 2026)

Kevin approved consolidating the two camera branches on 3 Dec 2026. This audit was written
before any code was changed. It compares:

- **Branch T** (`claude/zealous-brahmagupta-rb5l5m`, at 40909b2): the capture benchmark. That is
  `CAPTURE_REQUIREMENTS.md` (R1 to R16), `tools/capture_channels.py`, `tools/fieldscore.py`,
  `tools/capture_diag.py`, `tools/camera_bench.py`, `tools/camera_ocr/`, the iPhone runs and
  the direct-against-mss run.
- **Branch S** (`claude/camera-stage1`, at 060b000): Stage 1 of `CAMERA.md`. That is
  `app/capture/camera.py`, `app/capture/normalize.py`, `app/tests/camera_sim.py` with its
  profiles, `tools/selftest.py --camera`, `Settings.capture_backend`, the picker's Camera entry,
  and the unfinished Stage 2 tools `tools/camera_eval.py` and `tools/camera_record.py`.

The rule for each pair: keep the stronger one on correctness, maintainability and evidence; say
why; keep what is useful from the other. `CAPTURE_REQUIREMENTS.md` becomes the one camera plan.

## Pair by pair

| # | Function | Branch T | Branch S | Kept | Why, and what is kept from the other |
| --- | --- | --- | --- | --- | --- |
| 1 | Field scoring | `tools/fieldscore.py`: 14 fields, rank and suit apart, keyed by the true table's seat and card, confidence kept, `Tally`, complete-state count. Already behind `selftest` and `capture_diag`; unit tested; carries the 25,644-field result. False positives split out in `camera_bench.outcome4` | `camera_eval.score`: 8 fields plus 3 extra; right, UNKNOWN or wrong; instruction agreement; up to 3 tries on hero turns | **T** | Finer (rank and suit apart, false positives), already shared by two tools, tested, and behind a measured result. The outcomes map one to one: S's "wrong" is T's incorrect (shown as known), S's "UNKNOWN" is T's missing. Kept from S: a **button** category (the position field of the true button seat, no new field, so the counts don't move), and scoring a **rejected frame as an empty read** so accuracy is over every submitted image. `outcome4` and `FALSE_POSITIVE` move into `fieldscore.py` so the outcomes are defined in one place; `camera_bench` keeps its names |
| 2 | Capture abstraction for benchmarks | `capture_channels.Channel`: `acquire(drawn, meta)` gives the picture, `meta` in its pixels, and a `CaptureInfo`. `direct` and `screen:mss` are written. "Synthetic optical degradation" is planned but not written | `CameraPath(profile, seed)` in `camera_sim`, called by its own selftest hook (`Run.through_camera`) | **T's interface, S's content** | T's channel is the seam both tools already use, and its docstring planned this very channel. S's simulated camera becomes `CameraChannel` (`camera:<profile>`, normalized, configuration B) and `camera:<profile>:raw` (unmodified frame cut to the table's box, configuration A). `CaptureInfo` gains the quality, the gate's reasons and the normalizer's step times. S's selftest hook is removed |
| 3 | App capture source | None (live acquisition was left out) | `CameraSource(CaptureSource)` with `UvcBackend`, `FileBackend`, `ArrayBackend`; clean failure with no device; the setting and the picker entry | **S** | Only one exists. It sits beside `ScreenSource`, which stays the default. Live use on our demo table and 247 is inside rule 4 (section 6 of `CAPTURE_REQUIREMENTS.md`) |
| 4 | Synthetic camera images | `_photo()` in `test_camera_bench.py`: one homography, a blur, a brightness change and noise | `camera_sim`: phone pinhole geometry with jitter and lens distortion, defocus, motion, glare, vignetting, exposure, flicker, cast, noise, camera tone curve, moire, JPEG; HDMI/UVC scaling, chroma and MJPEG; five named profiles with committed parameters and per-image parameters recorded | **S** | Covers the degradation set the review asks for, seeded and recorded per image. T's `_photo` stays as the small, fast helper of T's importer tests. `camera_bench synth` (new) writes S's simulated photos of the shown fixtures, markers included, so simulated and real photos go through the **identical** import and scoring path |
| 5 | Geometry: finding and flattening the table | ArUco markers round each fixture: the fixture's identity and a homography from 16 corners, refused if the fit is off by more than 5% of a marker side. Works only where we draw the markers | Calibration chart once (white band and grey patches), sub-pixel edge fit in linear light, homography, anti-aliased warp. Works for any client, our demo table and 247 alike | **Both, for different jobs** | Markers register benchmark photos to their fixture and truth; nothing beats them where they can be drawn. The chart is how the app finds the screen when nothing can be drawn round the table. One warp: T's `straighten` now calls S's `warp_to_screen` (the same mapping, anti-aliased when shrinking, which matters for phone photos larger than the table) |
| 6 | Photometry | None (the reader gets the camera's colours) | Per-channel tone table from the chart's grey patches; optional | **S**, optional | Off by default in the benchmark's configuration A; on in configuration B. Configuration C (camera-adapted) is not built (section 3 of `CAPTURE_REQUIREMENTS.md`) |
| 7 | Rejecting frames | Screen channel: a frame code under the picture; a stale grab is never read. Photos: exactly one fixture's four markers, and a fit within 5% of a marker side. `camera_ocr`: a newest-frame slot drops stale camera frames | `QualityGate` on every camera frame: blur width, glare share, exposure, corner residual, age; reasons named | **All kept**, roles split | Staleness (frame code, newest-frame slot) and registration (markers) are T's and stay. Image quality is S's gate. In every benchmark a refused image is still **counted**, as an empty read, never dropped from the denominator |
| 8 | Quality metrics | None | Laplacian variance (reported), blur width (10 to 90% edge rise, slowest direction), glare share, exposure, residual, age | **S** | Reported per image and per profile, so accuracy can be broken down by degradation type and severity |
| 9 | Benchmark runner on simulated tables | `capture_diag.py`: per picture, the channel's read paired with the read as drawn, field by field; where each failure starts; latency, CPU, memory, stability; GUI | `camera_eval.py`: per-path readers, instruction agreement, multi-process jobs, a pre-registration check | **T** | T's runner is tested, measured (25,644 fields) and already attributes failures to a stage. With the camera channels it runs simulated cameras unchanged. Kept from S: the instruction check is the self-test's existing "same instruction as from the true table" per channel; the per-step camera timings go into `capture_diag`'s stage times. The pre-registration check and multi-process runs are not ported now; the statistics section says what the paired runs need. `camera_eval.py` is removed |
| 10 | Benchmark on saved photos | `camera_bench.py`: make, show (with the mss reference grabbed as each fixture appears), score; four sources (drawn, mss, straightened, cropped); the phone's own Camera app; the tool never opens a camera | `camera_record.py` (untested): opens a UVC device, records demo and live sessions, a labels template for 247 | **T** | Tested end to end under Xvfb, no device access, every photo tied to its fixture by markers, and the mss reference taken at the same moment. Kept from S: the quality metrics on each straightened photo, the gate's verdict reported, and fixtures without a usable photo counted over all submitted. A 247 labels template is a next step (247 cannot carry markers). `camera_record.py` is removed |
| 11 | Live camera OCR | `tools/camera_ocr/`: generic text, newest-frame slot, on-device iPhone runs | None | **T**, unchanged | Its slot pattern is the model for a live app loop if one is built |
| 12 | Self-test options | `--fields`, `channel`, `on_frame`, `hero_follows_truth` | `--camera PROFILE`, `--camera-seed` | **Both CLIs, T's mechanism** | `--camera` now builds a `CameraChannel`. A refused frame on the hero's turn is reported as its own mistake ("camera frame rejected on your turn") and the hero plays the true table's move |
| 13 | Run records | `runs/capture_bench/`, `runs/camera_ocr/` | `runs/camera/` (Stage 1 self-tests) | **T's folder** | S's Stage 1 outputs move to `runs/capture_bench/2026-12-03_synthetic_stage1/` |
| 14 | The plan | `CAPTURE_REQUIREMENTS.md` (R1 to R16) | `CAMERA.md` (stages, criteria, sandbox safeguards) | **T's file** | It is Kevin's requirement set. `CAMERA.md` becomes a pointer; its criteria are reconciled into one set, and its sandbox safeguards move into `CAPTURE_REQUIREMENTS.md`. `CAMERA.md`'s claim that R13 didn't exist was wrong (R13 is in `CAPTURE_REQUIREMENTS.md`) |

## Conflicting interfaces and how each is settled

- **`tools/selftest.py`, `Run.__init__` and `Run.frame`.** Both branches rewrote the same lines.
  T's `channel` argument stays; S's `camera`, `camera_seed` and `through_camera` go, re-expressed
  as a channel. `Run.frame` learns one thing from S: a channel may refuse a frame.
- **Outcome names.** "right / UNKNOWN / wrong" (S, `CAMERA.md`) against "correct / missing /
  incorrect" (T). T's names are used everywhere; the requirements file states the mapping once.
- **`match_seats` and `close`.** T moved them from `selftest` into `fieldscore`; nothing in S
  depends on them after `camera_eval.py` goes.
- **Rejected images.** T dropped fixtures without a usable photo from the scored set; S's gate
  dropped frames from the reader. Both now count every submitted image: an image that isn't read
  is scored as an empty read (each field missing, except where the table shows nothing).
- **Report homes.** One folder, `runs/capture_bench/`.

## Duplicated code removed

- `tools/camera_eval.py`: its scorer duplicated `fieldscore`, its runner duplicated
  `capture_diag`.
- `tools/camera_record.py`: duplicated `camera_bench show` with a weaker design (device access,
  no per-image identity, untested).
- `Run.through_camera` and the camera counters in `selftest`: duplicated the channel seam.
- The second warp in `camera_bench.straighten`: it now uses `normalize.warp_to_screen`.

## Kept unchanged

T's results and data: `runs/capture_bench/2026-12-03_direct_mss/` (25,644 fields, identical
through mss and direct), `runs/camera_ocr/2026-12-03_iphone.md` and its findings,
`tools/camera_ocr/`, `CAMERA_IMAGES.md`, and T's tests. S's tested code in `app/capture/` and
`app/tests/camera_sim.py`. `app/capture/grabber.py`, `ScreenSource` and mss, the default.
