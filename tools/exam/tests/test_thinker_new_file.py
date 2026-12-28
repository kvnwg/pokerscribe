"""The exam of a thinking bot on a new file (docs/research/runs/exam/thinker/kit/new_file.py, FIVE.md): the sum of three pieces, and who gets through, on made-up rows."""
import copy
import io
import json
import math
import os
import random
import sys
import tarfile

import pytest

import tools.exam.tests.made_up as M
import tools.exam.tests.test_thinker_kit as T

K = T.K
with pytest.MonkeyPatch.context() as patch:
    patch.setitem(sys.modules, "kit", K)
    N = T.program("new_file")
THIRD = os.path.join(T.J.ROOT, "docs", "research", "runs", "exam", "next", "results", "reading.txt")
STRONG, WEAK = ("big-tree", "stranger", "second", "bot"), ("formula", "amateur", "learned")


@pytest.fixture
def cfg(monkeypatch):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "SHARE", "W"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("EXAM", "FIVE")
    known = K.settings()
    files = {**known["files"], "five": {**known["files"]["five"], "made from": FULL["five"]}}
    return {**known, "files": files, **dict.fromkeys(K.BESIDE), "against": "D", "br6 in its own tree": {"holds": True, "said": "It wins 1 less than from R+."}, "tries before": ["`C`", "`D`"],
            "rented": {"page": "reading.txt", "raw": "raw.tar.xz", "file": "five", "bot": "five-council"}}


FULL = {"five": "f" * 64, "big-tree": "d2c49afacccda34b3ae6cf01220e5281f91aefc70e32f725885a843911489ddd"}        # the full files, which the rented exam plays
CLEARED = {"patch": "everybody", "hole finder": {"holds": True, "said": "He wins 1."}, "somebody who fools the notes": {"holds": True, "said": "Played."}}      # nothing is left that stands against a yes


NAMES = ["five-council", "five", "big-tree-council", "r-plus", "big-tree"]        # the seats in the rented exam's council sessions, "three steps"


def rented_rows(strong=1.0, weak=0.6, se=0.4, weak_se=0.95, council=(1.0, 1.0)):
    """The rented exam's result files: ``strong``, ``weak``: the file's lead, ``se``, ``weak_se``: its error over the many sessions. ``council``: what the council adds to either file."""
    out, line = {}, {"hands": 300, "seed": 5, "illegal": [0] * 5}
    for i, (kind, t, k) in enumerate((kind, t, k) for kind, of in (("strong", STRONG), ("weak", WEAK), ("alone", STRONG)) for t in of for k in (1, 2)):
        lead, e, t = (weak, weak_se, t) if kind == "weak" else (-strong if kind == "alone" else strong, se, t.split(" ")[0])
        name = N.R.turned_name if kind == "alone" else N.R.play_name
        out[name("file", k, t)] = {**line, "stream": i, "names": ["five", "big-tree"], "sessions": 800, "minus": [{"a": 0, "b": 1, "sums": M.sums(lead, e, 800)}]}
        # Every seat goes up and down around its level in a pattern of its own that has nothing in common with another's.
        kept = [[x + 1.7 * (1 if bin(k_ & (j + 1)).count("1") % 2 else -1) for k_ in range(64)] for j, x in enumerate([lead + council[0], lead, council[1], -2.0, 0.0])]
        out[name("council", k, t)] = {**line, "stream": i, "names": NAMES, "sessions": 64, "kept": kept, "minus": []}
    return {**out, "exam-sources.json": {"bad": [], "sha256": {"new-1.bps": FULL["five"], "hands-file-1438500000.bps": FULL["big-tree"], "flop.abs": "0" * 64}}}


def packed(rows, path):
    with tarfile.open(path, "w:xz") as f:
        for name, x in rows.items():
            text = json.dumps(x).encode()
            info = tarfile.TarInfo("results/" + name)
            info.size = len(text)
            f.addfile(info, io.BytesIO(text))


HOLDS = ("Fails: nothing. bb/100 over today's best", "| attacker fcpa6 | -1.21 ± 2.88 | under 10 | holds |")


def reading(cfg, rows, verdict="adopt", alone=HOLDS):
    """The rented exam's page, as tools/exam/read.py prints it, from its rows. ``alone``: on the card of the file alone, how many limits it breaks, and one of them."""
    def table(kind, over):
        q, figs = "weak" if kind == "weak" else "strong", {}
        for t in cfg[q]:
            figs[t] = [N.lead(cfg, rows, kind, t, k, 1) for k in (1, 2)]
        cells = lambda x: f"{x[0]} | {x[1]} | {K.average(x)} | {over}"
        pool = lambda of: [K.average([figs[t][k] for t in of]) for k in (0, 1)]
        lines = [f"| {next((k for k, v in N.CALLED.items() if v == t), t)}{' (stranger)' if t in cfg['strangers'] else ''} | 540,000 | {cells(x)} | ahead |" for t, x in figs.items()]
        lines.append(f"| **{'All weak tables' if q == 'weak' else 'All strong files'}** | | {cells(pool(cfg[q]))} | |")
        return lines + ([f"| **Strangers only** | | {cells(pool(cfg['strangers']))} | |"] if q == "strong" else [])
    lines = []
    for name, said, (fails, limit) in (("five", "not yet", alone), ("five-council", verdict, HOLDS)):
        lines += [f"# {name}: {said}", "", "Why:", "", f"{fails} (big-tree) in the same seat on the same cards.", "", "## 1. Does it beat strong players? yes", "", *table("strong", "+2.40 ± 0.30"), "", "## 2. Does it beat weaker players? yes", "", *table("weak", "+16.00 ± 0.90"), "",
                  "## Beside B0, the old rule engine (reported, it decides nothing)", "", "| formula | 300,000 | +42.5 ± 1.6 | +29.9 ± 1.6 | +12.6 ± 1.7 | ahead |", "",
                  "## The other seating: one strong file among five of it", "", *table("alone", "-2.10 ± 0.30"), "", "## 3. Does it fail anything?", "", "| Check | Figure | Bar | |", "| --- | --- | --- | --- |", limit,
                  "| attacker wide-t | -50.20 ± 4.19 | under 20 | holds |", "| attacker BR6 |  | under 5 | not settled |", ""]
    return "\n".join(lines + ["# The next bot: adopt", ""])


def exam(cfg, monkeypatch, tmp_path, better, before=None, verdict="adopt", alone=HOLDS, change=None, wrong=(), **page):
    """The whole page. ``better``: what thinking adds on the new file (and to today's best: "best"). ``before``: what D's exam said of it. ``change``: something done to the rows here.
    ``wrong``: what is wrong with D's rows."""
    rows = rented_rows(**page)
    packed(rows, tmp_path / "raw.tar.xz")
    (tmp_path / "reading.txt").write_text(reading({**cfg, "rented": {"file": "five", "bot": "five-council"}}, rows, verdict, alone), encoding="utf-8")
    monkeypatch.setattr(K, "ROOT", str(tmp_path))
    best = better.pop("best", 2.0)
    better = {"rival": best, **better, **{f"best-{t}": best for t in cfg["strong"]}}
    cfg = {**cfg, "best": {**cfg["best"], "hands": {"strong": 40 * cfg["session"], "weak": 0, "alone": 0}}}        # as many sessions as T.rows makes
    cfg, got = T.rows(cfg, better)
    old_cfg = K.settings(os.path.join(T.KIT, "settings-D.json"))
    old_cfg, old_got = T.rows(old_cfg, {"strong": best, "weak": 0.5, "alone": -best, **(before or {})})
    if change:
        change(got)
    return N.read(cfg, got, (old_cfg, old_got, K.parts(old_cfg), list(wrong)), {})


GOOD = {"strong": 2.0, "weak": 0.5, "alone": -2.0}


def test_the_rented_page_is_read_as_the_exams_reader_prints_it():
    text = open(THIRD, encoding="utf-8").read()
    alone, both = N.card(text, "big-tree"), N.card(text, "big-tree-council")
    assert (alone["verdict"], both["verdict"]) == ("adopt", "adopt")
    assert [str(f) for f in both["strong"]["small"]] == ["+0.56 ± 0.37", "-0.01 ± 0.37", "+0.27 ± 0.26", "+1.14 ± 0.28"]
    known = N.over_fixed({"strangers": ["small", "second", "bot"]}, alone, both)
    with open(os.path.join(T.KIT, "settings.json"), encoding="utf-8") as f:       # what C's exam wrote down by hand from the same page
        by_hand = T.json.load(f)["known"]
    by_hand = {k: v for k, v in by_hand.items() if k not in ("about", "read")}
    assert set(by_hand) == set(known) and all(abs(a - b) < 0.011 for k in known for a, b in zip(by_hand[k], known[k]))      # the strangers' line is put together from their rounded rows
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
    good = run(GOOD, {**cfg, **CLEARED}, se=0.2, weak_se=0.5)
    assert word(good) == "passes: adopted on the owner's word" and good.count(": yes**") == 3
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
    for k in ("against", "rented", "br6 in its own tree", "tries before"):
        assert f'"{k}" isn\'t in the settings yet' in run(GOOD, {**cfg, k: None})
    # One weak kind behind today's best by more than the limit.
    kind = run({**GOOD, "learned": -4.0}, se=0.2, weak_se=0.5)
    assert word(kind) == "don't adopt" and any(x.startswith("- learned: ") and "against today's best, the limit is -2" in x for x in kind.splitlines())


word = lambda page: next(x for x in page.splitlines() if x.startswith("# The exam")).split("thinking: ")[1]


def test_a_file_that_breaks_a_limit_when_it_stands_alone_is_no_yes(cfg, monkeypatch, tmp_path):
    """The rented exam's own rule: the file with the council is adopted, and the file alone breaks no limit."""
    run = lambda **more: exam(copy.deepcopy({**cfg, **CLEARED}), monkeypatch, tmp_path, dict(GOOD), se=0.2, weak_se=0.5, **more)
    assert "- five alone breaks no limit there (its card says \"not yet\")" in run()          # and BR6, unread on its card, is asked in our settings
    weak = run(alone=("Fails: 1. bb/100 over today's best", "| learned against today's best | -2.50 ± 0.30 | lower bound above -2 | **fails** |"))
    assert word(weak) == "don't adopt" and "1. The file by itself (the rented exam): NO" in weak and "- five alone, learned against today's best: -2.50 ± 0.30, the limit is broken" in weak
    opened = run(alone=("Fails: nothing. bb/100 over today's best", "| attacker fcpa6 | +4.00 ± 9.00 | under 10 | not settled |"))
    assert word(opened) == "don't adopt" and "- five alone, attacker fcpa6: +4.00 ± 9.00, not settled" in opened
    assert word(run(alone=("Fails: 2. bb/100 over today's best", HOLDS[1]))) == "don't adopt"        # a line that nobody knows how to read is no yes
    with pytest.raises(SystemExit, match="doesn't say which limits five breaks"):
        run(alone=("Nothing about it.", HOLDS[1]))


def test_wide_t_is_held_against_the_same_bot_without_its_thinking_too(cfg, monkeypatch, tmp_path):
    """The new file stands about 50 under R+ against him, because it reads tiny bets. That is no room for the thinking."""
    run = lambda wide, who, **more: exam(copy.deepcopy({**cfg, **CLEARED, "patch": who, **more.pop("add", {})}), monkeypatch, tmp_path, {**GOOD, "wide-t": wide}, se=0.2, weak_se=0.5, **more)
    line = lambda page, of: next(x for x in page.splitlines() if x.startswith(f"| wide-t, more than from {of}"))
    assert "BUT NOT TO BE ADOPTED YET: it has no mend of its own" in word(run(10.0, None))
    bad = run(60.0, None)
    assert word(bad) == "don't adopt" and "2. The thinking by itself, on the new file: NO" in bad and "- wide-t: he wins +60.00 ± 0" in bad and "+9.80 ± 4." in line(bad, "the fixed file")
    # Where every bot has the mend for big raises, that mend alone takes 130 from him. The thinking may not give 60 of them back.
    def mended(got):
        for r in got["wide-t"][1].values():
            r["arms"][1]["ways"] = [0.0, *[x - 60.0 * r["hands"] + 5.0 * (-1) ** r["number"] for x in r["arms"][0]["ways"][1:]]]
    hidden = run(-70.0, "everybody", change=mended)
    assert word(hidden) == "don't adopt" and "+60.00 ± " in line(hidden, "the same bot without its thinking") and "-120.20 ± 4." in line(hidden, "the fixed file")


def test_d_s_exam_has_to_have_passed_its_own_look_at_itself(cfg, monkeypatch, tmp_path):
    d, got = T.rows(K.settings(os.path.join(T.KIT, "settings-D.json")), {"strong": 2.0, "weak": 0.5, "alone": -2.0})
    monkeypatch.setattr(K, "settings", lambda path=None: d)
    monkeypatch.setattr(K, "load", lambda: got)
    assert N.old_rows(cfg)[3] == [] and os.environ["EXAM"] == "FIVE"
    d, got = T.rows(d, {"strong": 2.0, "weak": 0.5, "alone": -2.0, "check-bad": 1.0})
    said = N.old_rows(cfg)[3]
    assert len(said) == 1 and said[0].startswith("it says nothing: the bot that is bad for certain wasn't refused (+1.00 ± ")
    assert "**No verdict." in (page := exam(cfg, monkeypatch, tmp_path, dict(GOOD), wrong=said)) and "- D's exam: it says nothing: the bot that is bad" in page


def test_the_rented_exam_has_to_have_played_the_same_file(cfg, monkeypatch, tmp_path):
    for name in ("five", "big-tree"):
        for full in (None, "e" * 64):
            files = {**cfg["files"], name: {**cfg["files"][name], "made from": full}}
            with pytest.raises(SystemExit, match=f"didn't play the file that `{name}` here was made from"):
                exam({**copy.deepcopy(cfg), "files": files}, monkeypatch, tmp_path, dict(GOOD))
    five = json.load(open(os.path.join(os.path.dirname(K.HERE), "..", "fourth", "new_file.json")))        # what the training wrote about its own file, and the rented exam plays
    assert (K.settings()["files"]["five"]["made from"], five["name"]) == (five["sha256"], "five")        # the small form that sits here is made from that one


def test_the_page_says_what_nobody_has_looked_at_and_where_the_rows_come_from(cfg, monkeypatch, tmp_path):
    run = lambda **more: exam(copy.deepcopy({**cfg, **CLEARED, **more}), monkeypatch, tmp_path, dict(GOOD), se=0.2, weak_se=0.5, change=commit)

    def commit(got):
        for heads, _ in got.values():
            heads[0]["commit"] = "0123abcd"
    whole = run()
    assert word(whole) == "passes: adopted on the owner's word" and "Try number 3 of a bot that thinks. Before it: `C`; `D`." in whole and "Played from commit 0123abcd on every machine" in whole
    assert "Every bot here has its own file's mend for very big raises." in whole
    tiny = next(x for x in whole.splitlines() if x.startswith("**People who bet the least, beside the exam; it decides nothing.**"))
    assert tiny.endswith("more than the same bot without its thinking.") and "today's best" not in tiny        # today's best stands on another file and doesn't sit there
    for k, words in (("hole finder", "nobody has looked for hidden holes in this bot"), ("somebody who fools the notes", "the test against somebody who fools the council's notes isn't played"),
                     ("patch", "it has no mend of its own for very big raises, and today's best has one")):
        assert word(run(**{k: None})).startswith("passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: " + words), k
    assert "the hole finder doesn't clear it" in word(run(**{"hole finder": {"holds": False, "said": "He wins 9."}}))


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


def test_the_council_s_own_part_comes_from_both_rows_as_the_settings_say(cfg, monkeypatch, tmp_path):
    """In the rented rows the council adds 2.0 more to the new file than to today's best. In these rows it adds the same to both. Half counts at the weak tables, nothing at the strong ones."""
    row = lambda page, of: next(x for x in page.splitlines() if x.startswith(f"| {of} |")).split("|")
    whole = lambda page, of, k=6: float(row(page, of)[k].strip("* ").split(" ")[0])
    page = exam(copy.deepcopy(cfg), monkeypatch, tmp_path, dict(GOOD), se=0.2, weak_se=0.5, council=(3.0, 1.0))
    assert abs(whole(page, "formula") - 1.6) < 0.02 and abs(whole(page, "bot (stranger)") - 1.0) < 0.02
    # The rented page's own figure counts all of it.
    rows = rented_rows(council=(3.0, 1.0))
    asked = {**cfg, "rented": {"file": "five", "bot": "five-council"}}
    assert [round(N.lead(asked, rows, "weak", "formula", 1, x).mean, 6) for x in (0, 0.5, 1)] == [0.6, 1.6, 2.6]
    # The error by another road: from the single sessions, the many sessions' first ones being the council's.
    rng = random.Random(9)
    all_ = [(a := rng.gauss(0.5, 35), rng.gauss(1, 27) + 0.2 * a, rng.gauss(1, 27) - 0.1 * a) for _ in range(500)]        # the file's lead, and what the council adds to the new file and to the old one
    many = {**rows[N.R.play_name("file", 1, "formula")], "sessions": 500, "minus": [{"a": 0, "b": 1, "sums": [sum(x[0] for x in all_), sum(x[0] ** 2 for x in all_)]}]}
    few = {**rows[N.R.play_name("council", 1, "formula")], "sessions": 60, "kept": [list(x) for x in zip(*[(a + b, a, c, 5.0, 0.0) for a, b, c in all_[:60]])]}
    got = N.lead(asked, {N.R.play_name("file", 1, "formula"): many, N.R.play_name("council", 1, "formula"): few}, "weak", "formula", 1, 0.5)
    weigh = [a / 500 + (0.5 * (b - c) / 60 if i < 60 else 0) for i, (a, b, c) in enumerate(all_)]
    mean = lambda v: sum(v) / len(v)
    cov = lambda x, y: sum((i - mean(x)) * (j - mean(y)) for i, j in zip(x, y)) / (len(x) - 1)
    lead, adds = [x[0] for x in all_], [0.5 * (x[1] - x[2]) for x in all_[:60]]
    assert got.mean == pytest.approx(sum(weigh), abs=1e-9)
    assert got.se == pytest.approx(math.sqrt(cov(lead, lead) / 500 + cov(adds, adds) / 60 + 2 * cov(lead[:60], adds) / 500), rel=1e-9)


def test_rented_rows_that_lack_something_or_belong_to_another_page_are_refused(cfg, monkeypatch, tmp_path):
    asked = {**cfg, "rented": {"file": "five", "bot": "five-council"}}
    whole = rented_rows()
    name = N.R.play_name("council", 2, "learned")
    for change in ({"kept": None}, {"names": [*NAMES[:-1], "somebody"]}, {"stream": 99}):
        with pytest.raises(SystemExit, match="lack what is needed here: exam-play-file-2-learned.json"):
            N.lead(asked, {**whole, name: {**whole[name], **change}}, "weak", "learned", 2, 0.5)
    monkeypatch.setattr(N, "raw", lambda path: rented_rows(weak=0.8))          # the page says 0.6
    with pytest.raises(SystemExit, match="aren't of one exam: weak formula, test 1"):
        exam(copy.deepcopy(cfg), monkeypatch, tmp_path, dict(GOOD))


def test_the_new_file_and_today_s_best_share_their_card_tables(cfg):
    assert cfg["files"]["five"]["cards"] == cfg["files"]["big-tree"]["cards"] == "k200" and set(cfg["cards"]) == {"k200", "k10", "k200-second"}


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


def test_the_rules_are_d_s(cfg, monkeypatch, tmp_path):
    d = K.settings(os.path.join(T.KIT, "settings-D.json"))
    for k in ("limits", "council", "read", "strangers read", "session", "pairs", "ways", "weak", "strangers", "full strangers", "bad"):
        assert cfg[k] == d[k], k
    assert cfg["searchers"]["D"]["search"] == d["searchers"]["D"]["search"] and cfg["sessions"]["fcpa6"] == d["sessions"]["fcpa6"] and cfg["sessions"]["wide-t"] == d["sessions"]["wide-t"]
    assert all(K.sizes(cfg["searchers"]["D"])[k] >= K.sizes(d["searchers"]["D"])[k] for k in ("strong", "weak", "alone"))
    # Nothing starts while something is still open: not one counted hand, even of a part that lacks nothing.
    with pytest.raises(SystemExit, match="its sha256 isn't in the settings yet"):
        K.ready({**cfg, "files": {**cfg["files"], "five": {**cfg["files"]["five"], "sha256": None}}}, "five", "bins")
    monkeypatch.setenv("W", str(tmp_path))
    monkeypatch.setattr(K, "made_by", lambda cfg: {"engine": "abc", "settings": "def"})
    with pytest.raises(SystemExit, match="this exam isn't closed: files.five.sha256, patch can't be known yet"):
        K.play({**cfg, "open": ["files.five.sha256", "patch"]}, ["best-formula-1"])


# `five` was to have finer cards for an afternoon (docs/research/runs/shared_tree/FINER_FIVE.md). A later file may, so the kit can still make such tables, from recipes like these.
FINER = {"flopturn": {"build": ["--flop", "1000", "--turn", "550", "--streets", "turn,flop"], "over": "k200", "sha256": {"turn.abs": "1c093a82"}},
         "turn": {"copy": {"flop.abs": "k200", "turn.abs": "flopturn", "river.abs": "k200"}, "sha256": {"turn.abs": "1c093a82"}}}


def test_finer_card_tables_are_built_over_the_old_ones_or_copied(cfg, monkeypatch, tmp_path):
    asked = []
    cfg = {**cfg, "cards": {**cfg["cards"], **FINER}, "files": {**cfg["files"], "five": {**cfg["files"]["five"], "cards": "flopturn"}}}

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
