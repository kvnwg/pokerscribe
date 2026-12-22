"""Old (main's aivat.rs, aad5ab6d...) against new (the lazy-groups aivat.rs): every figure of
every report, the per-hand rows' hashes, and the timing. Reads this folder only.

    python3 docs/research/runs/speed/applied/compare.py
"""
import json
import os
import statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))


def load(path):
    r = json.load(open(os.path.join(HERE, path)))
    return r, r.pop("timing")


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{p}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{p}[{i}]")
    else:
        yield p, x


def same(a, b):
    """Every figure the same to the bit (floats compared by their shortest repr)."""
    la, lb = list(leaves(a)), list(leaves(b))
    return [p for p, _ in la] == [p for p, _ in lb] and all(
        type(x) is type(y) and repr(x) == repr(y) for (_, x), (_, y) in zip(la, lb)
    )


ok = True
print("100,000-deal reports, AIVAT on, 4 threads (timing/, rows/):")
for arm in "SM":
    ref, _ = load(f"timing/{arm}-old-on-1.json")
    others = [f"timing/{arm}-{v}-on-{k}.json" for v in ("old", "new") for k in (1, 2)]
    others += [f"rows/{arm}-old.json", f"rows/{arm}-new.json"]
    equal = [same(load(f)[0], ref) for f in others]
    ok &= all(equal)
    secs = {v: [load(f"timing/{arm}-{v}-on-{k}.json")[1]["seconds"] for k in (1, 2)] for v in ("old", "new")}
    print(
        f"  {arm}: {len(others)} reports against {arm}-old-on-1, {len(list(leaves(ref)))} figures each:"
        f" {'all equal' if all(equal) else 'DIFFERENT'}; seconds old {secs['old'][0]:.2f}, {secs['old'][1]:.2f},"
        f" new {secs['new'][0]:.2f}, {secs['new'][1]:.2f}; old over new {st.mean(secs['old']) / st.mean(secs['new']):.3f}"
    )
rows = {}
for line in open(os.path.join(HERE, "rows/rows.sha256")):
    digest, path = line.split()
    rows[os.path.basename(path)] = digest
for arm in "SM":
    eq = rows[f"{arm}-old.bin"] == rows[f"{arm}-new.bin"]
    ok &= eq
    print(f"  {arm} rows (600,000 hands of the 16M file, every AIVAT score and correction): "
          f"{'same sha256' if eq else 'DIFFERENT'} {rows[f'{arm}-old.bin'][:16]}...")
print("Six-max bots, one thread (bots/):")
for kind, what in (("tag", "tag-loose against five tag, 20,000 deals"), ("mixed", "mixed-loose against five mixed, 10,000 deals")):
    ref, _ = load(f"bots/{kind}-old-1.json")
    equal = all(same(load(f"bots/{kind}-{v}-{k}.json")[0], ref) for v in ("old", "new") for k in (1, 2))
    ok &= equal
    hs = {v: st.mean(load(f"bots/{kind}-{v}-{k}.json")[1]["hands_per_second"] for k in (1, 2)) for v in ("old", "new")}
    off = load(f"bots/{kind}-off.json")[1]["hands_per_second"]
    print(f"  {what}: {'all equal' if equal else 'DIFFERENT'}; hands a second without AIVAT {off:,.0f},"
          f" with AIVAT old {hs['old']:,.0f}, new {hs['new']:,.0f} ({hs['new'] / hs['old']:.2f} times);"
          f" AIVAT a hand old {1e6 / hs['old'] - 1e6 / off:.0f} us, new {1e6 / hs['new'] - 1e6 / off:.0f} us")
print("IDENTICAL" if ok else "DIFFERENCE FOUND")
