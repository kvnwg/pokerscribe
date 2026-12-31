"""The kit of docs/research/runs/council/alone/loaded_coin: who plays what, the words, how a piece is packed, and the rule on made-up rows."""
import importlib.util
import json
import os
import random
import tarfile

import pytest

AT = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "research", "runs", "council", "alone", "loaded_coin")


@pytest.fixture
def coin(tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path / "w"))
    monkeypatch.delenv("PRACTICE", raising=False)
    spec = importlib.util.spec_from_file_location("loaded_coin", os.path.join(AT, "coin.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_every_arm_is_our_best_council_to_the_letter(coin):
    exam, words = coin.EXAM, coin.words()
    assert words["B"] == "salt=1&home=seat&" + exam["words B"]
    assert [words[x] for x in ("coin=0.2", "coin=0.1")] == [words["B"] + "&coin=0.2", words["B"] + "&coin=0.1"]
    for name, t in coin.tables().items():
        said = [str(x) for x in coin.command(t, 0, 4, "out")]
        assert said[said.index("--arms") + 1].split(",") == list(words.values())
        assert ("--redeal" in said) == (t["set"] == "strong") and said[said.index("--homes") + 1] == "all", name


@pytest.mark.parametrize("n", [1, 2, 3, 5])
def test_every_session_is_played_once_by_somebody_who_has_the_file(coin, n):
    seen = {}
    for his in coin.STRANGERS:
        for work in coin.shares(his, n):
            for name, first, count in work:
                assert coin.tables()[name]["his"] == his
                seen.setdefault(name, []).extend(range(first, first + count))
    assert {name: sorted(x) for name, x in seen.items()} == {name: list(range(t["sessions"])) for name, t in coin.tables().items()}


def test_no_two_tables_share_their_people_or_leave_our_cards(coin, monkeypatch):
    def evenings():
        return [(t["people"], t["kind"], t["cards"], s) for t in coin.tables().values() for s in range(t["first"], t["first"] + t["sessions"])]
    counted = evenings()
    assert len(set(counted)) == len(counted)
    assert {t["cards"] for t in coin.tables().values()} <= set(range(1321301, 1321319))
    people = [(t["people"], t["kind"], s) for t in coin.tables().values() if t["weak"] for s in range(t["first"], t["first"] + t["sessions"])]
    assert len(set(people)) == len(people)
    monkeypatch.setattr(coin, "PRACTICE", True)
    tried = evenings()
    assert {x[2] for x in tried} <= set(range(1321331, 1321341)) and not set(people) & {(p, k, s) for p, k, _, s in tried if s >= 1000}


def test_a_piece_keeps_the_rows_and_adds_up_the_moves(coin, tmp_path):
    arms = ["plain", *coin.words().values()]
    head = "table,session,arm,played,priced,priced_1,priced_2,priced_3,moves,changed,illegal,open,booked,weak,beside,redealt"
    rows = [f"formula,7,{x},{k},{k},0,0,{k},400,{k},0,0,0,0,0,{k}.5" for k, x in enumerate(arms)]
    (tmp_path / "x.csv").write_text("\n".join([head, *rows]) + "\n")
    moves = ["arm,session,street,home,move,bb,strong,bb_redealt,share", "2,7,3,R900,F,1.5,2,2.5,0.25", "2,7,3,R700,F,0.5,1,0.5,0.5", "3,7,0,C,R300,-1,0,-2,1"]
    (tmp_path / "x.moves").write_text("\n".join([f"# {k} {x}" for k, x in enumerate(arms)] + moves) + "\n")
    got = coin.packed(str(tmp_path / "x"))["7"]
    assert got["B"]["priced"] == 1 and got["coin=0.2"]["redealt"] == 2.5 and got["plain"]["by"] == {}
    assert got["coin=0.2"]["by"] == {"3|RF|strong": [0.75, 2.0, 3.0]} and got["coin=0.1"]["by"] == {"0|CR|weak": [1.0, -1.0, -2.0]}


def made_up(coin, to, mixed=5.0, strong=0.0, five=5.0, spread=1.0):
    dice = random.Random(1)
    gain = {"two": mixed, "three": mixed, "five": five, "strong": strong}
    for name, t in coin.tables().items():
        sessions = {}
        for n in range(t["sessions"]):
            row = {}
            for arm, x in (("plain", 0.0), ("B", 1.0), ("coin=0.2", 1.0 + gain[t["set"]] + dice.gauss(0, spread)), ("coin=0.1", 0.0)):
                row[arm] = {**dict.fromkeys(("played", "priced", "priced_1", "priced_2", "priced_3", "redealt"), 3 * x), "moves": 400, "changed": 9, "by": {"3|RF|strong": [1, 3 * x, 3 * x]}}
            sessions[str(n)] = row
        with open(os.path.join(to, f"{name}.0-{t['sessions']}.json"), "w") as f:
            json.dump({"sessions": sessions, "times": {x: [1, 2, 3, 4, 100] for x in coin.words()}, "took": 9}, f)


@pytest.mark.parametrize("what, says", [
    ({}, "**YES"),
    ({"mixed": 1.4, "spread": 0.1}, "**NO: at the mixed"),
    ({"mixed": 1.6, "spread": 0.1}, "**YES"),
    ({"mixed": 3.0, "spread": 40.0, "strong": 30.0}, "**NO: at the mixed"),
    ({"strong": -1.0}, "**NO: among five strong"),
    ({"strong": -0.1, "spread": 6.0}, "**NOT YET"),
    ({"five": -3.0}, "**NO: it clearly loses at the tables of five weak"),
])
def test_the_rule_on_made_up_rows(coin, tmp_path, capsys, what, says):
    made_up(coin, tmp_path, **what)
    coin.read([str(tmp_path)])
    assert says in capsys.readouterr().out


def test_nothing_is_read_before_all_of_it_is_there(coin, tmp_path, capsys):
    made_up(coin, tmp_path)
    os.remove(tmp_path / f"three.gut.second.0-{coin.SETS['three']['sessions']}.json")
    with pytest.raises(SystemExit, match="Not whole.*three.gut.second"):
        coin.read([str(tmp_path)])
    assert not coin.whole([str(tmp_path)]) and "±" not in capsys.readouterr().out


def test_a_pack_is_read_like_a_folder_and_two_answers_stop_it(coin, tmp_path):
    (tmp_path / "a").mkdir(), (tmp_path / "b").mkdir()
    made_up(coin, tmp_path / "a")
    with tarfile.open(tmp_path / "b" / "machine-bot-1-of-2.tar.xz", "w:xz") as tar:
        for x in sorted(os.listdir(tmp_path / "a")):
            tar.add(tmp_path / "a" / x, arcname=f"./{x}")
    assert coin.load([str(tmp_path / "a")])[0] == coin.load([str(tmp_path / "b")])[0]
    made_up(coin, tmp_path / "a", mixed=6.0)
    with pytest.raises(SystemExit, match="twice"):
        coin.load([str(tmp_path)])
