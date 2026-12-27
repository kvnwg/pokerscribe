"""Deals the exam of `five` out to machines that don't all have every file (../FIVE.md, "Start"). kit.py's own dealing takes it that any file can come to any machine.

python3 deal_five.py            writes five_machines.json: what each machine plays, and prints the table
python3 deal_five.py line N     prints what machine N plays, a part and its sessions a line (five.sh reads it)
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "five_machines.json")
# Which files lie on each machine, as its own rows of C's and D's exams show, and how many hours after the first ones it can begin (the manager,
# 26 December 2026, 23:28 UTC: eight are free now, eight from about 01:30). exam-thinker-review-1 first looks for hidden holes in this very bot, about 5 hours.
ALL = ["five", "big-tree"]
MACHINES = [("exam-thinker-1", ALL, 0), ("exam-thinker-review-1", ALL, 5.2), ("exam-four-1", [*ALL, "second", "bot"], 0), ("better-reading-1", [*ALL, "second", "bot"], 0),
            ("exam-thinker-lines-6", [*ALL, "small", "second"], 0), ("next-tree-lines-2", [*ALL, "second"], 0), ("next-tree-lines-4", [*ALL, "small", "second"], 0),
            ("shared-tree-1", [*ALL, "second"], 0), ("search-road-1", [*ALL, "second", "bot"], 0.5), ("one-bot-lines-amateur", [*ALL, "second"], 0.5),
            ("search-road-lines-2", [*ALL, "second"], 0.5), ("search-road-lines-1", [*ALL, "small", "second"], 0.5), ("shared-tree-lines-4", [*ALL, "small", "second"], 0.5),
            ("shared-tree-lines-2", [*ALL, "small", "second"], 0.5), ("big-pots-1", [*ALL, "small", "second"], 0.5), ("week-bot-1", [*ALL, "small", "second"], 0.5)]
SMALLEST = 0.4        # hours: no shorter piece of a part, if it can be helped


def deal(parts, hours, needs, until, setup=0.3):
    """Every session of every part to a machine that has its files, so that nobody plays longer than ``until``. None if that can't be. The rarest files first, and each part to the
    machine with the most time left, so that few parts are cut."""
    left = {m: until - setup - late for m, _, late in MACHINES}
    can = {p: [m for m, files, _ in MACHINES if set(needs[p]) <= set(files)] for p in parts}
    jobs = {m: [] for m, _, _ in MACHINES}
    for p in sorted(parts, key=lambda p: (len(can[p]), -hours[p] * parts[p]["sessions"])):
        first, n = 0, parts[p]["sessions"]
        while first < n:
            # Whoever has fewer other things to do goes first: a machine with rare files is kept for them only while they last, and those are dealt already.
            who = [m for m in can[p] if not (parts[p].get("again") and any(q == parts[p]["again"] and a < n for q, a, _ in jobs[m]))]
            fits = [m for m in who if left[m] >= hours[p] * (n - first)]
            m = min(fits, key=lambda m: left[m]) if fits else max(who, key=lambda m: left[m])
            take = n - first if fits else 4 * int(left[m] / hours[p] / 4)
            if take <= 0 or not fits and take * hours[p] < SMALLEST:
                return None
            jobs[m].append((p, first, first + take - 1))
            left[m] -= take * hours[p]
            first += take
    return jobs, left


def table():
    os.environ["EXAM"] = "FIVE"
    import kit
    cfg = kit.settings()
    parts = kit.parts(cfg)
    hours, needs = {p: kit.hours_of(cfg, x) / x["sessions"] for p, x in parts.items()}, {p: kit.needs(cfg, x) for p, x in parts.items()}
    whole = sum(hours[p] * parts[p]["sessions"] for p in parts)
    until = (whole + sum(0.3 + late for _, _, late in MACHINES)) / len(MACHINES)
    while not (got := deal(parts, hours, needs, until)):
        until += 0.02
    jobs, left = got
    kinds = lambda p: (parts[p]["kind"] == "beside", )        # what decides nothing comes last
    return [{"n": i, "machine": m, "files": sorted({f for p, _, _ in jobs[m] for f in needs[p]}, key=["five", "big-tree", "small", "second", "bot"].index), "after": late,
             "hours": round(until - late - left[m], 1), "plays": [[p, a, b] for p, a, b in sorted(jobs[m], key=lambda j: kinds(j[0]))]} for i, (m, _, late) in enumerate(MACHINES, 1)]


if __name__ == "__main__":
    if sys.argv[1:2] == ["line"]:
        for part, a, b in next(m for m in json.load(open(OUT)) if m["n"] == int(sys.argv[2]))["plays"]:
            print(part, f"{a}-{b}")
        sys.exit()
    got = table()
    open(OUT, "w").write("[\n" + ",\n".join(" " + json.dumps(m) for m in got) + "\n]\n")
    print("| n | Machine | Plays | Needs | Hours |\n| --- | --- | --- | --- | ---: |")
    for m in got:
        print(f"| {m['n']} | {m['machine']} | " + ", ".join(f"`{p}` {a}-{b}" for p, a, b in m["plays"]) + f" | {', '.join(m['files'])} | {m['hours']}" + (f", from {m['after']} later" if m["after"] else "") + " |")
    print(f"\nFrom the first machine's start to the last row: {max(m['hours'] + m['after'] for m in got):.1f} hours")
