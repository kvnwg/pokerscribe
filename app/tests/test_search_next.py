"""The readers of the search repairs (docs/research/runs/search_next): the rules of PLAN.md on made-up runs."""
import importlib.util
import json
import math
import random
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "docs/research/runs/search_next"


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("/", "_"), HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run(copies, others, noise=0.1, seed=1, looks=2):
    """One searcher's readings: its score among copies and at the seven tables, the same hands for every run of a seed."""
    rng = random.Random(seed)
    out = []
    for t in ["copies"] + [f"table{k}" for k in range(7)]:
        luck = [[rng.gauss(0, noise) for _ in range(40)] for _ in range(3)]
        score = copies if t == "copies" else others
        hands = lambda level: [[looks * (level + x) for x in street] for street in luck]
        out.append({"table": t, "hand_looks": [[looks] * 40] * 3,
                    "readers": [{"hands": hands(2.0)}, {"hands": hands(score)}]})
    return {"b": out}


def written(tmp_path, runs, part="blind"):
    for share, r in runs.items():
        (tmp_path / f"{part}-{share}-1.json").write_text(json.dumps(r))
    return load("repairs_read").load(tmp_path, part, 1)


def test_the_smallest_share_wins_that_no_bigger_one_clearly_beats(tmp_path):
    read = load("repairs_read")
    runs = written(tmp_path, {"0": run(2.0, -4.0), "0.05": run(1.95, -1.0), "0.1": run(1.9, -0.2), "0.2": run(1.8, -0.25),
                              "0.5": run(1.2, 0.5)})
    # 0.5 is best at the tables, but keeps only 60% among copies; 0.2 isn't better than 0.1.
    assert read.chosen(runs) == "0.1"
    assert not read.bar(runs["0.5"])[1] and read.bar(runs["0.5"])[0]
    fine, kept, failed, _ = read.bar(runs["0.1"])
    assert kept and not fine and len(failed) == 21


def test_a_gain_is_paired_hand_by_hand(tmp_path):
    read = load("repairs_read")
    runs = written(tmp_path, {"0": run(2.0, -4.0, noise=3.0), "0.1": run(1.9, -3.5, noise=3.0)})
    mean, error = read.average(runs["0.1"], runs["0"])
    assert mean == pytest.approx(0.5) and error == pytest.approx(0.0, abs=1e-9)
    assert read.average(runs["0"])[1] > 0.05


def test_runs_on_other_hands_are_refused(tmp_path):
    with pytest.raises(ValueError, match="same hands"):
        written(tmp_path, {"0": run(2.0, -4.0), "0.1": run(1.9, -3.5, looks=3)})


def rivers(tmp_path, losses):
    for n, loss in losses.items():
        spots = [{"table": "stations", "deal": d, "pot": 1000.0, "file": [200 + 10 * d], "searcher": [1000 * loss + d],
                  "seconds": [n / 1e5]} for d in range(20)]
        (tmp_path / f"river-{n}-1.json").write_text(json.dumps({"a_spots": [{"kind": "river3", "spots": spots}]}))
    return load("repairs_read").spots(tmp_path, 1)


def test_more_iterations_stop_paying_under_a_tenth_of_a_big_blind(tmp_path, capsys):
    # A pot of 10 big blinds: 1% of it is 0.1 of a big blind.
    runs = rivers(tmp_path, {4096: 0.14, 32768: 0.035, 65536: 0.02, 131072: 0.012, 200000: 0.011})
    read = load("repairs_read")
    assert list(runs) == [4096, 32768, 65536, 131072, 200000]
    assert read.enough(runs) == 65536
    read.river(tmp_path, 1)
    out = capsys.readouterr().out
    assert "The rule's choice: 65,536" in out and out.count("| fails |") == 1


TABLES = ("stations", "formula", "amateur", "learned", "strangers")


def line(table, first, gains, base="M1", illegal=0):
    """What `exam play` prints for the arms file, two, all: each session's results, as sums and sums of squares."""
    arms = [[0.0, two, both] for two, both in gains]
    sums = lambda a, b: [sum(x[a] - x[b] for x in arms), sum((x[a] - x[b]) ** 2 for x in arms)]
    return {"table": table, "base": base, "first": first, "sessions": len(arms), "illegal": [0, 0, illegal], "seconds": 1.0,
            "minus": [{"a": a, "b": b, "sums": sums(a, b)} for a, b in ((0, 1), (0, 2), (1, 2))]}


def lines(gain_two, gain_all, **more):
    wobble = (-3.0, -1.0, 1.0, 3.0)
    gains = [(gain_two + w, gain_all + w / 2) for w in wobble]
    return [line(t, 100_000 * m, gains, **more) for t in TABLES for m in range(3)]


def test_the_match_leaves_big_pots_to_the_file_unless_both_leads_are_clear():
    read = load("match/read")
    say = lambda ls: read.verdict(read.pool(ls))
    assert say(lines(5.0, 9.0)).startswith("search all pots")
    assert "search in pots of two" not in say(lines(5.0, 5.1)) and say(lines(5.0, 5.1)).startswith("leave big pots")
    assert "isn't clearly ahead of the file" in say(lines(-9.0, -5.0))
    assert say(lines(5.0, 9.0, illegal=1)).startswith("an illegal move")
    mean, error = read.average(read.pool(lines(5.0, 9.0)), ("two", "all"))
    assert mean == pytest.approx(4.0) and error > 0


def test_a_session_is_never_counted_twice():
    read = load("match/read")
    twice = [line("stations", 0, [(1.0, 2.0)] * 4), line("stations", 3, [(1.0, 2.0)] * 4)]
    with pytest.raises(ValueError, match="twice"):
        read.pool(twice)
    # The same numbers on another base file are other hands.
    read.pool([twice[0], dict(twice[1], base="M2")])


def test_older_leaf_tables_do_only_when_they_clearly_lose_little():
    read = load("old_tables/read")
    say = lambda ls: read.verdict(read.match.pool(ls, read.ARMS))
    # lines(own, old): each session's result over the file. The wobble leaves an error of about 0.3 a table, 0.15 over all.
    assert say(lines(5.0, 4.8)) == "the old tables will do"
    assert say(lines(5.0, 2.0)) == "the old tables won't do"
    few = [line(t, 0, [(5.0 + w, 5.0 - w) for w in (-6.0, 6.0)]) for t in TABLES]
    assert say(few).startswith("not settled")
    assert say(lines(5.0, 4.8, illegal=1)).startswith("an illegal move")


def test_the_street_match_is_decided_by_the_flops_part_among_strangers():
    read = load("streets/read")
    def ls(flop, strangers=None, illegal=0):
        out = []
        for t in TABLES:
            gain = strangers if t == "strangers" and strangers is not None else flop
            for m in range(3):
                # file, river, flop, flop+river: the wobble is the luck of a session, a quarter of it on the flop's part.
                arms = [[0.0, 2.0 + w, gain + w, 2.0 + w + gain + w / 4] for w in (-3.0, -1.0, 1.0, 3.0)]
                sums = lambda a, b: [sum(x[a] - x[b] for x in arms), sum((x[a] - x[b]) ** 2 for x in arms)]
                out.append({"table": t, "base": "B1", "first": 100_000 * m, "sessions": 4, "illegal": [0, 0, 0, illegal], "seconds": 1.0,
                            "minus": [{"a": a, "b": b, "sums": sums(a, b)} for a in range(4) for b in range(a + 1, 4)]})
        return out
    say = lambda lines: read.verdict(read.match.pool(lines, read.ARMS))
    assert "gives up too much" in say(ls(3.0))
    assert "is enough" in say(ls(0.2))
    assert "isn't clearly" in say(ls(1.5))
    # The weaker tables decide nothing.
    assert "is enough" in say(ls(9.0, strangers=0.0))
    assert say(ls(3.0, illegal=1)).startswith("an illegal move")


def test_the_paper_estimate_counts_every_hand_dealt(tmp_path):
    paper = load("streets/paper")
    spots = [{"deal": d, "file": [30.0], "searcher": [10.0], "seconds": [0.5], "pot": 600.0} for d in (4, 9, 19)]
    (tmp_path / "copies-river2.json").write_text(json.dumps({"a_spots": [{"kind": "river2", "spots": spots}]}))
    gain, error, often, file, own, seconds = paper.street(tmp_path / "copies-river2.json")
    # Three spots in 20 hands, 0.2 big blinds each: 3 bb/100.
    assert gain == pytest.approx(3.0) and often == pytest.approx(15.0) and (file, own, seconds) == (0.3, 0.1, 0.5)
    assert error == pytest.approx(100 * 0.2 * math.sqrt(0.15 * 0.85 / 19))


def test_the_river_match_passes_only_ahead_of_strangers_and_nowhere_clearly_behind():
    read = load("river/read")
    def say(strangers, weak, big=0.0, illegal=0):
        out = []
        for t in TABLES:
            gain = strangers if t == "strangers" else weak.get(t, 2.0)
            arms = [[0.0, gain + w, gain + big + w] for w in (-3.0, -1.0, 1.0, 3.0) * 4]  # file, river, big pots too
            sums = lambda a, b: [sum(x[a] - x[b] for x in arms), sum((x[a] - x[b]) ** 2 for x in arms)]
            out.append({"table": t, "base": "B1", "first": 0, "sessions": len(arms), "illegal": [0, illegal, 0], "seconds": 1.0,
                        "minus": [{"a": a, "b": b, "sums": sums(a, b)} for a, b in ((0, 1), (0, 2), (1, 2))]})
        return read.verdict(read.match.pool(out, read.ARMS))
    two = lambda text: text.split("\n\n")[0]
    assert two(say(3.0, {})).endswith("It passes.") and say(3.0, {}).endswith("For the exam: river.")
    assert two(say(1.0, {})).endswith("It doesn't pass.") and say(1.0, {}).endswith("For the exam: none.")  # 1.0 with an error of 0.58
    assert "at: learned. It fails." in say(3.0, {"learned": -1.5})
    assert two(say(3.0, {"formula": 0.0})).endswith("at: formula.") and "Too few hands" in say(3.0, {"formula": 0.0})
    assert say(3.0, {}, big=1.0).endswith("For the exam: river, big pots too.")
    assert say(3.0, {}, big=-0.5).endswith("For the exam: river.")
    assert say(3.0, {}, illegal=1).startswith("an illegal move")


def among_b(tmp_path, gain, sessions=2400, illegal=0, spread=23.0):
    """A made-up match among five of the outside bot, in lines of 100 sessions: big pots too wins `gain` over the file."""
    rng = random.Random(3)
    lines = []
    for first in range(0, sessions, 100):
        file = [rng.gauss(5, 60) for _ in range(100)]
        arms = [file, [x + rng.gauss(gain / 2, spread) for x in file], [x + rng.gauss(gain, spread) for x in file]]
        sums = lambda x: [sum(x), sum(v * v for v in x)]
        minus = [{"a": a, "b": b, "sums": sums([x - y for x, y in zip(arms[a], arms[b])])} for a in range(3) for b in range(a + 1, 3)]
        lines.append({"table": "outside", "base": "B1q", "first": first, "sessions": 100, "arms": [sums(x) for x in arms], "minus": minus,
                      "illegal": [0, 0, illegal], "seconds": 1.0})
    path = tmp_path / "lines.jsonl"
    path.write_text("".join(json.dumps(x) + "\n" for x in lines))
    return str(path)


def test_the_match_among_the_outside_bot_is_read_by_its_rule(tmp_path, capsys):
    read = load("river/among_b")
    # Pots of two win half of what big pots too win here, so the exam's line can say less than the page's own.
    for gain, exam, own in ((6.0, "The gain holds", "The gain holds"), (-6.0, "It doesn't hold", "It doesn't hold"), (0.0, "Not shown", "Not shown"),
                            (1.3, "Not shown", "The gain holds")):
        read.main([among_b(tmp_path, gain)])
        two, big = capsys.readouterr().out.splitlines()[-2:]
        assert two.startswith("For today's exam, pots of two: " + exam) and big.startswith("This page's own figure, big pots too: " + own), (two, big)
    with pytest.raises(SystemExit, match="2300 of 2400"):
        read.main([among_b(tmp_path, 3.0, sessions=2300)])
    with pytest.raises(SystemExit, match="illegal"):
        read.main([among_b(tmp_path, 3.0, illegal=1)])


def printed(t, k, arms, illegal=0):
    """What `exam play` prints for these sessions, each a list of what the arms won."""
    pairs = [(a, b) for a in range(len(arms[0])) for b in range(a + 1, len(arms[0]))]
    sums = lambda a, b: [sum(x[a] - x[b] for x in arms), sum((x[a] - x[b]) ** 2 for x in arms)]
    return {"table": t, "base": "M1", "first": 100 * k, "sessions": len(arms), "illegal": [0] * (len(arms[0]) - 1) + [illegal],
            "seconds": 1.0, "minus": [{"a": a, "b": b, "sums": sums(a, b)} for a, b in pairs]}


def test_both_together_passes_only_if_neither_alone_is_better(tmp_path, capsys):
    read = load("both/read")
    tables = (*read.WEAK, "strangers")
    wobble = (-3.0, -1.0, 1.0, 3.0) * 25

    def played(extra, illegal=0):
        """The council wins 6 more than the file at a weak kind, the river 2 everywhere; `extra` more than their sum is what both win."""
        council = lambda t: 0.0 if t == "strangers" else 6.0
        return [printed(t, k, [[0.0, council(t) + 2 * w, 2.0 + w, council(t) + 2.0 + extra + 3.5 * w] for w in wobble], illegal)
                for t in tables for k in range(4)]
    rivers = read.match.pool([printed(t, 0, [[0.0, 2.0 + w / 4, 2.0] for w in wobble]) for t in tables], read.RIVER_ARMS)
    pooled = lambda *a: read.match.pool(played(*a), read.ARMS)
    m, s = read.together(pooled(1.5)["formula"])  # (both - council) - (river - file) = 1.5 + w / 2
    assert m == pytest.approx(1.5) and s == pytest.approx(math.sqrt(5.0) / 2 / math.sqrt(399))
    m, s = read.over_council(pooled(1.5), rivers, "formula")
    assert m == pytest.approx(3.5) and s == pytest.approx(math.hypot(math.sqrt(5.0) / 2 / math.sqrt(399), math.sqrt(5.0) / 4 / math.sqrt(99)))
    say = lambda *a: read.verdict(pooled(*a), rivers)
    assert say(0.0).startswith("both together it is") and say(-1.0).startswith("both together it is")  # 1 more than the council alone
    assert "against the council alone" in say(-3.0) and "the river alone" not in say(-3.0)
    assert "among strangers" in say(-2.0) and "against" not in say(-2.0)  # nothing more than the council alone, but no loss
    assert "against the river alone" in say(-7.0)
    assert say(0.0, 1).startswith("an illegal move")
    here, there = tmp_path / "here.jsonl", tmp_path / "there.jsonl"
    here.write_text("\n".join(json.dumps(x) for x in played(0.0)))
    there.write_text("\n".join(json.dumps(printed(t, 0, [[0.0, 2.0 + w / 4, 2.0] for w in wobble])) for t in (*tables, "stations")))
    read.main([str(here), "--river", str(there)])
    assert "both together it is" in capsys.readouterr().out


def test_both_on_the_outside_file_must_win_at_the_strong_tables_and_not_among_copies_alone(tmp_path, capsys):
    read = load("both/outside/read")
    wobble = (-3.0, -1.0, 1.0, 3.0) * 25
    council = lambda t: 0.0 if t in read.STRONG else 6.0
    path = tmp_path / "lines.jsonl"

    def saved(lines):
        path.write_text("\n".join(json.dumps(x) for x in lines))
        return [str(path)]

    def rivers(gain):
        """The river match's lines have two arms and no base."""
        lines = [printed(t, 0, [[0.0, gain(t) + w / 4] for w in wobble]) for t in read.TABLES]
        return [{k: v for k, v in x.items() if k != "base"} for x in lines]

    def played(extra, illegal=0):
        return [printed(t, k, [[0.0, council(t) + 2 * w, 2.0 + w, council(t) + 2.0 + extra(t) + 3.5 * w] for w in wobble], illegal)
                for t in read.TABLES for k in range(4)]

    def say(extra, gain=lambda t: 2.0, illegal=0):
        mine = read.pool(saved(played(extra, illegal)), read.both.ARMS)
        return read.verdict(mine, read.pool(saved(rivers(gain)), ("file", "river")))

    assert say(lambda t: 0.0).startswith("both together it is")
    # The river wins nothing among files that aren't copies: its win among copies carries the average, and isn't enough.
    among_copies = lambda t: {"ours": 0.0, "copies": 4.0}.get(t, 2.0)
    assert say(lambda t: 0.0, among_copies) == "not shown: it isn't ahead of the council among files that aren't copies"
    assert "clearly ahead" in say(lambda t: -1.9 if t in read.STRONG else 0.0)
    assert "learned, against the council alone" in say(lambda t: -3.0 if t == "learned" else 0.0)
    assert say(lambda t: 0.0, illegal=1).startswith("an illegal move")
    # Both minus the council is 3 + 1.5 w here and the river 2 + w, so the luck of the cards is all in the river's figure.
    mine, there = read.pool(saved(played(lambda t: 1.0)), read.both.ARMS), rivers(lambda t: {"ours": 1.0}.get(t, 3.0))
    other = read.pool(saved(there), ("file", "river"))
    luck, long = 5.0 / 399, 5.0 / 16 / 99  # the squared errors of w here, and of the river match
    share = 1.5 * luck / (luck + long)
    error = math.sqrt(1.5**2 * luck - share * 1.5 * luck)
    assert read.over_council(mine, other, "ours") == pytest.approx((3.0 - share, error, share))
    assert read.strong(mine, other) == pytest.approx((3.0, error / math.sqrt(2)))
    assert error < min(1.5 * math.sqrt(luck), math.hypot(0.5 * math.sqrt(luck), math.sqrt(long)))  # better than none of it and than all of it
    there = tmp_path / "there.jsonl"
    there.write_text("\n".join(json.dumps(x) for x in rivers(lambda t: 2.0)))
    with pytest.raises(SystemExit, match="amateur .400 of 600."):
        read.main([*saved(played(lambda t: 0.0)), "--river", str(there)])
    read.HERE, read.THERE = dict.fromkeys(read.TABLES, 400), dict.fromkeys(read.TABLES, 100)
    read.main([*saved(played(lambda t: 0.0)), "--river", str(there)])
    assert "both together it is" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="ours .0 of 400."):
        read.main([*saved([x for x in played(lambda t: 0.0) if x["table"] != "ours"]), "--river", str(there)])
