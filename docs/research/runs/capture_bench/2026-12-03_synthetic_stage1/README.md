# Simulated cameras, Stage 1 (3 Dec 2026)

Built as Stage 1 of the plan then in `docs/research/CAMERA.md` (Kevin, 3 Dec 2026); the plan is
now `docs/research/CAPTURE_REQUIREMENTS.md` (the consolidation, `../CONSOLIDATION.md`). Since the
consolidation the simulated camera is the `camera:PROFILE` capture channel
(`tools/capture_channels.py`) and `--camera` goes through it. Everything here is our own demo
table (`app/tests/demo_table.py`) seen through simulated cameras (`app/tests/camera_sim.py`), at
$0 in a cloud container. No poker client is captured, and nothing here touches GGPoker.

## Stage 1: the camera path, built (3 Dec 2026)

What was built:

| Part | Where | What it does |
| --- | --- | --- |
| `CameraSource` | `app/capture/camera.py` | A third `CaptureSource`, beside `ScreenSource` (mss, unchanged, still the default) and `ImageSource`. Backends: `UvcBackend` (`cv2.VideoCapture`: an HDMI/UVC capture device, or a phone that presents as a camera), `FileBackend` (a folder of saved camera images in name order, or a video file), and `ArrayBackend` (frames handed over in memory, for the self-test and the harness). A missing device or file raises `CameraUnavailable`, a `CaptureError`. |
| `FrameNormalizer` | `app/capture/normalize.py` | Geometry and photometry only. The screen's four corners come from the calibration chart (a white band round the edge and eleven grey patches, shown full screen once), found to a fraction of a pixel: the edge is where the light across it crosses halfway, a line is fitted along each side, and the corners are where the lines meet. Each frame is warped to the screen's own pixel size (a plain resize for HDMI/UVC). The grey patches give a per-channel tone table, which undoes the camera's tone curve, exposure and colour cast. |
| `FrameQuality` and `QualityGate` | `app/capture/normalize.py` | Per frame: sharpness (variance of the Laplacian), blur width, glare share, exposure, the corner fit's residual and the frame's age. A frame the gate rejects raises `CameraFrameUnusable`: the reader never sees it, and the app shows "Camera frame unusable: blurred" (or glare, too dark, too bright, corners, too old) and keeps the last state. |
| Synthetic fixtures | `app/tests/camera_sim.py`, `app/tests/data/camera_profiles.json` | A seeded camera model applied to `demo_table.render` pictures: the table full screen, the screen's sub-pixel stripes (moire), a tilted pinhole camera with residual lens distortion, the bezel and the room, a jittering stand, defocus, motion blur, a lamp's reflection, vignetting, exposure and flicker, colour cast, shot and read noise, the camera's tone curve and JPEG. HDMI/UVC: scaling, 4:2:2 or 4:2:0 chroma and MJPEG. Five profiles, parameters committed: `uvc-clean`, `uvc-mjpeg`, `phone-nominal`, `phone-hard` and `bad` (for the gate). Every fixture comes with its screen picture and the same truth. |
| `--camera PROFILE` | `tools/selftest.py` | The self-test's pictures through the whole camera path: `camera_sim`, `CameraSource`, the normalizer and the gate, then the same reader. Rejected frames are counted by reason (since the consolidation: through the `camera:PROFILE` channel, a refused picture scored as an empty read). |
| The setting | `Settings.capture_backend` | `screen` (the default, mss), `camera` (a device, `camera_device`) or `file` (`camera_file`). Anything else falls back to `screen`. The calibration is kept beside the settings (`camera_calibration.json`). |
| The source picker | `app/ui/main_window.py` | A "Camera" entry beside the screens, only when the setting is `camera` or `file`. Capture, Set table box and watch mode then read the camera. |
| Tests | `app/tests/test_camera.py` | See below. |

### Two choices made on the way, with their reasons

- **The blur measure.** The plan names the variance of the Laplacian. It is reported, but it
  depends on how much is on the table (a busy table scores four times an empty one at the same
  sharpness), so the gate uses a blur width instead: for each edge, the distance over which the
  light rises from 10% to 90% of the edge's own step, measured across it; edges grouped by
  direction, the slowest group's median kept, as the equivalent Gaussian sigma in screen
  pixels. A plain blur of sigma 2 or 4 reads within 0.6 px of 2 or 4, whatever the table shows,
  and a smear in one direction (motion blur) counts in full. The first two versions, both from
  the Laplacian's energy at two scales, read a 30 px smear as 1.4 px: the edges across the smear
  stay sharp and dominate the energy.
- **Where the corners come from.** The demo tables, like most clients, have a dark background
  at the screen's edge, so the screen's edge is barely visible against a black bezel in a
  camera frame. The corners are therefore found once, on the calibration chart, and kept: the
  plan's "four corners set once and remembered", found by the app instead of clicked. A phone
  on a stand moves little; the stand's jitter is in the model (0.2 px on `phone-nominal`, 0.6
  px on `phone-hard`).

### Checks

- Unit tests (`app/tests/test_camera.py`, 31 tests, all pass):
  - corners on eight drawn quads (half with noise): within 0.5 px, residual under 0.5 px; no
    quad in a frame without one;
  - the warp's round trip: the chart found by the corner finder, then a checkerboard on the
    same tilted screen (15 degrees of yaw, 10 of pitch) flattened back: every inner corner
    within 1 px of where the screen drew it;
  - the tone table brings the chart's grey patches back within 8 levels;
  - each quality metric on pictures made to pass and to fail (blur, smear, glare, too dark, too
    bright, corners that don't fit, a frame too old), and the gate naming each fault;
  - `FileBackend`: a folder in name order (1, 2, 10), the end of a recording, looping, a video
    file in order, missing or broken files failing with `CameraUnavailable`;
  - `UvcBackend` with no device at the index: `CameraUnavailable`, "No camera found at index
    57", no crash; with a stand-in device: frames, the requested size and format, released on
    close;
  - `CameraSource`: the flat picture, a region of it, a rejected frame raising
    `CameraFrameUnusable`;
  - the fixtures: every profile loads, the same seed and frame give the same picture bit for
    bit, another seed another pose, the calibration finds the corners within 1 px (2 px on
    `phone-hard`, whose lens distortion bends the edges), `uvc-clean` within 1 grey level of the
    screen picture on average, every `bad` frame refused;
  - one hand of the self-test through the camera path;
  - the setting (default, kept, rubbish falling back to `screen`) and the picker's Camera entry
    (absent by default; with `file`, it captures a flat camera frame);
  - the import directions: nothing in `app/recognition`, `app/vision`, `app/poker`,
    `app/state` or `app/solver` imports `app.capture.camera` or `app.capture.normalize`, and
    nothing in `app/capture` imports recognition, strategy, the UI or `app/interact`.
- The screen path: `tools/selftest.py --layouts wireframe,green --hands 12 --seed 1` gives the
  same output on this branch and on main (below). Nothing in `app/recognition` or `app/vision`
  changed.

### The self-test through the camera, two layouts

`python tools/selftest.py --layouts wireframe,green --hands 12 --seed 1 [--camera PROFILE]`,
12 hands a layout, 153 pictures each. The raw outputs are in `stage1/` (as first run, before the
consolidation) and `consolidated/` (the same commands through the capture channel, with the
field counts).

Through the capture channel (`consolidated/`), with the screen path on the same seeds
(`consolidated/selftest_screen.txt`; identical to `main`, `consolidated/selftest_screen_main.txt`):

| Path, layout | Same instruction | Refused | Blur median (px) | Fields incorrect / missing (of 4,699) | Complete states | The reader's mistakes |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| screen, wireframe | 13/13 | | | 2 / 24 | 145/153 | bet wrong 2 (derived bets where none is) |
| screen, green | 13/13 | | | 4 / 22 | 141/153 | bet wrong 4 (the same kind) |
| uvc-clean, wireframe | 13/13 | 0/153 | 0.69 | 2 / 24 | 145/153 | exactly the screen path's |
| uvc-clean, green | 13/13 | 0/153 | 0.71 | 35 / 64 | 112/153 | seat not found 1; bet wrong 35 (a lone "7" bet read as 0) |
| phone-nominal, wireframe | 13/13 | 0/153 | 1.08 | 24 / 47 | 129/153 | seat not found 3, stack wrong 3, bet wrong 5, in hand wrong 11, position wrong 5 |
| phone-nominal, green | 13/13 | 0/153 | 1.09 | 47 / 73 | 109/153 | bet wrong 35, in hand wrong 2, pot wrong 10 |

Every instruction matched the true table's on both cameras; the fields did not. On wireframe
under `phone-nominal`, the card backs merge with the acting seat's green ring under the blur
("in hand wrong"); on green, small bets are lost or read as 0 on both cameras. These are reader
misses on camera pictures, for stage S2 to measure and, if they hold, for a fix in the shared
pipeline under the no-regression rule.

`stage1/` holds the first outputs. Its `phone-nominal, green` run lacks the two "in hand wrong"
above: it was made from an earlier state of the Stage 1 code. The commit before the
consolidation (060b000) and this branch both give the two, run twice, so the consolidation
changed nothing in the camera path.

These are Stage 1's runs: they show the path runs end to end and where it stands. They are not
a measurement: two layouts, one rig seed each, no clustering. The paired measurement is stage S2
of `CAPTURE_REQUIREMENTS.md` (a power pilot first, then pre-registered thresholds).

Profiles file for these results: sha256 `5050de53a39c15f3095d2ccbb487a8e2eb4568c2fa7f6bfd2d0876afceeafa1a`
(before the depth of field was added on 3 Dec 2026; that change gives the phone profiles' frames a
different blur, so rerunning with today's file doesn't reproduce these pictures bit for bit).
