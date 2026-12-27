"""The exam after `five`'s (../NEXT.md): today's best bot with every small part that has passed its own test, against today's best. Standard library only.

    python3 next_version.py choose base=five guess=yes leaning=river mend=no plain=no    # on the day: writes the choice into settings-NEXT.json, with all that follows from it
    EXAM=NEXT python3 next_version.py names                                     # the two bots word for word
    EXAM=NEXT python3 next_version.py read                                      # the page with the verdict, once, when every row is there. It says nothing before
    EXAM=NEXT PRACTICE=1 python3 next_version.py errors                         # of a practice alone: how far one hand is off, for the sizes. Never a figure

It plays nothing: kit.py plays, with the same EXAM=NEXT. New is one thing: what the new version wins more than today's best isn't the difference of two counts. Both bots sit in one chair,
both are asked at every decision, and only the moves in which they differ are priced (`more:NEW than OLD`, exam::forks::Plays::Versus). The rule, every limit and every size's reason stay.

base     whose place it wants to take: `five` with D's thinking if that one has passed its exam, `big-tree` with D's thinking if it hasn't
guess    the council's guess of the others' hands, on the last card alone (runs/council_guess)
leaning  the search that pays for leaving the book (runs/anchored, B at heat 4): no, river, or every (flop, turn and river)
mend     `five`'s own mend for very big raises before the flop (runs/preflop_search, part 8): no, or both:SHA256. Both bots have it or neither (the manager, 27 December 2026): its own test has judged
         it, and the exam judges the other parts. Its file has to lie on every machine then
plain    where the council is open it starts from the plain file's answer to such raises, not from the mend's (preflop_search, part 9): no, or in how many hands of a session against each player at
         most (patch-hands=N; without a limit it isn't safe). Only the new version has it. Needs the mend, and an engine that knows the words
"""
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K             # noqa: E402
import new_file as F        # noqa: E402

SETTINGS = os.path.join(K.HERE, "settings-NEXT.json")
STREETS = ("before the flop", "flop", "turn", "river")
WAS = {"five": "FIVE", "big-tree": "D"}         # the exam whose rows say what D's thinking adds to that file
GUESS, HEAT = "posterior@river", "&anchor=4&floor=0.0001"
# Hands a table and test (amateur twice as many), by what is in the new version (../NEXT.md, "The sizes"). The guess speaks on last cards where the council is open, so almost only at the weak
# tables; the leaning search moves everywhere.
HANDS = {"no": {"strong": 50_000, "weak": 200_000, "alone": 50_000}, "river": {"strong": 200_000, "weak": 200_000, "alone": 50_000}, "every": {"strong": 200_000, "weak": 200_000, "alone": 50_000}}
# What distance("D") says of D's counted rows (`big-tree`, 26 December 2026; ../RESULTS_D.md prints the same). The rows themselves are too many for the main branch.
OF_D = {"strong": [4.0605, 0.1457], "strangers": [3.463, 0.1677], "formula": [0.0925, 0.5479], "amateur": [2.4569, 0.5494], "learned": [1.4338, 0.6261]}
# The same of `five`'s counted rows (27 December 2026; ../RESULTS_FIVE.md, "What the thinking adds to `five`").
OF_FIVE = {"strong": [3.9096, 0.1014], "strangers": [3.4437, 0.117], "formula": [0.5596, 0.3499], "amateur": [1.7085, 0.3475], "learned": [1.9225, 0.3452]}
# What `five`'s mend did in its own test (27 December 2026, 04:41 UTC; at the weak tables under the council). If both bots have it, it stands between today's best and the fixed file, and only there.
OF_MEND = {"formula": [-0.22, 0.21], "amateur": [-0.87, 0.32], "learned": [-1.03, 0.28]}
WITHOUT = "today's file with the council and without search"


# --- the choice, on the day ----------------------------------------------------------------------

def words_of(old, leaning):
    """The new version's search: today's, and near the book on the last card (`known=` stays the flop's and the turn's then), or on every street, where nothing else holds it back. Word for
    word the names that sat their own test (runs/anchored/programs/every.sh)."""
    if leaning not in ("no", "river", "every"):
        sys.exit("leaning: no, river or every")
    return {"no": old, "river": old + HEAT, "every": old.replace("&known=0.01", "") + HEAT}[leaning]


def distance(exam):
    """How far today's best stands over its own file with the council and without search, from the rows of the exam that it passed (or, for D on `big-tree`, sat): {table: [bb/100, error]}. Only
    the limits against the bot without search and against the fixed file use it. The lead over today's best never does: that comes from fresh cards alone."""
    now = os.environ.get("EXAM")
    os.environ["EXAM"] = exam
    try:
        cfg = {**K.settings(os.path.join(K.HERE, f"settings-{exam}.json")), "against": "council"}
        figs, wrong, _ = K.measured({**cfg, "known": {**cfg["known"], "wide-t": [0.0, 0.0]}}, K.load(), K.parts(cfg), cfg)
        if wrong:
            sys.exit(f"{exam}'s rows aren't whole here, so nobody knows how far today's best stands over the bot without search: {wrong[0]}")
        out = K.pooled(cfg, figs)
        return {x: [round(out[x].mean, 4), round(out[x].se, 4)] for x in ("strong", "strangers", *cfg["weak"])}
    finally:
        os.environ.pop("EXAM") if now is None else os.environ.update(EXAM=now)


def over_the_fixed_file(base):
    """How far the base's file with the council stands over the fixed file R+: for `big-tree` as in D's settings, for `five` from its rented exam, as five's own page reads it."""
    with open(os.path.join(K.HERE, f"settings-{WAS[base]}.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    if base == "big-tree":
        return {k: v for k, v in cfg["known"].items() if k not in ("about", "read")}
    if not cfg["rented"]:
        sys.exit('"rented" isn\'t in settings-FIVE.json yet: from there comes how far `five` stands over the fixed file')
    return {k: [round(x, 4) for x in v] for k, v in F.over_fixed(cfg, *F.rented(cfg)).items()}


def chosen(cfg, base, guess, leaning, mend, known=None, apart=None, plain="no"):
    """The settings with this choice in them. ``known``, ``apart``: made up, in a test."""
    if base not in WAS or guess not in ("yes", "no"):
        sys.exit("base: five or big-tree. guess: yes or no")
    if mend != "no" and base == "big-tree":
        sys.exit("the mend is five's own: `big-tree` has had one since 26 December")
    if not cfg["open"]:
        sys.exit("the choice is made already: git checkout settings-NEXT.json first")
    who, _, sha = mend.partition(":")
    if mend != "no" and (who != "both" or len(sha) != 64 or set(sha) - set("0123456789abcdef")):
        sys.exit("mend=no, or both:SHA256, the sha256 of its file")
    if not re.fullmatch(r"no|[1-9]\d*", plain) or (plain != "no" and mend == "no"):
        sys.exit("plain=no, or a number of hands, and only with the mend")
    if guess == "no" and leaning == "no" and plain == "no":
        sys.exit("no part is left, so there is no new version and no exam")
    old = cfg["searchers"]["D"]["search"]
    new = {**{k: v for k, v in cfg["searchers"]["N"].items() if k != "guess"}, "search": words_of(old, leaning), "hands": HANDS[leaning], **({"guess": GUESS} if guess == "yes" else {})}
    if plain != "no":
        new["council"] = f"&patch-open=plain&patch-hands={plain}"
    known = known or over_the_fixed_file(base)
    if who == "both":
        known = {**known, **{x: [round(known[x][0] + m, 4), round(math.hypot(known[x][1], e), 4)] for x, (m, e) in OF_MEND.items()}}
    out = {**cfg, "choice": {"base": base, "guess": guess, "leaning": leaning, "mend": who, "plain": plain}, "file": base, "searchers": {**cfg["searchers"], "N": new},
           "strong": ["copies" if base == "big-tree" else "big-tree", *cfg["strong"][1:]], "patch": {"no": None, "both": "everybody"}[who],
           "files": {**cfg["files"], "patch": {**cfg["files"]["patch"], "sha256": sha or None}},
           "known": {**{k: cfg["known"][k] for k in ("about", "read")}, **known},
           "today's best over the bot without search": {"about": cfg["today's best over the bot without search"]["about"], **(apart or {"big-tree": OF_D, "five": OF_FIVE}[base])}, "open": [],
           "tries before": [*cfg["tries before"], "`five`, a new file, with `D`'s thinking, 27 December 2026: " + ("passed, held against `D` on `big-tree`" + ("" if base == "five" else ", but it isn't today's best")) + " (RESULTS_FIVE.md)"]}
    out["again"] = [f"{out['strong'][0]}-1", "formula-1"]
    out["direct"] = {**cfg["direct"], "checked at": out["strong"][0]}
    return out


def write(cfg, path=SETTINGS):
    """One line for every key, as kit.wrote wants it: what comes in later is a commit of one line."""
    with open(path, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in cfg.items()) + "\n}\n")


# --- the verdict ---------------------------------------------------------------------------------

def held_against(cfg, figs):
    """Whom every limit holds against, as in D's exam: today's best (counted directly), the bot without search, or the limits would creep from thinker to thinker, and the fixed file. The
    second is this exam's lead and how far today's best stood over the bot without search. In the other seating both sit here themselves."""
    out, apart, known = K.pooled(cfg, figs), {k: K.Fig(*v) for k, v in cfg["today's best over the bot without search"].items() if k != "about"}, K.known(cfg)
    plain = {f"alone-{x}": K.average([figs[f"plain alone-{x}-{t}"] for t in (1, 2)]) for x in cfg["strong"]}
    bare = {**{x: out[x] + f for x, f in apart.items()}, "alone": K.average([plain[f"alone-{x}"] for x in cfg["strong"]]), "alone strangers": K.average([plain[f"alone-{x}"] for x in cfg["strangers"]])}
    return out, bare, lambda x: [("today's best", out[x]), (WITHOUT, bare[x]), ("the fixed file", bare[x] + known[x])]


def judged(cfg, figs):
    """The rule of ../PLAN.md, word for word D's. Gives the verdict, the reasons, the lead over today's best and over the bot without search."""
    lim, known = cfg["limits"], K.known(cfg)
    out, bare, each = held_against(cfg, figs)
    sick, bad = [], figs["check-bad"]
    if not (bad.z <= -K.CLEAR and bad.low <= lim["weak"]):
        sick.append(f"the bot that is bad for certain wasn't refused ({bad})")
    sick += [f"{c}: the changed moves and the chips are {figs[c + ' apart']} apart" for c in ("check-bad", "check-strong", "check-weak") if abs(figs[c + " apart"].z) >= 3]
    # The new ruler beside the old one, on a lead that is there for certain.
    if figs["check-direct"].z < K.CLEAR or abs(figs["check-direct apart"].z) >= 3:
        sick.append(f"check-direct: in one chair today's best wins {figs['check-direct']} more than without its thinking, by two counts {figs['check-direct by two counts']}, {figs['check-direct apart']} apart")
    fails = K.broken(cfg, figs, out, each=each)
    for a, f, against in (("fcpa6", figs["fcpa6"], fcpa6_from(cfg)), ("wide-t", figs["wide-t"], "the plain file"), ("wide-t", figs["wide-t"] + known["wide-t"], "the fixed file")):
        if K.too_much(cfg, a, f):
            fails.append(f"{a}: he wins {f} more than from {against}, the limit is {lim[a]:g}, error included")
    wins = K.clear_wins(cfg, out)
    said = "the exam says nothing" if sick else "don't adopt" if fails or not wins else "passes: adopted on the owner's word"
    return said, sick + fails + ([f"a clear win against {w}, in both tests" for w in wins] or ["no clear win over today's best"]), out, bare


def fcpa6_from(cfg):
    """Without the council, who says nothing against an attacker."""
    return "the file with its mend" if K.patched(cfg) == "everybody" else "the plain file"


def by_street(cfg, figs, tables):
    """The lead by the street of the move, both tests together. The mend speaks before the flop alone, the thinking after it."""
    return [K.average([figs[f"{x}-{t} street {i}"] for x in tables for t in (1, 2)]) for i in range(4)]


def parts_in(cfg):
    c = cfg["choice"]
    return [words for has, words in ((c["guess"] == "yes", "the council's guess of the others' hands on the last card"), (c["leaning"] == "river", "the leaning search on the last card"),
            (c["leaning"] == "every", "the leaning search on the flop, the turn and the last card"), (c["plain"] != "no", "the plain file's answers to very big raises where the council is open")) if has]


def read(cfg, got, by):
    """The page."""
    all_ = K.parts(cfg, K.small())
    top = ["# DRY RUN on practice seeds: no figure here means anything", ""] if K.practice() else []
    figs, wrong, notes = K.measured({**cfg, "known": {**cfg["known"], "wide-t": [0.0, 0.0]}}, got, all_, cfg)       # wide-T is counted from the plain file, and what is known is added below
    wrong += [f"not chosen yet: {', '.join(cfg['open'])}"] * bool(cfg["open"])
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", "", *[f"- {w}" for w in wrong]])
    said, why, out, bare = judged(cfg, figs)
    stands = (["nobody has looked for hidden holes in this bot"] * (K.found(cfg, "hole finder")[0] is None) + K.beside_it(cfg)) if said.startswith("passes") else []
    word = f"passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: {', and '.join(stands)}" if stands else said
    hands = lambda n: f"{all_[n]['sessions'] * all_[n]['hands']:,}"
    lines = top + [f"# The exam of the next version: {word}", "", f"Today's best is `{cfg['file']}` with the council{', its mend for very big raises' if cfg['choice']['mend'] == 'both' else ''} and `D`'s thinking. The new version is the same with {', and '.join(parts_in(cfg))}.", "", *K.played_from(cfg, got)]
    lines += [f"Written into the settings after the first hand: \"{k}\" ({x})." for k, x in by.items()] + [""] * bool(by)
    lines += [f"Try number {len(cfg['tries before']) + 1} of a bot that thinks. Before it: {'; '.join(cfg['tries before'])}.", "", "Why this verdict:", "", *[f"- {w}" for w in why], ""]
    lines += [*[x.replace("our best file without", "today's file without") for x in K.holes(cfg, figs)], "", *people(cfg, figs), ""]
    lines += ["bb/100 that the new version wins more than today's best, both in one chair, one standard error after the ±. The last column adds how far today's best stood over the bot without search in its own exam; only the "
              "limits use it.", "", "| Five of | Hands a test | Test 1 | Test 2 | Both | In plain chips, both | Over the bot without search |", "| --- " * 7 + "|"]
    for q, words in (("strong", "All strong files"), ("weak", "All weak tables")):
        for x in cfg[q]:
            chips = K.average([figs[f"{x}-{t} chips"] for t in (1, 2)])
            lines.append(f"| {x}{' (stranger)' if x in cfg['strangers'] else ''} | {hands(x + '-1')} | {figs[x + '-1']} | {figs[x + '-2']} | {out[x]} | {chips} | {bare.get(x, '')} |")
        lines.append(f"| **{words}** | | {out[q + '-1']} | {out[q + '-2']} | **{out[q]}** | | {bare.get(q, '')} |")
        if q == "strong":
            lines.append(f"| **The strangers alone** | | | | **{out['strangers']}** | | {bare['strangers']} |")
    lines += ["", "Where the lead comes from, by the street of the move. It decides nothing:", "", "| | " + " | ".join(STREETS) + " |", "| --- " * 5 + "|",
              *[f"| {words} | " + " | ".join(str(f) for f in by_street(cfg, figs, tables)) + " |" for words, tables in (("Strong files", cfg["strong"]), ("The strangers alone", cfg["strangers"]), ("Weak tables", cfg["weak"]))]]
    lines += ["", "What one strong file wins more when it sits alone among five of the new version (less is better), and what the attackers win more:", "", "| | More than from today's best | More than from the bot without search | Limit, error included |",
              "| --- " * 4 + "|", *[f"| {x} | {out['alone-' + x]} | {K.average([figs[f'plain alone-{x}-{t}'] for t in (1, 2)])} | |" for x in cfg["strong"]],
              *[f"| **{words}** | **{out[k]}** | {bare[k]} | {cfg['limits']['alone']:g} |" for k, words in (("alone", "All of them"), ("alone strangers", "The strangers alone"))],
              f"| fcpa6 ({hands('fcpa6')} hands) | | {figs['fcpa6']}, more than from {fcpa6_from(cfg)} | {cfg['limits']['fcpa6']:g} |",
              f"| wide-T ({hands('wide-t')} hands) | | {figs['wide-t']}, more than from the plain file; {figs['wide-t'] + K.known(cfg)['wide-t']}, more than from the fixed file | {cfg['limits']['wide-t']:g} |"]
    lines += ["", "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-strong", "check-weak")) + ".",
              f"The count in one chair beside the two counts of before, on what `D`'s thinking adds to the file at {cfg['direct']['checked at']}: {figs['check-direct']} and {figs['check-direct by two counts']}, {figs['check-direct apart']} apart."]
    if notes:
        name, share = max(notes, key=lambda x: x[1])
        lines.append(f"The ten largest hands of a table hold at most {share:.0f}% of its noise ({name}, in the other seating).")
    return "\n".join(lines)


def people(cfg, figs):
    """What stands beside the exam and decides nothing."""
    _, fooled = K.found(cfg, "somebody who fools the notes")
    out = [f"**Somebody who knows this bot and fools the council's notes:** {fooled}" if fooled else "**Not played yet: somebody who knows this bot and fools the council's notes** (`runs/one_bot/README.md`, \"Safety\"). It has to be "
           "played before this bot is adopted.", ""]
    return out + (["**People who bet the least, beside the exam: not played whole, so not read.** They decide nothing."] if "tiny" not in figs else
                  [f"**People who bet the least, beside the exam; it decides nothing.** From five ordinary people who bet one big blind after the flop whenever they would have checked, the new version wins **{figs['tiny']}** more than today's best."])


def errors(cfg, got):
    """Of a practice alone: how far one dealt hand is off at each table, in big blinds, the seconds a hand, and by how much one hand of the largest sessions stands out. No mean."""
    if not K.practice():
        sys.exit("only of a practice: nobody looks into counted rows before they are read")
    print("| Part | Hands | One hand is off by | Core seconds a hand |\n| --- | ---: | ---: | ---: |")
    for name, part in K.parts(cfg, K.small()).items():
        rows, bots = list(got.get(name, ([], {}))[1].values()), K.names_of(cfg, part)
        if len(rows) < 2 or not {"more", "both"} & set(bots):
            continue
        w, n, a = K.best_way(cfg, part), sum(r["hands"] for r in rows), bots.index("more" if "more" in bots else "both")
        b = bots.index("rival") if "more" not in bots and "rival" in bots else None
        se = K.of_sessions(rows, lambda r: r["arms"][a]["ways"][w] - (r["arms"][b]["ways"][w] if b is not None else 0.0)).se
        print(f"| {name} | {n:,} | {se * n ** 0.5 / 100:.3f} | {sum(r['seconds'] for r in rows) / n:.3f} |")


def names(cfg):
    """The two bots, word for word as the engine gets them, with the machine's own paths left out."""
    part = next(p for p in K.parts(cfg).values() if p["kind"] == "alone")
    arms = K.command(cfg, part, 0, 1, cfg["judging"], "forks", 4)
    arms = dict(zip(K.names_of(cfg, part), arms[arms.index("--arms") + 1].split(",")))
    clean = lambda s: s.replace(os.path.expanduser("~"), "~").replace(K.work(), "{W}")
    return {"the new version": clean(arms["both"]), "today's best": clean(arms["rival"])}


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if what == "choose" and len(rest) == 5:
        asked = dict(x.split("=", 1) for x in rest)
        with open(SETTINGS, encoding="utf-8") as f_:
            write(chosen(json.load(f_), **asked))
        print("written. Next: EXAM=NEXT python3 deal_next.py, and commit both files")
    elif what in ("read", "errors", "names") and os.environ.get("EXAM") == "NEXT":
        cfg_ = K.settings()
        if what == "errors":
            errors(cfg_, K.load())
        elif what == "names":
            print("\n\n".join(f"{k}:\n{v}" for k, v in names(cfg_).items()))
        else:
            print(read(cfg_, K.load(), K.wrote(cfg_)))
    else:
        sys.exit(__doc__)
