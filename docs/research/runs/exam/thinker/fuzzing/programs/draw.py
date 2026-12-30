"""Writes habits by machine: python3 draw.py SEED COUNT > habits.txt

A line is a habit: its number, its rule for `trick:on=RULE:NAME` (engine/crates/exam/src/habits.rs) and its sentence, with tabs between. The words and how often each
is drawn stand below, and so does what is thrown away as nonsense before anything is played."""

import random
import sys

HANDS = [("weak", 4), ("good", 3), ("middle", 2), ("", 2)]
SPOTS = {
    # street: how often, spots, where he sits, moves with nobody in, after a bet, after a raise of it
    "pre": (4, [("free", 4), ("bet", 5), ("again", 2)], [("", 3), ("early", 1), ("late", 2), ("blinds", 2)],
            {"free": ["x2", "x3", "x4", "x6", "allin", "call", "fold"], "bet": ["x2", "x4", "x5", "x8", "allin", "call", "fold"], "again": ["x2", "x3", "allin", "call", "fold"]}),
}
AFTER = ([("free", 5), ("bet", 4), ("again", 1)], [("", 4), ("first", 3), ("last", 3)],
         {"free": ["0.1", "0.25", "0.33", "0.5", "0.75", "1", "1.5", "2.5", "allin", "check"], "bet": ["min", "0.33", "0.5", "1", "2", "allin", "call", "fold"], "again": ["min", "1", "allin", "call", "fold"]})
for street, often in (("flop", 3), ("turn", 3), ("river", 3), ("after", 3)):
    SPOTS[street] = (often, *AFTER)
SEATS = [("", 5), ("two", 3), ("more", 2)]
POTS = [("", 6), ("small", 2), ("mid", 1), ("big", 2)]

TINY = "after.free~0.1"  # "one blind wherever you would check" is somebody else's job today; this is its nearest relative


def nonsense(words, what):
    """What nobody needs to play to know that it loses, and the one that was asked to stay out."""
    hand = next((w for w in words if w in ("weak", "middle", "good")), "")
    big = what == "allin" or what.replace(".", "").isdigit() and float(what) >= 1 or what in ("x6", "x8")
    return any([
        what == "fold" and hand in ("good", ""),           # folds good hands, or everything
        what == "call" and hand in ("weak", "") and words[0] != "pre",   # calls every bet after the flop with nothing
        what == "call" and hand == "" and words[1] != "free",  # calls every raise
        big and hand in ("middle", ""),                    # a very large bet that isn't a bluff and isn't for value
        ".".join(words) + "~" + what == TINY,
    ])


STREET = {"pre": "before the flop", "flop": "on the flop", "turn": "on the turn", "river": "on the river", "after": "on any street after the flop"}
SPOT = {"free": "nobody has bet", "bet": "somebody has bet", "again": "there was a bet and a raise"}
SPOT_PRE = {"free": "nobody has raised", "bet": "somebody has raised", "again": "it was raised twice or more"}
WORD = {"first": "I speak first", "last": "I speak last", "early": "I sit early", "late": "I sit on the button or just before it", "blinds": "I am a blind",
        "two": "two of us are left", "more": "more than two of us are left", "small": "the pot is small", "mid": "the pot is middling", "big": "the pot is big"}
WITH = {"": "whatever I hold", "weak": "with a weak hand", "middle": "with a middling hand", "good": "with a good hand"}
SHARE = {"0.1": "a tenth of the pot", "0.25": "a quarter of the pot", "0.33": "a third of the pot", "0.5": "half the pot", "0.75": "three quarters of the pot", "1": "the pot",
         "1.5": "one and a half pots", "2": "two pots", "2.5": "two and a half pots"}


def sentence(words, what):
    street, spot, rest = words[0], words[1], words[2:]
    hand = next((w for w in rest if w in WITH), "")
    when = [SPOT_PRE[spot] if street == "pre" else SPOT[spot]] + [WORD[w] for w in rest if w in WORD]
    if what in ("call", "check", "fold"):
        move = "I just call the big blind" if (street, spot, what) == ("pre", "free", "call") else f"I {what}"
    elif what == "allin":
        move = "I go all in"
    elif what == "min":
        move = "I make the smallest raise"
    elif what[0] == "x":
        move = f"I raise to {what[1:]} big blinds" if spot == "free" else f"I raise to {what[1:]} times the bet"
    else:
        move = f"I bet {SHARE[what]}" if spot == "free" else f"I raise by {SHARE[what]}"
    return f"{STREET[street][0].upper()}{STREET[street][1:]}, when {' and '.join(when)}, {move} {WITH[hand]}."


def draw(dice):
    pick = lambda list_: dice.choices([x for x, _ in list_], [n for _, n in list_])[0]
    street = pick([(s, x[0]) for s, x in SPOTS.items()])
    _, spots, places, moves = SPOTS[street]
    words = [street, pick(spots), pick(places)] + ([] if street == "pre" else [pick(SEATS), pick(POTS)]) + [pick(HANDS)]
    return [words[0], words[1]] + [w for w in words[2:] if w], dice.choice(moves[words[1]])


def main():
    dice, count = random.Random(int(sys.argv[1])), int(sys.argv[2])
    had = set()
    while len(had) < count:
        words, what = draw(dice)
        rule = ".".join(words) + "~" + what
        if rule in had or nonsense(words, what):
            continue
        had.add(rule)
        print(f"{len(had):03d}\t{rule}\t{sentence(words, what)}")


if __name__ == "__main__":
    main()
