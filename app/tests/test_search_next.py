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


def truth_row(number, rng, cost, most, before=0, late=0.0):
    """One table number of the truth test: two rivers in 30 hands. `cost` is what the guess costs and `most` what the truth is worth,
    in bb per 100 hands. `late`: the share of both that sits after an odd bet on the river."""
    rivers = []
    for k in range(2):
        a, b = [100 * 30 / 100 / 2 * (x + rng.gauss(0, 6)) for x in (cost, most)]
        split = lambda d: [d * (1 - late), 0.0, d * late]
        rivers.append({"deal": number * 30 + k, "pot": 1500, "before": before, "values": [0.0, b - a, b], "parts": [split(a), split(b), split(b - a)],
                       "odd": [[0.8, 0.0, 0.2]] * 3, "rare": 0.0, "solves": 8, "silent": 0})
    return {"number": number, "hands": 30, "failed": 0, "seconds": 5.0, "rivers": rivers}


def truth_file(tmp_path, table, count, **kinds):
    rng = random.Random(7)
    rows = [truth_row(n, rng, **kinds) for n in range(count)]
    path = tmp_path / f"{table}.jsonl"
    path.write_text("".join(json.dumps({"first": f, "table": table, "rows": rows[f:f + 20]}) + "\n" for f in range(0, count, 20)))
    return str(path)


def test_the_truth_test_reads_each_half_by_its_two_bars(tmp_path, capsys):
    read = load("river/truth/read")
    # The guess is the trouble among the weak: it costs 3, and the truth wins 1.4 where today's search loses 1.6.
    weak = truth_file(tmp_path, "B-learned", 1500, cost=3.0, most=1.4)
    # Among strangers it costs little, and what is lost is lost with the truth too.
    ours = truth_file(tmp_path, "B-ours", 1500, cost=0.3, most=-1.0)
    assert read.main([weak, ours]) == 0
    out = capsys.readouterr().out
    lines = [x for x in out.splitlines() if x.startswith(("Weak", "Strong"))]
    assert "Step 2 may be proposed." in lines[0] and "This half stops here." in lines[1], out
    # Not complete: nothing is read. The pilot's mode never prints an average.
    cut = truth_file(tmp_path, "B-ours", 1499, cost=0.3, most=-1.0)
    with pytest.raises(SystemExit, match="not complete"):
        read.main([cut])
    capsys.readouterr()
    read.main(["--pilot", cut])
    said = capsys.readouterr().out
    assert "error at 22,500 hands" in said and "+" not in said and "minus" not in said


def test_the_truth_test_concludes_nothing_where_its_search_isnt_the_matchs(tmp_path, capsys):
    read = load("river/truth/read")
    # Today's search wins 4 here, and lost 1.64 in the match.
    read.main([truth_file(tmp_path, "B-learned", 1500, cost=3.0, most=7.0)])
    assert "nothing is concluded" in capsys.readouterr().out


def test_the_truth_test_keeps_the_two_suspects_apart(tmp_path, capsys):
    read = load("river/truth/read")
    first = "the reading of sizes comes first"
    read.main([truth_file(tmp_path, "B-learned", 1500, cost=3.0, most=1.4, late=0.9)])
    assert first in capsys.readouterr().out
    read.main([truth_file(tmp_path, "B-learned", 1500, cost=3.0, most=1.4, late=0.2)])
    assert first not in capsys.readouterr().out
    # Where every river has an odd bet before it, all of the loss sits after one and that says nothing.
    path = truth_file(tmp_path, "B-learned", 1500, cost=3.0, most=1.4, before=2)
    read.main([path])
    assert first not in capsys.readouterr().out
    rows = list(read.load([path])["B-learned"].values())
    assert read.odd_rivers(rows) == (1.0, 1.0)
    assert read.per_100(rows, read.odd(0)) == read.per_100(rows, read.difference(0))
    # The five places of a decision add up to the whole, and to the odd part without the first.
    for kinds in ({"late": 0.3}, {"before": 1, "late": 0.3}, {"before": 2}):
        rows = list(read.load([truth_file(tmp_path, "B-learned", 40, cost=3.0, most=1.4, **kinds)])["B-learned"].values())
        five = [read.per_100(rows, read.place(0, k))[0] for k in range(5)]
        assert math.isclose(sum(five), read.per_100(rows, read.difference(0))[0])
        assert math.isclose(sum(five[1:]), read.per_100(rows, read.odd(0))[0])


def test_a_table_number_read_twice_stops_the_truth_test(tmp_path):
    read = load("river/truth/read")
    path = truth_file(tmp_path, "B-learned", 20, cost=1.0, most=1.0)
    with pytest.raises(SystemExit, match="twice"):
        read.load([path, path])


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


def guess_tables(tmp_path, step, names, gains, cost=3.0, noise=1.0, short=None):
    """A made-up file for every table of river/better: each candidate's gain over today's guess there, in bb/100."""
    read, files = load("river/better/read"), []
    most, weak = read.NUMBERS[step]
    for t in read.STRONG + read.COPIES + (read.WEAK if weak else []):
        rng, rows = random.Random(t), []
        for n in range(weak if t in read.WEAK else most):
            luck = [rng.gauss(0, noise) for _ in range(2 + len(names))]
            of = lambda x, l: (x + l) * 30  # bb/100 to chips in 30 hands
            values = [0.0, 0.0, of(cost, luck[0])] + [of(gains.get((t, name), gains.get(name, 0.0)), l) for name, l in zip(names, luck[2:])]
            rows.append({"number": n, "hands": 30, "failed": 0, "seconds": 1.0, "rivers": [{"values": values, "silent": 0}]})
        rows = rows[:-1] if t == short else rows
        files.append(tmp_path / f"{step}-{t}.jsonl")
        files[-1].write_text(json.dumps({"first": 0, "table": t, "step": step, "also": [f"streets=river&{x}" for x in names], "rows": rows}) + "\n")
    return read, [str(f) for f in files]


def test_a_better_guess_passes_by_a_third_among_strangers_and_half_among_copies(tmp_path, capsys):
    names = ["odd=raise", "safe=0.6", "blind=0.1/0.3"]
    gains = {"odd=raise": 0.2, "safe=0.6": 1.6, "blind=0.1/0.3": 1.3,
             ("B-same", "safe=0.6"): -0.2, ("lab-same", "safe=0.6"): -0.9, ("lab-stranger", "blind=0.1/0.3"): 1.01, ("B-same", "blind=0.1/0.3"): 0.0}
    read, files = guess_tables(tmp_path, "test", names, gains)
    read.main(files)
    said = capsys.readouterr().out
    assert "B, odd=raise: fails (B-ours: -0.8" in said and "looser" not in said.split("B, odd=raise")[1].split("\n")[0]
    assert "B, safe=0.6: passes" in said and "B, blind=0.1/0.3: passes" in said and "B: the winner is safe=0.6" in said
    # On the lab file the safeguard costs too much among copies, and the third one wins back a third, but not by 2 errors.
    assert "lab, safe=0.6: fails (lab-same: -0." in said
    assert "lab, blind=0.1/0.3: fails (lab-stranger" in said and "would pass by the looser reading" in said.split("lab, blind=0.1/0.3")[1]
    assert "lab: the winner" not in said


def test_a_better_guess_is_not_read_before_every_table_is_there(tmp_path):
    read, files = guess_tables(tmp_path, "test", ["safe=0.6"], {}, short="lab-same")
    with pytest.raises(SystemExit, match="lab-same has 1499 of 1500"):
        read.main(files)
    with pytest.raises(SystemExit, match="twice"):
        read.main(files + files[:1])


def test_the_setting_chosen_wins_back_most_and_keeps_to_half_among_copies(tmp_path, capsys):
    names = ["odd=raise", "safe=0.3", "safe=0.9", "blind=0.1/0.3", "blind=0.1/0.5"]
    gains = {"safe=0.3": 1.0, "safe=0.9": 2.0, ("B-same", "safe=0.9"): -1.5, "blind=0.1/0.3": 0.4, "blind=0.1/0.5": 0.8,
             ("lab-same", "blind=0.1/0.3"): -0.7, ("B-same", "blind=0.1/0.5"): -0.9}
    read, files = guess_tables(tmp_path, "choose", names, gains)
    read.main(files)
    # The stricter safeguard loses too much among copies. Neither blind share keeps to the half, so the one that loses least there.
    assert "Chosen: safe=0.3, blind=0.1/0.3" in capsys.readouterr().out
