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


def machine(folder, name, first=0, honest=180, related=60, switch=15.0, second=45, bound=9.9, safe="yes", strangers=("outside", "ours"), priced=None, only=None):
    """One machine's rows with one file. Blinds a session by the changes: today's bot 45, T the same, V 54, V2= 48. `switch`: by the second file. `priced`: other changes of V at one table."""
    folder.mkdir(exist_ok=True)
    arms = {f"T-{name}-{'-'.join(PRICES['T'])}": (45, switch), f"V-{name}-{'-'.join(PRICES['V'])}": (54, switch), "today": (45, 0), f"V-{WITHOUT}": (48, 0)}
    for k in only or read.WEAK:
        n = honest if k in read.HONEST[name[:2]] else related
        for arm, (changes, its) in arms.items():
            changes = (priced or {}).get(k, changes) if arm[0] == "V" and its else changes
            for b in range(0, n, 60):          # several blocks
                rows(folder / "tables" / f"{k}.{arm}.b{(first + b) // 20}.csv", changes, its, second if its else 0, first + b, min(60, n - b))
    for arm, (_, its) in arms.items():
        if arm == f"V-{WITHOUT}":
            continue
        for who, n in zip(strangers, (80, 40)):
            rows(folder / "strong" / f"{who}.{arm}.b{first // 20}.csv", -0.6 if arm[0] == "V" else 0.0, -0.3 if its else 0.0, 6 if its else 0, first + 1000 * (who == "ours"), n)
        for k in read.EXAM:
            rows(folder / "tables" / f"exam-{k}.{arm}.b{first // 20}.csv", 54 if arm[0] == "V" else 45, its, second if its else 0, first, 80)
    (folder / "lone").mkdir(exist_ok=True)
    text = "".join(f"{who},{s},{s},{0.18 + 0.1 * (-1) ** s},0\n" for who in ("fcpa6", "off6", "trap6") for s in range(200))       # 0.03 a hand more
    (folder / "lone" / f"{name}.csv").write_text("attacker,session,deal,with_second,with_file\n" + text)
    lines = ["# a remark", "base T - 0.06 +10.0", f"base V - {WITHOUT} +9.9"] + [f"{x} {form} {c} {whole} {bound:+.1f}" for x in ("gr10", "td20") for form, (c, whole) in PRICES.items()]
    (folder / "prices.txt").write_text("\n".join(lines) + "\n")
    (folder / "own.txt").write_text("# a remark\n" + "".join(f"{name} {form} {c} {whole} {safe}\n" for form, (c, whole) in PRICES.items()))
    return folder


def said(f, *args):
    out = io.StringIO()
    with redirect_stdout(out):
        f(*map(str, args))
    return out.getvalue()


def candidate(form, name, *folders):
    at = read.priced_at(folders[0])
    return read.Candidate(folders, form, name, at[form, name], at["T", "base"][2], at["V", "base"][1])


def test_a_gain_is_the_switch_and_the_changes_less_those_of_another_bot(tmp_path):
    a = machine(tmp_path / "a", "td20")
    t, v = (candidate(form, "td20", a) for form in "TV")
    assert set(t.today) == set(read.WEAK) and len(t.today["formula"]) == 180 and len(t.today["folk"]) == 60 and not t.short()
    assert t.today["formula"].more()[0] == pytest.approx(5, abs=0.3) and t.same is t.today       # today's bot is T without its file
    assert v.today["amateur"].more()[0] == pytest.approx((54 + 15 - 45) / 3, abs=0.3)
    assert v.same["amateur"].more()[0] == pytest.approx((54 + 15 - 48) / 3, abs=0.3)
    assert "on paper +1.6" in said(v.tell)          # 45 of 300 hands, times 10.83 in every hand


def test_machines_count_together_by_session_and_never_play_the_same_one(tmp_path):
    a = machine(tmp_path / "a", "gr10", 0, 120, 60, switch=12.0)
    b = machine(tmp_path / "b", "gr10", 400, 60, 0, switch=18.0, strangers=())
    x = candidate("T", "gr10", a, b)
    assert len(x.today["gut"]) == 180 and len(x.today["formula"]) == 60 and not x.short()
    assert x.today["gut"].more()[0] == pytest.approx((120 * 4 + 60 * 6) / 180, abs=0.3)
    assert x.today["gut"].machines().startswith("a +") and ", b +" in x.today["gut"].machines()
    with pytest.raises(AssertionError, match="on two machines"):
        candidate("T", "gr10", a, machine(tmp_path / "c", "gr10", 60))


def test_the_rule_reads_the_honest_tables_and_asks_all_five_kinds(tmp_path):
    text = said(read.reading, machine(tmp_path / "a", "gr10"))
    assert "PASS a to e: T:gr10, V:gr10\n" in text and "(RELATED)" in text and "T:td20" in text        # nobody has played td20
    # What a candidate wins or loses among strong strangers in all goes to line f: V's changes too.
    f = {form: next(x for x in text.split(f"\n{form}:gr10,")[1].splitlines() if "f, to ask" in x) for form in "TV"}
    assert "chances.py by-kind formula=+" in f["T"] and "strong=-0.1" in f["T"] and "strong=-0.3" in f["V"]
    # Line d: the second file plays 2% of the hands; 3.7 in every one at the outside bot's tables, 0.25 at ours.
    assert candidate("V", "gr10", tmp_path / "a").loses()[0] == pytest.approx(-0.02 * (80 * 3.7 + 40 * 0.25) / 120)
    for n, (words, more) in enumerate({
        "asked +3 and 2.5": {"switch": 5.0},                                    # T is only 1.7 ahead
        "missing": {"honest": 160},
        "behind today's bot by 2.5 errors: formula": {"priced": {"formula": 20}},      # also where the makers are related
        "c: as safe as today's bot": {"safe": "no"},
    }.items()):
        text = said(read.reading, machine(tmp_path / f"n{n}", "gr10", **more))
        assert any(words in x and x.strip().startswith("NO") for x in text.splitlines()), words
        assert ("T:gr10" in text.splitlines()[-1]) == ("priced" in more)
    (tmp_path / "a" / "own.txt").unlink()
    assert "by its own strikes (not played)" in said(read.reading, tmp_path / "a") and "PASS a to e: nobody" in said(read.reading, tmp_path / "a")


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
    x = read.attacked(folder, "td99")
    assert max(x, key=lambda who: read.danger(x[who])) == "off6" and x["off6"][0] == pytest.approx(0.13, abs=0.01) and x["off6"][2] == pytest.approx(0.05)
    gain, its, books, _ = read.struck(folder, "V")["trap6"]
    assert gain == pytest.approx(0.6, abs=0.02) and its < 0.05 and books == pytest.approx(0.02)
    assert read.struck(folder, "V")["off6"][0] == pytest.approx(0.3, abs=0.02)


@pytest.fixture
def nothing_known(monkeypatch):
    """Only what the made-up rows say. And shorter sessions, so that it is quicker."""
    monkeypatch.setattr(read, "known", lambda word: {})
    monkeypatch.setattr(read, "Account", functools.partial(read.Account, hands=60, most=12.0))


def test_what_was_measured_before_counts_too(tmp_path):
    a, e = read.pooled((0.2, 0.1), (0.5, 0.2))
    assert a == pytest.approx(0.26) and e == pytest.approx(0.1 * 0.8**0.5)
    folder, before = attacks(tmp_path / "a", {"T-base": 0.3, "V-base": 0.6}), read.known("strike")["T", "trap6"]
    assert before[0] < read.struck(folder, "T")["trap6"][0] < 0.32 and read.struck(folder, "T")["trap6"][1] < before[1]
    account = read.Account(paid(tmp_path / "b"), hands=20)
    assert account.cost["books_trap6_1"] == read.known("pays")["books_trap6_1",] and account.cost["trap6"][0] == 0


def test_the_prices_make_a_candidate_as_safe_as_todays_bot_and_not_dearer(tmp_path, nothing_known):
    folder = attacks(paid(tmp_path / "a"), {"T-base": 0.3, "V-base": 0.6})
    text = said(read.prices, folder, "td99")
    (folder / "prices.txt").write_text(text)
    at = read.priced_at(folder)
    assert "added up" in text and at["T", "base"][1] == "0.06" and "none" not in text        # two_files.sh takes that word for a missing price
    whole = {form: float(at[form, "td99"][1]) for form in "TV"}
    assert 0.06 < whole["T"] and float(at["V", "base"][1]) < whole["V"]          # the second file's hole has to be paid for
    account, (seen, who) = read.Account(folder), read.worst(folder, "td99")
    lines = read.today(folder)[1]
    for form in "TV":
        strikes, price = read.on_top(folder, form, "td99", seen)[0], float(at[form, "td99"][0])
        by = lambda P, c: read.plans(account, form, P, c, strikes, seen[who])
        assert read.as_safe(by(whole[form], price), lines)
        assert max(m for m, _ in by(whole[form], price).values()) <= max(m for m, _ in lines.values())       # in the middle too, against the attacker who suits it best
        assert not read.as_safe(by(round(whole[form] - 0.01, 2), round(whole[form] - 0.01, 2)), lines)       # a cent less isn't enough
    # Line c at the end: the candidate's own strikes. A higher one asks for a higher price than was played.
    mine = attacks(tmp_path / "b", {"T-td99": 0.9, "V-td99": 0.1})
    text = said(read.own, folder, mine)
    assert {tuple(x.split()[1::-1]): x.split()[4] for x in text.splitlines() if x[0] != "#"} == {("T", "td99"): "no", ("V", "td99"): "yes"} and text.count("NOT AS SAFE") == 1
    assert "aren't played yet" in said(read.own, folder, tmp_path)


def test_a_strike_on_the_open_councils_own_deals_is_that_strike_and_the_difference(tmp_path):
    folder = attacks(tmp_path / "a", {"T-base": 0.3, "T-td99": 0.5})
    bare, (got, how) = read.struck(folder, "T")["trap6"], read.on_top(folder, "T", "td99", None, folder)
    assert "on the open council's deals" in how and got["trap6"][0] == pytest.approx(bare[0] + 0.2, abs=0.02)
    assert bare[1] < got["trap6"][1] < bare[1] + 0.02


def test_a_strike_that_no_price_covers_is_said_and_not_played(tmp_path, nothing_known):
    folder = attacks(paid(tmp_path / "a", 8), {"T-base": 0.3, "V-base": 90.0})
    text = said(read.prices, folder, "td99")
    (folder / "prices.txt").write_text(text)
    assert "base V none none" in text and "td99 V none none" in text
    assert set(read.priced_at(folder)) == {("T", "base"), ("T", "td99")}
