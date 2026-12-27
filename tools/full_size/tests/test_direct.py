"""The direct test of `five`'s earlier files (docs/research/runs/next_tree/long_training/DIRECT.md): its job is the one that played big-tree's, and its rule finds what was put in."""
import importlib.util
import json
import math
import os

import pytest

from tools.cloud import settings as cloud
from tools.exam import job as J
from tools.exam import make_config
from tools.exam import read as R
from tools.exam import steps as S

MC = make_config.as_of("fourth")         # its page of the new file is `five`'s
RUNS = os.path.join(J.ROOT, "docs", "research", "runs")
FOLDER = os.path.join(RUNS, "next_tree", "long_training", "direct")


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


F = module("direct_figure_test", os.path.join(FOLDER, "figure.py"))
M = F.M


def record(home, made):
    (home / "one-tree-1" / "results").mkdir(parents=True, exist_ok=True)
    (home / "one-tree-1" / "results" / "s1b-bp2-summary.json").write_text(json.dumps({"complete": True, "training": {"files": made}}))


@pytest.fixture
def kit(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    m = module("direct_prepare", os.path.join(RUNS, "exam", "after", "prepare.py"))
    m.job(FOLDER)
    files = m.load("steps.json")["files"]
    m.made = [{"file": files[n]["file"], "bytes": 10993913000 + k, "sha256": str(k) * 64, "iterations": 5} for k, n in enumerate(M.FILES[:2])] + [{k: files["five"][k] for k in ("file", "bytes", "sha256")}]
    record(tmp_path, m.made)
    return m


def test_the_job_is_written_by_its_program_and_the_exams_own_checks_take_it(kit):
    assert kit.load("steps.json") == M.job()
    cfg = kit.config()
    assert set(cfg["files"]) == {*M.FILES, "second"} and set(cfg["trained"]) == {"stranger"} and cfg["fetched"] == ["b"]
    assert [cfg["files"][n]["sha256"][:2] for n in M.FILES] == ["00", "11", "83"]
    with open(MC.NEW_FILE, encoding="utf-8") as f:
        five = json.load(f)
    assert (cfg["files"]["five"]["sha256"], cfg["files"]["five"]["file"]) == (five["sha256"], five["file"])
    text = json.dumps(cfg["steps"])
    assert not any(w in text for w in ("council:", "respond", "wide-t", "fcpa6"))


def test_another_trainings_record_is_refused(kit, tmp_path):
    for made in ([*kit.made[:2], {**kit.made[2], "sha256": "f" * 64}], [kit.made[1], kit.made[0], kit.made[2]]):
        record(tmp_path, made)
        with pytest.raises(SystemExit, match="another training's record"):
            kit.config()


def test_the_commands_are_those_that_played_big_trees_files(kit, tmp_path):
    """Word for word but for the files, the seed and the sessions at the weak tables."""
    cfg, old = kit.config(), module("four_files_direct", os.path.join(RUNS, "trainer_hands", "full_size", "longer", "four_files.py"))
    s = cfg["steps"][0]
    job = S.Steps(cfg, str(tmp_path / "d"), text="", blueprint="/bin/blueprint")
    job.bins["exam"], job.threads = "/bin/exam", 64
    got = {r["to"][:-5]: [job.fill(s, x) for x in r["cmd"]] for r in s["runs"]}
    files = [job.agent(n) for n in M.FILES]
    old.SEED, old.FILES, old.SESSIONS = M.SEED, M.FILES, M.SESSIONS
    want = old.commands("/bin/exam", {"files": files, "strangers": {k: job.agent(v) for k, v in M.STRANGERS.items()}}, 64)
    assert got == want and s["at_once"] == old.AT_ONCE and len({a.split("?")[1] for a in files}) == 1
    assert R.RANGES["tuning"][0] <= M.SEED <= R.RANGES["tuning"][1]


def test_its_settings_and_its_price(kit, tmp_path):
    (tmp_path / kit.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s@p.iam.gserviceaccount.com\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)) == "ready: early"
    s = cloud.load(str(tmp_path / kit.SETTINGS), environ={}, require_file=True)
    assert s.RUN_NAME == "five-early-1" and s.BUDGET_USD == 2 and s.DELETE_WHEN_FINISHED
    got = kit.env(str(tmp_path / kit.SETTINGS))
    assert set(got["REUSE_ARTIFACTS"].split(",")) == {*(f"one-tree-1:{x['file']}" for x in kit.made), f"stranger2:{kit.files()['second']['file']}", "exam-trial-1:exam-stranger.bps"}
    assert set(got["TRAINER_FILES"].split(",")) == {"~/abstraction/k200", "~/abstraction/k200-second"}
    cost, cap = (float(x.split()[0].rstrip(",")) for x in kit.price().rsplit("$", 2)[1:])
    assert cost < 1 and cap == 2
    s = kit.load("steps.json")
    assert s["start"] + s["steps"][0]["limit"] + 15 < cap / s["an hour"] * 60


# --- the rule ---

def line(means, sessions, spread):
    """A line of ``exam play`` in which the files won ``means``, and any two lie ``spread`` apart in a session."""
    def sums(m, sd):
        return [m * sessions, (sd ** 2 * (sessions - 1) / sessions + m ** 2) * sessions]
    n = len(means)
    return {"sessions": sessions, "illegal": [0] * n, "arms": [sums(m, 100) for m in means], "minus": [{"a": a, "b": b, "sums": sums(means[a] - means[b], spread)} for a in range(n) for b in range(a + 1, n)]}


def played(folder, strong, soft):
    for name, part, _ in M.tables():
        up = soft if part == "weak" else strong if part == "strong" else [-x for x in strong]
        (folder / f"after-early--{name}.json").write_text(json.dumps(line(up, M.SESSIONS[part], 20)))
    return str(folder)


def test_the_tables_say_what_was_won(tmp_path):
    got = F.load(played(tmp_path, [0, 0.4, 0.6], [0, 1.0, 1.5]))
    assert F.ahead(got, "five-409", "five-204").mean == pytest.approx(0.4) and F.ahead(got, "five", "five-409").mean == pytest.approx(0.2)
    assert F.weak(got, "five", "five-204").mean == pytest.approx(1.5) and "| **Among the three strangers** | +0.40" in F.early(got)
    y, v = F.doublings(got, F.ahead)
    assert y == pytest.approx([0.4, 0.2]) and v[0][1] < 0       # both have the file in the middle
    (tmp_path / "after-early--lone-bot.json").unlink()
    with pytest.raises(SystemExit, match="lone-bot is missing"):
        F.load(str(tmp_path))


def free(*steps, e=0.05):
    return list(steps), [[e * e if i == j else 0.0 for j in range(len(steps))] for i in range(len(steps))]


def test_the_fade_that_was_put_in_comes_out():
    for f in (0.25, 0.5, 0.75):
        m, se = F.middle(F.fades(free(1, f, f * f, e=0.02)))
        assert m == pytest.approx(f, abs=0.03) and se < 0.05
    assert F.middle(F.fades(free(0.0, 0.0, e=0.1)))[0] == pytest.approx(0.5, abs=0.05)      # nothing known: every fade counts the same
    one, both = F.middle(F.fades(free(1, 0.5, e=0.1))), F.middle(F.fades(free(1, 0.5, e=0.1), free(2, 1, 0.5, e=0.1)))
    assert both[1] < one[1]


def test_practice_and_finer_cards_are_added_as_the_page_says():
    half = [float(f == 0.5) for f in F.FADES]
    m, se = F.practice((0.4, 0.0), half, 4)
    assert m == pytest.approx(0.4 * (0.5 + 0.25)) and se == pytest.approx(0, abs=1e-9)
    assert F.practice((0.4, 0.0), half, 8)[0] == pytest.approx(0.4 * (0.5 + 0.25 + 0.125))
    assert F.plus((0.3, 0.3), (0.8, 0.4)) == (pytest.approx(0.9), pytest.approx(math.hypot(0.3, 0.3)))
    assert F.plus((0.3, 0.0), (-0.8, 0.4))[0] == pytest.approx(-0.5) and F.plus((0.3, 0.1), None) == (0.3, 0.1)


def test_who_gets_a_yes():
    assert F.why_not(0.5, (-0.3, 0.2), 5.0) == [] and len(F.why_not(0.49, (-0.5, 0.2), 5.1)) == 3 and F.why_not(0.9, (0, 1), None) == ["fcpa6 hasn't played it"]
    assert F.choice({"k200": (True, 0.60), "flopturn": (True, 0.64)}) == "k200" and F.choice({"k200": (True, 0.60), "flopturn": (True, 0.66)}) == "flopturn"
    assert F.choice({"k200": (False, 0.4), "flopturn": (True, 0.5)}) == "flopturn" and F.choice({"k200": (False, 0.4), "flopturn": (False, 0.4)}) is None


def test_twice_is_taken_unless_four_times_is_clearly_better():
    said = {"k200": (False, 0.1), "flopturn": (True, 0.70)}
    assert [F.length("flopturn", said, two) for two in ((True, 0.60), (True, 0.61), (False, 0.49))] == [4, 2, 4]
    assert F.length(None, said, (True, 0.5)) == 2 and F.length(None, said, (False, 0.4)) == 0
    assert F.practice((0.4, 0.0), [float(f == 0.5) for f in F.FADES], 2)[0] == pytest.approx(0.2)


class Lab:
    """The lab's reader with made-up sets: every file's strength is known, and each pair has an error of 0.05."""
    LEAST, LEAST_END = 5, 3
    AT = {"k200": {25: 0.0, 50: 0.8, 100: 1.2, 200: 1.4}, "flopturn": {25: 0.0, 50: 1.0, 100: 2.0, 200: 2.6}}

    def __init__(self, end=5):
        self.end = end

    def whole(self, outs, group):
        return [("x", str(k)) for k in range(6 if group == "through" else self.end)]

    def strangers(self, have, a, b):
        (x, m), (y, n) = (w.split("-") for w in (a, b))
        return [self.AT[x][int(m)] - self.AT[y][int(n)], 0.05]

    def gap(self, have, tables, a, b):
        return self.strangers(have, a, b)

    def over(self, pairs):
        return [sum(p[0] for p in pairs) / len(pairs), math.hypot(math.sqrt(sum(p[1] ** 2 for p in pairs)) / len(pairs), 0.2 / math.sqrt(len(pairs)))]

    def attacks(self, outs):
        return {}

    def attacked(self, got, a, b):
        return [1.0, 0.5, 2]


def test_the_whole_way_from_rows_to_a_word(tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(F, "chance", lambda figs, repeats=0: seen.append(figs) or (0.7 if figs["strangers"][0] > 0.2 else 0.1))
    x = F.lab(Lab(), ["x"])
    assert x["steps"]["strangers"][0] == pytest.approx([0.8, 0.4, 0.2]) and x[4]["k200"]["finer"] == {} and x[4]["flopturn"]["finer"]["strangers"][0] == pytest.approx(0.8)
    said = F.page(F.load(played(tmp_path, [0, 0.4, 0.6], [0, 1.0, 1.5])), x)
    # The last doubling at full size was 0.2 and half is left each time: 0.15 more. Finer cards add 0.8 in the lab, 0.6 at full size.
    assert [f["strangers"][0] for f in seen[:3]] == [pytest.approx(0.25, abs=0.03), pytest.approx(0.15, abs=0.03), pytest.approx(0.75, abs=0.03)]      # twice, with the cards after 50 million (+0.2); then four times
    assert "ANSWER: four times the practice, finer cards, may be proposed" in said and said.count("shown only") == 3        # eight times, and twice as long as nobody said that it counts
    monkeypatch.setattr(F, "TWICE", True)
    assert "ANSWER: twice the practice, finer cards, may be proposed" in F.page(F.load(str(tmp_path)), x)
    monkeypatch.setattr(F, "TWICE", False)
    few = F.lab(Lab(end=2), ["x"])
    assert few[8] is None and len(few["steps"]["weak"][0]) == 2
    flat = F.page(F.load(played(tmp_path, [0, 0.4, 0.4], [0, 1.0, 1.0])), {**few, 4: {a: {**few[4][a], "finer": {}} for a in few[4]}})
    assert "ANSWER: NO." in flat


def test_the_chance_comes_from_the_exams_own_reader():
    sure = {t: (3.0, 0.1) for t in ("strangers", *F.WEAK)}
    assert F.chance(sure, 60) > 0.9 and F.chance({t: (-0.5, 0.1) for t in sure}, 60) == 0


def test_the_page_after_the_run_reads_the_nine_tables(kit, tmp_path):
    played(tmp_path, [0, 0.4, 0.6], [0, 1.0, 1.5])
    (tmp_path / "after-early.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 600}))
    said = kit.result(str(tmp_path))
    assert "# The rented job five-early-1" in said and "+0.40" in said and "COULDN'T" not in said
