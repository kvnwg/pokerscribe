"""The reader on made-up evenings ($0, no game): the rule of PLAN.md says what it should where the answer is known beforehand.  python3 check.py"""
import json
import os
import random
import tempfile

import duel as D


def made_up(folder: str, today: float = 0.0, weak_whole: float = 80, weak_careful: float = 55, strong_whole: float = 60, strong_careful: float = 60, attack: tuple = (900, 60), odd: dict = {}) -> None:
    D.OUT = folder
    dice = random.Random(5)
    luck = {}
    for p in D.pieces():
        if "attack" in p:
            line = {"hands": p["hands"], "bb_per_100": attack[0] if p["attack"] == "today" else attack[1], "std_err": 90 if p["attack"] == "today" else 25}
        else:
            weak = p["kind"] in D.S["weak"]
            true = {"today": today, "whole": weak_whole if weak else strong_whole, "careful": weak_careful if weak else strong_careful, **{k[1]: v for k, v in odd.items() if k[0] == p["kind"]}}
            kept = []
            for bot in D.arms(p["who"]):
                shared = [luck.setdefault((p["kind"], p["test"], p["first"] + i), dice.gauss(0, 40)) for i in range(p["sessions"])]
                # Strong ones: the council hardly ever speaks, so the two new forms play nearly the same evenings.
                noise = [dice.gauss(0, 20) for _ in shared] if weak or bot == "today" else [dice.gauss(0, 2) for _ in shared]
                kept.append([true[bot] + x + y for x, y in zip(shared, noise)])
            line = {"kept": kept, "illegal": [0] * len(kept), "chairs": 2, "hands": 300, "first": p["first"]}
        with open(f"{folder}/{p['name']}.json", "w", encoding="utf-8") as f:
            json.dump(line, f)


CASES = [
    ("the council helps", {}, "whole"),
    ("the council does nothing", {"weak_whole": 55}, "careful"),
    ("the council loses among strong ones", {"strong_whole": 40}, "careful"),
    ("nobody is better than today's bot", {"today": 60, "weak_whole": 60, "weak_careful": 60}, None),
    ("one weak kind robs the new bots", {"odd": {("amateur", "whole"): -30, ("amateur", "careful"): -30}}, None),
    ("one weak kind robs the council alone", {"odd": {("amateur", "whole"): -30}}, "careful"),
    ("the attacker takes more from the new bots", {"attack": (100, 300)}, None),
]
for what, true, wanted in CASES:
    with tempfile.TemporaryDirectory() as folder:
        made_up(folder, **true)
        said = D.reading()["form"]
        print(f"{'right' if said == wanted else 'WRONG'}: {what}: {said}")
        assert said == wanted
        os.remove(f"{folder}/b0-2-new-000.json")
        try:
            D.reading()
        except SystemExit as why:
            assert "1 pieces are missing" in str(why)
        else:
            raise AssertionError("it read an exam that isn't whole")
