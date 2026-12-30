"""The yardstick again (docs/research/runs/pluribus_yardstick/again): the bots' names, the queue that plays the rows, and the one reading."""
import importlib.util
import json
import math
import os
import random
import re
import signal
import subprocess
import sys
import time

import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
JOB = os.path.join(ROOT, "docs/research/runs/pluribus_yardstick/again")
FILES = {"FOUR": ("/x/four.bps", "/x/kf"), "BIG": ("/x/big.bps", "/x/k")}
# A match program that writes made-up numbers: every arm wins what its place says, and every tenth number takes a while.
TOY = """#!{python}
import json, sys, time
a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
done = {{json.loads(x)["number"] for x in open(a["--done"])}}
arms = a["--arms"].count(",") + 1
for n in range(int(a["--first"]), int(a["--first"]) + int(a["--count"])):
    if n in done: continue
    time.sleep(float({wait}))
    arm = lambda k: {{"chips": 0.0, "ways": [0.0, 1.0 * k, 1.0 * k], "streets": [0, 0, 0, 0], "odd": 0, "thinking": 0, "pricing": 0}}
    print(json.dumps({{"number": n, "hands": int(a["--hands"]), "seconds": 1.0, "arms": [arm(k) for k in range(arms)]}}), flush=True)
"""


def module(name):
    sys.path.insert(0, JOB)
    try:
        spec = importlib.util.spec_from_file_location(f"yardstick_again_{name}", os.path.join(JOB, name + ".py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        return m
    finally:
        sys.path.remove(JOB)


bots, read = module("bots"), module("read")
T = read.T


def test_our_bot_is_the_exams_candidate_and_the_yardstick_is_the_old_one(monkeypatch, tmp_path):
    monkeypatch.delenv("EXAM", raising=False)
    cfg = {**json.load(open(os.path.join(bots.KIT, "settings-FOUR.json"))), "candidate": bots.page()["candidate"], "open": []}
    (tmp_path / "exam.json").write_text(json.dumps(cfg))
    monkeypatch.setenv("KIT", str(tmp_path / "exam.json"))
    assert bots.same().endswith(cfg["candidate"])
    ours, word = bots.name("ours", FILES), cfg["searchers"][cfg["candidate"]]
    assert ours == (f"both:hands={word['guess']}:council:/x/four.bps?tables=/x/kf&read={cfg['read']}&map=1&{cfg['council']}"
                    f"|over:{word['search']}@blueprint:/x/four.bps?tables=/x/kf&read={cfg['read']}&map=1")
    assert bots.name("yard", FILES) == "free:yardstick:@blueprint:/x/big.bps?tables=/x/k&read=never-all-in+near-all-in&map=1"
    assert ours.endswith("@" + bots.name("plain-four", FILES))


def test_nothing_is_launched_with_another_candidate_or_an_open_one(monkeypatch, tmp_path):
    cfg = json.load(open(os.path.join(bots.KIT, "settings-FOUR.json")))
    monkeypatch.setenv("KIT", str(tmp_path / "exam.json"))
    for change, says in (({"candidate": {"G": "GO", "GO": "G"}[bots.page()["candidate"]], "open": []}, "isn't the exam's candidate"), ({"open": ["G or GO"]}, "isn't closed"), ({"patch": "x", "open": []}, "mend")):
        (tmp_path / "exam.json").write_text(json.dumps({**cfg, **change}))
        with pytest.raises(SystemExit, match=says):
            bots.same()


def test_the_job_brings_the_file_that_the_exam_judges():
    plan = json.load(open(os.path.join(JOB, "plan.json")))
    assert plan["its own files"]["four-flopturn"]["sha256"] == bots.page()["sha256"]
    assert plan["must hold"].endswith("again/bots.py same")


def test_the_candidates_one_word_is_the_exams(monkeypatch, tmp_path):
    cfg = json.load(open(os.path.join(bots.KIT, "settings-FOUR.json")))
    said = {}
    for word in ("G", "GO"):
        (tmp_path / f"{word}.json").write_text(json.dumps({**cfg, "candidate": word}))
        monkeypatch.setenv("KIT", str(tmp_path / f"{word}.json"))
        said[word] = bots.from_the_exam()[0]["ours"]
    assert "unless=odd" in said["GO"] and said["GO"].replace("&unless=odd", "") == said["G"]


def test_the_seeds_are_the_registered_ones():
    page = open(os.path.join(ROOT, "docs/research/seeds.json")).read()
    first, last = map(int, re.search(r'"yardstick-again".*?"seeds": \[\s*(\d+),\s*(\d+)', page, re.S).groups())
    seeds = [T.ROWS[n]["seed"] for n in T.TWINS]      # a twin sits on its row's cards
    assert all(T.ROWS[t]["seed"] == T.ROWS[n]["seed"] for n, t in T.TWINS.items())
    assert len(set(seeds)) == len(seeds) and all(first <= s < T.PRACTICE for s in seeds) and T.PRACTICE + 4 == last
    people = {x["players"] for x in T.ROWS.values() if "players" in x}
    assert all(1316601 <= p <= 1316700 for p in people)      # tuning, never the exam's judging ones


@pytest.fixture
def toy(tmp_path):
    def make(wait="0"):
        at = tmp_path / "forks"
        at.write_text(TOY.format(python=sys.executable, wait=wait))
        at.chmod(0o755)
        return {**{k: v for k, v in os.environ.items() if k not in ("KIT", "EXAM", "PRACTICE")}, "FORKS": str(at), "OUT": str(tmp_path / "out"), "T": "2", "BOT": "plcp:/x/b", "PRACTICE": "1", "COUNT": "30",
                **{k: "?tables=".join(v) for k, v in FILES.items()}}
    return make


def play(env, *rows):
    return subprocess.run([sys.executable, os.path.join(JOB, "play.py"), *rows], env=env, capture_output=True, text=True, timeout=60)


def test_two_rows_play_at_once_and_nothing_is_played_twice(toy, tmp_path):
    env = toy()
    assert play(env, "ours-among-yards", "outside").returncode == 0
    got = read.load(str(tmp_path / "out/practice"), "outside")
    assert sorted(got) == list(range(30)) and len(got[0]["arms"]) == 2
    files = sorted(os.listdir(tmp_path / "out/practice"))
    again = play(env, "ours-among-yards", "outside")
    assert again.returncode == 0 and "30 of 30" in again.stdout and files == sorted(os.listdir(tmp_path / "out/practice"))
    # One after the other gives the same.
    one = {**env, "AT_ONCE": "1", "OUT": str(tmp_path / "one")}
    assert play(one, "ours-among-yards", "outside", "formula").returncode == 0
    assert len(read.load(str(tmp_path / "one/practice"), "formula")) == 30 and read.load(str(tmp_path / "one/practice"), "outside") == got
    # Another bot under the same row's name: nothing is mixed.
    assert play({**env, "BOT": "plcp:/x/c"}, "outside").returncode != 0


def test_a_stop_keeps_what_was_finished(toy, tmp_path):
    env = toy("0.1")
    p = subprocess.Popen([sys.executable, os.path.join(JOB, "play.py"), "ours-among-yards"], env=env, stdout=subprocess.DEVNULL)
    time.sleep(1.8)
    p.send_signal(signal.SIGTERM)
    assert p.wait(10) == 75
    some = read.load(str(tmp_path / "out/practice"), "ours-among-yards")
    assert 0 < len(some) < 30
    assert play(toy("0"), "ours-among-yards").returncode == 0
    assert len(read.load(str(tmp_path / "out/practice"), "ours-among-yards")) == 30


def rows(folder, wins, share=1.0, gap=None, odd=0, spread=100.0):
    """Made-up rows: ``wins`` bb/100 for each row and bot. The luck of a hand is shared by the bots of a row."""
    rng = random.Random(5)
    os.makedirs(folder / "rows", exist_ok=True)
    for name, x in T.ROWS.items():
        lines = []
        for i in range(round(share * x["count"])):
            if (name, i) == gap:
                continue
            luck, arms = random.Random(f"{x['seed']} {i}").gauss(0, spread / x["hands"] ** 0.5), []      # of the file against the common one: the same in a row and in its twin
            for bot in x["arms"]:
                v = (wins[name, bot] + luck * (T.OF.get(bot, bot) != x["plain"])) * x["hands"]
                arms.append({"chips": v + rng.gauss(0, 9 * x["hands"] ** 0.5), "ways": [0, v, v if x["ways"].endswith("all") else 0], "streets": [v, 0, 0, 0], "odd": odd, "thinking": 1, "pricing": 1})
            lines.append(json.dumps({"number": x.get("first", 0) + i, "hands": x["hands"], "seconds": 1, "arms": arms}) + "\n")
        for k in range(0, len(lines), 40):
            (folder / "rows" / f"{name}.{json.loads(lines[k])['number']}.jsonl").write_text("".join(lines[k:k + 40]))


WINS = {**{(n, "ours"): 9.0 for n in ("outside", *T.WEAK)}, **{(n, "yard"): 3.0 for n in ("outside", *T.WEAK)},
        ("ours-among-yards", "ours"): 5.0, ("yard-among-ours", "yard"): -5.0,
        **{(t, f): {"plain-four": 2.0, "plain-big": -2.0}[f] for t in T.TWINS.values() for f in T.ROWS[t]["arms"]}}


def figure(text, starts):
    line = next(x for x in text.splitlines() if x.startswith("| " + starts))
    return [float(x) for x in re.search(r"([+-][\d.]+) ± ([\d.]+)", line).groups()], line


def test_the_reading_finds_what_was_put_in(tmp_path):
    rows(tmp_path, WINS, spread=30.0)
    text = read.reading(str(tmp_path))
    (m, e), line = figure(text, "1. Face to face")
    assert abs(m - 5.0) < 4 * e and "AHEAD" in line
    (m, e), line = figure(text, "2. Among five of the outside bot")
    assert abs(m - 6.0) < 4 * e and "AHEAD" in line
    (_, alone), _ = figure(text, "outside |")
    assert e < 0.6 * alone      # the twin's many hands take most of the luck away
    (m, e), _ = figure(text, "3. Weak tables")
    assert abs(m - 6.0) < 4 * e
    outside = figure(text, "2. Among five")[0]
    (m, e), _ = figure(text, "Among strong strangers")
    assert m == pytest.approx(outside[0] - 2.40, abs=0.011) and e == pytest.approx(math.hypot(1.27, outside[1]), abs=0.011)
    assert "The instrument held" in text and "too short" not in text


def test_the_twin_takes_luck_away_and_nothing_else():
    rng, sums = random.Random(3), []
    for _ in range(400):
        files = [rng.gauss(1.0, 3.0) for _ in range(300)]
        row = [f + rng.gauss(0.5, 1.0) for f in files[:50]]      # 1.5 a number
        sums.append((*read.with_twin(row, files), *read.mean(row)))
    of = lambda k: [s[k] for s in sums]
    m, e = read.mean(of(0))
    assert abs(m - 1.5) < 4 * e
    assert e * 20 == pytest.approx(sum(of(1)) / 400, rel=0.12)      # the error it gives is the one it has
    assert sum(of(1)) < 0.6 * sum(of(3))
    assert read.with_twin(row, files[:49]) == read.mean(row)      # a twin that isn't longer than its row isn't used
    # A twin that has nothing in common with its row does no harm.
    other = [[rng.gauss(0.0, 9.0) for _ in range(300)] for _ in range(200)]
    both = [(read.with_twin(r, f)[1], read.mean(r)[1]) for f in other for r in [[rng.gauss(0.0, 1.0) for _ in range(50)]]]
    assert sum(a for a, _ in both) < 1.03 * sum(b for _, b in both)


def test_the_words_change_at_2_8_errors():
    assert "AHEAD" in read.word(2.8, 1.0) and "BEHIND" in read.word(-2.8, 1.0)
    assert read.word(2.7, 1.0) == "not told apart, +0.70 to +4.70"


def test_a_row_is_read_up_to_its_first_gap_and_a_short_one_not_at_all(tmp_path):
    n = T.ROWS["outside"]["count"]
    rows(tmp_path / "a", WINS, gap=("outside", round(0.6 * n)))
    assert f"| outside | {round(0.6 * n) * T.ROWS['outside']['hands']:,} |" in read.reading(str(tmp_path / "a"))
    rows(tmp_path / "b", WINS, gap=("outside", round(0.4 * n)))
    with pytest.raises(SystemExit, match="nothing is read: outside"):
        read.reading(str(tmp_path / "b"))
    # A weak table that is too short is left out, and the page says so.
    rows(tmp_path / "c", WINS, gap=("learned", 3))
    text = read.reading(str(tmp_path / "c"))
    assert "Not read, too short:** learned" in text and "the mean of formula, amateur," in text


def test_a_broken_instrument_is_said_first(tmp_path):
    rows(tmp_path, WINS, odd=1)
    assert "LOOK AT THE INSTRUMENT FIRST" in read.reading(str(tmp_path)).splitlines()[2]


def test_the_old_digits_may_differ_twice(tmp_path):
    keys = ("chips", "ways", "noise", "streets", "decisions", "forks", "odd")
    want = [x.split(" ", 1) for x in open(os.path.join(JOB, "../programs/d_practice.txt"))]

    def put(wrong):
        for f in tmp_path.glob("*.jsonl"):
            f.unlink()
        for i, (row, rest) in enumerate(want):
            n, *v = json.loads(rest)
            v[0] += i < wrong
            with open(tmp_path / f"practice-{row}.jsonl", "a") as f:
                f.write(json.dumps({"number": n, "arms": [dict(zip(keys, v))]}) + "\n")
        return read.old(str(tmp_path))
    assert put(0) and put(2) and not put(3)


def test_the_minutes_follow_from_the_practices_seconds(toy, tmp_path, capsys):
    assert play(toy(), "ours-among-yards", "ours-among-yards-files", "yard-among-ours", "yard-among-ours-files").returncode == 0
    read.minutes(str(tmp_path / "out"))
    hands = sum(T.ROWS[n]["count"] for n in ("ours-among-yards", "ours-among-yards-files", "yard-among-ours", "yard-among-ours-files"))      # the toy: a second a number of 300 hands
    said = capsys.readouterr().out.splitlines()
    assert f"about {hands / 1.6 / 64 / 60:.0f} minutes" in said[0] and "not measured: outside" in said[1]
