"""The 10,000 hands that Pluribus played against five professionals, as one line each for `real_strong look`.

    python3 -I hands.py PHH_DATASET OUT        PHH_DATASET: a clone of github.com/uoftcprg/phh-dataset with data/pluribus

Offline research on a public dataset (MIT licence). **No name leaves this program:** player 0 is Pluribus, and 1 to 5 are the five others by their chair in
that session, not the same people from one session to the next. OUT stays on the machine and out of the repository. One folder of the dataset is one session. Two
sessions of one day (`40` and `40b`) get the numbers 80 and 81, so half the number, rounded down, is the day.
"""
import json
import re
import sys
import tomllib
from pathlib import Path

SEEN = re.compile(r"^p([1-6]) (f|cc|cbr (\d+)|sm(?: (\w{4}))?)$")


def session(folder, number):
    chairs, lines = {}, []
    for path in sorted(folder.glob("*.phh"), key=lambda p: int(p.stem)):
        hand = tomllib.loads(path.read_text())
        assert (hand["variant"], hand["blinds_or_straddles"], hand["antes"]) == ("NT", [50, 100, 0, 0, 0, 0], [0] * 6), path
        assert hand["starting_stacks"] == [10000] * 6, path
        names = hand["players"]
        # In the first hand the small blind gets chair 0. Nobody changes the chair, so later the button has moved.
        chairs = chairs or {name: k for k, name in enumerate(names)}
        seat = [chairs[name] for name in names]
        assert all((seat[k] - seat[0]) % 6 == k for k in range(6)), f"{path}: somebody changed the chair"
        hole, board, moves, up = [None] * 6, "", [], [False] * 6
        for word in hand["actions"]:
            if word.startswith("d dh "):
                _, _, who, cards = word.split()
                hole[seat[int(who[1]) - 1]] = cards
            elif word.startswith("d db "):
                board += word.split()[2]
            else:
                who, move, to, cards = SEEN.match(word).groups()
                if move.startswith("sm"):
                    if cards:
                        up[seat[int(who) - 1]] = True
                        assert cards == hole[seat[int(who) - 1]], path
                else:
                    moves.append("f" if move == "f" else "c" if move == "cc" else f"r{to}")
        end = [0] * 6
        for k, x in enumerate(hand["finishing_stacks"]):
            end[seat[k]] = x
        apart = [name == "Pluribus" for name in chairs]
        assert sum(apart) == 1, path
        others = iter(range(1, 6))
        ids = [0 if x else next(others) for x in apart]
        lines.append({"session": number, "place": len(lines), "ids": ids, "button": seat[5], "hole": hole, "board": board, "moves": moves, "up": up, "end": end})
    return lines


if __name__ == "__main__":
    folders = sorted((Path(sys.argv[1]) / "data" / "pluribus").iterdir(), key=lambda p: (int(re.match(r"\d+", p.name)[0]), p.name))
    numbers = [2 * int(re.match(r"\d+", p.name)[0]) + (not p.name.isdigit()) for p in folders]
    assert len(set(numbers)) == len(folders)
    out = [line for number, folder in zip(numbers, folders) for line in session(folder, number)]
    Path(sys.argv[2]).write_text("".join(json.dumps(x) + "\n" for x in out))
    sizes = [sum(x["session"] == k for x in out) for k in numbers]
    print(len(out), "hands,", len(sizes), "sessions, lengths", ",".join(map(str, sizes)))
