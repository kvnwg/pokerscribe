"""Reads the evenings of README.md here by its rule: python3 -B read.py [noise] rows/*.tar.xz (or folders with the .jsonl files)

What our best bot wins more with each arm, and what the arms win more than `lean-half`, evening by evening. Figures are shown only when every arm that was played has every evening at every
table; until then, and with `noise`, only how many there are and the errors."""
import importlib.util
import os
import sys

SPEC = importlib.util.spec_from_file_location("panel_read", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../strong_map/panel/read.py"))
panel = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(panel)
BASE = "lean-half"
SHARE = {BASE: 0.5, "half-inside": 0.5, "half-all": 0.5, "more-inside": 0.65, "most-inside": 0.75, "most-all": 0.75, "nearly-inside": 0.9, "half-ends": 0.5, "most-ends": 0.75,
         "half-free": 0.5, "more-free": 0.65, "most-free": 0.75, "nearly-free": 0.85, "half-free-ends": 0.5, "more-free-ends": 0.65, "most-free-ends": 0.75}
FLOP = ("half-all", "most-all")
ENDS = ("half-ends", "most-ends", "half-free-ends", "more-free-ends", "most-free-ends")


def apart(one, other):
    """What `one` wins more than `other`: at each table, and at all of them alike."""
    each = {k: panel.mean([one[k][e][0] - other[k][e][0] for e in one[k]]) for k in one}
    return each, panel.together(list(each.values()))


def takes(arm, each, D):
    """May this arm take the place of `lean-half`? And the words for it."""
    if behind := [k for k, (m, e) in each.items() if m < -2 * e]:
        return False, "behind at " + ", ".join(behind)
    if SHARE[arm] > SHARE[BASE]:
        return D[0] > 0 and D[0] >= 2 * D[1], "more trust: 2 errors over nothing are asked"
    return D[0] - 2 * D[1] > -0.5, "no more trust: not half a blind behind, its error included, is asked"


def goes_on(rows):
    """The arm that goes on, and what is said about each. `rows`: arm -> table -> {evening: figures}."""
    found, said = {}, []
    for arm in rows:
        if arm != BASE:
            each, D = apart(rows[arm], rows[BASE])
            ok, why = takes(arm, each, D)
            said.append(f"{arm} less {BASE}: {D[0]:+.2f} ± {D[1]:.2f} (" + ", ".join(f"{k} {m:+.2f} ± {e:.2f}" for k, (m, e) in each.items()) + f"): {'MAY' if ok else 'NO'} ({why})")
            if ok:
                found[arm] = D[0]
    if not found:
        return BASE, said + [f"nobody takes its place: {BASE} stays"]
    first = max(found, key=found.get)
    near = [a for a in found if a == first or (lambda d: d[0] <= d[1])(apart(rows[first], rows[a])[1])]
    goes = min(near, key=lambda a: (SHARE[a], a in ENDS, a not in FLOP))
    return goes, said + [f"{goes} GOES ON" + ("" if goes == first else f" ({first} has the most, and isn't an error ahead of it)")]


def main(places):
    noise = places[0] == "noise"
    how, name, evenings, rows, took, _, who, made, _ = panel.gather(places[noise:])
    assert name == "inside", ("not the rows of these evenings", name)
    assert set(rows) <= set(SHARE) and BASE in rows, sorted(rows)
    due = set(range(panel.FIRST, panel.FIRST + evenings))
    missing = {a: {k: len(due - set(rows[a].get(k, {}))) for k in panel.TABLES} for a in rows}
    print(f"{len(places) - noise} packs, {made} with advisers that their own machine made; {evenings} evenings a table are asked for; the arms: " + ", ".join(f"{a} ({how[a]})" for a in rows))
    whole = not any(n for t in missing.values() for n in t.values())
    if not whole:
        print("NOT YET: " + "; ".join(f"{a} lacks " + ", ".join(f"{n} at {k}" for k, n in t.items() if n) for a, t in missing.items() if any(t.values())))
    shown = whole and not noise
    for arm, tables in rows.items():
        each = {k: panel.mean([x[0] for x in tables[k].values()]) for k in panel.TABLES if len(tables.get(k, {})) > 1}
        if each:
            print(f"{arm} over the bot: " + ", ".join(f"{k} " + (f"{m:+.2f} " if shown else "") + f"± {e:.2f}" for k, (m, e) in {**each, "all": panel.together(list(each.values()))}.items()))
    if shown:
        print("\n".join(goes_on(rows)[1]))


if __name__ == "__main__":
    main(sys.argv[1:])
