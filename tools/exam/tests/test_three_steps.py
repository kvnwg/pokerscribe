"""A new file with today's council on it, against today's best bot, in three steps (``read.py``, ``in_three``; docs/research/runs/exam/fourth/PLAN.md, "Three steps"),
and the pages of the exams that were read before it."""
import hashlib
import json
import math
import os
import random
import tarfile

import pytest

from tools.exam import job as J
from tools.exam import make_config
from tools.exam import read as R
from tools.exam.tests import made_up as M
from tools.exam.tests.test_fourth import FILE, TODAY, TOP, V0, load, whole

MC = make_config.as_of("fourth")
RUNS = os.path.join(J.ROOT, "docs", "research", "runs", "exam")
FILES = ("longer", "big-tree")
NAMES = [TOP, "longer", TODAY, "r-plus", "big-tree"]        # as the council's sessions have them: a, b, c, the fixed file, d


# --- the pages of the exams already read -------------------------------------------------------------------

def packed(path):
    with tarfile.open(path) as t:
        return {os.path.basename(x.name): json.load(t.extractfile(x)) for x in t if os.path.basename(x.name).startswith(R.PREFIX) and x.name.endswith(".json")}


@pytest.mark.parametrize("exam, config, more", [("trial", "trial.json", True), ("first", "results/exam-first.json", False), ("outside", "results/exam-outside.json", True),
                                                 ("next", "results/exam-next.json", False)])
def test_every_page_of_the_exams_already_read_is_the_same_to_the_last_byte(exam, config, more):
    """``results/reading.txt`` as it stands: that exam's own config, its own raw files and B0's. ``more``: that kit's own answer stands under the page."""
    folder = os.path.join(RUNS, exam)
    with open(os.path.join(folder, config), "rb") as f:
        text = f.read()
    got = packed(os.path.join(folder, "results", "raw.tar.xz"))
    if os.path.exists(b0 := os.path.join(folder, "results", "b0.tar.xz")):
        got.update(packed(b0))
    assert hashlib.sha256(text).hexdigest()[:16] == got["exam-job.json"]["fingerprint"]        # it is the config that the machine played
    cfg = json.loads(text)
    assert not any("three_steps" in r or "seats" in r for r in cfg["rows"].values())
    page = R.page(R.reading(cfg, got))
    with open(os.path.join(folder, "results", "reading.txt"), encoding="utf-8", newline="") as f:
        then = f.read()
    assert (then.startswith(page) if more else then.rstrip("\n") == page.rstrip("\n")) and len(page) > 15000


# --- the arithmetic, on made-up sessions --------------------------------------------------------------------

def sessions(rng, n, leads, council=(5.0, 5.0)):
    """What each of the four wins in ``n`` sessions on the same cards, and the fixed file: ``leads`` of the file and of its council over the other's. The cards' luck is everybody's. The two
    files lie far apart, a council lies close to its own file, both councils do some of the same, and what the council does goes along with how the files differ."""
    out = []
    for _ in range(n):
        cards, files, both = rng.gauss(0, 200), rng.gauss(leads[0], 35), rng.gauss(10, 4)
        d = cards
        b = d + files
        a = b + both + leads[1] + rng.gauss(0, council[0]) + 0.1 * (files - leads[0])
        c = d + both + rng.gauss(0, council[1]) - 0.05 * (files - leads[0])
        out.append((a, b, c, cards + rng.gauss(-3, 30), d))
    return out


def line(rows, names, keep=True):
    cols = list(zip(*rows))
    many = [cols[NAMES.index(x)] for x in names]
    got = {"names": list(names), "sessions": len(rows), "hands": 300, "seed": 1, "stream": 0, "illegal": [0] * len(names), "minus": [
        {"a": i, "b": k, "sums": [sum(x := [p - q for p, q in zip(many[i], many[k])]), sum(v * v for v in x)]} for i in range(len(names)) for k in range(i + 1, len(names))]}
    return {**got, "kept": [list(x) for x in many]} if keep else got


def three(few, many):
    return R.in_three(few, many, TOP, "longer", TODAY, "big-tree")


def test_with_the_same_sessions_on_both_sides_the_three_steps_are_the_one_step():
    rows = sessions(random.Random(1), 60, (1.0, 0.5))
    one, steps = R.minus(line(rows, NAMES), TOP, TODAY), three(line(rows, NAMES), line(rows, [*FILES, "r-plus"], False))
    assert steps.mean == pytest.approx(one.mean, abs=1e-9) and steps.se == pytest.approx(one.se, rel=1e-9)


def test_with_more_of_the_files_sessions_it_is_the_few_sessions_steps_and_the_many_ones():
    rows = sessions(random.Random(2), 500, (1.0, 0.5))
    few, many = line(rows[:40], NAMES), line(rows, [*FILES, "r-plus"], False)
    m = lambda x, a, b: R.minus(x, a, b)      # noqa: E731
    got = three(few, many)
    assert got.mean == pytest.approx(m(few, TOP, "longer").mean + m(many, *FILES).mean - m(few, TODAY, "big-tree").mean, abs=1e-9)
    # The error once more by another road: from the sums of the pairs alone, as ``through`` does it. var(x - y) of every pair gives every covariance.
    at = {TOP: 1.0, "longer": -1.0, TODAY: -1.0, "big-tree": 1.0}

    def var(p, q):
        return 40 * m(few, p, q).se ** 2 if p != q else 0.0

    def cov(x, y):
        return -0.5 * sum(u * v * var(p, q) for p, u in x.items() for q, v in y.items())

    rest = m(many, *FILES).se
    assert got.se == pytest.approx(math.sqrt(cov(at, at) / 40 + rest ** 2 + 2 * cov(at, {"longer": 1.0, "big-tree": -1.0}) / 500), rel=1e-9)


def test_the_mean_is_right_and_the_error_is_honest_over_many_draws():
    """600 exams of one table: 30 sessions with a council, 400 of the files. The truth is 1.0 for the file and 0.5 for its council."""
    rng, draws, truth = random.Random(3), 600, 1.5
    steps, ones, apart = [], [], []
    for _ in range(draws):
        rows = sessions(rng, 400, (1.0, 0.5))
        few, many = line(rows[:30], NAMES), line(rows, FILES, False)
        steps.append(three(few, many))
        ones.append(R.minus(few, TOP, TODAY))
        apart.append(R.average_of([(a - b) - (c - d) for a, b, c, _, d in rows[:30]]).se ** 2 + R.minus(many, *FILES).se ** 2)
    for figs in (steps, ones):
        mean, spread = sum(f.mean for f in figs) / draws, R.average_of([f.mean for f in figs]).se * math.sqrt(draws)
        assert abs(mean - truth) < 3 * spread / math.sqrt(draws)                                     # both have the same average, the true one
        assert math.sqrt(sum(f.se ** 2 for f in figs) / draws) == pytest.approx(spread, rel=0.08)      # the error is as large as the luck really is
        assert 0.92 < sum(f.low < truth < f.high for f in figs) / draws < 0.975
    assert sum(f.se for f in steps) < 0.45 * sum(f.se for f in ones)
    # To leave out what the steps share would be wrong: here what the councils do goes along with how the files differ, so the error would be too small.
    assert sum(apart) < 0.9 * sum(f.se ** 2 for f in steps)


# --- in the exam ----------------------------------------------------------------------------------------------

def test_the_reader_takes_three_steps_to_todays_best_and_two_to_the_fixed_file():
    cfg, got = whole({TODAY: V0, TOP: {"weak": 15.8, "strong": 1.0}, "longer": {"weak": 2.0, "strong": 1.0}}, both=False)
    m = R.measured(cfg, got, TOP)
    assert not m["missing"] and len(m["tables"]) == 7 and len(m["turned"]) == 4
    for part, name_of in (("tables", R.play_name), ("turned", R.turned_name)):
        for t, x in m[part].items():
            for k in (1, 2):
                few, many = got[name_of("council", k, t)], got[name_of("file", k, t)]
                assert few["names"] == NAMES and TODAY not in many["names"]
                assert x["tests"][k]["best"] == three(few, many) and x["tests"][k]["best"].mean == pytest.approx(R.minus(few, TOP, TODAY).mean, abs=1e-6)
                assert x["tests"][k]["fixed"] == R.through(few, many, TOP, "longer", "r-plus")
    # The file alone is read as before: straight from its own sessions.
    alone = R.measured(cfg, got, "longer")["tables"]["formula"]["tests"][1]
    assert alone["best"] == R.minus(got[R.play_name("file", 1, "formula")], *FILES)


def test_a_table_that_lacks_what_the_steps_need_isnt_played():
    cfg, got = whole({TODAY: V0, TOP: {"weak": 15.8}, "longer": {"weak": 2.0}}, both=False)
    name = R.play_name("council", 1, "formula")
    for change in ({"kept": None}, {"kept": [x[:-1] for x in got[name]["kept"]]}, {"names": [*NAMES[:-1], "somebody"]}):
        less = {k: v for k, v in {**got[name], **change}.items() if v is not None}
        assert R.measured(cfg, {**got, name: less}, TOP)["missing"] == ["formula, test 1"]
    assert R.reading(cfg, got)["rows"][TOP]["verdict"] == "adopt"


def config():
    return json.loads(json.dumps(MC.two_councils(file=FILE)))


def test_settings_from_before_the_extra_seat_are_read_as_before():
    """Without the two words the row has no extra seat and is read in one step, as the exams that were planned before."""
    cfg, got = whole({TODAY: V0, TOP: {"weak": 15.8}, "longer": {"weak": 2.0}}, both=False)
    for k in ("three_steps", "seats"):
        del cfg["rows"][TOP][k]
    J.check_config(cfg)
    assert J.groups(cfg)["council"]["arms"] == NAMES[:-1]
    for test in (1, 2):
        few = got[R.play_name("council", test, "formula")]
        assert R.measured(cfg, got, TOP)["tables"]["formula"]["tests"][test]["best"] == R.minus(few, TOP, TODAY)


def test_three_steps_are_refused_without_what_they_need():
    def refused(change, words):
        cfg = config()
        J.check_config(cfg)
        change(cfg)
        with pytest.raises(J.Refused, match=words):
            J.check_config(cfg)

    row = lambda c: c["rows"][TOP]        # noqa: E731
    refused(lambda c: row(c).pop("seats"), "three_steps: big-tree has no seat in longer-council's own sessions")
    refused(lambda c: row(c).update(seats=[]), "has no seat in longer-council's own sessions")
    refused(lambda c: row(c).update(seats=["r4"]), "seats:|has no seat")
    refused(lambda c: row(c).update(seats=["big-tree", "r4"]), "seats: longer-council is read in three steps through whoever gets a seat")
    refused(lambda c: row(c).pop("three_steps"), "seats: longer-council is read in three steps through whoever gets a seat, or nobody gets one")
    refused(lambda c: row(c).update(three_steps="r-plus"), "names the plain file under today's best")
    refused(lambda c: row(c).update(three_steps="longer"), "names the plain file under today's best")
    refused(lambda c: c.update(keep=[]), "have to be kept one by one")
    refused(lambda c: c["rows"]["longer"].update(three_steps="big-tree", seats=["big-tree"]), "three_steps: longer is read through a new file's own row")


def test_no_limit_and_no_size_moves_with_the_three_steps():
    assert R.KINDS["file"] == {"weak": -2.0, "strong": -0.75, "se": 0.22} and (R.WIN, R.STRANGER, R.LIMITS) == (2.5, 2.0, {"fcpa6": 10.0, "wide-t": 20.0})
    cfg = config()
    assert cfg["rows"][TOP]["sessions"] == {"strong": 600, "weak": 1800, "turned": 450} and cfg["rows"]["longer"]["sessions"] == MC.FULL
    assert [x["sessions"] for x in J.plays(cfg) if x["group"] == "council"] == [*[600] * 4, *[1800] * 3, *[450] * 4] * 2


def test_the_chances_on_the_page_come_from_the_exams_own_judge(capsys):
    """PLAN.md, "Three steps": a better file is hardly ever adopted in one step and mostly in three, and a file that isn't better never is."""
    m = load("chances")
    alone, one, three_ = (m.file_chances(1.0, 0.6, how, 300) for how in ("alone", "one", "three"))
    assert alone["adopt"] > 0.98 and one["adopt"] < 0.05 and 0.78 < three_["adopt"] < 0.94 and 0.06 < three_["stopped: weak"] < 0.24
    for lead in ((0.0, 0.0), (-1.0, -1.0)):
        assert all(m.file_chances(*lead, how, 200)["adopt"] < 0.02 for how in ("alone", "one", "three"))
    assert m.file_chances(1.0, 0.6, "three", 300, {"weak": 2700})["adopt"] > three_["adopt"] + 0.05 and m.more_weak(2700) == pytest.approx(14.625)
    # The spreads are the third exam's own, to the digits on the page.
    m.R.load, was = lambda _: packed(os.path.join(RUNS, "next", "results", "raw.tar.xz")), m.R.load
    try:
        m.file_spreads("")
    finally:
        m.R.load = was
    said = capsys.readouterr().out
    for k in m.FILES_APART:
        assert f"| {k} | {m.FILES_APART[k]:.1f} | {m.COUNCIL_ADDS[k]:.1f} | " in said and f" | {m.MANY[k]:.3f} |" in said
