"""The reader of the council on the six pairs (docs/research/runs/trainer_hands/pairs/council.py), on made-up sessions."""
import csv
import importlib.util
import json
import math
import random
from pathlib import Path

import pytest

from tools.hands_file.tests.test_pairs import pair

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("council_pairs", ROOT / "docs/research/runs/trainer_hands/pairs/council.py")
council = importlib.util.module_from_spec(spec)
spec.loader.exec_module(council)
KINDS = council.KINDS


def machine(m, gap=3.0, lean=12.0, mwi=12.0, many=20000, sessions=200, wide=1.0):
    """One machine: the bigger tree ``gap`` ahead without the council, which adds ``lean`` and ``mwi`` to the two files."""
    dice = random.Random(m)
    kinds = {}
    for t in KINDS:
        first = [dice.gauss(gap, 20 * wide) for _ in range(sessions)]
        on = {x: {"priced": [dice.gauss(add, 8 * wide) for _ in range(sessions)], "changed": 0.04} for x, add in (("lean", lean), ("mwi", mwi))}
        for v in on.values(): v["chips"] = v["priced"]
        kinds[t] = {"first": first, "gap": [gap, 20 * wide / many ** 0.5], "own": gap, "plain": {}, "council": on}
    return {"machine": m, "sessions": sessions, "many": many, "options": "o", "program": "p", "tables": "a", "missing": [], "wrong": [],
            "seeds": [[1316685 + m, 1316685 + m, 300]], "kinds": kinds, "gap": [gap, 20 * wide / (3 * many) ** 0.5]}


def answer(tmp_path, capsys, made):
    for c in made:
        p = pair(c["machine"])
        for t in KINDS:
            if t in c["kinds"]: p["free"][t]["gap"] = [c["kinds"][t]["own"], 0.5]
        (tmp_path / f"pair-{c['machine']}.json").write_text(json.dumps(p))
        (tmp_path / f"council-{c['machine']}.json").write_text(json.dumps(c))
    code = council.read(str(tmp_path))
    text = capsys.readouterr().out
    return code, text, [line for line in text.splitlines() if line.startswith("ANSWER")][0]


def six(**k):
    return [machine(m, **k) for m in range(1, 7)]


def test_a_lead_that_stays(tmp_path, capsys):
    code, text, said = answer(tmp_path, capsys, six())
    assert code == 0 and "THE BIGGER TREE COUNTS AS USEFUL" in said
    assert "| Without the council, the three weak kinds | +3.00 |" in text


def test_a_lead_that_the_council_takes(tmp_path, capsys):
    _, text, said = answer(tmp_path, capsys, six(mwi=9.0))
    assert "NOT SHOWN TO BE USEFUL UNDER THE COUNCIL" in said and "is not proposed as it is" in said
    assert "Of the bigger tree's lead without the council" in text


def test_nothing_is_read_before_all_six_are_there(tmp_path, capsys):
    code, text, said = answer(tmp_path, capsys, six()[:5])
    assert code == 1 and "NOT COMPLETE. 5 of 6" in said and "Under the council" not in text
    made = six()
    made[2]["missing"] = ["council-mwi-learned-120"]
    code, text, said = answer(tmp_path, capsys, made)
    assert code == 1 and "NOT COMPLETE. 5 of 6" in said and "Under the council" not in text


@pytest.mark.parametrize("change, says", [
    (lambda c: c.update(seeds=[[1316689, 1317199, 300]]), "other seeds"),
    (lambda c: c.update(tables="b"), "other card tables"),
    (lambda c: c.update(options="hedge=0"), "differ in options"),
    (lambda c: c.update(program="q"), "differ in program"),
    (lambda c: c.update(wrong=["mwi at amateur: an illegal move"]), "illegal"),
])
def test_a_machine_that_played_something_else_is_refused(tmp_path, capsys, change, says):
    made = six()
    change(made[3])
    with pytest.raises(AssertionError, match=says):
        answer(tmp_path, capsys, made)


def test_other_hands_than_the_pairs_own_are_refused(tmp_path, capsys):
    made = six()
    answer(tmp_path, capsys, made)
    made[1]["kinds"]["formula"]["own"] += 0.01
    (tmp_path / "council-2.json").write_text(json.dumps(made[1]))
    with pytest.raises(AssertionError, match="not the pair's own hands"):
        council.read(str(tmp_path))


def test_the_two_steps_and_what_they_share():
    """If the council takes exactly the plain lead away on every session, the first sessions say nothing new and the error is that of the rest."""
    dice = random.Random(5)
    gap = [dice.gauss(2, 10) for _ in range(1000)]
    value, error = council.two_steps([-x for x in gap[:100]], gap[:100], council.P.mean(gap), 1000)
    assert value == pytest.approx(sum(gap) / 1000 - sum(gap[:100]) / 100)
    tries = []
    for _ in range(3000):
        g = [dice.gauss(0, 10) for _ in range(200)]
        tries.append(sum(g) / 200 - sum(g[:40]) / 40)
    a = council.two_steps([-x for x in g[:40]], g[:40], council.P.mean(g), 200)[1]
    assert a == pytest.approx(math.sqrt(sum(x * x for x in tries) / 3000), rel=0.25)


def rows(path, arms, first, sessions, seed, add=0.0, off=0.0):
    with open(path, "w", newline="") as f:
        out = csv.writer(f)
        out.writerow("table,tables,seed,session,hands,arm,played,priced,moves,changed,illegal".split(","))
        for s in range(first, first + sessions):
            for a in arms:
                out.writerow(["t", seed, seed, s, 300, a, f"{s % 7 + add + off + (1 if a != 'plain' else 0):.4f}", "1.0" if a != "plain" else "0.0", 100, 4, 0])


@pytest.mark.parametrize("off", [0.0, 0.5])
def test_pack_knows_the_same_hands_from_others(tmp_path, off):
    out, on = tmp_path / "out", tmp_path / "council"
    out.mkdir(), on.mkdir()
    (out / "k60.sha256").write_text("a\n"), (on / "options.txt").write_text("o\n"), (on / "program.sha256").write_text("p\n")
    for t in KINDS:
        for x, add in (("lean", 0.0), ("mwi", 2.0)):
            rows(on / f"plain-{x}-{t}.csv", ["plain"], 0, 160, 1316699, add)
            for i in (0, 50):
                rows(on / f"council-{x}-{t}-{i}.csv", ["plain", "o"], i, 50, 1316699, add, off)
        mean = sum(s % 7 for s in range(160)) / 160
        (out / f"free-{t}.json").write_text(json.dumps({"sessions": 160, "files": {"lean": {"bb_per_100": [mean, 1]}, "mwi": {"bb_per_100": [mean + 2, 1]}}}))
    d = council.pack(str(tmp_path), 7, 100, 160)
    assert d["missing"] == [] and d["seeds"] == [(1316699, 1316699, 300)]
    assert d["kinds"]["formula"]["gap"] == [2.0, 0.0] and d["gap"] == [2.0, 0.0] and d["kinds"]["learned"]["council"]["mwi"]["priced"] == [1.0] * 100
    assert (d["wrong"] == []) == (off == 0.0)
    (on / "council-mwi-learned-50.csv").unlink()
    d = council.pack(str(tmp_path), 7, 100, 160)
    assert d["missing"] == ["council-mwi-learned-50"] and "learned" not in d["kinds"]
