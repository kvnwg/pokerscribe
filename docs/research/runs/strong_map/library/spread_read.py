"""How far the eleven files are from each other: spread_read.py FOLDER [STREET]. 0 the same, 1 never the same move; each pair both ways round, the mean of the two."""
import json, sys
NAMES = ["five", "near", "elder", "other", "coarse", "pot", "drip", "hammer", "quick", "careful", "caller"]
SIX = NAMES[5:]
street = int(sys.argv[2]) if len(sys.argv) > 2 else 3
apart, seen = {}, {}
for plain in NAMES:
    there = [n for n in NAMES if n != plain]
    sums = [[0.0, 0] for _ in there]
    for line in open(f"{sys.argv[1]}/{'lib-' if plain in SIX else ''}{plain}.jsonl"):
        for s, arm in zip(sums, json.loads(line).get("detail", [])):
            for f in arm:
                if f[1] == street: s[0] += f[6]; s[1] += 1
    for n, (a, k) in zip(there, sums): apart[plain, n], seen[plain, n] = a / k, k
of = lambda a, b: (apart[a, b] + apart[b, a]) / 2
print("| | " + " | ".join(NAMES) + " | mean of the ten |\n| --- |" + " ---: |" * (len(NAMES) + 1))
mean = {a: sum(of(a, b) for b in NAMES if b != a) / 10 for a in NAMES}
for a in NAMES: print(f"| {a} | " + " | ".join("" if a == b else f"{of(a, b):.2f}" for b in NAMES) + f" | {mean[a]:.3f} |")
print("fewest decisions in a pair", min(seen.values()), "| the two of the six:", sorted(SIX, key=lambda n: -mean[n])[:2], {n: round(mean[n], 3) for n in SIX})
