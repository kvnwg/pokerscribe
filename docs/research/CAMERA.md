# Camera capture: see CAPTURE_REQUIREMENTS.md

The camera plan is `docs/research/CAPTURE_REQUIREMENTS.md`, the one authoritative file since the
consolidation of 3 Dec 2026 (`runs/capture_bench/CONSOLIDATION.md`). This file kept the staged
plan of 3 Dec 2026; its parts now live there:

| Was here | Now |
| --- | --- |
| The design (`CameraSource`, `FrameNormalizer`, `FrameQuality`, the setting) | Section 3 |
| Stage 1 (the camera path on synthetic fixtures) | Built; stage S1 in section 9; runs in `runs/capture_bench/2026-12-03_synthetic_stage1/` |
| Stage 2's criteria 1 to 7 | Section 8, reconciled with R1 to R16 into one set |
| Stage 3's restricted parts R-a to R-d | Section 2 |
| Stage 3's sandbox safeguards | Section 11 (the one place they are kept) |
| Stage 4 (end-to-end in the approved environment) | Section 11, the end-to-end evaluation (R-d) |

A correction: this file said R13 wasn't defined anywhere in the repository. It was: R13 ("same
cases through mss and the camera") is one of Kevin's requirements in
`CAPTURE_REQUIREMENTS.md`, on a branch this plan's session hadn't seen.

The authorization record is `AUTHORIZATION.md`.
