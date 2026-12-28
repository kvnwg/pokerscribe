"""Deals the exam of `four-flopturn` (../FOUR.md, "Start") out to twelve machines, by the files that each gets. The dealing itself is deal_five.py's.

python3 deal_four.py            writes four_machines.json: what each machine plays, and prints the table
python3 deal_four.py line N     prints what machine N plays, a part and its sessions a line (four.sh reads it)
python3 deal_four.py files N    prints the files that machine N needs, and where they go
python3 deal_four.py close GO   the one switch: the candidate's word is GO (the rule after strange bets rests) or G (it doesn't), and the exam is closed. Commit it as "FOUR'S EXAM: CLOSED, ..."
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deal_five as D       # noqa: E402

OUT = os.path.join(D.HERE, "four_machines.json")
SETTINGS = os.path.join(D.HERE, "settings-FOUR.json")
SETUP = 0.3                 # hours: building and the last checks. The card tables are made before the start
NEW, OURS = "four-flopturn", "five"
# As few files on a machine as go: the outside bot's file lies on two machines already, and a fresh one gets the new file and at most one more.
MACHINES = [("has-the-outside-bot-1", [NEW, OURS, "bot"], 0), ("has-the-outside-bot-2", [NEW, OURS, "bot"], 0), ("fresh-3", [NEW, "small"], 0), ("fresh-4", [NEW, "small"], 0),
            ("fresh-5", [NEW, "second"], 0), ("fresh-6", [NEW, "second"], 0), ("fresh-7", [NEW, OURS], 0), ("fresh-8", [NEW, OURS], 0),
            ("fresh-9", [NEW], 0), ("fresh-10", [NEW], 0), ("fresh-11", [NEW], 0), ("fresh-12", [NEW], 0)]


def table(cfg):
    import kit
    parts = kit.parts(cfg)
    hours, needs = {p: kit.hours_of(cfg, x) / x["sessions"] for p, x in parts.items()}, {p: kit.needs(cfg, x) for p, x in parts.items()}
    until = sum(hours[p] * parts[p]["sessions"] for p in parts) / len(MACHINES) + SETUP
    before, D.MACHINES = D.MACHINES, MACHINES
    try:
        while not (got := D.deal(parts, hours, needs, until, SETUP)):
            until += 0.02
    finally:
        D.MACHINES = before
    jobs, left = got
    last = lambda p: parts[p]["kind"] == "beside"       # what decides nothing comes last
    return [{"n": i, "machine": m, "files": sorted({f for p, _, _ in jobs[m] for f in needs[p]}, key=[NEW, OURS, "small", "second", "bot"].index), "hours": round(until - left[m], 1),
             "plays": [[p, a, b] for p, a, b in sorted(jobs[m], key=lambda j: last(j[0]))]} for i, (m, _, _) in enumerate(MACHINES, 1)]


def shown(got):
    lines = ["| n | Machine | Plays | Needs | Hours |", "| --- | --- | --- | --- | ---: |"]
    lines += [f"| {m['n']} | {m['machine']} | " + ", ".join(f"`{p}` {a}-{b}" for p, a, b in m["plays"]) + f" | {', '.join(m['files'])} | {m['hours']} |" for m in got]
    return "\n".join([*lines, "", f"From the start to the last row: {max(m['hours'] for m in got):.1f} hours"])


def closed(text, word):
    """The settings' text with this word as the candidate and nothing open any more. Two lines change, and only before the first hand."""
    if word not in ("G", "GO"):
        sys.exit("the switch has two places: G or GO")
    text, n = re.subn(r'^ "candidate": "[A-Z]+",$', f' "candidate": "{word}",', text, flags=re.M)
    text, m = re.subn(r'^ "open": \[.*\],$', ' "open": [],', text, flags=re.M)
    if (n, m) != (1, 1) or json.loads(text)["candidate"] != word:
        sys.exit("the settings aren't as they were: nothing changed")
    return text


def one(n):
    return next((m for m in json.load(open(OUT)) if str(m["n"]) == n), None) or sys.exit(f"no machine has the number {n}")


if __name__ == "__main__":
    what = sys.argv[1:]
    if what[:1] == ["line"]:
        for part, a, b in one(what[1])["plays"]:
            print(part, f"{a}-{b}")
    elif what[:1] == ["files"]:
        files = json.load(open(SETTINGS))["files"]
        for f in one(what[1])["files"]:
            print(f, files[f]["at"])
    elif what[:1] == ["close"]:
        text = closed(open(SETTINGS, encoding="utf-8").read(), " ".join(what[1:]))
        open(SETTINGS, "w", encoding="utf-8").write(text)
        print(f"closed: the candidate is {what[1]}. Commit {os.path.basename(SETTINGS)} with the headline \"FOUR'S EXAM: CLOSED, the word is {what[1]}\" and push")
    elif what:
        sys.exit(__doc__)
    else:
        os.environ["EXAM"] = "FOUR"
        import kit
        dealt = table(kit.settings())
        with open(OUT, "w") as f:
            f.write("[\n" + ",\n".join(" " + json.dumps(m) for m in dealt) + "\n]\n")
        print(shown(dealt))
