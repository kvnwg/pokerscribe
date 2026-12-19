"""FC-B, descriptive: X - S on FC-B's deals, as (X - B0) - (S - B0) hand by hand (the two arms
play the same seeds and hands), the session the unit, by table and pooled. Not a registered
reading: FC-B is reported as its two arms; read_fc.py's b_reading names their difference in its
docstring but doesn't print it."""
import json, os, sys

out, repo = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(repo, "tools"))
import compare  # noqa: E402

TABLES = ["stations", "fish247", "nits", "tags", "lags", "maniacs", "mixed"]
rep, all_v, all_u = {}, [], []
for tb in TABLES:
    v, u, differ = [], [], 0
    for s in (0, 1):
        x = json.load(open(f"{out}/b-x-{tb}-s{s}.json"))["tables"][tb]
        y = json.load(open(f"{out}/b-s-{tb}-s{s}.json"))["tables"][tb]
        assert x["hand_index"] == y["hand_index"], (tb, s)
        for a, b in zip(x["resampled"], y["resampled"]):
            # resampled is other - base (B0 - agent); the agent minus B0 is its negative
            d = (-a) - (-b)
            v.append(d)
            u.append((tb, s))
            differ += d != 0
    m, se = compare.summary(v, u)
    rep[tb] = {"x_minus_s": m, "se_session": se, "hands": len(v), "hands_differ": differ}
    all_v += v
    all_u += u
m, se = compare.summary(all_v, all_u)
rep["pooled"] = {"x_minus_s": m, "se_session": se, "sessions": len(set(all_u))}
print(json.dumps(rep, indent=1))
