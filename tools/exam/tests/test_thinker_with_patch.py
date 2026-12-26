"""docs/research/runs/exam/thinker/with_patch.sh and .py: do D's thinking and the big-raise patch do together what each does alone? On made-up rows."""
import importlib.util
import os
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HERE = os.path.join(ROOT, "docs", "research", "runs", "exam", "thinker")


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


W = load("with_patch", "with_patch.py")


def row(number, change=None):
    """A session of 300 hands: in every tenth somebody raises very big, in every seventh D thinks its way to another move. ``change``: {(hand, bot): what its moves were worth}."""
    each = [[] for _ in range(7)]
    for k in range(300):
        big, thinks = 5.0 * (k % 10 == 9), 2.0 * (k % 7 == 3)
        worth = [big, thinks, thinks + big, 1.0, 1.0 + big, 1.0 + thinks, 1.0 + thinks + big]
        for i, x in enumerate(worth):
            x = (change or {}).get((k, i), x)
            if x or k % 2:      # a bot that never came to a decision isn't in the row
                each[i].append([150.0, 0.01 * i, x, 0.0, 0.0, float(k)])
    return {"number": number, "hands": 300, "arms": [{"odd": 0} for _ in each], "each": each}


def both(**first):
    """Ten sessions at each table, the first of `amateur` changed."""
    return {t: [row(n, first.get("change") if t == "amateur" and n == 0 else None) for n in range(10)] for t in W.TABLES}


def test_two_that_do_together_what_each_does_alone_are_shown():
    text = W.page(both())
    assert "do together what each does alone" in text and "0 of 2,700 hands" in text and "BROKEN" not in text and "NOT WHOLE" not in text
    assert "thinking adds +0.0 ± 0.0" in text


def test_one_hand_is_enough_to_break_a_line():
    text = W.page(both(change={(50, W.ALONE_PATCH): 0.01}))
    assert "NOT SHOWN" in text and "Line 1, the thinking alone: BROKEN" in text and "[(0, 50)]" in text and "Line 2, under the council: BROKEN" not in text
    # D under the council differs before anybody raised very big, and the council alone doesn't.
    text = W.page(both(change={(5, W.D_PATCH): 3.0}))
    assert "NOT SHOWN" in text and "Line 1, the thinking alone: BROKEN" not in text and "any other in 1" in text


def test_the_council_may_choose_otherwise_and_remember():
    # The council looks ahead: it differs without such a raise, and D under it with it.
    assert "NOT SHOWN" not in W.page(both(change={(5, W.COUNCIL_PATCH): 3.0, (5, W.D_PATCH): 3.0}))
    # Its notes are other notes after the first difference (hand 9 here).
    assert "NOT SHOWN" not in W.page(both(change={(12, W.D_PATCH): 3.0}))


def test_nothing_is_shown_before_all_is_there():
    whole = both()
    assert "NOT SHOWN" in W.page({"amateur": whole["amateur"]}) and "NOT WHOLE" in W.page({**whole, "bot": whole["bot"][:9]})
    whole["bot"][3]["arms"][5]["odd"] = 1
    assert "NOT SHOWN" in W.page(whole)


def test_no_very_big_raise_is_no_figure():
    none = {(k, i): 0.0 if i in (W.MARK, W.COUNCIL, W.COUNCIL_PATCH) else 2.0 * (k % 7 == 3) for k in range(300) for i in range(7)}
    text = W.page({t: [row(n, none) for n in range(10)] for t in W.TABLES})
    assert "Too few to say" in text and "inf" not in text


def test_the_script_seats_the_exams_own_bots(tmp_path, monkeypatch):
    """The names are the kit's, without the patch and with it in everybody."""
    monkeypatch.setenv("EXAM", "D")
    monkeypatch.setenv("W", str(tmp_path))
    kit = load("thinker_kit_beside", "kit", "kit.py")
    (tmp_path / "forks").write_text('#!/bin/bash\nprintf "%s\\n" "$@"\n')
    (tmp_path / "forks").chmod(0o755)
    cfg = kit.settings()
    file, cards = kit.place_of(cfg, "big-tree")
    env = {**os.environ, "OURS": file, "TABLES": cards, "PATCH": kit.place_of(cfg, "patch")[0], "B": "x.plcp?tables=y", "X": str(tmp_path), "OUT": str(tmp_path / "out"), "T": "4"}
    subprocess.run(["bash", os.path.join(HERE, "with_patch.sh")], env=env, check=True, capture_output=True)
    words = (tmp_path / "out" / "amateur.jsonl").read_text().split("\n")
    of = lambda words, key: words[words.index(key) + 1]
    seated = of(words, "--arms").split(",")
    for patch, at in ((None, (W.COUNCIL, W.D)), ("everybody", (W.COUNCIL_PATCH, W.D_PATCH))):
        part = kit.parts(cfg)["amateur-1"]
        there = kit.command({**cfg, "patch": patch}, part, 0, 10, {"deals": 1, "players": [2, 3], "people": 4}, "forks", 4)
        named = dict(zip(kit.names_of(cfg, part), of(there, "--arms").split(",")))
        assert [seated[i] for i in at] == [named["council"], named["both"]]
        assert all(of(there, key) == of(words, key) for key in ("--plain", "--hands", "--pairs", "--ways", "--whole-from"))
    assert (of(words, "--seed"), of(words, "--players"), of(words, "--count")) == ("1319819", "1316601", "10")
    other = (tmp_path / "out" / "bot.jsonl").read_text().split("\n")
    assert (of(other, "--table"), of(other, "--seed")) == ("strong:plcp:x.plcp?tables=y", "1319820")
    used = {cfg["judging"]["deals"] + p["place"] for p in kit.parts(cfg).values()}
    assert not used & {1319819, 1319820}, "no part of the exam sits on these cards"
