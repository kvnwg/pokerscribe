"""Deals the next version's exam (../NEXT.md, "Start") out to the sixteen machines that played five's, by the files that lie on each. The dealing itself is deal_five.py's.

python3 deal_next.py            writes next_machines.json: what each machine plays, and prints the table. After every `next_version.py choose`
python3 deal_next.py line N     prints what machine N plays, a part and its sessions a line (next.sh reads it)
LATE="exam-four-1=2"            that machine begins so many hours after the others, or not at all with 99
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deal_five as D       # noqa: E402

OUT = os.path.join(D.HERE, "next_machines.json")
SETUP = 0.15                # hours: building. The files and their card tables lie there since five's exam


def machines(cfg):
    """Who has what: five's exam left `five` and `big-tree` on every machine. The mend is a file more, which has to come to every machine if it is in."""
    late = {k: float(h) for k, h in (x.split("=") for x in os.environ.get("LATE", "").split())}
    if set(late) - {m for m, _, _ in D.MACHINES}:
        sys.exit(f"LATE: no machine is called {', '.join(sorted(set(late) - {m for m, _, _ in D.MACHINES}))}")
    return [(m, [*files, *["patch"] * bool(cfg["patch"])], late.get(m, 0)) for m, files, _ in D.MACHINES if late.get(m, 0) < 99]


def table(cfg):
    import kit
    parts, them = kit.parts(cfg), machines(cfg)
    hours, needs = {p: kit.hours_of(cfg, x) / x["sessions"] for p, x in parts.items()}, {p: kit.needs(cfg, x) for p, x in parts.items()}
    until = (sum(hours[p] * parts[p]["sessions"] for p in parts) + sum(SETUP + late for _, _, late in them)) / len(them)
    before, D.MACHINES = D.MACHINES, them
    try:
        while not (got := D.deal(parts, hours, needs, until, SETUP)):
            until += 0.02
    finally:
        D.MACHINES = before
    jobs, left = got
    last = lambda p: parts[p]["kind"] == "beside"       # what decides nothing comes last
    order = [cfg["file"], "big-tree", "small", "second", "bot", "patch"]
    return [{"n": i, "machine": m, "files": sorted({f for p, _, _ in jobs[m] for f in needs[p]}, key=order.index), "after": late, "hours": round(until - late - left[m], 1),
             "plays": [[p, a, b] for p, a, b in sorted(jobs[m], key=lambda j: last(j[0]))]} for i, (m, _, late) in enumerate(them, 1)]


def shown(got):
    lines = ["| n | Machine | Plays | Needs | Hours |", "| --- | --- | --- | --- | ---: |"]
    lines += [f"| {m['n']} | {m['machine']} | " + ", ".join(f"`{p}` {a}-{b}" for p, a, b in m["plays"]) + f" | {', '.join(m['files'])} | {m['hours']}" + (f", from {m['after']} later" if m["after"] else "") + " |" for m in got]
    return "\n".join([*lines, "", f"From the first machine's start to the last row: {max(m['hours'] + m['after'] for m in got):.1f} hours"])


if __name__ == "__main__":
    if sys.argv[1:2] == ["line"]:
        for part, a, b in next(m for m in json.load(open(OUT)) if m["n"] == int(sys.argv[2]))["plays"]:
            print(part, f"{a}-{b}")
        sys.exit()
    os.environ["EXAM"] = "NEXT"
    import kit
    dealt = table(kit.settings())
    with open(OUT, "w") as f:
        f.write("[\n" + ",\n".join(" " + json.dumps(m) for m in dealt) + "\n]\n")
    print(shown(dealt))
