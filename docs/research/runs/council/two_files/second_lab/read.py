"""The second lab of two files (../SECOND_LAB.md), first part: a practised file minus this machine's `mwi`, on the same cards, bb/100.
read.py OUT [OUT ...]    each OUT is one machine's folder of lines. Errors are the luck of the cards only: one training a file."""
import csv, json, math, os, sys


def mean(v):
    m = sum(v) / len(v); return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))


def say(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"


def attacker(path):
    """What it wins a deal of six hands, by its own guess of the all-in luck, in bb/100."""
    return {r["deal"]: float(r["a6"]) / float(r["hands"]) for r in csv.DictReader(open(path))}


for out, name in [(out, f[6:-6]) for out in sys.argv[1:] for f in sorted(os.listdir(out)) if f.startswith("train-") and f.endswith(".jsonl")]:
    last = json.loads(open(f"{out}/train-{name}.jsonl").read().splitlines()[-1])
    print(f"\n{name}: {last['rounds'] / 1e6:.2f} million rounds in {last['seconds']:.0f} s, {last['gb']} GB\n\n| Table | `mwi` itself | {name} minus `mwi` | Illegal moves |\n| --- | --- | --- | --- |")
    for t in ("learned", "folk", "formula", "amateur", "gut", "five-b", "five-third", "five-lean"):
        f = f"{out}/{t}-{name}.jsonl"
        if not os.path.exists(f): continue
        r = {x["arm"]: x for x in map(json.loads, open(f))}; a, b = r["mwi"]["rows"], r[name]["rows"]
        print(f"| {t} | {say(mean(a))} | {say(mean([y - x for x, y in zip(a, b)]))} | {r['mwi']['illegal'] + r[name]['illegal']} |")
    print(f"\n| Attacker | Wins from five of `mwi` | Wins more from five of {name} |\n| --- | --- | --- |")
    for s in ("fcpa6", "off6", "trap6"):
        if not all(os.path.exists(f"{out}/{s}-{x}.csv") for x in ("mwi", name)): continue
        a, b = attacker(f"{out}/{s}-mwi.csv"), attacker(f"{out}/{s}-{name}.csv"); assert a.keys() == b.keys()
        print(f"| {s} | {say(mean(list(a.values())))} | {say(mean([b[k] - a[k] for k in a]))} |")
