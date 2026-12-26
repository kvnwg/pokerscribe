"""The exam of a thinking bot on a new file (docs/research/runs/exam/thinker/kit/new_file.py, FIVE.md): the sum of three pieces, and who gets through, on made-up rows."""
import copy
import math
import os
import random
import sys

import pytest

import tools.exam.tests.test_thinker_kit as T

K = T.K
with pytest.MonkeyPatch.context() as patch:
    patch.setitem(sys.modules, "kit", K)
    N = T.program("new_file")
THIRD = os.path.join(T.J.ROOT, "docs", "research", "runs", "exam", "next", "results", "reading.txt")
STRONG, WEAK = ("big-tree", "stranger (stranger)", "second (stranger)", "bot (stranger)"), ("formula", "amateur", "learned")


@pytest.fixture
def cfg(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("EXAM", "FIVE")
    return {**K.settings(), **dict.fromkeys(K.BESIDE), "against": "D", "br6 in its own tree": {"holds": True, "said": "It wins 1 less than from R+."},
            "rented": {"page": "reading.txt", "file": "five", "bot": "five-council"}}


def reading(strong=1.0, weak=0.6, verdict="adopt", se=0.4, weak_se=0.95):
    """The rented exam's page, as tools/exam/read.py prints it."""
    row = lambda who, x, e, over: f"| {who} | 540,000 | {x:+.2f} ± {e:.2f} | {x:+.2f} ± {e:.2f} | {x:+.2f} ± {e / math.sqrt(2):.2f} | {over} | ahead |"
    pool = lambda who, x, e, over: f"| **{who}** | | {x:+.2f} ± {e:.2f} | {x:+.2f} ± {e:.2f} | {x:+.2f} ± {e / math.sqrt(2):.2f} | {over} | |"
    lines = []
    for name, said in (("five", "adopt"), ("five-council", verdict)):
        lines += [f"# {name}: {said}", "", "Why:", "", "## 1. Does it beat strong players? yes", "", *[row(t, strong, se, "+2.40 ± 0.30") for t in STRONG],
                  pool("All strong files", strong, se / 2, "+2.40 ± 0.15"), pool("Strangers only", strong, se / math.sqrt(3), "+2.20 ± 0.18"), "",
                  "## 2. Does it beat weaker players? yes", "", *[row(t, weak, weak_se, "+16.00 ± 0.90") for t in WEAK], pool("All weak tables", weak, weak_se / math.sqrt(3), "+16.00 ± 0.60"), "",
                  "## Beside B0, the old rule engine (reported, it decides nothing)", "", "| formula | 300,000 | +42.5 ± 1.6 | +29.9 ± 1.6 | +12.6 ± 1.7 | ahead |", "",
                  "## The other seating: one strong file among five of it", "", *[row(t, -strong, se, "-2.10 ± 0.30") for t in STRONG], pool("All strong files", -strong, se / 2, "-2.10 ± 0.15"),
                  pool("Strangers only", -strong, se / math.sqrt(3), "-2.00 ± 0.18"), "", "## 3. Does it fail anything?", "", "| attacker fcpa6 | -1.21 ± 2.88 | under 10 | holds |",
                  "| attacker wide-t | -50.20 ± 4.19 | under 20 | holds |", ""]
    return "\n".join(lines + ["# The next bot: adopt", ""])


def exam(cfg, monkeypatch, tmp_path, better, before=None, **page):
    """The whole page. ``better``: what thinking adds on the new file (and to today's best: "best"). ``before``: what D's exam said of it."""
    (tmp_path / "reading.txt").write_text(reading(**page), encoding="utf-8")
    monkeypatch.setattr(K, "ROOT", str(tmp_path))
    best = better.pop("best", 2.0)
    better = {"rival": best, **better, **{f"best-{t}": best for t in cfg["strong"]}}
    cfg = {**cfg, "best": {**cfg["best"], "hands": {"strong": 40 * cfg["session"], "weak": 0, "alone": 0}}}        # as many sessions as T.rows makes
    cfg, got = T.rows(cfg, better)
    old_cfg = K.settings(os.path.join(T.KIT, "settings-D.json"))
    old_cfg, old_got = T.rows(old_cfg, {"strong": best, "weak": 0.5, "alone": -best, **(before or {})})
    return N.read(cfg, got, (old_cfg, old_got, K.parts(old_cfg), []), {})


GOOD = {"strong": 2.0, "weak": 0.5, "alone": -2.0}


def test_the_rented_page_is_read_as_the_exams_reader_prints_it():
    text = open(THIRD, encoding="utf-8").read()
    alone, both = N.card(text, "big-tree"), N.card(text, "big-tree-council")
    assert (alone["verdict"], both["verdict"]) == ("adopt", "adopt")
    assert [str(f) for f in both["strong"]["small"]] == ["+0.56 ± 0.37", "-0.01 ± 0.37", "+0.27 ± 0.26", "+1.14 ± 0.28"]
    known = N.over_fixed(alone, both)
    with open(os.path.join(T.KIT, "settings.json"), encoding="utf-8") as f:       # what C's exam wrote down by hand from the same page
        by_hand = T.json.load(f)["known"]
    assert {k: v for k, v in by_hand.items() if k not in ("about", "read")} == known
    # B0's table has as many columns and is nobody's lead.
    assert str(both["weak"]["formula"][0]) == "+15.86 ± 1.26"
    with pytest.raises(SystemExit, match="no card for five"):
        N.card(text, "five")


def test_the_error_of_the_sum_is_the_one_that_a_thousand_exams_show():
    rng, seen, said = random.Random(4), [], []
    for _ in range(1500):
        shared = [rng.gauss(0, 1) for _ in range(40)]
        adds = {k: 3 + shared[k] + rng.gauss(0, 0.5) for k in range(40)}
        beside = {k: 1 + shared[k] + rng.gauss(0, 0.5) for k in range(25)}
        f = N.together(K.Fig(rng.gauss(1, 0.1), 0.1), adds, beside, [1 + rng.gauss(0, 1.1) for _ in range(30)])
        seen.append(f.mean)
        said.append(f.se ** 2)
    mean = sum(seen) / len(seen)
    spread = math.sqrt(sum((x - mean) ** 2 for x in seen) / (len(seen) - 1))
    assert abs(mean - 3) < 0.03 and abs(math.sqrt(sum(said) / len(said)) / spread - 1) < 0.06
    alone = N.together(K.Fig(1.0, 0.0), {0: 1.0, 1: 3.0, 2: 5.0}, {}, [])       # today's best without search: one piece less
    assert alone.mean == 4.0 and abs(alone.se - 2 / math.sqrt(3)) < 1e-12


def test_who_gets_through(cfg, monkeypatch, tmp_path):
    run = lambda better, cfg_=cfg, **more: exam(copy.deepcopy(cfg_), monkeypatch, tmp_path, dict(better), **more)
    word = lambda page: next(x for x in page.splitlines() if x.startswith("# The exam")).split("thinking: ")[1]
    ours = {"somebody who fools the notes": {"holds": True, "said": "Played."}}
    good = run(GOOD, {**cfg, **ours}, se=0.2, weak_se=0.5)
    assert word(good) == "passes: adopted on the owner's word" and good.count(": yes**") == 3
    assert "NOT TO BE ADOPTED YET" in word(run(GOOD, se=0.2, weak_se=0.5))              # nobody has tried to fool its notes
    # The file is no better: its thinking wins, the whole bot doesn't beat today's best.
    same = run(GOOD, strong=0.0, weak=0.0, se=0.2, weak_se=0.5)
    assert word(same) == "don't adopt" and "3. The whole bot against today's best: NO" in same and "2. The thinking by itself, on the new file: yes" in same
    # A far better file can't carry bad thinking through, though the whole bot is ahead.
    bad = run({"strong": -1.5, "weak": -1.0, "alone": 1.5, "best": 0.0}, strong=5.0, weak=5.0, se=0.2, weak_se=0.5)
    assert word(bad) == "don't adopt" and "3. The whole bot against today's best: yes" in bad and "2. The thinking by itself, on the new file: NO" in bad
    # The file's own exam and BR6 have to be there and to say yes.
    learned = run({**GOOD, "learned": -4.0}, weak=6.0, se=0.2, weak_se=0.5)      # the file makes up for it, and that doesn't help
    assert word(learned) == "don't adopt" and "- learned: " in learned and "against the same bot without its thinking, the limit is -2" in learned and "against today's best: yes" in learned
    assert "1. The file by itself (the rented exam): NO" in run(GOOD, verdict="not yet", se=0.2, weak_se=0.5)
    assert word(run(GOOD, {**cfg, "br6 in its own tree": {"holds": False, "said": "It wins 9 more."}}, se=0.2, weak_se=0.5)) == "don't adopt"
    for k in ("against", "rented", "br6 in its own tree"):
        assert f'"{k}" isn\'t in the settings yet' in run(GOOD, {**cfg, k: None})
    # One weak kind behind today's best by more than the limit.
    kind = run({**GOOD, "learned": -4.0}, se=0.2, weak_se=0.5)
    assert word(kind) == "don't adopt" and any(x.startswith("- learned: ") and "against today's best, the limit is -2" in x for x in kind.splitlines())


def test_today_s_best_can_be_either_thinker_or_nobody(cfg, monkeypatch, tmp_path):
    row = lambda page, of: next(x for x in page.splitlines() if x.startswith(f"| {of} |") or x.startswith(f"| **{of}**")).split("|")
    run = lambda who, before: exam({**copy.deepcopy(cfg), "against": who}, monkeypatch, tmp_path, dict(GOOD), before=before, se=0.2, weak_se=0.5)
    whole = lambda page, of: float(row(page, of)[6].strip("* ").split(" ")[0])
    # The file +1.0, thinking adds 2.0 to it: against D (+2.0 on the old file), against C (+0.5 there), against the bot without search.
    d, c, none = (run(who, {"rival": 0.5}) for who in ("D", "C", "council"))
    assert abs(whole(d, "bot (stranger)") - 1.0) < 0.02 and abs(whole(none, "bot (stranger)") - 3.0) < 0.02
    # C's own rows: 2.0 in the new parts (``rival`` there is the made-up best) and 0.5 in D's exam, 40 sessions each.
    assert abs(whole(c, "bot (stranger)") - 1.75) < 0.02
    assert abs(whole(d, "formula") - 0.6) < 0.02                                       # no part of its own at the weak tables: D's rows alone


def test_what_is_played(cfg):
    parts, seeds = K.parts(cfg), {"deals": 5, "players": [1, 2], "people": 3}
    made = {n: K.command({**cfg, "files": {**cfg["files"], "five": {**cfg["files"]["five"], "sha256": "0" * 64}}}, p, 0, 4, seeds, "forks", 4) for n, p in parts.items()}
    word = lambda n, k: made[n][made[n].index(k) + 1]
    tiny, plain = cfg["read"], cfg["strangers read"]
    for n in ("small-1", "big-tree-2", "bot-1"):
        a, b = made[n], made["best-" + n]
        assert "five/strategy.bps" in word(n, "--plain") and "big-tree/strategy.bps" in word("best-" + n, "--plain")
        assert "five" not in " ".join(b) and "big-tree" not in word(n, "--arms")
        for k in ("--players", "--seed", "--hands", "--first", "--ways"):          # the same seats on the same cards
            assert a[a.index(k)] == b[b.index(k)] and word(n, k) == word("best-" + n, k)
        assert word("best-" + n, "--arms").count("council") == 1 + len(cfg["best"]["words"]) and "|over:streets=flop+turn+river" in word("best-" + n, "--arms")
    # Our own two files read tiny bets as our best bot does, at the table too. The strangers don't.
    assert f"read={tiny}&" in word("big-tree-1", "--table") and f"read={plain}&" in word("small-1", "--table") and "&" + tiny not in word("small-1", "--table")
    assert word("best-big-tree-1", "--table") == "strong:same"
    assert K.needs(cfg, parts["best-small-1"]) == ["big-tree", "small"] and K.needs(cfg, parts["best-big-tree-1"]) == ["big-tree"] and K.needs(cfg, parts["big-tree-1"]) == ["five", "big-tree"]
    # With the mend against very big raises every file has its own.
    both = {**cfg, "patch": "everybody"}
    assert K.needs(both, parts["best-small-1"])[-1] == "patch of big-tree" and K.needs(both, parts["small-1"])[-1] == "patch"
    assert "bots/big-tree/big-1319016.patch" in " ".join(K.command(both, parts["best-small-1"], 0, 4, seeds, "forks", 4)) and "bots/five/big.patch" in " ".join(K.command(both, parts["small-1"], 0, 4, seeds, "forks", 4))


def test_the_rules_are_d_s(cfg):
    d = K.settings(os.path.join(T.KIT, "settings-D.json"))
    for k in ("limits", "council", "read", "strangers read", "session", "pairs", "ways", "weak", "strangers", "full strangers", "bad"):
        assert cfg[k] == d[k], k
    assert cfg["searchers"]["D"]["search"] == d["searchers"]["D"]["search"] and cfg["sessions"]["fcpa6"] == d["sessions"]["fcpa6"] and cfg["sessions"]["wide-t"] == d["sessions"]["wide-t"]
    assert all(K.sizes(cfg["searchers"]["D"])[k] >= K.sizes(d["searchers"]["D"])[k] for k in ("strong", "weak", "alone"))
    # Nothing starts while the page says that it isn't closed.
    with pytest.raises(SystemExit):
        K.ready(cfg, "five", "bins")


def test_finer_card_tables_are_built_over_the_old_ones_or_copied(cfg, monkeypatch, tmp_path):
    asked = []

    def build(cmd, **more):
        at = cmd[cmd.index("--out") + 1]
        asked.append(" ".join(cmd[2:]).replace(str(tmp_path), "W"))
        os.makedirs(at, exist_ok=True)
        for x in ("flop.abs", "turn.abs", "river.abs"):
            with open(os.path.join(at, x), "w") as f:
                f.write(f"{x} of {os.path.basename(at)}")
    monkeypatch.setenv("W", str(tmp_path))
    monkeypatch.setattr(K.subprocess, "run", build)
    right = {**cfg, "cards": {k: {**x, "sha256": {}} for k, x in cfg["cards"].items()}}
    K.make_cards(right, "five", "bins")
    assert asked == ["--out W/cards/k200 --buckets 200 --threads 4", "--out W/cards/flopturn --flop 1000 --turn 550 --streets turn,flop --over W/cards/k200 --threads 4"]
    K.make_cards(right, "big-tree", "bins")      # the same machine's other file: its tables are there already
    K.make_cards({**right, "files": {**cfg["files"], "five": {**cfg["files"]["five"], "cards": "turn"}}}, "five", "bins")
    assert len(asked) == 2 and [(tmp_path / "cards" / "turn" / f"{x}.abs").read_text() for x in ("flop", "turn", "river")] == ["flop.abs of k200", "turn.abs of flopturn", "river.abs of k200"]
    # Tables that came out another stop the machine.
    (tmp_path / "other").mkdir()
    monkeypatch.setenv("W", str(tmp_path / "other"))
    with pytest.raises(SystemExit, match="came out another"):
        K.make_cards(cfg, "five", "bins")
