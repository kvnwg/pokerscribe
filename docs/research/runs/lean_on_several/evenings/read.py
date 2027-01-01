"""Reads the evenings of README.md here by its rule: python3 -B read.py [noise] rows/*.tar.xz (or folders with the .jsonl files)

What the arms win more than `lean-half`, tonight's form, evening by evening: they were played straight against it, in one chair; those of the second set against it or `half-free`. Strong tables
and weak ones come in packs of their own and are read one set at a time. Figures are shown only when every arm has every evening at every table of the set; until then, and with `noise`, only how many there are and the errors."""
import importlib.util
import json
import os
import sys

SPEC = importlib.util.spec_from_file_location("panel_read", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../strong_map/panel/read.py"))
panel = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(panel)
BASE, SECOND = "lean-half", "half-free"      # what the first set is held against, and the second
SHARE = {BASE: 0.5, "half-inside": 0.5, "half-all": 0.5, "more-inside": 0.65, "most-inside": 0.75, "most-all": 0.75, "nearly-inside": 0.9, "half-ends": 0.5, "most-ends": 0.75,
         "half-free": 0.5, "more-free": 0.65, "most-free": 0.75, "nearly-free": 0.85, "half-free-ends": 0.5, "more-free-ends": 0.65, "most-free-ends": 0.75}
FLOP = ("half-all", "most-all")
ENDS = ("half-ends", "most-ends", "half-free-ends", "more-free-ends", "most-free-ends")
EQUALS = ("equals", "equals-inside")      # ../EQUALS.md: the books choose among the moves that the thinking mixes, by play-outs or inside the solve
TRUST = ("trust-flop",)      # ../MORE_TRUST.md: read by themselves, also at a fifth table that doesn't count in the sum but at which they mustn't be behind
THINKER = "thinker"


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
    return D[0] + 2 * D[1] > 0, "no more trust: not shown behind, and ENDS.md mustn't say that it costs on the turn"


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


def harmless(rows):
    """What is said about each arm at the weak kinds, with the council in front: the exam's own line, what it may lose there at most."""
    for arm, tables in rows.items():
        each = {k: panel.mean([x[0] for x in t.values()]) for k, t in tables.items()}
        D = panel.together(list(each.values()))
        behind = [k for k, (m, e) in each.items() if m < -2 * e]
        ok = D[0] - 2 * D[1] > -2.0 and not behind
        yield f"{arm} at the weak kinds: {'HARMLESS' if ok else 'NOT SHOWN HARMLESS: no exam with it'} ({D[0]:+.2f} ± {D[1]:.2f}; less 2 errors over -2.0 is asked{', and it is 2 errors behind at ' + ', '.join(behind) if behind else ''})"


def adds_up(rows, evenings, less=SECOND):
    """The second set: what is said about each arm that holds several pieces, over the form without them. EQUALS and TRUST have rules of their own (../EQUALS.md, ../MORE_TRUST.md): each has to bring something."""
    first = evenings <= 80
    for arm, tables in rows.items():
        each = {k: panel.mean([x[0] for x in t.values()]) for k, t in tables.items()}
        D, behind = panel.together([x for k, x in each.items() if k != THINKER]), [k for k, (m, e) in each.items() if m < -2 * e]
        least, yes, no = (0.5, "GOES INTO THE NEXT BOT", "DEAD") if arm in EQUALS + TRUST else (0, "GOES INTO THE NEXT EXAM", "THE PIECES DON'T ADD UP")
        if behind:
            word = ("80 evenings more there: " if first else f"{no}: ") + "2 errors behind at " + ", ".join(behind)
        elif D[0] >= (2.5 if first else 2.7) * D[1]:
            word = yes
        else:
            word = no if D[0] + 2 * D[1] < least or not first else "NOT CLEAR: 80 evenings more at all four"
        yield f"{arm} less {less}: {D[0]:+.2f} ± {D[1]:.2f} (" + ", ".join(f"{k} {m:+.2f} ± {e:.2f}" for k, (m, e) in each.items()) + f"): {word}"
        if THINKER in each:
            yield f"at the strangers who think, who don't count in the sum: {each[THINKER][0]:+.2f} ± {each[THINKER][1]:.2f}" + (": less than what it was held against, which the owner hears whatever the error" if each[THINKER][0] < 0 else "")
    if set(EQUALS) <= set(rows):
        each, D = apart(rows["equals"], rows["equals-inside"])
        yield (f"equals less equals-inside, on the same evenings: {D[0]:+.2f} ± {D[1]:.2f} (" + ", ".join(f"{k} {m:+.2f} ± {e:.2f}" for k, (m, e) in each.items()) + "): if both may go on, "
               + ("the play-outs are worth their time" if D[0] > 2 * D[1] else "the one inside the solve goes on, which costs no more time"))


def main(places):
    noise = places[0] == "noise"
    packs = places[noise:]
    how, name, evenings, rows, took, _, who, made, _ = panel.gather(packs)
    assert name == "inside", ("not the rows of these evenings", name)
    less = {json.loads(panel.pack(p)["set.jsonl"]).get("less") for p in packs}
    assert less in ({BASE}, {SECOND}), "these arms weren't held against tonight's form, or not all against the same one"
    less = less.pop()
    news = not set(rows) & set(SHARE)      # an arm of the second set, or `equals`: its own rule, whichever of the two it was held against
    assert news or less == BASE and set(rows) <= set(SHARE) - {BASE}, sorted(rows)
    weak = {bool(set(t) & set(panel.WEAK)) for t in rows.values()}
    assert len(weak) == 1 and not any(set(t) & set(panel.WEAK) and set(t) & set(panel.TABLES) for t in rows.values()), "strong tables and weak ones are read one set at a time"
    trust = bool(set(rows) & set(TRUST))
    assert not trust or set(rows) <= set(TRUST), "the forms of MORE_TRUST.md are read by themselves"
    fifth = trust or any(a.startswith("everything") for a in rows)      # README.md, "The second set", 12:59 UTC: five strangers who think, beside the four tables
    at = panel.WEAK if weak == {True} else tuple(panel.TABLES) + ((THINKER,) if fifth else ())
    equals = bool(set(rows) & set(EQUALS))
    assert not equals or set(rows) <= set(EQUALS), "equals is read by itself or with its other form: they have more evenings at one table"
    a_table = evenings // 2 if equals and weak == {False} else evenings      # ../EQUALS.md: twice as many at `think` as at the others
    due = {k: set(range(panel.FIRST, panel.FIRST + (evenings if k == "think" else a_table))) for k in at}
    missing = {a: {k: len(due[k] - set(rows[a].get(k, {}))) for k in at} for a in rows}
    print(f"{len(packs)} packs, {made} with advisers that their own machine made; {a_table} evenings a table are asked for{'' if a_table == evenings else f', {evenings} at think'}; the arms, each less {less}: " + ", ".join(f"{a} ({how[a]})" for a in rows))
    whole = not any(n for t in missing.values() for n in t.values())
    if not whole:
        print("NOT YET: " + "; ".join(f"{a} lacks " + ", ".join(f"{n} at {k}" for k, n in t.items() if n) for a, t in missing.items() if any(t.values())))
    shown = whole and not noise
    for arm, tables in rows.items():
        each = {k: panel.mean([x[0] for x in tables[k].values()]) for k in at if len(tables.get(k, {})) > 1}
        if each:
            hours = sum(x for arms, t in took.items() if arm in arms for k in t.values() for x in k.values()) / 3600
            print(f"{arm}: " + ", ".join(f"{k} " + (f"{m:+.2f} " if shown else "") + f"± {e:.2f}" for k, (m, e) in {**each, "all": panel.together([x for k, x in each.items() if k != THINKER] or list(each.values()))}.items()) + f"; {hours:.1f} machine hours with those beside it")
    if shown and weak == {True}:
        print("\n".join(harmless(rows)))
    elif shown and news:
        print("\n".join(adds_up(rows, a_table, less)))
    elif shown:
        print("\n".join(goes_on({BASE: {k: {e: (0.0,) for e in due[k]} for k in at}, **rows})[1]))


if __name__ == "__main__":
    main(sys.argv[1:])
