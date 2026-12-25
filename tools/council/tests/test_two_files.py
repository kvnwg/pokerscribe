"""The reading of docs/research/runs/council/two_files/: prices, gains and the rule, on small tables made by hand."""

import importlib.util
import io
import random
from contextlib import redirect_stdout
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[3] / "docs" / "research" / "runs" / "council" / "two_files"
spec = importlib.util.spec_from_file_location("two_files_read", FOLDER / "read.py")
read = importlib.util.module_from_spec(spec)
spec.loader.exec_module(read)

O = "salt=1&home=seat"
SECOND = "&second=/x/td20.bps&second-pays=0.05"
ARMS = {
    "S": f"{O}&credit=5&moves=off{SECOND}",
    "T": f"{O}&pays=0.12&credit=7.5{SECOND}",
    "V": f"{O}&kinds=TDR&pays=0.19&credit=5&agree=off&bluffs=agree{SECOND}",
    "V2": f"{O}&pays=0.19&credit=5&agree=off&bluffs=agree",
    "V0": f"{O}&pays=0.06&credit=7.5",
    "file": "file=/x/td20.bps",
    "plain": "plain",
}
HEAD = "table,tables,seed,session,hands,arm,played,priced,moves,changed,illegal,second,open,charged_p,charged_c,idle,booked\n"


def rows(path, arms, sessions=8, seed=1):
    """`arms`: by name, blinds won and priced a session of 300 hands, on top of the luck that all share."""
    dice, text = random.Random(seed), HEAD
    for s in range(sessions):
        luck = dice.gauss(0, 50)
        for name, (played, priced) in arms.items():
            own = 0.0 if name == "plain" else dice.gauss(0, 0.3)
            text += f"formula,1,2,{s},300,{ARMS[name]},{luck + played + own},{priced + own},500,9,0,{30 if name in 'STV' else 0},6,3,60,15,4.5\n"
    path.write_text(text)


def folder(tmp_path, gains, bound=4.0, lost=0.1, level=20):
    """`gains`: by kind, bb/100 of the switch in chips; V's changes win 3 more than V2's, T's 2 less."""
    for name in ("chips", "priced", "strong"):
        (tmp_path / name).mkdir(exist_ok=True)
    lines, names = ["# a remark"], set()
    for k, (kind, more) in enumerate(gains.items()):
        name = {"formula": "td", "amateur": "td", "learned": "gr", "folk": "gr", "gut": "a"}[kind] + str(level)
        names.add(name)
        rows(tmp_path / "chips" / f"{kind}-{name}.csv", {"plain": (0, 0), "S": (3 * more, 0), "T": (3 * more, 0), "V": (3 * more, 0), "file": (6 * more, 0)}, seed=k)
        rows(tmp_path / "priced" / f"{kind}-base.csv", {"plain": (0, 0), "V2": (15, 15), "V0": (12, 12)}, seed=10 + k)
        rows(tmp_path / "priced" / f"{kind}-{name}.csv", {"plain": (0, 0), "V": (3 * more + 24, 24), "T": (3 * more + 9, 9)}, seed=10 + k)
    for name in sorted(names):
        rows(tmp_path / "strong" / f"strangers-{name}.csv", {"plain": (0, 0), "S": (-3 * lost, 0), "T": (-3 * lost, 0), "V": (-3 * lost, 0)}, sessions=400)
        lines += [f"{name} S 0.050 0.00 +2.0", f"{name} T 0.050 0.12 +3.0  open", f"{name} V 0.050 0.19 {bound:+.1f}  open"]
    (tmp_path / "prices.txt").write_text("\n".join(lines) + "\n")
    return tmp_path


def said(f, *args):
    out = io.StringIO()
    with redirect_stdout(out):
        f(*args)
    return out.getvalue()


def test_every_arm_is_known_by_its_words():
    assert {name: read.form_of(arm) for name, arm in ARMS.items()} == {name: name for name in ARMS}
    assert read.form_of(ARMS["V"] + "&moves=off") == "V" and read.form_of(ARMS["T"] + "&moves=off") == "T"


def test_a_gain_is_the_switch_and_the_changes_less_those_of_v2(tmp_path):
    f = folder(tmp_path, {"formula": 6.0})
    x = read.found(f)["td20"]["formula"]
    assert x.switch("S")[0] == pytest.approx(6, abs=0.2) and x.switch("file")[0] == pytest.approx(12, abs=0.2)
    assert x.gain("V")[0] == pytest.approx(6 + 3, abs=0.3)
    assert x.gain("T")[0] == pytest.approx(6 - 2, abs=0.3)
    assert x.gain("S")[0] == pytest.approx(6 - 5, abs=0.3)      # the switch alone hasn't V2's changes
    assert x.gain("V", "V0")[0] == pytest.approx(6 + 4, abs=0.3)
    assert x.won("V")[0] == pytest.approx(6 + 3, abs=0.5)
    assert read.share(x.chips["S"], "second") == pytest.approx(0.1)


def test_the_candidate_is_the_largest_gain_inside_the_safety_lines(tmp_path):
    gains = {"formula": 4.0, "amateur": 5.0, "learned": 6.0, "folk": 7.0}
    assert "CANDIDATE: V:20" in said(read.first, folder(tmp_path / "a" if (tmp_path / "a").mkdir() is None else None, gains))
    (tmp_path / "b").mkdir()
    assert "CANDIDATE: T:20" in said(read.first, folder(tmp_path / "b", gains, bound=5.1))      # the planner wins too much from V
    (tmp_path / "c").mkdir()
    text = said(read.first, folder(tmp_path / "c", gains, lost=0.6))
    assert "CANDIDATE" not in text and text.count("OUTSIDE A SAFETY LINE") == 3
    (tmp_path / "d").mkdir()
    assert "not all four kinds yet" in said(read.first, folder(tmp_path / "d", {"formula": 4.0}))


def alone(path, keep):
    """Only one form, as the second reading plays it."""
    for table in (*path.glob("chips/*"), *path.glob("strong/*"), *(p for p in path.glob("priced/*") if "base" not in p.name)):
        lines = table.read_text().splitlines()
        table.write_text("\n".join(x for x in lines if x.startswith("table") or x.split(",")[5] in ("plain", ARMS[keep], ARMS["file"])) + "\n")
    return path


def test_the_rule_over_two_machines(tmp_path):
    one, two, three = (tmp_path / x for x in "abc")
    for x in (one, two, three):
        x.mkdir()
    alone(folder(one, {"formula": 4.0, "amateur": 1.0, "gut": 2.0}), "V")
    alone(folder(two, {"learned": 6.0, "folk": 7.0}), "V")
    text = said(read.answer, one, two)
    assert "ANSWER: the idea goes on" in text and "NO " not in text
    assert "NO   all five kinds" in said(read.answer, one)
    alone(folder(three, {"learned": -9.0, "folk": 7.0}), "V")        # -9 + 3 at one kind
    text = said(read.answer, one, three)
    assert "ANSWER: it fails" in text and "NO   at no kind behind" in text


def deals(path, won):
    path.parent.mkdir(exist_ok=True)
    path.write_text("deal,hands,actual,all_in_equity,a6,averaged\n" + "".join(f"{k},6,0,{600 * x},0,0\n" for k, x in enumerate(won)))


def paid(tmp_path):
    """Payers whose account is only what they lose on purpose."""
    dice = random.Random(5)
    (tmp_path / "payers").mkdir()
    for name, cost in (("trap6", 0.0), ("books_trap6_0.5", 0.02), ("books_trap6_1", 0.1)):
        text = "session,hand,won,booked\n"
        for s in range(30):
            for h in range(300):
                gave = cost * dice.expovariate(1)
                text += f"{s},{h},{0.4 - gave},{gave}\n"
        (tmp_path / "payers" / f"{name}.csv").write_text(text)
    return read.Account(tmp_path)


def test_the_prices_rest_on_both_rules(tmp_path):
    dice = random.Random(2)
    luck = [dice.gauss(0, 1) for _ in range(4000)]
    for who, more in (("fcpa6", 0.05), ("off6", 0.13), ("trap6", 0.10)):
        deals(tmp_path / "plain" / f"{who}-base.csv", luck)
        deals(tmp_path / "plain" / f"{who}-td20.csv", [x + more + dice.gauss(0, 0.2) for x in luck])
    x, its, who = read.attacked(tmp_path, "td20")
    assert who == "off6" and x == pytest.approx(0.13, abs=0.01)
    account = paid(tmp_path)
    # The switch alone: a strike worth nothing needs no more than the plain files say.
    c, whole, bound = read.choose(account, "S", 0.05, (0.0, 0.0), (0.0, 0.01))
    assert (c, whole) == (0.05, 0.0) and bound < read.BAR
    # A dear strike raises c until the planner is under the bar, and one step less isn't enough.
    c, _, bound = read.choose(account, "S", 0.005, (0.0, 0.0), (0.4, 0.02))
    assert c > 0.03 and bound < read.BAR <= account.bound(read.NEVER, c - read.STEP, (0.0, 0.0), (0.4, 0.02), 5.0)
    # The council's price: its floor, or what an open hand is worth.
    _, whole, _ = read.choose(account, "V", 0.05, (0.1, 0.01), (0.05, 0.01))
    assert whole == 0.19
    _, whole, _ = read.choose(account, "V", 0.05, (0.8, 0.01), (0.05, 0.01))
    assert whole >= 0.25


def test_the_planners_sums_are_the_same_here(tmp_path):
    """`modes` says for its pairs how much the best plan wins: the middle and the bound."""
    account, strike, second = paid(tmp_path), (0.5, 0.05), (0.1, 0.01)
    text = said(read.PLANNER.modes, str(tmp_path / "payers"), *map(str, (*strike, *second)))
    lines = [x.split() for x in text.splitlines() if x.startswith("  P ") and " c " in x and "(" in x]
    assert lines
    for _, whole, _, c, middle, bound, *_ in lines[:3]:
        whole, c, bound = float(whole), float(c.rstrip(":")), float(bound.strip("();"))
        assert account.free(whole, c, strike, second, 5.0) == pytest.approx(float(middle), abs=0.06)
        assert account.bound(whole, c, strike, second, 5.0, enough=1e9) == pytest.approx(bound, abs=0.06)


def test_a_strike_is_read_beside_the_same_attacker_at_strong_files(tmp_path):
    sure, dice = read.P.SURE, random.Random(3)
    lines = [f"{s} 10 {me} 0 {sure + (1 if me < 5 else -1)} 3.0" for s in (4, 7) for me in range(1, 6)]     # four of five are open
    (tmp_path / "odds.txt").write_text("\n".join(lines) + "\n")
    for slot, s in enumerate((4, 7)):
        for who, more in (("trap6", 0.4), ("off6", 0.2)):
            luck = [dice.gauss(0, 1) for _ in range(300)]
            deals(tmp_path / "strikes" / f"plain_{who}_{slot}.csv", luck)
            name = "V-td20" if who == "trap6" else "V-td20-o"
            deals(tmp_path / "strikes" / f"{name}_{who}_{slot}_{s}_10.csv", [x + more + dice.gauss(0, 0.05) for x in luck])
    x, its, who = read.struck(tmp_path, "V-td20")
    assert who == "trap6" and x == pytest.approx(0.4 / 0.8, abs=0.02) and its < 0.05
