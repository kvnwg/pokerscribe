# Calibration benchmark (Stages D and E)

- made on: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- profiles: uvc-clean, phone-nominal
- measurement seeds (camera_sim rigs): [101, 102, 103, 104]
- layouts: wireframe, green; hands per layout: 1; players: 6
- all $0 in the container. Absolute latency is a container proxy; the real figure needs Kevin's Mac (criterion 6).

## Pre-registration

Thresholds were fixed before this run, on the development seeds ([1, 2, 3, 5, 6, 7, 11, 22, 99]), and are not tuned on the measurement seeds above:

- Camera-moved tolerance (Stage B): 6.0 px. Measured on the development seeds (phone-nominal, 9 seeds): a steady rig re-fits its own screen corners to 0.0 px, and a changed pose moves a corner by at least 27.7 px (median 53 px; phone-hard at least 63 px). 6.0 px sits well above the fit's own noise and well below any real move. (The check needs the screen to sit inside the frame, so it is for a phone camera; a UVC device whose whole frame is the screen can't move within it.)
- Quality gate thresholds: the QualityGate defaults (set on Stage 1's synthetic fixtures); unchanged here.
- Stage D acceptance: every key field (hero rank, hero suit, board rank, board suit, board count, stack, bet, pot, position, acting seat, to call, hero to act) read correctly on the accepted frames.

## Calibration accuracy (corner error vs truth)

The corners the calibration found against where the rig put the screen, over the measurement seeds (and picture sizes). RMS over the four corners, and the worst corner.

| Profile | corner RMS (px) median / p95 | worst corner (px) |
| --- | ---: | ---: |
| uvc-clean | 0.0 / 0.0 | 0.0 |
| phone-nominal | 0.2 / 0.2 | 0.3 |

## Recognition accuracy, before vs after normalisation

The same camera frames, read with perspective normalisation off (the frame cut to the table, not straightened) and on (flattened by the calibration, then cut). Over every submitted picture, a gate-refused frame counting as an empty read.

| Profile | off: accuracy | off: incorrect | off: missing | on: accuracy | on: incorrect | on: missing | refused (on) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| uvc-clean | 96.74% | 0 | 80 | 96.74% | 0 | 80 | 0/72 |
| phone-nominal | 93.36% | 46 | 117 | 93.08% | 44 | 126 | 0/72 |

## Latency per step (ms, p50 / p95)

Camera-path steps on the normalised (on) path, and the reader. Container proxy.

| Profile | capture | warp | tone | quality | recognise |
| --- | ---: | ---: | ---: | ---: | ---: |
| uvc-clean | 0.0 / 0.0 | 0.7 / 1.0 | 0.0 / 0.0 | 43.3 / 51.1 | 769.9 / 949.2 |
| phone-nominal | 0.0 / 0.0 | 2.1 / 3.1 | 6.9 / 8.3 | 49.3 / 61.4 | 886.1 / 1046.8 |

## Limitations

- Synthetic camera frames only (camera_sim); the synthetic-to-real gap is Stage S4, and waits for the iPhone run.
- Absolute latency is a container figure, not Kevin's M3 (criterion 6 is measured there).
- The corner error is against the simulator's own geometry; a real rig adds lens and mount error the model only approximates.
- One scorer, one reader, one camera pipeline throughout; nothing here is tuned to raise a number.
- External validity (the domain gap). These numbers are on our own inputs only: the demo table, 247 Free Poker and camera_sim. They do NOT establish recognition accuracy on any commercial poker client, which differs in rendering, themes, anti-aliasing and animations; success on our own data must never be presented as commercial-client accuracy. Datasets stay our-own-tables / 247 / synthetic (CAPTURE_REQUIREMENTS.md section 6, "External validity (the domain gap)"; R-a and R-b are gated). A held-out verdict means a separate capture session (dataset C), not a fresh seed of the same tables.

