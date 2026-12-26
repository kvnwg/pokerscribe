"""The reader of the new council's safety tests (docs/research/runs/council/room_safety/read.py), on made-up rows whose answer is known."""
import csv
import importlib.util
import sys
from pathlib import Path

import pytest

FOLDER = Path(__file__).resolve().parents[3] / "docs/research/runs/council/room_safety"


@pytest.fixture
def read(monkeypatch):
    monkeypatch.setattr(sys, "path", list(sys.path))
    before = {name: sys.modules.pop(name, None) for name in ("pays", "read")}      # other folders have readers of the same names
    spec = importlib.util.spec_from_file_location("room_safety", FOLDER / "read.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    yield module
    for name, old in before.items():
        sys.modules.pop(name, None)
        if old is not None: sys.modules[name] = old


LOSS = {"today": 0.42, "average": 0.92, "margin": 0.81, "nobluff": 0.52, "nobluffold": 0.56}      # five open councils, a hand, to trap6
KINDS = {"formula": "&kinds=TDR", "amateur": "&kinds=GTD", "learned": "&kinds=GR", "gut": ""}


def table(path, head, rows):
    path.parent.mkdir(exist_ok=True)
    with open(path, "w", newline="") as f: csv.writer(f).writerows([head, *rows])


def odds(path, sessions, hands, paid):
    """Five councils a session, all open to the player, who take each other for the file."""
    path.parent.mkdir(exist_ok=True)
    path.write_text("".join(f"{s} {h} {me} {about} {9.0 if about == 0 else -1.0} {paid(h) if about == 0 else 7.5}\n"
                            for s in range(sessions) for h in hands for me in range(1, 6) for about in range(6) if about != me))


@pytest.fixture
def run(tmp_path):
    head = ["deal", "hands", "all_in_equity"]
    win = lambda deal, more: [deal, 6, ((deal % 7 - 3) + more) * 600]                                # all_in_equity is in hundredths, over six hands
    for a, better in (("fcpa6", 0.0), ("trap6", 0.1)):                                               # trap6 is the better one at plain files, by 0.1
        table(tmp_path / f"strikes/plain_{a}_0.csv", head, [win(d, better) for d in range(80)])
        for who, loss in LOSS.items():
            for slot in range(8):
                table(tmp_path / f"strikes/{who}_{a}_{slot}_{slot}_5.csv", head, [win(d, better + (loss if a == "trap6" else 0.2)) for d in range(slot * 10, slot * 10 + 10)])
    odds(tmp_path / "odds_small1.txt", 8, (5,), lambda h: 9.0)
    return tmp_path


def test_the_price_is_a_fifth_of_the_worse_attackers_win(read, run):
    """fcpa6 wins 0.2 more from councils, but is 0.1 behind at plain files: councils lose 0.1 to it. trap6 decides."""
    v = read.versions(run)
    assert {key: x[2] for key, x in v.items()} == {"today": 0.06, "todaysafe": 0.09, "average": 0.06, "rich": None, "averagesafe": 0.19, "marginsafe": 0.17, "nobluffsafe": 0.11, "nobluffoldsafe": 0.12}
    assert v["nobluffsafe"][1] == "salt=1&home=seat&pays=0.11&credit=7.5&agree=off&bluffs=off"
    assert v["rich"][1] == "salt=1&home=seat&pays=0.09&credit=7.5&agree=off&rich=0.19"
    assert v["average"][3] == pytest.approx((0.92, 0.0), abs=1e-9)


def test_softer_shows_what_a_ban_saves(read, run, capsys):
    read.softer(run)
    out = capsys.readouterr().out
    assert "no extra bluffs                  trap6: five open councils lose +0.520 ± 0.000 a hand, 8 sessions; minus the average -0.400 ± 0.000" in out
    assert "minus the average -0.360 ± 0.000; minus no extra bluffs +0.040 ± 0.000" in out


def weak_tables(run, read, gains, plain_again=5.0):
    """`gains` in bb/100. The rows are `room`'s: the big blinds of a whole session of 300 hands."""
    head = ["table", "session", "hands", "arm", "priced", "moves", "changed", "illegal"]
    versions = read.every_version(run)
    for kind, letters in KINDS.items():
        arm = lambda w: w.replace("home=seat", "home=seat" + letters)
        row = lambda s, key: [kind, s, 300, arm(versions[key][1]), 3 * (gains[key] + (1 if s % 2 else -1)), 100, 7, 0]
        table(run / f"weak/{kind}-000.csv", head, [x for s in range(4) for x in ([kind, s, 300, "plain", 5.0, 100, 0, 0], *(row(s, key) for key in versions if key != "todayseven"))])
        table(run / f"weak/{kind}-seven-000.csv", head, [x for s in range(4) for x in ([kind, s, 300, "plain", plain_again, 100, 0, 0], row(s, "todayseven"))])


def test_the_weak_tables(read, run, capsys):
    gains = {"today": 10, "todaysafe": 8, "average": 40, "rich": 20, "averagesafe": 30, "marginsafe": 31, "nobluffsafe": 35, "nobluffoldsafe": 33, "todayseven": 9}
    weak_tables(run, read, gains)
    read.weak(run)
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("4 sessions a kind")
    assert "no extra bluffs, safe price | +35.0 ± 0.6 | +35.0 ± 0.6 | +35.0 ± 0.6 | +35.0 ± 0.6 | +35.0 ± 0.3 | +35.0 ± 0.3" in out
    assert "today, price 0.07, minus today | -1.0 ± 0.0 | -1.0 ± 0.0 | -1.0 ± 0.0 | -1.0 ± 0.0 | -1.0 ± 0.0 | -1.0 ± 0.0" in out
    assert "no extra bluffs, safe price, minus the average | -5.0 ± 0.0 | -5.0 ± 0.0 | -5.0 ± 0.0 | -5.0 ± 0.0 | -5.0 ± 0.0 | -5.0 ± 0.0" in out
    assert not any(x.startswith("today, price 0.07, minus the average") for x in out)
    assert "today: 7.0% of its moves aren't the file's" in out


def test_other_cards_in_the_later_run_are_refused(read, run):
    weak_tables(run, read, dict.fromkeys(read.every_version(run), 10), plain_again=6.0)
    with pytest.raises(AssertionError, match="the same cards in every run"): read.weak(run)


def test_the_best_trick_on_paper(read, run, capsys):
    """After acting weak for h hands an account holds 7.5 and h / 10. The cheapest act gives 0.06 a hand away, a caller loses 90 big blinds and buys 67.5."""
    versions = read.every_version(run)
    table(run / "paper/acts_gave.csv", ["who", "session", "hand", "gift"], [[w, s, h, 0.06 if w == "small:1" else 0.1] for w in ("limps:1", "small:1", "small:3", "gives:6", "stays", "calls") for s in range(200) for h in range(20)])
    for price in {x[2] for x in versions.values()} - {None}:
        for w in ("limps1", "small1", "small3", "gives6"): odds(run / f"paper/odds_{price}_{w}.txt", 60, (3, 5, 10, 20), lambda h: 7.5 + h / 10)
    for key in ("today", "averagesafe", "marginsafe", "nobluffsafe", "nobluffoldsafe"):
        odds(run / f"paper/odds_calls-{key}.txt", 400, (3, 5, 10), lambda h: 67.5)
        (run / f"paper/chips_calls-{key}.txt").write_text("".join(f"{s} -90 -90 -90\n" for s in range(400)))
    read.paper(run)
    lines = capsys.readouterr().out.splitlines()
    costs = [x for x in lines if "truly gives" in x]
    assert len(costs) == 6 and costs[1].split() == "small1: truly gives +0.18 ± 0.00 in 3 hands, +0.30 ± 0.00 in 5 hands, +0.60 ± 0.00 in 10 hands, +1.20 ± 0.00 in 20 hands".split()
    out = {x.split("  ")[0]: x for x in lines if x not in costs}
    assert set(out) == {x[0] for key, x in versions.items() if key != "rich"}
    # today's: 0.42 a hand. 3 hands of acting give 0.18 away and buy int(7.8 / 0.30) = 26 open hands, the next time int(0.3 / 0.30) = 1, worth 0.42 - 0.18 a round.
    rounds = (300 - 3 - 26) // 4
    assert f"best trick {(0.42 * 26 - 0.18 + rounds * (0.42 - 0.18)) / 3:+6.2f} ± 0.00 (small1, 3 hands: gives 0.2, strikes 26 hands, {1 + rounds} rounds)" in out["today"]
    assert "price 0.09, loses +0.420" in out["today, safe price"]
    # the larger sample of what acting weak costs takes the place of the first one: at 1 a hand nobody pays a second time
    table(run / "paper/acts_gave_more.csv", ["who", "session", "hand", "gift"], [["small:1", s, h, 1.0] for s in range(4000) for h in range(20)])
    read.paper(run)
    today = next(x for x in capsys.readouterr().out.splitlines() if x.startswith("today  "))
    assert f"best trick {(0.42 * 26 - 3) / 3:+6.2f} ± 0.00 (small1, 3 hands: gives 3.0, strikes 26 hands, 1 rounds)" in today


def test_who_calls_everything_is_counted_by_chips(read, run):
    odds(run / "paper/odds_calls-today.txt", 400, (3, 5, 10), lambda h: 67.5)
    (run / "paper/chips_calls-today.txt").write_text("".join(f"{s} -10 -20 -60\n" for s in range(400)))
    worth, chips, bought = read.called(run, "calls-today", (0.42, 0.0), 0.06)[10]
    assert bought == 225 and chips[0] == -60 and worth[0] == pytest.approx((0.42 * 225 - 60) / 3)
