"""The reading of docs/research/runs/council/two_files/: prices, gains and the rule, on small tables made by hand."""

import functools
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

HEAD = "table,tables,seed,session,hands,arm,played,priced,moves,changed,illegal,second,open,charged_p,charged_c,idle,booked,switched\n"
PRICES = {"T": ("0.03", "0.08"), "V": ("0.05", "0.14")}
WITHOUT = "0.11"


def rows(path, priced, switched=0.0, second=0, first=0, sessions=40, spread=1.0):
    """One arm beside the plain file: blinds a session of 300 hands, by its changes and by the switch."""
    dice, text = random.Random(path.name), HEAD
    for s in range(first, first + sessions):
        luck = random.Random(s).gauss(0, 50)
        a, b = priced + dice.gauss(0, spread), switched + dice.gauss(0, spread / 3)
        text += f"formula,1,2,{s},300,plain,{luck},0,430,0,0,0,0,0,0,0,0.0,0\n"
        text += f"formula,1,2,{s},300,salt=1&x,{luck + a + b},{a},430,9,0,{second},60,40,20,6,4.5,{b}\n"
    path.parent.mkdir(exist_ok=True)
    path.write_text(text)


def machine(folder, files, kinds=None, bound=9.0, second=45, spread=1.0, exam=False):
    """`files`: by name, blinds a session of the switch. Changes: today's bot 45, T the same, V 54, V without a second file 48."""
    folder.mkdir()
    lines = ["# a remark", "base T - 0.06 +10.0", f"base V - {WITHOUT} +9.9"]
    for name, switch in files.items():
        for k in kinds or [k for k in read.HONEST[name[:2]] if k != "gut"]:
            for b in (0, 1):        # two blocks of sessions
                more = {"first": 40 * b, "spread": spread}
                rows(folder / "tables" / f"{k}.today.b{b}.csv", 45, **more)
                rows(folder / "tables" / f"{k}.V-{WITHOUT}.b{b}.csv", 48, **more)
                rows(folder / "tables" / f"{k}.T-{name}-{'-'.join(PRICES['T'])}.b{b}.csv", 45, switch, second, **more)
                rows(folder / "tables" / f"{k}.V-{name}-{'-'.join(PRICES['V'])}.b{b}.csv", 54, switch, second, **more)
        for form, (c, whole) in PRICES.items():
            lines += [f"{name} {form} {c} {whole} {bound:+.1f}", "#   a remark"]
            rows(folder / "strong" / f"{form}-{name}-{c}-{whole}.b0.csv", 0, -0.5, 6)
            for k in read.EXAM if exam else ():
                rows(folder / "tables" / f"exam-{k}.today.b0.csv", 45)
                rows(folder / "tables" / f"exam-{k}.{form}-{name}-{c}-{whole}.b0.csv", 54, switch, second)
        (folder / "lone").mkdir(exist_ok=True)
        text = "".join(f"{who},{s},{s},{0.18 + 0.1 * (-1) ** s},0\n" for who in ("fcpa6", "off6") for s in range(200))       # 0.03 a hand more
        (folder / "lone" / f"{name}.csv").write_text("attacker,session,deal,with_second,with_file\n" + text)
    rows(folder / "strong" / "today.b0.csv", 0)
    (folder / "prices.txt").write_text("\n".join(lines) + "\n")
    return folder


def said(f, *args):
    out = io.StringIO()
    with redirect_stdout(out):
        f(*args)
    return out.getvalue()


def test_a_gain_is_the_switch_and_the_changes_less_those_of_another_bot(tmp_path):
    x = {str(c): c for c in read.found(machine(tmp_path / "a", {"td10": 15.0}))}
    t, v = x["T:td10"], x["V:td10"]
    assert set(t.kinds) == {"formula", "amateur"} and len(t.kinds["formula"]) == 80
    assert t.today["formula"][0] == pytest.approx(5, abs=0.3) and t.same["formula"] == t.today["formula"]       # today's bot is T without its file
    assert v.today["amateur"][0] == pytest.approx((54 + 15 - 45) / 3, abs=0.3)
    assert v.same["amateur"][0] == pytest.approx((54 + 15 - 48) / 3, abs=0.3)
    assert "on paper +0.9" in said(v.tell)          # 45 of 300 hands, times 6.22 in every hand


def test_the_first_reading_takes_the_best_level_of_each_form_and_file(tmp_path):
    text = said(read.first, machine(tmp_path / "a", {"td10": 9.0, "td20": 15.0, "gr10": 12.0}))
    on = text.splitlines()[-1]
    assert on.startswith("GO ON") and all(x in on for x in ("T:td20", "V:td20", "T:gr10", "V:gr10")) and "td10" not in on
    # gr20 loses 9.7 among strangers in every hand: with 6 of 300 hands that is inside line d, with 30 it is not.
    ahead = machine(tmp_path / "b", {"gr10": 12.0, "gr20": 30.0})
    assert "T:gr20" in said(read.first, ahead).splitlines()[-1]
    for form, price in PRICES.items():
        rows(ahead / "strong" / f"{form}-gr20-{'-'.join(price)}.b0.csv", 0, -0.5, 30)
    text = said(read.first, ahead)
    assert "gr10" in text.splitlines()[-1] and "gr20" not in text.splitlines()[-1] and "OUTSIDE A SAFETY LINE" in text
    # Not as safe as today's bot.
    assert "STOP" in said(read.first, machine(tmp_path / "c", {"td10": 9.0}, bound=10.1))


def test_the_rule_reads_the_honest_tables_and_asks_all_five_kinds(tmp_path):
    text = said(read.second, machine(tmp_path / "a", {"gr10": 15.0}, read.WEAK, exam=True))
    assert "PASS a to e: T:gr10, V:gr10" in text and "NO " not in text and "(RELATED)" in text
    assert "chances.py by-kind formula=+8." in text and "strong=-0.04±0.00" in text
    assert "ANSWER: it fails" in said(read.second, machine(tmp_path / "b", {"gr10": 15.0}))              # three kinds are missing
    text = said(read.second, machine(tmp_path / "c", {"gr10": 6.0}, read.WEAK))
    assert "PASS a to e: V:gr10" in text                                                                 # T is only 2 ahead
    behind = machine(tmp_path / "d", {"gr10": 15.0}, read.WEAK)
    for b in (0, 1):
        rows(behind / "tables" / f"formula.V-gr10-{'-'.join(PRICES['V'])}.b{b}.csv", 30, 5, 45, first=40 * b)
    text = said(read.second, behind)
    assert "PASS a to e: T:gr10" in text and "NO   a: at no kind behind today's bot" in text             # also where the makers are related


def deals(path, won, books):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("deal,hands,actual,all_in_equity,a6,averaged\n" + "".join(f"{k},6,0,{600 * x},0,0\n" for k, x in enumerate(won)))
    path.with_suffix(".books").write_text(f"{6 * len(won)} {books} 0.01\n")


def paid(folder, sessions=20):
    """Payers whose account is only what they lose on purpose, and a little luck."""
    dice = random.Random(5)
    (folder / "payers").mkdir(parents=True)
    for name, cost in (("trap6", 0.0), ("books_trap6_0.5", 0.02), ("books_trap6_1", 0.1)):
        text = "session,hand,won,booked\n"
        for s in range(sessions):
            for h in range(300):
                gave = cost * dice.expovariate(1)
                text += f"{s},{h},{0.4 - gave},{gave + dice.gauss(0, 0.2)}\n"
        (folder / "payers" / f"{name}.csv").write_text(text)
    return folder


def test_the_planners_sums_are_the_same_here(tmp_path):
    account = read.Account(paid(tmp_path), hands=60)
    P = read.PLANNER
    chances = [(-account.cost[n][0], *P.in_steps(account.booked[n].ravel())) for n in account.names]
    some = [(0.19, 0.05, 0.5, 0.1, 0.0, 0.0), (0.12, 0.03, 0.4, 0.2, 0.07, 0.11), (0.06, 9.0, 0.3, 0.0, 0.0, 0.0)]
    got = account.free([(*x, 0.0, 0.0) for x in some], 5.0)
    for (whole, small, strike, second, more, on_top), x in zip(some, got):
        want = 100 * P.free_plan(chances, 5 * whole, 5 * small, strike, second, 60, 5.0, more=(more, on_top))
        assert x == pytest.approx(want, abs=1e-6)


def attacks(folder, strike, more=0.13):
    """Five plain files, and five open councils in both forms without a second file. `strike`: by form what an open hand wins."""
    dice = random.Random(2)
    luck = [dice.gauss(0, 1) for _ in range(3000)]
    for who, x in (("fcpa6", 0.4 * more), ("off6", more), ("trap6", 0.8 * more)):
        deals(folder / "books" / f"base_{who}_0.csv", luck, 0.0)
        deals(folder / "books" / f"td99_{who}_0.csv", [a + x + dice.gauss(0, 0.2) for a in luck], 0.05)
    sure = read.P.SURE
    told = "".join(f"{s} 10 {me} 0 {sure + (1 if me < 5 else -1)} 3.0\n" for s in (4, 7) for me in range(1, 6))      # four of five are open
    for slot, s in enumerate((4, 7)):
        for who, share in (("trap6", 1.0), ("off6", 0.5)):
            luck = [dice.gauss(0, 1) for _ in range(300)]
            deals(folder / "strikes" / f"plain_{who}_{slot}.csv", luck, 0.0)
            for name, x in strike.items():
                deals(folder / "strikes" / f"{name}_{who}_{slot}_{s}_10.csv", [a + 0.8 * share * x + dice.gauss(0, 0.05) for a in luck], 0.016)
                (folder / "strikes" / f"odds-{name.split('-')[1]}.txt").write_text(told)
    return folder


def test_the_worst_attacker_counts_with_what_he_is_booked(tmp_path):
    folder = attacks(tmp_path / "a", {"T-base": 0.3, "V-base": 0.6})
    x = read.attacked(folder, folder, "e0", "td99")
    assert max(x, key=lambda who: read.danger(x[who])) == "off6" and x["off6"][0] == pytest.approx(0.13, abs=0.01) and x["off6"][2] == pytest.approx(0.05)
    gain, its, books, _, who = read.struck(folder, "V")
    assert who == "trap6" and gain == pytest.approx(0.6, abs=0.02) and its < 0.05 and books == pytest.approx(0.02)


def test_the_prices_make_a_candidate_as_safe_as_todays_bot_and_not_dearer(tmp_path, monkeypatch):
    monkeypatch.setattr(read, "Account", functools.partial(read.Account, hands=100, most=12.0))      # shorter sessions: quicker
    folder = attacks(paid(tmp_path / "a"), {"T-base": 0.3, "V-base": 0.6})
    text = said(read.prices, str(folder), str(folder), "e0", "td99")
    (folder / "prices.txt").write_text(text)
    at = read.priced_at(folder)
    assert "NOT MEASURED" in text and at["T", "base"][1] == "0.06"
    now = at["T", "base"][2]
    whole = {form: float(at[form, "td99"][1]) for form in "TV"}
    assert 0.06 < whole["T"] and float(at["V", "base"][1]) < whole["V"]          # the second file's hole has to be paid for
    account, x = read.Account(folder), read.attacked(folder, folder, "e0", "td99")["off6"]
    for form in "TV":
        a, b, c, d, _ = read.struck(folder, form)
        strike, price = (a + x[0], read.math.hypot(b, x[1]), c + x[2], read.math.hypot(d, x[3])), float(at[form, "td99"][0])
        bound = lambda P, c: account.bound(P, c, strike, x, read.CREDIT[form])
        assert at[form, "td99"][2] <= now + 0.05 and bound(whole[form], price) <= now
        assert bound(round(whole[form] - 0.01, 2), round(whole[form] - 0.01, 2)) > now       # a cent less isn't enough
    # A strike on the second file that was measured goes first.
    attacks(folder, {"T-td99": 0.9})
    assert float([r.split() for r in said(read.prices, str(folder), str(folder), "e0", "td99").splitlines() if r.startswith("td99 T")][0][3]) > whole["T"]


def test_a_strike_that_no_price_covers_is_said_and_not_played(tmp_path, monkeypatch):
    monkeypatch.setattr(read, "Account", functools.partial(read.Account, hands=40, most=9.0))
    folder = attacks(paid(tmp_path / "a", 8), {"T-base": 0.3, "V-base": 90.0})
    text = said(read.prices, str(folder), str(folder), "e0", "td99")
    (folder / "prices.txt").write_text(text)
    assert "it needs more than P 0.60" in text and "base V none none" in text and "td99 V none none" in text
    assert set(read.priced_at(folder)) == {("T", "base"), ("T", "td99")}
