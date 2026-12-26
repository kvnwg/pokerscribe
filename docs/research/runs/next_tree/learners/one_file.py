"""Reads what one_file.sh left: python3 one_file.py OUT "RULES" "SEEDS" NAME=FILE ... What the learner wins from five of each file, bb/100, ± one error."""
import csv, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv, (out, rules, trained, *files) = [sys.argv[0], sys.argv[1]], sys.argv[1:]
from read import mean, seeds, show  # noqa: E402 (it reads its folder from the command line, and has nothing to say about this one)

names, trained = [x.split("=")[0] for x in files], trained.split()
SAID = {"plain": "as it is", "tiny-check": "a tiny bet is read as a check", "small-folds": "it folds less to small bets", "small-bets": "both free rules"}
WHERE = {"learner": "**All hands**", "before_flop": "Of it: hands that are over before the flop", "checked_down": "The others, if everybody checked from the flop on",
         "flop": "Betting on the flop", "turn": "Betting on the turn", "river": "Betting on the river"}
for rule in rules.split():
    d = {}
    for n in names:
        for s in trained:
            path = os.path.join(out, f"judged-{n}-{rule}-{s}.csv")
            if os.path.exists(path):
                rows = list(csv.DictReader(open(path)))
                bad = sum(int(r["illegal"]) for r in rows)
                if bad:
                    print(f"{n}, {rule}, {s}: {bad} ILLEGAL MOVES, not read")
                else:
                    d[n, s] = {int(r["session"]): r for r in rows}
    have = [n for n in names if all((n, s) in d for s in trained)]
    if not have:
        print(f"\n{rule}: nothing whole to read")
        continue
    ids = sorted(d[have[0], trained[0]])
    of = lambda n, k: [[float(d[n, s][i][k]) for i in ids] for s in trained]
    minus = lambda a, b, k: [[x - y for x, y in zip(p, q)] for p, q in zip(of(a, k), of(b, k))]
    two = seeds if len(trained) > 1 else lambda each: mean(each[0])
    print(f"\n{SAID.get(rule, rule)}, {len(ids)} sessions of 1,000 hands, {len(trained)} trainings\n| | " + " | ".join(have + [f"{have[0]} minus {b}" for b in have[1:]]) + " |\n|" + " --- |" * (2 * len(have)))
    for k, said in WHERE.items():
        print(f"| {said} | " + " | ".join([show(two(of(n, k))) for n in have] + [show(two(minus(have[0], b, k))) for b in have[1:]]) + " |")
