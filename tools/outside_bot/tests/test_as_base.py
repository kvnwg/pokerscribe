"""The reading of docs/research/runs/outside_bot/AS_BASE.md: its rule, and what it does with parts of a run."""
import importlib.util
import json
import math
import os
import tarfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "..", "..", "..", "docs", "research", "runs", "outside_bot", "as_base", "read.py")
spec = importlib.util.spec_from_file_location("as_base_read", PATH)
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


@pytest.mark.parametrize("kinds, attack, word", [
    ((0.0, 0.0, 0.0), (3.0, 4.0), "yes, as it is"),
    ((5.0, -0.9, 2.0), (10.0, 4.0), "yes, as it is"),              # -0.9 - 1.96 * 0.5 is above -2
    ((5.0, -1.1, 2.0), (3.0, 4.0), "only with the council on top"),
    ((-7.0, -7.0, -9.9), (3.0, 4.0), "only with the council on top"),
    ((-7.0, -7.0, -10.1), (3.0, 4.0), "no"),
    ((-7.0, -7.0, -10.1), None, "no"),                             # the attacker can't save it
    ((0.0, 0.0, 0.0), (18.1, 4.0), "no"),
    ((0.0, 0.0, 0.0), (17.9, 4.0), "open"),
    ((0.0, 0.0, 0.0), None, "open"),
])
def test_the_rule(kinds, attack, word):
    three = [(m, 0.5) for m in kinds]
    assert R.verdict(three, R.pooled(three), attack).split(":")[0] == word


def part(folder, seed, kind, first, sessions, **changes):
    n, total = len(sessions), sum(sessions)
    bot = {"refused": 0, "bad_answers": 0, "decisions": 10 * n, "sources": {"blueprint": 9 * n, "rule": n},
           "by_answer": {"blueprint": {"hands": 290 * n, "sums": [total, sum(x * x for x in sessions)]},
                         "rule": {"hands": 10 * n, "sums": [0.0, 0.0]}}}
    line = {"illegal": [0], "hands": 300, "first": first, "kept": [sessions], "outside_arms": [{**bot, **changes}]}
    with open(os.path.join(folder, f"weak-{seed}-{kind}-{first}.json"), "w", encoding="utf-8") as f:
        json.dump(line, f)


def test_parts_are_joined_up_to_the_first_gap(tmp_path, capsys):
    for seed in R.SEEDS:
        for kind in R.KINDS:
            part(tmp_path, seed, kind, 0, [30.0, 20.0])
            part(tmp_path, seed, kind, 2, [10.0, 40.0])
            part(tmp_path, seed, kind, 6, [999.0, 999.0])        # sessions 4 and 5 are missing
    assert R.weak(tmp_path)[1316710, "formula"][0] == [30.0, 20.0, 10.0, 40.0]
    R.main(str(tmp_path))
    page = capsys.readouterr().out
    assert "| 1,316,710 | formula | 4 | +25.00 ± 6.45 | -2.12 ± 6.46 |" in page
    assert "| rule | 3.33% of hands, adds +0.00 ± 0.00 |" in page and "| decisions: rule | 10.00% |" in page
    assert "The reading: open: fcpa6 is missing" in page


def test_the_attacker_is_read_deal_by_deal_beside_the_fixed_file(tmp_path, capsys):
    out, exam = tmp_path / "out", tmp_path / "exam" / "results"
    out.mkdir(), exam.mkdir(parents=True)
    rows = "deal,hands,actual,all_in_equity,a6,averaged\n"
    (out / "fcpa6-1316712-0.csv").write_text(rows + "0,6,0,600,0,0\n1,6,0,660,0,0\n")
    (out / "fcpa6-1316712-2.csv").write_text(rows + "2,6,0,540,0,0\n")
    for who, deals in (("r-plus", [90.0, 90.0]), ("r4", [100.0, 100.0]), ("l4096", [0.0, 0.0])):
        (exam / f"exam-attack-fcpa6-{who}-0.json").write_text(json.dumps({"first": 0, "deals": deals}))
        (exam / f"exam-attack-fcpa6-{who}-1.json").write_text(json.dumps({"first": 2, "deals": deals}))
    R.main(str(out), str(exam))
    page = capsys.readouterr().out
    assert "fcpa6 wins +100.00 ± 5.77 from the outside bot, 3 deals" in page
    assert "more than from r-plus, the same 3 deals: +10.00 ± 5.77" in page


@pytest.mark.parametrize("bad", [{"refused": 1}, {"bad_answers": 2}])
def test_a_part_with_an_unusable_answer_stops_the_reading(tmp_path, bad):
    part(tmp_path, 1316710, "formula", 0, [1.0, 2.0], **bad)
    with pytest.raises(SystemExit):
        R.weak(tmp_path)


def test_our_figures_are_the_exams_own(tmp_path):
    runs = os.path.dirname(os.path.dirname(os.path.dirname(PATH)))
    with tarfile.open(os.path.join(runs, "exam", "first", "results", "raw.tar.xz")) as t:
        t.extractall(tmp_path, filter="data")
    for test, seed in enumerate(R.SEEDS, 1):
        for i, kind in enumerate(R.KINDS):
            line = json.loads((tmp_path / "results" / f"exam-play-versions-{test}-{kind}.json").read_text())
            n = line["sessions"]
            assert (line["seed"], line["stream"], line["first"], n) == (seed, 4 + i, 0, 18000)      # weak.sh's streams
            for name, (total, squares) in zip(line["names"], line["arms"]):
                m = total / n
                of = {"r4": "R4", "r-plus": "R+", "l4096": "L4096"}[name]
                assert R.OURS[of][seed][i] == (round(m, 2), round(math.sqrt((squares / n - m * m) / (n - 1)), 2))
    r4, plus = (R.exam_deals(tmp_path, "fcpa6", who) for who in ("r4", "r-plus"))
    assert (len(r4), len(plus)) == (25000, 100000)
    assert R.show(R.mean([a - b for a, b in zip(r4, plus)])) == "-2.58 ± 2.50"      # as in the exam's RESULTS.md
