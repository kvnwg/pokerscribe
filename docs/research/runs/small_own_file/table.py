"""The play table with one of our files and the council on top: how much memory it takes and how long the bots think. $0. See README.md::

    python3 docs/research/runs/small_own_file/table.py "FILE.bps?tables=FOLDER" [HANDS] [LINEUP]

The chairs, the names and the adviser are the window's own (app/play/bots.py). In place of the window a simple player calls, checks, raises or folds by chance and
asks for the advice at each decision, as the window does. It needs the engine's module (tools/play/setup_engine.sh) and no window. Linux, for the memory. The last
line is a sha256 of all moves: the ordinary and the small file must give the same one. Seed 1,318,232."""
import hashlib
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4)))

from app.play import bots  # noqa: E402

SEED = 1318232


def memory() -> dict:
    """Megabytes in memory: the program's own, and pages of files, which the computer can put aside."""
    with open("/proc/self/status", encoding="utf-8") as f:
        kb = {k: int(v.split()[0]) for k, _, v in (x.partition(":") for x in f) if k in ("RssAnon", "RssFile", "VmHWM")}
    return {"own": kb["RssAnon"] // 1000, "files": kb["RssFile"] // 1000, "most": kb["VmHWM"] // 1000}


def spread(ms: list) -> dict:
    ms = sorted(ms)
    at = lambda q: round(ms[min(len(ms) - 1, int(q * len(ms)))], 1)
    return {"number": len(ms), "half": at(0.5), "95%": at(0.95), "99%": at(0.99), "longest": round(ms[-1], 1)}


def main(bot: str, hands: int = 60, lineup: str = "council") -> None:
    import pokerscribe_engine

    strategy, problem = bots.find(bot)
    if problem:
        raise SystemExit(problem)
    dice, now = random.Random(SEED), time.perf_counter
    names = [None, *(c.name for c in bots.table(lineup, strategy, dice))]
    start = now()
    table = pokerscribe_engine.PlayTable(names, SEED, adviser=bots.adviser(lineup, strategy))
    opened, after_opening = now() - start, memory()
    moves, advice, said = [], [], hashlib.sha256()
    for _ in range(hands):
        table.deal()
        while (chair := table.to_act) is not None:
            start = now()
            if chair != 0:
                table.bot_moves()
                moves.append(1000 * (now() - start))
                continue
            said.update(repr(table.advice()).encode())
            advice.append(1000 * (now() - start))
            legal, x = table.seen()["legal"], dice.random()
            if legal["raise"] and x < 0.2:
                table.person_moves("raise", dice.randint(*legal["raise"]) if x < 0.1 else legal["raise"][0])
            elif legal["fold"] and x > 0.8:
                table.person_moves("fold", None)
            else:
                table.person_moves("check" if legal["check"] else "call", None)
        said.update(json.dumps([table.seen(), table.all_cards()], sort_keys=True).encode())
    print(json.dumps({"file": strategy.label, "lineup": lineup, "hands": hands, "seconds to open": round(opened, 1), "a bot's move, ms": spread(moves),
                      "the advice, ms": spread(advice), "memory after opening, MB": after_opening, "memory at the end, MB": memory(), "all moves": said.hexdigest()[:16]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], *(int(x) for x in sys.argv[2:3]), *sys.argv[3:4])
