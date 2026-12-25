"""The one reading of the folk's sealed people: does the next council version win more from people
nobody has met than today's safer council? The plan and the rule: docs/research/runs/council/next_version/PLAN.md,
step 4. Written before the first sealed table is played.

    python -m tools.council.sealed run VERSIONS.json FOLK FOLDER     # prints the commands, plays nothing
    python -m tools.council.sealed read VERSIONS.json FOLDER         # refuses until every table is there

VERSIONS.json: {"today": NAME, "chosen": NAME, "plain": NAME, "other": NAME or null}, each a name that
`folk play --agent` takes. "other" is the version without the fifth kind, if the chosen one has it."""
import json
import math
import os
import sys

SEED, TABLES, HANDS, BLOCK = 1_317_861, 1_000, 300, 100
CLEAR = 2.5
WHY = "the next council version, docs/research/runs/council/next_version/PLAN.md, step 4"
ORDER = ("today", "chosen", "plain", "other")


class NotYet(Exception):
    pass


def names(versions):
    out = [(k, versions[k]) for k in ORDER if versions.get(k)]
    missing = [k for k in ORDER[:3] if not versions.get(k)]
    if missing:
        raise NotYet(f"no name for {', '.join(missing)}")
    if len({n for _, n in out}) != len(out):
        raise NotYet("two versions have the same name")
    return out


def commands(versions, folk, folder):
    """One command a block of tables. Today's council comes first, so every other one is read against it."""
    agents = ",".join(n for _, n in names(versions))
    return [[folk, "play", "--agent", agents, "--seed", str(SEED), "--first", str(first), "--sessions", str(BLOCK),
             "--hands", str(HANDS), "--open-sealed", WHY, ">", os.path.join(folder, f"sealed-{first:04}.jsonl")]
            for first in range(0, TABLES, BLOCK)]


def rows_of(path, wanted):
    with open(path, encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    if [r["agent"] for r in rows] != [n for _, n in wanted]:
        raise NotYet(f"{path}: other versions, or in another order, than in the plan")
    for r in rows:
        if (r["seed"], r["sessions"], r["hands"]) != (SEED, BLOCK, HANDS):
            raise NotYet(f"{path}: seed {r['seed']}, {r['sessions']} tables of {r['hands']} hands")
        if r["illegal"]:
            raise NotYet(f"{path}: {r['illegal']} illegal moves")
    return rows


def pool(pairs):
    """Blocks of the same size: the mean of their means, and its error."""
    return sum(m for m, _ in pairs) / len(pairs), math.sqrt(sum(e * e for _, e in pairs)) / len(pairs)


def read(versions, folder):
    wanted = names(versions)
    files = [os.path.join(folder, f"sealed-{first:04}.jsonl") for first in range(0, TABLES, BLOCK)]
    missing = [os.path.basename(p) for p in files if not os.path.exists(p) or not os.path.getsize(p)]
    if missing:
        raise NotYet(f"{len(missing)} of {len(files)} blocks aren't there, so nothing is read: {', '.join(missing)}")
    blocks = [rows_of(p, wanted) for p in files]
    out = {}
    for i, (key, _) in enumerate(wanted):
        out[key] = {"wins": pool([(b[i]["bb_per_100"], b[i]["error"]) for b in blocks])}
        if i:
            out[key]["over_today"] = pool([(b[i]["more_than_the_first"], b[i]["error_of_that"]) for b in blocks])
            out[key]["blocks"] = [b[i]["more_than_the_first"] for b in blocks]
    m, e = out["chosen"]["over_today"]
    out["z"] = m / e if e else math.copysign(math.inf, m) if m else 0.0
    out["passes"] = out["z"] >= CLEAR
    return out


WORDS = {"today": "Today's safer council", "chosen": "**The chosen version**", "plain": "The file alone",
         "other": "The chosen form without the fifth kind"}


def page(result):
    m, e = result["chosen"]["over_today"]
    lines = [f"**{'It passes' if result['passes'] else 'It does not pass'}:** the chosen version wins {m:+.1f} ± {e:.1f} bb/100 "
             f"more than today's council, {result['z']:.1f} errors, and {CLEAR} were asked.", "",
             f"| The same seat at the same {TABLES:,} tables of sealed people, {HANDS} hands each | bb/100 | More than today's council |",
             "| --- | --- | --- |"]
    for key in ORDER:
        if key in result:
            w, over = result[key]["wins"], result[key].get("over_today")
            lines.append(f"| {WORDS[key]} | {w[0]:+.1f} ± {w[1]:.1f} | {f'{over[0]:+.1f} ± {over[1]:.1f}' if over else ''} |")
    blocks = result["chosen"]["blocks"]
    lines += ["", f"By blocks of {BLOCK} tables: {', '.join(f'{b:+.1f}' for b in blocks)}."]
    return "\n".join(lines)


def main(argv):
    if len(argv) < 3 or argv[0] not in ("run", "read"):
        print(__doc__)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        versions = json.load(f)
    try:
        if argv[0] == "run":
            for c in commands(versions, argv[2], argv[3]):
                print(" ".join(f"'{x}'" if " " in x or "&" in x else x for x in c))
        else:
            print(page(read(versions, argv[2])))
    except NotYet as why:
        print(f"not yet: {why}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
