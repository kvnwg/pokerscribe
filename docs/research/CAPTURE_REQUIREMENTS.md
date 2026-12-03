# Capture requirements tracker (R1 to R16)

Kevin's requirements of 3 Dec 2026 for an iPhone (Continuity Camera) capture backend and its
benchmark, kept as written. Status: completed, in progress, blocked, unimplemented. A blocked
requirement stays here unchanged; the reason is given once.

Two kinds of camera work are kept apart (Kevin, 3 Dec 2026):

- **Saved-image recognition benchmarking**: camera images taken with the iPhone's own camera and
  saved, imported afterwards by a standalone benchmark utility and read by the unchanged
  PokerScribe reader beside the mss reference. Not blocked. `tools/camera_bench.py`.
- **Live camera integration**: PokerScribe (or a tool for it) opening the camera and feeding its
  frames to the reader continuously, in the production capture loop or beside it. Blocked.

Blocked means: live camera acquisition into PokerScribe is outside what the assistant will build
(an assistant restriction, not a technical limit). It affects only the live parts listed.

| # | Requirement | Status | Notes |
| --- | --- | --- | --- |
| R1 | Preserve mss as an alternative capture backend | completed | `app/capture/grabber.py` unchanged; the benchmark's screen channel uses it (`tools/capture_channels.py`) |
| R2 | Investigate Continuity Camera compatibility with the Python architecture | partially completed | Finding only: it is a standard AVFoundation video device, which OpenCV and PyObjC can open. No backend built (see R3) |
| R3 | Continuous frame acquisition (camera) | blocked | Live camera acquisition |
| R4 | Account for perspective, glare, moiré, exposure, focus | blocked | Live camera feed. Not substituted. Saved images: the benchmark measures their effect (straightened against cropped separates perspective from optics) without compensating in the reader, as R13 requires |
| R5 | Camera calibration and frame health checks | partially completed | Screen channel: pixel-scale calibration and a frame code checking freshness. Camera calibration blocked |
| R6 | Reject unreliable frames rather than guess | partially completed | Screen channel: stale grabs rejected, never read. Saved camera images: an image is used only if exactly one fixture's four markers are seen and fit (a video frame caught between fixtures is rejected). Live camera frames blocked |
| R7 | Handle camera disconnections gracefully | blocked | Live camera acquisition |
| R8 | Capture layer independent of recognition | completed | Channels return pictures only; scoring and reading are separate (`tools/capture_channels.py`, `tools/fieldscore.py`); `app/capture` imports nothing from recognition |
| R9 | Benchmark: full-state accuracy, field accuracy, end-to-end latency, frame stability, CPU and memory | in progress | `tools/capture_diag.py` for the direct and mss channels; run of 3 Dec 2026 (`runs/capture_bench/2026-12-03_direct_mss/`): field and full-state accuracy, latency, CPU, memory measured; frame stability not yet clean (the extra read lacks the hand memory). Camera, saved images: field and full-state accuracy, by category and overall, through `tools/camera_bench.py`; built and tested on simulated camera images, not yet run on iPhone images. Live camera latency, CPU and stability blocked |
| R10 | Inspect the repo: reuse, changes, dependencies | completed | No new dependencies. Reused: `tools/selftest.py` simulator and reader, `app/capture` |
| R11 | Architecture, plan and risks before code | completed | Given in the session before coding |
| R12 | Proof of concept with a diagnostic interface | in progress | `tools/capture_diag.py --gui`: channels and screens, picture, OCR values, expected, confidence, incorrect and missing, latency, cumulative accuracy. Camera device list and camera feed blocked |
| R13 | Same cases through mss and the camera | in progress | mss: same pictures through direct and mss (hero plays the truth), identical on all 25644 fields. Camera, saved images: `tools/camera_bench.py` built (identical fixtures and truth, mss reference, iPhone images imported, the same TableRecognizer, text reader, thresholds, layout profiles and scoring for every source; incorrect, missing and false positive apart; by category and overall); tested on simulated camera images only. Waiting for the first iPhone run. Live camera blocked |
| R14 | Don't modify the OCR engine before a camera baseline | completed | The OCR engine is untouched |
| R15 | Find where failures start | in progress | Capture, layout, character recognition, parsing, card recognition; other fields "not isolated". Camera, saved images: each camera failure is split into right through mss (capture) or also wrong through mss |
| R16 | Benchmark report with recommendations from measured failures | in progress | For direct and mss: `runs/capture_bench/2026-12-03_direct_mss/README.md`. Camera, saved images: waiting for the iPhone run. Live camera blocked |

Separate deliverable, not counted toward R1 to R16: a recorded-video benchmark (empirical optical
samples of the local simulator replayed offline), proposed 3 Dec 2026, not started.

## Standalone live camera OCR diagnostic (requested 3 Dec 2026)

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
