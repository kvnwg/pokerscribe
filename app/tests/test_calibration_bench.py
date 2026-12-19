"""The calibration benchmark (docs/research/CAPTURE_REQUIREMENTS.md, Stages D and E): the
recognition-region acceptance check reads known tables through the UNCHANGED recognizer, and the
report driver measures corner error, before/after accuracy and latency. Kept small so it runs in
CI; the full report is run by hand (python tools/calibration_bench.py report)."""
from __future__ import annotations

import numpy as np

from tools.calibration_bench import (camera_seeds, collect_fixtures, recognition_region_check, report_text,
                                      run_bench)


def test_camera_seeds_split_is_disjoint():
    s = camera_seeds()
    assert s["development"] and s["measurement"]
    assert not (set(s["development"]) & set(s["measurement"]))


def test_recognition_region_check_passes_on_clean_profiles():
    """Normalising a known table and reading it keeps every field the reader reads on the drawn
    picture (the self-test tables are the ground truth)."""
    fx = collect_fixtures(["wireframe"], 1, 1, 6)
    assert len(fx) > 5
    for profile in ("uvc-clean", "phone-nominal"):
        res = recognition_region_check(profile, seed=1, fixtures=fx)
        assert res.checked > 50
        assert res.passed, res.regressions[:10]
        assert res.correct_both == res.checked and res.refused == 0


def test_recognition_region_check_fails_when_frames_are_refused():
    """A profile the gate refuses can't pass the acceptance check: fields the reader reads on the
    drawn picture go missing on the refused camera frames, which is a regression."""
    fx = collect_fixtures(["wireframe"], 1, 1, 6)
    res = recognition_region_check("bad", seed=1, fixtures=fx)
    assert not res.passed and res.refused == len(fx) and res.regressions


def test_run_bench_reports_corner_error_accuracy_and_latency():
    results = run_bench(["uvc-clean"], [1], ["wireframe"], hands=1, players=6)
    pr = results["uvc-clean"]
    # corner error measured against the rig's truth
    assert pr.corner_rms and all(r >= 0 for r in pr.corner_rms)
    # both configurations read the same number of submitted pictures
    assert pr.off.submitted == pr.on.submitted > 5
    # uvc-clean is nearly the screen: normalised accuracy is high and nothing is refused
    on_correct = pr.on.tally.total()["correct"]
    assert on_correct > 0 and pr.on.refused == 0
    # latency recorded per step
    assert pr.on.step_s.get("warp") and pr.on.recognize_s
    text = report_text(results, ["uvc-clean"], [1], ["wireframe"], 1, 6, camera_seeds()["development"])
    for heading in ("Calibration accuracy", "before vs after normalisation", "Latency per step",
                    "Limitations", "Pre-registration"):
        assert heading in text
