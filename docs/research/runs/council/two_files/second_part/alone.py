"""What practised files lose alone among five strong strangers, bb/100 more than `mwi`: the mean of the three tables of the first part, for line d of the rule.
alone.py OUT NAME [NAME ...]    prints each file's name, the figure and its error, as the switch's reader wants them (alone.txt)."""
import json, math, sys

for name in sys.argv[2:]:
    some = []
    for t in ("b", "third", "lean"):
        r = {x["arm"]: x["rows"] for x in map(json.loads, open(f"{sys.argv[1]}/five-{t}-{name}.jsonl"))}
        d = [y - x for x, y in zip(r["mwi"], r[name])]; m = sum(d) / len(d)
        some.append((m, math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d))))
    print(name, f"{sum(m for m, _ in some) / 3:.3f}", f"{math.sqrt(sum(e * e for _, e in some)) / 3:.3f}")
