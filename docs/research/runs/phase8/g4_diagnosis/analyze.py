"""Summaries of diag.py runs: python analyze.py DIR [DIR ...] (each DIR one table)."""
import glob
import json
import math
import os
import sys
from collections import Counter, defaultdict

STREET = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}
POS = ["BTN", "SB", "BB", "UTG", "HJ", "CO"]


def mse(v):
    m = sum(v) / len(v)
    return m, (sum((x - m) ** 2 for x in v) / len(v)) ** 0.5 / math.sqrt(len(v))


def cls(a):
    return {"fold": "F", "check": "X", "call": "C"}.get(a, "R")


def load(pattern):
    out = []
    for p in glob.glob(pattern):
        with open(p) as f:
            out += [json.loads(x) for x in f]
    return out


def summary(d):
    run = json.load(open(os.path.join(d, "run.json")))
    res = run["resampled"]
    n = len(res)
    m, se = mse(res)
    bm, bse = mse(run["base"])
    om, ose = mse(run["other"])
    out = {"hands": n, "replayed6": (round(100 * m, 1), round(100 * se, 1)),
           "b0_raw": (round(100 * bm, 1), round(100 * bse, 1)), "bp_raw": (round(100 * om, 1), round(100 * ose, 1)),
           "agent": run["agent"]}
    dec = load(os.path.join(d, "dec-*.jsonl"))
    first = [r for r in dec if r["salt"] == 0 and "err" not in r]
    allok = [r for r in dec if "err" not in r]
    out["decisions_first"] = len(first)
    out["errors"] = sum(1 for r in dec if "err" in r)
    off = [r for r in allok if not r["on_tree"]]
    out["off_tree_share"] = round(len(off) / len(allok), 4)
    by_st = defaultdict(lambda: [0, 0])
    for r in allok:
        by_st[STREET[r["street"]]][0] += 1
        by_st[STREET[r["street"]]][1] += (not r["on_tree"])
    out["off_tree_by_street"] = {k: f"{v[1]}/{v[0]} ({v[1] / v[0]:.1%})" for k, v in by_st.items()}
    # why off the tree
    why = Counter()
    for r in off:
        if "raise-read-as-all-in" in r["tags"]:
            why["after a raise read as all in"] += 1
        elif "stop" in r:
            why[f"stopped at {r['stop'][2]} on the {r['stop'][1]}"] += 1
        else:
            why["other (street or seat to act)"] += 1
    out["off_tree_why"] = dict(why.most_common())
    # how the others' moves were read, over all moves seen at the decisions (last decision of each play)
    last = {}
    for r in allok:
        key = (r["deck"], r["rot"], r["salt"])
        if key not in last or r["line"] >= last[key]["line"]:
            last[key] = r
    seen = Counter()
    for r in last.values():
        for t in r["tags"]:
            seen[t] += 1
    raises = seen["raise"] + seen["raise-read-as-all-in"] + seen["all-in-read-as-raise"]
    out["others_and_own_raises"] = raises
    out["raise_read_as_all_in_share"] = round(seen["raise-read-as-all-in"] / max(1, raises), 4)
    out["limp_read_as_open"] = seen["call-read-as-raise"]
    out["plays_with_a_misread_all_in"] = round(sum("raise-read-as-all-in" in r["tags"] for r in last.values()) / len(last), 4)
    out["plays_with_a_limp_read_as_open"] = round(sum("call-read-as-raise" in r["tags"] for r in last.values()) / len(last), 4)
    # facing a bet: fold rate, by whether the bet faced was read as all in
    face = [r for r in allok if r["to_call"] > 0]
    def last_raise_tag(r):
        for t in reversed(r["tags"]):
            if t.startswith("raise") or t == "all-in-read-as-raise" or t.startswith("call-read-as-raise"):
                return t
        return None
    groups = defaultdict(list)
    for r in face:
        t = last_raise_tag(r)
        g = ("off tree" if not r["on_tree"] else "misread all in" if t == "raise-read-as-all-in"
             else "limp read as open" if t == "call-read-as-raise" else "read as a menu raise")
        groups[(STREET[r["street"]] if r["street"] == 0 else "postflop", g)].append(r)
    out["facing_a_bet"] = {f"{k[0]}, {k[1]}": f"n {len(v)}, folds {sum(x['kind'] == 'fold' for x in v) / len(v):.0%}, "
                           f"calls {sum(x['kind'] == 'call' for x in v) / len(v):.0%}, raises "
                           f"{sum(x['kind'] in ('raise', 'all-in', 'bet') for x in v) / len(v):.0%}"
                           for k, v in sorted(groups.items())}
    # where B0 and the blueprint part: the first decision of the first play where they differ
    sp = load(os.path.join(d, "split-*.jsonl"))
    plays = defaultdict(lambda: defaultdict(dict))
    for r in sp:
        plays[(r["deck"], r["rot"])][r["j"]][r["who"]] = r
    contrib = defaultdict(list)
    for (deck, rot), js in plays.items():
        k = deck * 6 + rot
        if k >= n:
            continue
        cat = "never parted"
        for j in sorted(js):
            pair = js[j]
            if "b0" not in pair or "bp" not in pair:
                continue
            a, b = pair["b0"], pair["bp"]
            if (a["action"], round(a["amount"] or 0, 1)) != (b["action"], round(b["amount"] or 0, 1)):
                tags = b.get("tags", [])
                lt = None
                for t in reversed(tags):
                    if t.startswith("raise") or t.startswith("call-read") or t == "all-in-read-as-raise":
                        lt = t
                        break
                read = ("off tree" if b.get("on_tree") is False else "misread all in" if lt == "raise-read-as-all-in"
                        else "limp read as open" if lt == "call-read-as-raise" else "")
                face = "facing a bet" if a["to_call"] > 0 else "no bet"
                cat = f"{STREET[a['street']]}, {face}: B0 {cls(a['action'])}, BP {cls(b['action'])}" + (f" [{read}]" if read else "")
                break
        contrib[cat].append(res[k])
    rows = []
    for cat, v in contrib.items():
        rows.append((sum(v) / n * 100, cat, len(v), sum(v) / len(v) * 100))
    rows.sort()
    out["parted_at"] = [f"{c:+7.1f} bb/100 | {cat} | {cnt} hands, {per:+.0f} bb/100 each" for c, cat, cnt, per in rows]
    return out


for d in sys.argv[1:]:
    print(f"=== {os.path.basename(d)}")
    s = summary(d)
    for k, v in s.items():
        if k == "parted_at":
            print("parted_at (contribution to the replayed-6 figure, most negative first):")
            for line in v[:14]:
                print("   ", line)
            print("    ...", len(v), "categories; positive end:")
            for line in v[-4:]:
                print("   ", line)
        else:
            print(f"{k}: {v}")


def draws(d):
    """Does the move played follow the strategy's chances? On the replays after the first
    (salt 2 on), every decision is a fresh draw after the split: the first plays are chosen
    because the blueprint parted from B0, and the first replay draws the moves before the split
    once for all the replays."""
    dec = [r for r in load(os.path.join(d, "dec-*.jsonl"))
           if "err" not in r and r["basis"] == "agent" and r["salt"] >= 2]
    n = len(dec)
    pf = sum(r["p_fold"] for r in dec) / n
    pr = sum(r["p_raise"] for r in dec) / n
    sf = sum(r["kind"] == "fold" for r in dec) / n
    sr = sum(r["kind"] in ("raise", "bet", "all-in") for r in dec) / n
    se_f = sum(r["p_fold"] * (1 - r["p_fold"]) for r in dec) ** 0.5 / n
    se_r = sum(r["p_raise"] * (1 - r["p_raise"]) for r in dec) ** 0.5 / n
    return (f"{n} decisions: fold chance {pf:.4f}, folded {sf:.4f} (z {(sf - pf) / se_f:+.2f}); "
            f"raise chance {pr:.4f}, raised {sr:.4f} (z {(sr - pr) / se_r:+.2f})")


if os.environ.get("DRAWS"):
    for d in sys.argv[1:]:
        print(os.path.basename(d), draws(d))


def by_hand(d):
    """Contribution to the replayed-6 figure of hands by what the blueprint met in its first play."""
    run = json.load(open(os.path.join(d, "run.json")))
    res = run["resampled"]
    n = len(res)
    dec = [r for r in load(os.path.join(d, "dec-*.jsonl")) if r["salt"] == 0 and "err" not in r]
    flags = defaultdict(set)
    for r in dec:
        k = r["deck"] * 6 + r["rot"]
        if not r["on_tree"]:
            flags[k].add("off")
        if "raise-read-as-all-in" in r["tags"]:
            flags[k].add("allin")
        if "call-read-as-raise" in r["tags"]:
            flags[k].add("limp")
        flags[k].add("played")
    out = {}
    for name, test in (("blueprint played its own hand (parted from B0)", lambda f: "played" in f),
                       ("  went off its tree at some decision", lambda f: "off" in f),
                       ("  met a raise read as all in", lambda f: "allin" in f),
                       ("  met a limp read as an open", lambda f: "limp" in f),
                       ("  met neither", lambda f: "played" in f and not f & {"allin", "limp", "off"})):
        ks = [k for k in range(n) if test(flags.get(k, set()))]
        tot = sum(res[k] for k in ks) / n * 100
        out[name] = f"{len(ks)} hands, {tot:+.1f} bb/100"
    return out


if os.environ.get("BYHAND"):
    for d in sys.argv[1:]:
        print(os.path.basename(d))
        for k, v in by_hand(d).items():
            print("   ", k, ":", v)
