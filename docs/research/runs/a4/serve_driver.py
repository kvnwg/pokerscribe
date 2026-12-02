"""Fixed-seed decisions through `search serve`, for proving that two builds or two ways of
holding the files play the same (IDEAS.md A4). It deals heads-up hands from a seed, asks the
server for every decision of both seats, draws each action from the answer with a seeded
generator, and writes every answer: the hand, the seat, the actions before it and the
probabilities as the server printed them (serde_json prints the shortest text that reads
back to the same f64, so equal text is equal bits). The answers' times (`ms`, and each solve's
`ms`) are left out of it; `--times` keeps the decisions' times, with a summary by street.
Two runs with the same seed ask the same questions as long as they give the same answers, so
`cmp` on the two transcripts is the check.

    python3 serve_driver.py --hands N [--seed S] [--stack CHIPS] --out T.jsonl -- \\
        search serve --strategy S.bps --leaf S.leaf [--map on] [settings...]
"""

import argparse
import json
import random
import subprocess
import sys
import time

RANKS = "23456789TJQKA"
SUITS = "cdhs"
DECK = [r + s for r in RANKS for s in SUITS]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hands", type=int, required=True)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--stack", type=int, default=20_000)
    ap.add_argument("--out", required=True)
    ap.add_argument("--times")
    ap.add_argument("command", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    command = a.command[1:] if a.command[:1] == ["--"] else a.command
    server = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

    def ask(request):
        server.stdin.write(json.dumps(request) + "\n")
        server.stdin.flush()
        line = server.stdout.readline()
        if not line:
            sys.exit(f"the server stopped: {command}")
        return json.loads(line)

    deal = random.Random(a.seed)
    draw = random.Random(a.seed * 7919 + 1)
    started = time.time()
    decisions, times = 0, []
    with open(a.out, "w") as out:
        for hand in range(a.hands):
            ask({"cmd": "new_hand"})
            cards = deal.sample(DECK, 9)
            holes, board = [cards[0:2], cards[2:4]], cards[4:9]
            table = {"stack": a.stack, "small_blind": 50, "big_blind": 100, "button": hand % 2}
            actions = []
            while True:
                answer = None
                for seat in (0, 1):
                    r = ask({"cmd": "act", "seat": seat, "hole": holes[seat], "board": board,
                             "actions": actions, "table": table})
                    if "error" not in r:
                        answer = (seat, r)
                        break
                    if "turn, not seat" not in r["error"] or "None" in r["error"]:
                        break
                if answer is None:
                    break
                seat, r = answer
                times.append((r.get("street"), r.pop("ms")))
                for solve in r.get("solves", []):
                    solve.pop("ms", None)        # each solve's time: not part of the answer
                out.write(json.dumps({"hand": hand, "seat": seat, "actions": list(actions),
                                      "answer": r}) + "\n")
                decisions += 1
                u = draw.random()
                acc, pick = 0.0, r["probs"][-1][0]
                for action, p in r["probs"]:
                    acc += p
                    if u < acc:
                        pick = action
                        break
                actions.append(pick)
    server.stdin.close()
    server.wait()
    summary = {"hands": a.hands, "seed": a.seed, "decisions": decisions,
               "seconds": round(time.time() - started, 1)}
    # Decision times by street (ms): how many, median, 95th percentile, most.
    for street in sorted({s for s, _ in times}, key=str):
        ms = sorted(t for s, t in times if s == street)
        summary[f"{street}_ms"] = {"decisions": len(ms), "p50": round(ms[len(ms) // 2], 1),
                                   "p95": round(ms[min(len(ms) - 1, int(0.95 * len(ms)))], 1),
                                   "max": round(ms[-1], 1)}
    if a.times:
        with open(a.times, "w") as f:
            json.dump({"ms": times, **summary}, f)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
