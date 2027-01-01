"""The rules by which the runs of docs/research/runs/lean_on_several are read, tried on made-up rows: what is a yes, a no, and what goes to the owner."""
import importlib.util
import json
import pathlib
import random
import shutil

import pytest

HERE = pathlib.Path(__file__).resolve().parents[3] / "docs/research/runs/lean_on_several/brake_read.py"
SPEC = importlib.util.spec_from_file_location("brake_read", HERE)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)
LEVEL = [(0.1, 0.1)] * 3


def test_the_rule_of_the_brake():
    assert R.answer((-9, 1), (0.1, 0.1), LEVEL) == "YES"
    assert R.answer((-9, 1), (-0.9, 0.1), [(-0.9, 0.2)] * 3).startswith("NO: we lose")
    assert R.answer((-1.5, 0.1), (0.1, 0.1), LEVEL).startswith("NO: the enemy")
    assert R.answer((-9, 4), (0.1, 0.1), LEVEL).startswith("BETWEEN")      # three errors are asked
    assert R.answer((-9, 1), (0.1, 0.1), [(0.8, 0.1), (0.8, 0.1), (-1.3, 0.1)]).startswith("BETWEEN")      # one table far behind


def test_the_rule_for_leaning_more():
    assert R.go_on((-3, 1), (1.2, 0.2), [(1.2, 0.3)] * 3) == "YES"
    assert R.go_on((-1.9, 1), (1.2, 0.2), [(1.2, 0.3)] * 3).startswith("NOT SURE")
    assert R.go_on((2.1, 1), (1.2, 0.2), [(1.2, 0.3)] * 3).startswith("the owner's")
    assert R.go_on((-3, 1), (0.4, 0.2), [(0.4, 0.3)] * 3).startswith("NO")      # not 2.5 errors
    assert R.go_on((-3, 1), (1.2, 0.2), [(2.0, 0.3), (2.0, 0.3), (-0.7, 0.3)]).startswith("NO")      # behind at one table


def rows(folder, ways, shift):
    folder.mkdir()
    for t in R.TABLES:
        rng, lines = random.Random(t), []
        for number in range(2):
            rivers = []
            for deal in range(0, 1000, 9):
                base, beats = rng.gauss(0, 900), rng.gauss(300, 300)
                rivers.append({"deal": deal, "values": [base + 100 * shift.get(w, (0, 0))[1] for w in ways], "attack": [[beats + 100 * shift.get(w, (0, 0))[0], 0, 0] for w in ways]})
            lines.append(json.dumps({"number": number, "hands": 1000, "failed": 0, "seconds": 9, "rivers": rivers}))
        (folder / f"{t}-0.jsonl").write_text("\n".join(lines) + "\n")
    return str(folder)


def test_more_is_held_against_both_forms_river_by_river(tmp_path, capsys):
    # 112 rivers in 1,000 hands: a blind a river is 11.2 in 100 hands, and without noise the errors come from the hands that have no river
    inside = rows(tmp_path / "inside", R.INSIDE, {"a": (0.2, 0.1), "g": (-1, 0.1)})
    more = rows(tmp_path / "more", R.MORE, {"j": (-1, 0.1), "k": (-0.5, 0.3), "l": (1, 0.4)})
    R.more(more, inside, False)
    said = capsys.readouterr().out
    part = {x[:4].strip(): x for x in said.split("lean ")[1:]}
    assert part["0.65"].count("NO: it doesn't win more") == 2
    assert part["0.75"].count(": YES") == 2 and "W less g: +2.2" in part["0.75"]
    assert part["0.9:"].count("the owner's") == 2
    R.more(more, inside, True)
    assert "YES" not in (quiet := capsys.readouterr().out) and "+" not in quiet
    with pytest.raises(AssertionError, match="today's thinking came out otherwise"):
        R.more(rows(tmp_path / "other", R.MORE, {"today": (0, 0.5)}), inside, False)


EVE = importlib.util.spec_from_file_location("evenings_read", HERE.parent / "evenings/read.py")
E = importlib.util.module_from_spec(EVE)
EVE.loader.exec_module(E)


def evenings(ahead, noise=1.0, seed=1):
    """An arm's figures: `ahead` of a shared run of luck at each of the four tables."""
    luck, own = random.Random(7), random.Random(seed)
    return {k: {e: (luck.gauss(0, 9) + ahead[i] + own.gauss(0, noise), 0, 0, 0) for e in range(1000, 1080)} for i, k in enumerate(E.panel.TABLES)}


def test_the_rule_of_the_whole_evenings():
    base = evenings([1.5] * 4, seed=2)
    goes = lambda **arms: E.goes_on({"lean-half": base, **{a.replace("_", "-"): x for a, x in arms.items()}})[0]
    level, more, less = evenings([1.5] * 4, seed=3), evenings([2.5] * 4, seed=4), evenings([0.5] * 4, seed=5)
    assert goes(half_inside=level) == "half-inside"      # the brake inside need only not be behind
    assert goes(half_inside=less) == "lean-half"
    assert goes(most_inside=level) == "lean-half"      # more trust has to win more
    assert goes(half_inside=level, most_inside=more) == "most-inside"
    assert goes(most_inside=more, nearly_inside=evenings([2.5] * 4, seed=6)) == "most-inside"      # level with each other: the smaller share
    assert goes(half_inside=level, half_all=evenings([1.5] * 4, seed=8)) == "half-all"      # level: the brake on the flop too
    assert goes(half_inside=level, half_ends=evenings([1.5] * 4, seed=10)) == "half-inside"      # level: without the round's end
    assert goes(half_inside=level, most_ends=more) == "most-ends"
    assert goes(most_inside=evenings([4, 4, 4, -1], seed=9)) == "lean-half"      # behind at one table
    assert goes(more_free=level, most_free=more) == "most-free"      # the same without any brake
    assert goes(half_free=level, half_free_ends=evenings([1.5] * 4, seed=10)) == "half-free"
    said = E.goes_on({"lean-half": base, "most-inside": more})[1]
    assert any("MAY" in x for x in said) and said[-1] == "most-inside GOES ON"


def evening_packs(folder, tables, arms, ahead, less="lean-half", n=4, there=None):
    """Packs as the kit writes them: each arm straight against tonight's form, `ahead[arm]` blinds a hand over it, a little more at every second evening."""
    folder.mkdir()
    (folder / "set.jsonl").write_text(json.dumps({"set": "inside", "evenings": n, "made": "no", **({"less": less} if less else {})}) + "\n")
    (folder / "arms.jsonl").write_text("".join(json.dumps({"arm": a, "how": "lean", "asks": "near=1"}) + "\n" for a in arms))
    for t in tables:
        own = t in E.panel.WEAK      # there our own hands alone are counted, and `all` reads 0
        row = lambda a, n: {"odd": 0, "ways": [0, 15000 * (ahead[a] + 0.001 * (n % 2)) if own else 7, 0 if own else 15000 * (ahead[a] + 0.001 * (n % 2))], "streets": [0, 0, 0, 0]}
        (folder / f"{t}-1000.jsonl").write_text("".join(json.dumps({"number": n, "hands": 150, "seconds": 9, "arms": [row(a, n) for a in arms]}) + "\n" for n in range(1000, 1000 + (there or n))))
    return str(folder)


def test_the_whole_evenings_are_read_straight_against_tonight_s_form(tmp_path, capsys):
    strong = evening_packs(tmp_path / "strong", E.panel.TABLES, ["more-free", "most-free"], {"more-free": 0.01, "most-free": 0.02})
    E.main([strong])
    said = capsys.readouterr().out
    assert "most-free less lean-half: +2.05 ± 0.01" in said and "most-free GOES ON" in said
    E.main(["noise", strong])
    assert "+" not in (quiet := capsys.readouterr().out) and "GOES ON" not in quiet and "± 0.03" in quiet
    weak = evening_packs(tmp_path / "weak", E.panel.WEAK, ["more-free", "most-free"], {"more-free": -0.001, "most-free": -0.01})
    E.main([weak])
    said = capsys.readouterr().out
    assert "more-free at the weak kinds: HARMLESS (-0.05 ± 0.02" in said and "most-free at the weak kinds: NOT SHOWN HARMLESS" in said
    # The exam's own line: nobody is harmless of whom two errors say that he may lose 2 bb/100 or more there, or who is two errors behind at one kind.
    weak_ones = lambda luck, last=0.0: next(E.harmless({"x": {k: {n: (last * (k == "learned") + luck * (-1) ** n,) for n in range(50)} for k in E.panel.WEAK}}))
    assert ": HARMLESS (+0.00 ± 0.5" in weak_ones(6.7) and "NOT SHOWN HARMLESS" in weak_ones(13.0)
    assert ": HARMLESS" in weak_ones(6.7, 3.0) and "NOT SHOWN HARMLESS" in weak_ones(6.7, -3.0) and "2 errors behind at learned" in weak_ones(6.7, -3.0)
    with pytest.raises(AssertionError, match="one set at a time"):
        E.main([strong, weak])
    with pytest.raises(AssertionError, match="weren't held against tonight's form"):
        E.main([evening_packs(tmp_path / "other", E.panel.TABLES, ["most-free"], {"most-free": 0}, less=None)])
    with pytest.raises(AssertionError, match="not all against the same one"):
        E.main([strong, evening_packs(tmp_path / "second", E.panel.TABLES, ["everything"], {"everything": 0.02}, less="half-free")])


def test_the_second_set_asks_whether_the_pieces_add_up(tmp_path, capsys):
    pack = evening_packs(tmp_path / "all", E.panel.TABLES, ["everything"], {"everything": 0.02}, less="half-free")
    E.main([pack])      # not without the fifth table, five strangers who think
    assert "NOT YET: everything lacks 4 at thinker" in (said := capsys.readouterr().out) and "+" not in said and "EXAM" not in said
    for share in (0.01, -0.01):
        fifth = evening_packs(tmp_path / f"fifth-{share}", [E.THINKER], ["everything"], {"everything": share}, less="half-free")
        E.main([pack, fifth])      # they don't count in the sum, but it mustn't be behind there
        assert "everything less half-free: +2.05 ± 0.01" in (said := capsys.readouterr().out) and ("GOES INTO THE NEXT EXAM" in said) == (share > 0) and ("2 errors behind at thinker" in said) == (share < 0)
    E.main(["noise", pack, fifth])
    assert "+" not in (quiet := capsys.readouterr().out) and "EXAM" not in quiet
    # The books choosing among our moves: twice as many evenings at `think` as at the others, and only together.
    three = evening_packs(tmp_path / "three", [t for t in E.panel.TABLES if t != "think"], ["equals"], {"equals": 0.02})
    for there, says in ((4, "NOT YET: equals lacks 4 at think"), (8, "GOES INTO THE NEXT BOT")):
        E.main([three, evening_packs(tmp_path / f"think-{there}", ["think"], ["equals"], {"equals": 0.02}, n=8, there=there)])
        said = capsys.readouterr().out
        assert says in said and "each less lean-half" in said and "4 evenings a table are asked for, 8 at think" in said and ("EXAM" in said or "BOT" in said) == (there == 8)
    # The same choice inside the solve, on the same evenings: by the same rule, and then straight against the other.
    three_of = [t for t in E.panel.TABLES if t != "think"]
    for share, says in ((0.019, "the play-outs are worth their time"), (0.02, "the one inside the solve goes on")):
        ahead, at = {"equals-inside": share}, tmp_path / f"inside-{share}"
        at.mkdir()
        other = [evening_packs(at / "three", three_of, ["equals-inside"], ahead), evening_packs(at / "think", ["think"], ["equals-inside"], ahead, n=8)]
        E.main([three, evening_packs(at / "its-think", ["think"], ["equals"], {"equals": 0.02}, n=8), *other])
        said = capsys.readouterr().out
        assert said.count("GOES INTO THE NEXT BOT") == 2 and f"equals less equals-inside, on the same evenings: {100 * (0.02 - share):+.2f} ± 0.00" in said and says in said
    E.main(other)
    assert "GOES INTO THE NEXT BOT" in (said := capsys.readouterr().out) and "on the same evenings" not in said
    with pytest.raises(AssertionError, match="read by itself"):
        E.main([three, evening_packs(tmp_path / "beside", E.panel.TABLES, ["everything"], {"everything": 0.02})])
    with pytest.raises(AssertionError):      # an arm of the first set isn't read by the second one's rule
        E.main([evening_packs(tmp_path / "wrong", E.panel.TABLES, ["most-free"], {"most-free": 0.02}, less="half-free")])

    def word(ahead, noise=3.0, seed=3, n=80):
        rows = {k: {e: x for e, x in t.items() if e < 1000 + n} for k, t in own_luck(ahead, noise, seed, n).items()}
        return next(E.adds_up({"everything": rows}, n)).split("): ")[1]

    def own_luck(ahead, noise, seed, n):
        luck = random.Random(seed)
        rows = {}
        for i, k in enumerate(E.panel.TABLES):
            x = [luck.gauss(0, noise) for _ in range(n)]
            rows[k] = {1000 + e: (ahead[i] + x[e] - sum(x) / n, 0, 0, 0) for e in range(n)}      # its mean is `ahead` to the digit
        return rows

    # 80 evenings with a noise of 3 an evening: an error of a third a table, a sixth together.
    assert word([1.0] * 4) == "GOES INTO THE NEXT EXAM" and word([0.3] * 4) == "NOT CLEAR: 80 evenings more at all four"
    assert word([-1.0, -0.6, -0.6, -0.6]).startswith("80 evenings more there: 2 errors behind at bot") and word([-0.45] * 4) == "THE PIECES DON'T ADD UP"
    assert word([2, 2, 2, -1]) == "80 evenings more there: 2 errors behind at think"
    assert word([0.25] * 4, n=160) == "THE PIECES DON'T ADD UP" and word([1.0] * 4, n=160) == "GOES INTO THE NEXT EXAM"
    assert word([2, 2, 2, -1], n=160) == "THE PIECES DON'T ADD UP: 2 errors behind at think"
    # The books choosing among the thinking's moves are one piece, and have to bring half a blind (EQUALS.md).
    for ahead, says in ((1.0, "GOES INTO THE NEXT BOT"), (0.3, "NOT CLEAR: 80 evenings more at all four"), (0.1, "DEAD")):
        assert next(E.adds_up({"equals": own_luck([ahead] * 4, 3.0, 3, 80)}, 80)).split("): ")[1] == says


def test_more_trust_is_read_at_a_fifth_table_too(tmp_path, capsys):
    five = [*E.panel.TABLES, E.THINKER]
    four = evening_packs(tmp_path / "four", E.panel.TABLES, ["trust-flop"], {"trust-flop": 0.02})
    E.main([four])
    assert "NOT YET: trust-flop lacks 4 at thinker" in (said := capsys.readouterr().out) and "+" not in said
    for share, says in ((0.01, "+1."), (-0.01, "-")):
        fifth = evening_packs(tmp_path / f"fifth-{share}", [E.THINKER], ["trust-flop"], {"trust-flop": share})
        E.main([four, fifth])
        said = capsys.readouterr().out
        # The fifth table doesn't count in the sum, but nobody may be two errors behind there.
        assert "trust-flop less lean-half: +2.05 ± 0.01" in said and ("GOES INTO THE NEXT BOT" in said) == (share > 0) and ("80 evenings more there: 2 errors behind at thinker" in said) == (share < 0)
        assert f"who don't count in the sum: {says}" in said and ("the owner hears" in said) == (share < 0)
        E.main(["noise", four, fifth])
        assert "+" not in (quiet := capsys.readouterr().out) and "BOT" not in quiet and "thinker ± " in quiet
    with pytest.raises(AssertionError, match="read by themselves"):
        E.main([evening_packs(tmp_path / "beside", five, ["trust-flop", "equals"], {"trust-flop": 0.02, "equals": 0.02})])


TURN = importlib.util.spec_from_file_location("turn_read", HERE.parent / "turn_read.py")
T = importlib.util.module_from_spec(TURN)
TURN.loader.exec_module(T)


def test_the_rule_of_the_turn(tmp_path, capsys):
    assert T.yes((0.3, 0.1), [(0.3, 0.17)] * 3) == "YES"
    assert T.yes((0.3, 0.1), [(0.9, 0.17), (0.6, 0.17), (-0.6, 0.17)]) == "NO"      # behind at one table
    assert T.yes((0.0, 0.07), [(0.0, 0.12)] * 3) == "NO"                            # too little to care
    assert T.yes((0.1, 0.1), [(0.1, 0.17)] * 3) == "NOT SURE"
    assert T.brake((0.0, 0.05), [(0.0, 0.09)] * 3) == "IT COSTS NOTHING"
    assert T.brake((-0.5, 0.1), [(-0.5, 0.17)] * 3) == "IT COSTS"
    assert T.brake((-0.2, 0.1), [(-0.2, 0.17)] * 3) == "NOT SURE"
    # Rows as strong_map writes them: two hands of 100 with a turn decision, where the second move pays 2 blinds more; today never makes it, a and b a half of the time, c and d three quarters and always.
    leads = [[[0, 0], [0.6, 0.1]]] * 5
    for t in T.TABLES:
        rows = [{"hand": h, "street": 2, "b": [1, 0], "v": [0, 2], "moves": ["x", "r300"], "behind": 90, "leads": leads,
                 "c": [[0.5, 0.5], [0.5, 0.5], [0.25, 0.75], [0, 1], [0, 1]]} for h in (3, 7)] + [{"done": True, "hands": 100, "seconds": 1}]
        (tmp_path / f"{t}-0.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    T.main(str(tmp_path), "1")
    said = capsys.readouterr().out
    assert "| a: half, today's brake | +2.00" in said and "| d: b, and he goes on from the end as the five files do | +4.00" in said and "| the round's end, the dear form: d less b | +2.00" in said
    assert "| files 0.5: the files' own move, lead at least 0.5 (a look) | +4.00" in said and "| files 1: the files' own move, lead at least 1 (a look) | +0.00" in said
    assert "Into the whole evenings on the turn: " in said
    # Half of the time b makes the better move already, so the books choosing among its moves win the other half; d and e make it alone, and there is nothing left to choose.
    assert "| equal 0.01: the books choose among b's moves from 1% on | +4.00" in said and "(EQUALS.md): equal 0.01 less b | +2.00" in said
    assert T.equal({"leads": leads, "moves": ["x", "r300"], "behind": 90}, [0.995, 0.005], 0.01) == [0.995, 0.005] and T.equal({"leads": leads, "moves": ["x", "r300"], "behind": 3}, [0.5, 0.5], 0.01) == [0.5, 0.5]
    T.main(str(tmp_path), "1", "noise")
    assert "+" not in (said := capsys.readouterr().out) and "evenings" not in said


BEFORE = importlib.util.spec_from_file_location("before_read", HERE.parents[1] / "strong_map/before_read.py")
B = importlib.util.module_from_spec(BEFORE)
BEFORE.loader.exec_module(B)


FLOP_SPEC = importlib.util.spec_from_file_location("flop_read", HERE.parent / "flop_read.py")
FLOP = importlib.util.module_from_spec(FLOP_SPEC)
FLOP_SPEC.loader.exec_module(FLOP)


def flop_rows(folder, bets, lead=0.6):
    """Two blocks a table in which a bet of half the pot wins a blind more than today's check: `bets` says how often each form makes it, `lead` what the five files think of it."""
    folder.mkdir()
    luck = random.Random(5)
    for t, k in ((t, k) for t in FLOP.TABLES for k in range(2)):
        lines = {"flop": [], "files": [], "first": []}
        for hand in range(150):
            what = {"hand": hand, "line": "f f f r250 f c x", "moves": ["x", "r250", "r9750"]}
            mix = lambda f: [1 - bets[f], bets[f], 0.0]
            lines["flop"].append({**what, "street": 1, "behind": 97.5, "b": [1.0, 0.0, 0.0], "v": [0.0, luck.gauss(1, 1), -5.0], "c": [mix(f) for f in FLOP.FORMS], "leads": [[[0.0, 0.0], [lead, 0.01], [9.0, 0.01]]] * 5})
            lines["files"].append({**what, "c": [mix("g")]})
            lines["first"].append({**what, "c": [mix("a")]})
        lines["flop"].append({"done": True, "hands": 300, "seconds": 1})
        (folder / f"{t}-{k}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines["flop"]))
        for name, rows in (("files", lines["files"]), ("first", lines["first"][:40])):
            (folder / f"{name}-{t}-{k}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in [*rows, {"done": True, "hands": 300}]))
    return str(folder)


def test_the_rule_of_the_flop(tmp_path, capsys):
    bets = {"a": 0.1, "b": 0.2, "c": 0.5, "d": 0.6, "e": 0.9, "f": 0.9, "g": 0.4}
    there = flop_rows(tmp_path / "flop", bets)
    FLOP.main(there, "2", "trust=0.5")
    said = capsys.readouterr().out
    assert "outside: 600 hands, 300 flop decisions" in said and "at most 0.5: b GOES INTO THE WHOLE EVENINGS" in said and "g less" not in said      # c and d win more, but half is the most that may go on
    assert "the files' own move, lead at least 0.5 |" in said and "less b: +" in said and "THE FILES KNOW MORE THAN THE THINKING USES" in said
    FLOP.main(there, "2", "trust=0.5", f"files={there}")
    said = capsys.readouterr().out
    assert "THE DEAR FORM TAKES ITS PLACE" in said and "less g: +" in said
    FLOP.main(there, "2", "noise", f"files={there}")
    assert "+" not in (quiet := capsys.readouterr().out) and "GOES" not in quiet and "| g: half, and he goes on from the end as the five files do | ±" in quiet
    # No better than what is there: it takes nobody's place. And a lead under half a blind isn't played by the move that is asked about.
    small = flop_rows(tmp_path / "small", {**bets, "g": 0.2}, lead=0.3)
    FLOP.main(small, "2", "trust=0.5", f"files={small}")
    said = capsys.readouterr().out
    assert "it doesn't take its place" in said and "not clearly more than the thinking uses" in said
    # Other hands than those of the rows show at the first decisions.
    first = tmp_path / "flop/first-small-1.jsonl"
    first.write_text(first.read_text().replace("[0.9, 0.1, 0.0]", "[0.8, 0.2, 0.0]"))
    with pytest.raises(AssertionError, match="form a came out otherwise"):
        FLOP.main(there, "2", "trust=0.5", f"files={there}")


def test_the_rule_before_the_flop(tmp_path, capsys):
    say = lambda every, raised, less: B.verdict({"all": every, "raised": raised, "all less raised": less})[0]
    good, little, none, behind = [(1.0, 0.2)] * 3, [(0.6, 0.5)] * 3, [(0.0, 0.1)] * 3, [(2.0, 0.2), (2.0, 0.2), (-0.5, 0.2)]
    assert say(good, good, none) == "raised GOES ON"
    assert say([(2.0, 0.2)] * 3, good, good) == "all GOES ON"
    assert say(behind, good, good) == "raised GOES ON"      # behind at one table
    assert say(none, none, none) == "NOTHING GOES ON"
    assert say(none, little, none).startswith("NOT SURE")
    # One spot that comes in every second hand facing a raise, one in every fourth where nobody has raised; folding is the file's way, and a call or a limp is worth a blind more.
    row = lambda raises, k, paid, **more: {"raises": raises, "k": k, "came": k, "behind": 100.0, "moves": ["f", "c", "r300", "r10000"], "x": 3, "bot": {"seen": [9.0, 0.1]},
                                            "leads": [[[0, 0], [1.0, 0.1], [0.5, 0.1], [9.0, 0.1]]] * 5, "paid": [[0, 0], [paid, 0.01], [0.0, 0.01], [5.0, 0.01]], **more}
    rows = [row(1, 500, 1.0), row(0, 250, -0.4), row(1, 9, 1.0, leads=[None] * 5), {"done": True, "hands": 1000}]
    for t in B.TABLES:
        (tmp_path / f"before-{t}.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    B.main(str(tmp_path))
    said = capsys.readouterr().out
    assert "| all | 75.0 | +40.00" in said and "| raised | 50.0 | +50.00" in said and "| all less raised |  | -10.00" in said      # all-ins are never picked
    assert "| a raise | +50.00" in said and "| nothing | -10.00" in said and "raised GOES ON" in said
    B.main(str(tmp_path), True)
    said = capsys.readouterr().out
    assert "+" not in said and "GOES ON" not in said


FREE = importlib.util.spec_from_file_location("free_read", HERE.parent / "free_read.py")
F = importlib.util.module_from_spec(FREE)
FREE.loader.exec_module(F)
UNDER = dict(zip(F.SHARES[1:], F.SHARES))


def climb(won=1.0, enemy=-5.0, thinks=0.0, over=1.0, each=None, **at):
    """A climb in which every step looks alike, except what `at` says of one of them."""
    of = lambda what, s, x: at.get(f"{what}_{s[2:]}", x)
    return F.climb({s: ((of("won", s, won), 0.2), each or [(1, 0.3)] * 3) for s in UNDER}, {s: (of("enemy", s, enemy), 0.5) for s in UNDER},
                   {s: (of("thinks", s, thinks), 0.3) for s in UNDER if s in F.THINKER}, {s: (of("over", s, over), 0.3) for s in UNDER if s in F.THINKER})


def test_trust_climbs_without_the_brake_until_a_step_fails():
    assert climb()[0] == "0.85"
    assert climb(won_65=0.4)[0] == "0.5"                                                    # 2 errors aren't 2.5
    assert climb(enemy_85=-0.9) == ("0.75", ["0.5 to 0.65: YES", "0.65 to 0.75: YES", "0.75 to 0.85: NO, who knows everything may win more than today"])
    assert climb(thinks_75=-0.7)[0] == "0.65" and climb(thinks_75=-0.5)[0] == "0.85"        # behind by 2 errors at the one who thinks, or not
    assert climb(over_65=0.5)[0] == "0.5"                                                   # no more than today's thinking there
    assert climb(each=[(1, 0.3), (1, 0.3), (-0.7, 0.3)])[0] == "0.5"                        # behind at one strong table


def free_rows(folder, tables, ways, more, each=1000, attack=True):
    """Like `rows`, in blocks as the machines write them: what way `w` wins and what the enemy wins are `more[w]` blinds a river over today's."""
    folder.mkdir()
    for t in tables:
        lines = []
        for number in range(F.HANDS[t] // each):
            rivers = [{"deal": deal, "values": [7.0 * number + 100 * more.get(w, (0, 0))[1] for w in ways],
                       "attack": [[100 * more.get(w, (0, 0))[0], 0, 0] for w in ways] if attack else []} for deal in range(3, each, 9)]
            lines.append(json.dumps({"number": number, "hands": each, "failed": 0, "seconds": 9, "rivers": rivers}))
        (folder / f"{t}-0.jsonl").write_text("\n".join(lines) + "\n")
    return str(folder)


def test_the_rows_without_the_brake_are_read_together(tmp_path, capsys):
    brake = free_rows(tmp_path / "brake", R.TABLES, R.WAYS, {"a": (0, 0.1), "b": (-1, 0.1), "d": (-0.5, 0.3)})
    strong = free_rows(tmp_path / "free", R.TABLES, F.FREE, {"0.65": (-0.8, 0.2), "0.85": (0.1, 0.4), "0.75 inside": (-0.4, 0.3)})
    thinks = free_rows(tmp_path / "thinks", ["thinks"], F.THINKER, {"a": (0, 0.1), "0.5": (-1, 0.1), "0.65": (-1, 0.1), "0.75": (-1, 0.1)})
    weak = free_rows(tmp_path / "weak", F.KINDS, F.WEAK, {"a": (0, 0.1), "0.5": (0, 0.1), "0.75": (0, 0.0), "0.75 inside": (0, 0.1)}, each=250, attack=False)
    F.main(strong, brake, thinks, weak)
    said = capsys.readouterr().out
    assert "0.65 to 0.75: YES" in said and "0.75 to 0.85: NO, who knows everything may win more than today" in said and "0.75 WITHOUT THE BRAKE GOES ON" in said
    assert "leaning beats a strong player who thinks" in said and "at 0.75: W +0.00 ± 0.00" in said and "no better" in said
    assert "0.5 at the weak kinds without the council: HARMLESS" in said and "0.75 at the weak kinds without the council: NOT SHOWN HARMLESS" in said
    F.main(strong, brake, thinks, weak, "noise")
    assert "YES" not in (quiet := capsys.readouterr().out) and "+" not in quiet
    # Today's thinking may differ a little between the two runs, and each way is held against that of its own run; not by much, and the plain file not at all.
    for name, way, by, fine in [("a_little", 1, 0.001, True), ("much", 1, 0.005, False), ("the_file", 0, 0.0005, False)]:
        moved = {w: (0, x + by) for w, x in (("a", 0.1), ("b", 0.1), ("d", 0.3))} if way == 1 else {}
        other = free_rows(tmp_path / name, R.TABLES, R.WAYS, {**moved, R.WAYS[way]: (0, by)})
        if fine:
            F.main(strong, other, thinks, weak)
            out = capsys.readouterr().out
            assert "the two runs are 0.0111 ± " in out and "| 0.5 | +1.11 ± " in out
        else:
            with pytest.raises(AssertionError, match="held side by side" if way else "the plain file"):
                F.main(strong, other, "-", "-")
    with pytest.raises(AssertionError, match="40000 are asked for"):
        F.main("-", "-", free_rows(tmp_path / "short", ["thinks"], F.THINKER, {}, each=40_000 // 7), "-")


def test_the_attacker_is_asked_before_the_exam(tmp_path, capsys):
    spec = importlib.util.spec_from_file_location("attacker_read", HERE.with_name("attacker_read.py"))
    a = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a)
    assert a.verdict(8.1, 1.5, 100_000).startswith("OUT: a hole") and a.verdict(7.9, 1.5, 100_000).startswith("OUT as it is") and a.verdict(2.5, 0.1, 100_000).startswith("OUT as it is")
    assert a.hands_for(-3, 1.5, 100_000) == 100_000 and a.hands_for(1, 1.52, 100_000) == 130_000 and a.hands_for(2, 1.52, 100_000) == 220_000
    e = 1.52 * (100_000 / 220_000) ** 0.5
    assert 0.84 <= (a.LIMIT - a.AT * e - 2) / e < 0.9                                        # four times in five with a figure of 2

    def rows(more, folder):                                                                 # more: what he wins more from each form in a session, by turns, bb/100
        folder.mkdir()
        (folder / "forms.txt").write_text("today " + " ".join(more) + "\n")
        arm = lambda x: {"ways": [0, 0, 20 * x], "streets": [0, 0, 20 * x, 0], "chips": 0}    # noqa: E731
        for first in (0, 250):
            lines = [{"number": n, "hands": 20, "arms": [arm(7.0), *(arm(7.0 + m[n % len(m)]) for m in more.values())]} for n in range(first, first + 250)]
            (folder / f"fcpa6-{first}.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
        return str(folder)
    both = rows({"0.5": [-3, 1], "0.75": [2, 4]}, tmp_path / "both")
    got = a.main(both, 10_000)
    said = capsys.readouterr().out
    assert got["0.5"][0] == pytest.approx(-1) and got["0.5"][1] == pytest.approx(2 / 499 ** 0.5) and got["0.75"][0] == pytest.approx(3)
    assert "0.5: -1.00 ± 0.09   (flop +0.00 ± 0.00, turn -1.00 ± 0.09, river +0.00 ± 0.00)   GOES ON, and the exam gives him 100,000 hands" in said and "+3.00 ± 0.04" in said and "OUT as it is" in said
    a.main(both, noise=True)
    assert "GOES" not in (quiet := capsys.readouterr().out) and "+" not in quiet and "-" not in quiet
    with pytest.raises(AssertionError, match="100000 are asked for"):
        a.main(both)
    gap = rows({"0.5": [-3, 1]}, tmp_path / "gap")                                           # a block that was taken off the list: it has to be named, and only it may be missing
    (tmp_path / "gap/fcpa6-0.jsonl").unlink()
    assert a.main(gap, 5_000, without=set(range(250)))["0.5"][0] == pytest.approx(-1)
    for other in ((), range(249), range(1, 251), range(251)):
        with pytest.raises(AssertionError, match="a session is missing"):
            a.main(gap, 5_000, without=set(other))


BOOK = importlib.util.spec_from_file_location("real_read", HERE.parents[1] / "book/real_read.py")
PAGES = importlib.util.module_from_spec(BOOK)
BOOK.loader.exec_module(PAGES)


def test_the_rule_of_the_book(tmp_path, capsys):
    assert PAGES.can((2.0, 0.1), [(2.0, 0.2)] * 3, (1.0, 0.3)) == "CAN GO ON"
    assert PAGES.can((2.0, 0.1), [(2.0, 0.2)] * 3, (2.0, 0.3)) == "NO: X"                   # 2.6 with two errors
    assert PAGES.can((2.0, 0.1), [(4.0, 0.2), (3.0, 0.2), (-1.0, 0.2)], (1.0, 0.3)) == "NO: behind at a table"
    assert PAGES.can((0.9, 0.1), [(0.9, 0.2)] * 3, (0.0, 0.3)) == PAGES.can((1.2, 0.5), [(1.2, 0.9)] * 3, (0.0, 0.3)) == "NO: W"
    assert PAGES.pick({"lean90": (2.0, 0.1, 1.5), "lean75": (1.95, 0.1, 0.9), "lean50": (1.5, 0.1, 0.1)}) == "lean75"      # within one error the smaller price
    # Rows as `book` writes them, sums over a thousand hands in big blinds: every page wins a given figure more than the file, and he wins a given figure more from it.
    wins = {"asked": 30, "raised": 25, "quarter": 20, "equal1": 24, "equal3": 23, "equal10": 18, "lean90": 22, "lean75": 21, "lean50": 15, "lean75b": 1}
    price = {"asked": 60, "raised": 50, "quarter": 30, "equal1": 30, "equal3": 25, "equal10": 12, "lean90": 15, "lean75": 8, "lean50": 2, "lean75b": 8}
    machines = [["asked", "raised", "quarter", "equal1", "equal3", "equal10"], ["lean90"], ["lean75"], ["lean50"], ["lean75b"]]
    for made in machines:
        job = tmp_path / f"book-{made[0]}"
        job.mkdir()
        swing = lambda b: 10 * (-1) ** b
        for t in PAGES.TABLES:
            rows = [{"others": t, "block": b, "won": {"file": swing(b), **{f"/home/x/queue/book/{p}.book": swing(b) + wins[p] + b % 3 for p in made}}} for b in range(12)]
            (job / f"table-{t}-rows.jsonl").write_text("\n".join(json.dumps(r) for r in reversed(rows)))
        rows = [{"from": p, "alone": False, "block": b, "won": {"the file": 0.0, "he": swing(b) + price.get(p, 0) + (b % 3 if p != "file" else 0)}} for p in ("file", *(p for p in made if p not in PAGES.TRIED)) for b in range(12)]
        (job / "attack-rows.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    PAGES.main(str(tmp_path))
    said = capsys.readouterr().out
    assert "| lean75 | +2.20 ± 0.02 | +2.20 ± 0.02 | +2.20 ± 0.02 | +2.20 ± 0.01 | +0.90 ± 0.02 | CAN GO ON |" in said and "| asked | +3.10 ± 0.02" in said and said.count("NO: X") == 5
    assert said.count("not asked, +41.4 ± 1.4 in the try") == 2 and "| equal10 | +1.90 ± 0.02 | +1.90 ± 0.02 | +1.90 ± 0.02 | +1.90 ± 0.01 | +1.30 ± 0.02 | CAN GO ON |" in said
    assert "GOES ON: lean90" in said and "lean75 trained once more: W -2.00 ± 0.02, MORE THAN 3 ERRORS LOWER" in said
    PAGES.main(str(tmp_path), "noise")
    quiet = capsys.readouterr().out
    assert "+" not in quiet and "GO" not in quiet
    (tmp_path / "book-lean50" / "table-small-rows.jsonl").write_text(json.dumps({"others": "small", "block": 0, "won": {"file": 99.0, "/home/x/queue/book/lean50.book": 99.0}}))
    with pytest.raises(AssertionError, match="own rows differ"):
        PAGES.main(str(tmp_path))
    # The page of the machine that began late: the others are read without it, but only if that is said.
    shutil.rmtree(tmp_path / "book-lean50")
    with pytest.raises(AssertionError, match="not all pages are there"):
        PAGES.main(str(tmp_path))
    capsys.readouterr()
    PAGES.main(str(tmp_path), "without=lean50")
    assert "GOES ON: lean90" in (said := capsys.readouterr().out) and "lean50" not in said


def test_a_page_s_lead_is_split_by_sizes(tmp_path, capsys):
    spec = importlib.util.spec_from_file_location("real_sizes", HERE.parents[1] / "book/real_sizes.py")
    sizes = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(sizes)
    # He has opened to 2.5 blinds (250 chips). Ours: fold, call, a third bet of 3 times that, which everybody knows, one of 4 times, which the strangers never learned, and all in.
    spot = {"moves": ["f", "c", "r750", "r1000", "r10000"], "line": "f f r250", "raises": 1, "b": [0.5, 0.5, 0.0, 0.0, 0.0], "paid": [[-0.1, 0.0], [0.1, 0.0], [0.4, 0.1], [0.9, 0.2], [-3.0, 0.5]], "k": 10, "came": 10}
    assert [sizes.big(spot, m) for m in range(5)] == [False, False, False, True, False]
    fourth = {**spot, "line": "r250 r750", "raises": 2, "moves": ["f", "c", "r1700", "r1800", "r10000"]}
    assert [sizes.big(fourth, m) for m in range(5)] == [False, False, False, True, False] and not sizes.big({**spot, "raises": 0, "line": "f f"}, 3)
    # A page that folds no more: a quarter of the time it bets 3 times, a quarter 4 times. What they win is counted over the fold that they take the place of.
    (unknown, _), (known, _) = sizes.split(spot, [0.0, 0.5, 0.25, 0.25, 0.0])
    assert abs(unknown - 0.25 * 1.0) < 1e-9 and abs(known - 0.25 * 0.5) < 1e-9 and sizes.split(spot, spot["b"]) == ((0.0, 0.0), (0.0, 0.0))
    job = tmp_path / "book-equal-s"
    job.mkdir()
    (job / "sizes.txt").write_text("sizes asked equal1\n")
    for t in sizes.TABLES:
        rows = [{**spot, "c": [[0.0, 0.5, 0.25, 0.25, 0.0], [0.25, 0.5, 0.25, 0.0, 0.0]]}] * 10 + [{"done": True, "hands": 1000}]
        (job / f"sizes-{t}.jsonl").write_text("\n".join(json.dumps(r) for r in rows))
    sizes.main(str(tmp_path))
    said = capsys.readouterr().out
    assert "| asked | big re-raises | +2.50 ± 0.16 |" in said and "| asked | the rest | +1.25 ± 0.08 |" in said and "| asked | **share of the big re-raises** | | | | 0.67 |" in said
    assert "| equal1 | big re-raises | +0.00 ± 0.00 |" in said and "| equal1 | the rest | +1.25 ± 0.08 |" in said and "0.00 |" in said


def test_what_somebody_wins_who_knows_the_rule(tmp_path, capsys):
    spec = importlib.util.spec_from_file_location("known_read", HERE.with_name("known_read.py"))
    known = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(known)
    assert [known.verdict(*x)[:12] for x in ((-3.0, 0.5), (0.9, 0.5), (1.1, 0.5), (6.0, 0.5), (6.1, 0.5))] == ["NO MORE OPEN", "NO MORE OPEN", "MORE OPEN TH", "MORE OPEN TH", "A HOLE: no e"]

    # Rows as the two programs write them: of every table 400 hands a number, and on each round somebody who knows a way wins a given number of chips more from it.
    def rows(street, more):
        for n in range(3):
            its = [[100.0 + (-1) ** k * 5 + m * (1 + 0.1 * (-1) ** k) for m in more] for k in range(4)]
            if street == "river":
                yield {"number": n, "hands": 400, "failed": 0, "seconds": 1.0, "rivers": [{"deal": k, "attack": [[7.0, 0, 0], [v[0], 0, 0], [3.0, 0, 0], *([x, 0, 0] for x in v[1:])], "values": [0.0, 50.0, 0.0, *(50.0 - 10 * w for w in range(1, len(v)))]} for k, v in enumerate(its)]}
            else:
                yield {"number": n, "hands": 400, "one_in": 5, "failed": 0, "seconds": 1.0, "spots": [{"deal": k, "pot": 500, "first": True, "level": 90.0, "knows": v, "costs": [0.0, *(2.0 * w for w in range(1, len(v)))], "other": v} for k, v in enumerate(its)]}

    def put(street, more):
        for t in known.TABLES + (("thinks",) if street == "river" else ()):
            (tmp_path / (f"{t}-0.jsonl" if street == "river" else f"{street}-{t}-0.jsonl")).write_text("\n".join(json.dumps(r) for r in rows(street, more)))
    # The river is read alone as soon as its tables are there. The fourth way wins him 900 chips more on each of 4 rivers in 400 hands: 9 blinds.
    put("river", [0.0, -50.0, -800.0, 900.0, 300.0, 900.0, 300.0])
    known.main(str(tmp_path))
    said = capsys.readouterr().out
    assert "| half, and the choice from 1 in 100 on | +9.00 ± 2.60 | +9.00 ± 2.60 | +9.00 ± 2.60 | +9.00 ± 2.60 | +9.00 ± 1.50 | +0.30 ± 0.05 |" in said
    assert "On the river, half, and the choice from 1 in 100 on: OUT (+9.00 ± 1.50" in said and "from 1 in 10 on: not out by this line (+3.00" in said and "added up" not in said and "The flop" not in said
    # A flop stands for five. More trust: the two rounds and the river of FREE.md.
    put("flop", [0.0, -20.0, 100.0, 400.0, 200.0, 0.0])
    known.main(str(tmp_path))
    assert "On the flop, three quarters, and the choice from 1 in 100 on: OUT (+20.00" in (said := capsys.readouterr().out) and "added up" not in said
    for more, says in ((10.0, "NO MORE OPEN THAN TODAY"), (100.0, "MORE OPEN THAN TODAY"), (400.0, "A HOLE")):
        put("turn", [0.0, 0.0, 0.0, more, 0.0, 0.0, 0.0])
        known.main(str(tmp_path))
        assert f"the three rounds added up (the river from FREE.md): {-6.17 + 5 + more / 20:+.2f} ± " in (said := capsys.readouterr().out) and f": {says}" in said.splitlines()[-1]
    known.main(str(tmp_path), noise=True)
    quiet = capsys.readouterr().out
    assert "+" not in quiet and "OUT" not in quiet and "OPEN" not in quiet and "± 2.60" in quiet
    (tmp_path / "turn-small-0.jsonl").unlink()
    with pytest.raises(AssertionError, match="the turn: not all tables are there"):
        known.main(str(tmp_path))
