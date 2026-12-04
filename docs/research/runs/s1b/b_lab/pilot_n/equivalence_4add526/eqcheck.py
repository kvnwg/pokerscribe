"""The equivalence check (S1b, 4 Dec 02:40 UTC): the new build with N alone against pilot_n (92c2147).

    python3 eqcheck.py OLD_DIR NEW_DIR

tags: the table's line and the Rust strategy's line from compare.py, character for character.
arena.json and lbr6.json: every value to every digit, except the keys that hold clock time or
memory (listed in the output, never compared).
"""
import json
import re
import sys

SKIP = re.compile(r"(second|timing|resident|wall|cpu|_ms$|_ms_|^ms|per_s|elapsed)", re.I)


def flat(v, path=""):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from flat(x, f"{path}.{k}" if path else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from flat(x, f"{path}[{i}]")
    else:
        yield path, v


def lines(path):
    out = open(path).read().splitlines()
    for i, s in enumerate(out):
        if s.startswith("tags "):
            return out[i:i + 2]
    return []


old, new = sys.argv[1], sys.argv[2]
ok = True
a, b = lines(f"{old}/table-tags.out"), lines(f"{new}/table-tags.out")
same = a == b and len(a) == 2
ok &= same
print("tags line:", "same" if same else "DIFFERS")
for s in a + b if not same else a:
    print("  ", s)
for name in ("arena.json", "lbr6.json"):
    x = dict(flat(json.load(open(f"{old}/{name}"))))
    y = dict(flat(json.load(open(f"{new}/{name}"))))
    skipped = sorted(k for k in set(x) | set(y) if any(SKIP.search(p) for p in re.split(r"[.\[\]]", k) if p))
    keys = sorted((set(x) | set(y)) - set(skipped))
    diff = [(k, x.get(k), y.get(k)) for k in keys if x.get(k) != y.get(k)]
    ok &= not diff
    print(f"{name}: {len(keys)} values compared, {len(diff)} differ; not compared (clock or memory): {skipped}")
    for d in diff[:40]:
        print("   ", d)
print("EQUIVALENT" if ok else "NOT EQUIVALENT")
sys.exit(0 if ok else 1)
