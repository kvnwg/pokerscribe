"""tools/capture_stats.py: paired, deal-level statistics over capture_diag runs, on run folders
written here with known answers."""
from __future__ import annotations

import json

import numpy as np
import pytest

from tools import capture_stats as cs


def _write(run, channel, pictures):
    """pictures: (layout, hand, fields, incorrect, missing, refused)."""
    run.mkdir(parents=True, exist_ok=True)
    n = {}
    with open(cs.frames_path(str(run), channel), "w") as fh:
        for lay, hand, fields, inc, mis, ref in pictures:
            k = n.get(lay, 0)
            n[lay] = k + 1
            probs = [{"field": "bet", "index": str(i), "outcome": "incorrect"} for i in range(inc)]
            probs += [{"field": "pot", "index": str(i), "outcome": "missing"} for i in range(mis)]
            fh.write(json.dumps({"layout": lay, "hand": hand, "picture": k, "fields": fields, "base": fields,
                                 "correct_base": fields - inc - mis, "problems": probs,
                                 "refused": ["blurred"] if ref else []}) + "\n")


def test_the_difference_is_over_every_field_and_paired(tmp_path):
    a = [("green", h, 30, 1, 2, False) for h in (1, 1, 2, 2, 3)]
    b = [("green", h, 30, 0, 2, False) for h in (1, 1, 2, 2, 3)]
    _write(tmp_path / "s1", "camera:x:tone", a)
    _write(tmp_path / "s1", "camera:x:geom", b)
    r = cs.summarize([cs.PairedRun(str(tmp_path / "s1"), "camera:x:tone", "camera:x:geom")], 2000, 1, [0.95], [(4, 10)])
    inc = r["outcomes"]["incorrect"]
    assert inc["difference"] == pytest.approx(5 / 150)
    assert inc["treatment"] == pytest.approx(5 / 150) and inc["control"] == 0.0
    assert r["outcomes"]["correct"]["difference"] == pytest.approx(-5 / 150)
    assert r["outcomes"]["missing"]["difference"] == 0.0
    assert inc["se"] == pytest.approx(0.0, abs=1e-12)  # the same excess in every picture: no spread
    assert r["deals"] == 3 and r["pictures"] == 5 and r["fields"] == 150


def test_channels_that_saw_other_pictures_are_not_paired(tmp_path):
    _write(tmp_path / "s", "a", [("green", 1, 30, 0, 0, False)])
    _write(tmp_path / "s", "b", [("green", 1, 31, 0, 0, False)])
    with pytest.raises(ValueError):
        cs.PairedRun(str(tmp_path / "s"), "a", "b")


def test_a_refused_picture_counts_as_submitted(tmp_path):
    _write(tmp_path / "s", "full", [("green", 1, 30, 0, 28, True), ("green", 1, 30, 0, 0, False)])
    _write(tmp_path / "s", "open", [("green", 1, 30, 2, 0, False), ("green", 1, 30, 0, 0, False)])
    r = cs.summarize([cs.PairedRun(str(tmp_path / "s"), "full", "open")], 500, 1, [0.95], [])
    assert r["refused_treatment"] == 1 and r["fields"] == 60
    assert r["outcomes"]["incorrect"]["difference"] == pytest.approx(-2 / 60)
    assert r["outcomes"]["correct"]["difference"] == pytest.approx(-26 / 60)
    g = cs.gate_split([str(tmp_path / "s")], "full", "open")
    assert g["refused"]["pictures"] == 1 and g["refused"]["incorrect"] == pytest.approx(2 / 30)
    assert g["accepted"]["incorrect"] == 0.0


def _sessions(tmp_path, S, D=12, P=4, F=30, sb=0.004, sw=0.02, base=0.1, seed=3):
    rng = np.random.default_rng(seed)
    runs = []
    for s in range(S):
        shift = rng.normal(0, sb)
        a, b = [], []
        for d in range(D):
            p = float(np.clip(base + shift + rng.normal(0, sw), 0, 1))
            for _ in range(P):
                a.append(("green", d, F, int(rng.binomial(F, p)), 0, False))
                b.append(("green", d, F, int(rng.binomial(F, base)), 0, False))
        run = tmp_path / f"s{s}"
        _write(run, "t", a)
        _write(run, "c", b)
        runs.append(cs.PairedRun(str(run), "t", "c"))
    return runs


def test_the_bootstrap_and_the_planned_se_agree(tmp_path):
    """Sessions with their own shift and deals scattered within: the bootstrap's SE, the SE the
    variance components give for the same size and the true SE agree; resampling deals again
    inside the sessions (two-stage) overstates it."""
    S, D, P, F, sb, sw, base = 30, 12, 4, 30, 0.004, 0.02, 0.1
    runs = _sessions(tmp_path, S, D, P, F, sb, sw, base)
    e = cs.summarize(runs, 4000, 5, [0.95], [(S, D)])["outcomes"]["incorrect"]
    binom = 2 * base * (1 - base) / (P * F)  # the pictures' own sampling noise, both channels
    true = np.sqrt(sb ** 2 / S + (sw ** 2 + binom) / (S * D))
    assert e["se"] == pytest.approx(true, rel=0.25)
    assert e["planned_se"][f"{S}x{D}"] == pytest.approx(e["se"], rel=0.2)
    two = cs.summarize(runs, 1000, 5, [0.95], [], two_stage=True)["outcomes"]["incorrect"]
    assert two["se"] > 1.2 * e["se"]


def test_bounds_cover_a_true_zero_at_the_stated_rate(tmp_path):
    """No true difference (each session's shift averages out): over many replications the
    one-sided 95% bounds exclude zero about 5% of the time on each side (here at most 20% of 60
    replications, allowing for the replications' own noise, and at least once overall)."""
    above = below = 0
    reps = 60
    for k in range(reps):
        runs = _sessions(tmp_path / str(k), 12, D=6, P=2, sb=0.003, sw=0.01, base=0.05, seed=100 + k)
        e = cs.summarize(runs, 1000, k, [0.95], [])["outcomes"]["incorrect"]
        below += e["upper"]["0.95"] < 0.0
        above += e["lower"]["0.95"] > 0.0
    assert below <= 0.2 * reps and above <= 0.2 * reps
    assert below + above >= 1


def test_cli_writes_the_report_and_json(tmp_path, capsys):
    for s in ("s1", "s2"):
        _write(tmp_path / s, "camera:p", [("green", h, 30, h % 2, 1, False) for h in range(6)])
        _write(tmp_path / s, "camera:p:tone", [("green", h, 30, 0, 1, h == 3) for h in range(6)])
    out = tmp_path / "stats.json"
    assert cs.main(["--runs", str(tmp_path / "s1"), str(tmp_path / "s2"), "--pair", "camera:p,camera:p:tone",
                    "--gate", "camera:p:tone,camera:p", "--resamples", "300", "--plan", "8,20",
                    "--level", "0.95", "--level", "0.9875", "--json", str(out)]) == 0
    text = capsys.readouterr().out
    assert "## camera:p against camera:p:tone" in text and "## Gate:" in text and "8x20" in text
    data = json.loads(out.read_text())
    assert data["pairs"]["camera:p against camera:p:tone"]["sessions"] == 2


def test_gzipped_records_read_the_same(tmp_path):
    import gzip
    import shutil

    for s in ("s1", "s2"):
        _write(tmp_path / s, "a", [("green", h, 30, h % 3, 1, False) for h in range(5)])
        _write(tmp_path / s, "b", [("green", h, 30, 0, 1, False) for h in range(5)])
    plain = cs.summarize([cs.PairedRun(str(tmp_path / s), "a", "b") for s in ("s1", "s2")], 200, 1, [0.95], [])
    for s in ("s1", "s2"):
        for ch in ("a", "b"):
            src = cs.frames_path(str(tmp_path / s), ch)
            with open(src, "rb") as fi, gzip.open(src + ".gz", "wb") as fo:
                shutil.copyfileobj(fi, fo)
            (tmp_path / s / f"frames_{ch}.jsonl").unlink()
    gz = cs.summarize([cs.PairedRun(str(tmp_path / s), "a", "b") for s in ("s1", "s2")], 200, 1, [0.95], [])
    assert gz == plain

