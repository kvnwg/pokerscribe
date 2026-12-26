"""The page of a bot that thinks on a NEW file, against today's best on another one (../FIVE.md). Standard library only.

    EXAM=FIVE python3 new_file.py read     # the page with the verdict, once, when every row is there. It says nothing before
    EXAM=FIVE python3 new_file.py errors   # how exact each figure is, never the figure: for the sizes, and only of a practice

It plays nothing: kit.py plays, with the same EXAM=FIVE. The whole bot's lead is the sum of three pieces, each from its own rows:
    the new file against today's best file, nothing on either              the rented exam's many sessions ("rented" in the settings: its page and its raw rows)
  + what the council and the thinking add to the new file                   this exam's rows
  - what the council and the thinking add to today's best file              D's exam (rows-D), and this exam's parts called "best-..."
What the council alone adds is measured twice at the weak tables: here, move by move, and by the rented exam, session by session. Each counts as much as the settings say ("council's own part").
"""
import json
import math
import os
import re
import sys
import tarfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit as K     # noqa: E402
sys.path.insert(1, os.path.join(K.HERE, *[".."] * 6))
from tools.exam import read as R     # noqa: E402

CALLED = {"stranger": "small"}      # the rented exam's names for our tables, where they are others
OLD = "D"                           # the exam whose rows hold what thinking adds to today's best


# --- the rented exam's page ----------------------------------------------------------------------

def fig(cell):
    """"+0.87 ± 0.20" as a figure, or nothing."""
    m = re.fullmatch(r"\**([+-][0-9.]+) ± ([0-9.]+)\**", cell.strip())
    return K.Fig(float(m[1]), float(m[2])) if m else None


def card(text, name):
    """What the rented exam's page says about one bot: its verdict, and its tables: {part: {table: [test 1, test 2, both, over the fixed file]}}, and the attackers over the fixed file."""
    found = re.search(rf"^# {re.escape(name)}: (.+)$", text, re.M)
    if not found:
        sys.exit(f"the rented exam's page has no card for {name}")
    body, out, part = text[found.end():], {"verdict": found[1].strip(), "strong": {}, "weak": {}, "alone": {}, "attackers": {}}, None
    end = re.search(r"^# ", body, re.M)
    for line in (body[:end.start()] if end else body).splitlines():
        if line.startswith("## "):
            part = "strong" if "strong players" in line else "weak" if "weaker players" in line else "alone" if "other seating" in line else None
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if part and len(cells) >= 6 and all(fig(c) for c in cells[2:6]):
            who = cells[0].strip("* ").replace(" (stranger)", "")
            out[part][{"All strong files": "strong", "Strangers only": "strangers", "All weak tables": "weak"}.get(who, CALLED.get(who, who))] = [fig(c) for c in cells[2:6]]
        if m := re.match(r"attacker (fcpa6|wide-t)$", cells[0]):
            out["attackers"][m[1]] = fig(cells[1])
    return out


def rented(cfg):
    """The new file's own exam: the card of the file alone and the one with today's council."""
    x = cfg["rented"]
    with open(os.path.join(K.ROOT, x["page"]), encoding="utf-8") as f:
        text = f.read()
    alone, both = card(text, x["file"]), card(text, x["bot"])
    lacks = [t for q, part in (("strong", "strong"), ("weak", "weak"), ("strong", "alone")) for t in cfg[q] if t not in both[part]]
    if lacks or not ("strong" in both["strong"] and "strong" in both["alone"]) or alone["attackers"].get("wide-t") is None:
        sys.exit(f"the rented exam's page lacks figures that are needed here: {', '.join(lacks) or 'the pooled lines, or wide-t against the file alone'}")
    return alone, both


def raw(path):
    """The rented exam's result files, from its raw.tar.xz."""
    with tarfile.open(path) as t:
        return {n: json.load(t.extractfile(x)) for x in t if (n := os.path.basename(x.name)).startswith(R.PREFIX) and n.endswith(".json")}


def lead(cfg, rows, kind, table, test, share):
    """The new file's lead over today's best file at one table: alone, over the rented exam's many sessions, plus ``share`` times what today's council adds to it there more than it adds to today's
    best file (the few sessions of the council, the same cards). A share of 1 is the figure that stands on the rented exam's own page ("three steps")."""
    x, was = cfg["rented"], next((k for k, v in CALLED.items() if v == table), table)
    name = R.turned_name if kind == "alone" else R.play_name
    new, best, councils = x["file"], cfg["best"]["file"], (x["bot"], x["file"], cfg["best"]["file"] + "-council", cfg["best"]["file"])
    many, few = (rows.get(name(g, test, was)) for g in ("file", "council"))
    if not many or not few or R.cards(many) != R.cards(few) or not set(councils) <= set(few["names"]) or len(few.get("kept") or ()) != len(few["names"]):
        sys.exit(f"the rented exam's rows lack what is needed here: {name('file', test, was)}, and in the council's own sessions of it {', '.join(councils)}, each session by itself")
    rest = R.minus(many, new, best)
    if not share:
        return K.Fig(rest.mean, rest.se)
    a, b, c, d = (few["kept"][few["names"].index(k)] for k in councils)
    f = R.in_two([share * ((i - j) - (k - m)) for i, j, k, m in zip(a, b, c, d)], [j - m for j, m in zip(b, d)], rest, many["sessions"])
    return K.Fig(f.mean, f.se)


def leads(cfg, both):
    """Every table's lead as this exam counts it, and the raw rows held against the rented exam's page."""
    rows, out, part_of = raw(os.path.join(K.ROOT, cfg["rented"]["raw"])), {}, {"strong": "strong", "weak": "weak", "alone": "strong"}
    for kind, q in part_of.items():
        for t in cfg[q]:
            for k in (1, 2):
                page, own = both[kind][t][k - 1], lead(cfg, rows, kind, t, k, 1)
                if abs(page.mean - own.mean) > 0.0051 or abs(page.se - own.se) > 0.0051:
                    sys.exit(f"the rented exam's page and its raw rows aren't of one exam: {kind} {t}, test {k}: {page} on the page, {own} from the rows")
                out[kind, t, k] = lead(cfg, rows, kind, t, k, cfg["council's own part"]["rented"][kind])
    return out


def over_fixed(cfg, alone, both):
    """What is known over the fixed file, as kit.py wants it: the file with the council, and wide-T against the file alone. The strangers are ours: to a file with card tables of its own
    `big-tree` is one too, so the page's own line for them may hold four files."""
    pair = lambda f: [f.mean, f.se]
    strangers = {k: K.average([both[part][t][3] for t in cfg["strangers"]]) for k, part in (("strangers", "strong"), ("alone strangers", "alone"))}
    return {**{t: pair(x[3]) for t, x in both["weak"].items() if t != "weak"}, "strong": pair(both["strong"]["strong"][3]), "alone": pair(both["alone"]["strong"][3]),
            **{k: pair(f) for k, f in strangers.items()}, "wide-t": pair(alone["attackers"]["wide-t"])}


# --- the pieces ----------------------------------------------------------------------------------

def sessions(rows, bots, a, b, w, less=1.0):
    """Session by session, bb/100: what bot ``a`` wins more than bot ``b``. ``less``: that share of what ``b`` wins more than the plain file, so 0 is ``a`` over the plain file."""
    i, j = bots.index(a), bots.index(b)
    return {n: (r["arms"][i]["ways"][w] - less * r["arms"][j]["ways"][w]) / r["hands"] for n, r in rows.items()}


def together(first, adds, beside, before):
    """first + the mean of ``adds`` - the mean of ``beside`` and ``before``, with its error. ``beside`` was played on the same cards as ``adds``, session by session: where thinking helps
    both bots in the same hand, that luck falls out, and the error counts it. ``before`` are other cards. An empty pair of them is today's best without search."""
    n, m = len(adds), len(beside) + len(before)
    mean, was = sum(adds.values()) / n, (sum(beside.values()) + sum(before)) / m if m else 0.0
    off = [(x - mean) / n - ((beside[k] - was) / m if k in beside else 0.0) for k, x in adds.items()]
    off += [(x - was) / m for k, x in beside.items() if k not in adds] + [(x - was) / m for x in before]
    return K.Fig(first.mean + mean - was, math.sqrt(first.se ** 2 + sum(x * x for x in off) * len(off) / (len(off) - 1)))


def old_rows():
    """D's exam: its settings, its rows, and what is wrong with them."""
    now = os.environ.get("EXAM")
    os.environ["EXAM"] = OLD
    try:
        cfg = K.settings(os.path.join(K.HERE, f"settings-{OLD}.json"))
        got, all_ = K.load(), K.parts(cfg, K.small())
        return cfg, got, all_, K.measured({**cfg, "against": "council"}, got, all_)[1]
    finally:
        os.environ.pop("EXAM") if now is None else os.environ.update(EXAM=now)


def pieces(cfg, got, all_, old, lead_of):
    """The figures "whole TABLE-TEST" (against today's best) and "bare TABLE-TEST" (against that file with the council and without search). ``lead_of``: see ``leads``. What the rented rows don't
    say about the council (all of it at the strong tables, a part at the weak ones) comes from these rows, for both files."""
    out, best, words = {}, cfg["against"], cfg["best"]["words"]
    old_cfg, old_got, old_parts = old
    for name, part in all_.items():
        if part["kind"] not in ("strong", "weak", "alone") or part.get("best") or "again" in part:
            continue
        w, t, kind = K.best_way(cfg, part), part["table"], part["kind"]
        less = cfg["council's own part"]["rented"][kind]
        rows = lambda g, n: g.get(n, ([], {}))[1]
        first, adds = lead_of[kind, t, part["test"]], sessions(rows(got, name), K.names_of(cfg, part), "both", "council", w, less)
        fresh, was = all_.get("best-" + name), name.replace(cfg["best"]["file"], "copies") if t == cfg["best"]["file"] else name
        old_names, old_rows_ = K.names_of(old_cfg, old_parts[was]), rows(old_got, was)

        def over(of):
            """What today's best file gets from the bot ``of`` there: on the same cards as the new file's, and from D's exam."""
            here = {"council": "council", best: ("both", "rival")[words.index(best)] if best in words else "council"}[of]
            there = {"council": "council", best: "both" if best == old_cfg["candidate"] else "rival" if best in words else "council"}[of]
            beside = sessions(rows(got, "best-" + name), K.names_of(cfg, fresh), here, "council", w, less) if fresh else {}
            return beside, list(sessions(old_rows_, old_names, there, "council", w, less).values())
        out["whole " + name] = together(first, adds, *over(best))
        out["bare " + name] = together(first, adds, *over("council"))
    return out


# --- the verdict ---------------------------------------------------------------------------------

def judged(cfg, figs, both, file_alone):
    """The rule of ../FIVE.md: four questions, all of them yes. Gives the verdict, the reasons for each question, and the pooled figures."""
    said, own, thinks = K.verdict(cfg, figs)                                     # 2. the thinking by itself, with every limit of D's exam
    own = [w.replace("today's best", "the same bot without its thinking") for w in own]      # kit.py calls it so, where no other file is in the exam
    whole, bare = K.pooled(cfg, figs, "whole "), K.pooled(cfg, figs, "bare ")
    # Against today's best, and against today's file without search, so that the limits can't creep from thinker to thinker. Against the fixed file they hold in the second question.
    plain = [] if cfg["against"] == "council" else [f"`{cfg['best']['file']}` with the council and without search"]
    fails = K.broken(cfg, figs, whole, each=lambda x: [("today's best", whole[x]), *[(words, bare[x]) for words in plain]])
    wins = K.clear_wins(cfg, whole)
    hole, looked = K.found(cfg, "br6 in its own tree")
    first = [f"{cfg['rented'][k]}: \"{x['verdict']}\" in its own exam" for k, x in (("file", file_alone), ("bot", both))]
    good = both["verdict"].startswith("adopt") and hole is True
    first += [f"BR6 in the new file's own tree: {looked or 'not read yet'}"]
    third = fails + ([f"a clear win against {x}, in both tests" for x in wins] or ["no clear win over today's best"])
    if said == "the exam says nothing":
        word = said
    elif good and said.startswith("passes") and wins and not fails:
        word = "passes: adopted on the owner's word"
    else:
        word = "don't adopt"
    return word, [("1. The file by itself (the rented exam)", good, first), ("2. The thinking by itself, on the new file", said.startswith("passes"), own), ("3. The whole bot against today's best", bool(wins) and not fails, third)], thinks, whole, bare


def read(cfg, got, old, by):
    """The page."""
    all_ = K.parts(cfg, K.small())
    top = ["# DRY RUN on practice seeds: no figure here means anything", ""] if K.practice() else []
    old_cfg, old_got, old_parts, wrong = old
    figs, bad, notes = K.measured(cfg, got, all_)
    missing = [k for k in ("against", "rented", "br6 in its own tree") if not cfg[k]]
    wrong = bad + [f"{OLD}'s exam: {w}" for w in wrong] + [f'"{k}" isn\'t in the settings yet' for k in missing]
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", "", *[f"- {w}" for w in wrong]])
    if cfg["against"] not in ("council", *cfg["best"]["words"]):
        sys.exit('"against" in the settings: "council", or ' + " or ".join(cfg["best"]["words"]))
    file_alone, both = rented(cfg)
    cfg = {**cfg, "known": {**cfg["known"], **over_fixed(cfg, file_alone, both)}}
    lead_of = leads(cfg, both)
    figs.update(pieces(cfg, got, all_, (old_cfg, old_got, old_parts), lead_of))
    word, questions, thinks, whole, bare = judged(cfg, figs, both, file_alone)
    best, against = cfg["best"]["file"], cfg["against"]
    stands = K.beside_it(cfg) if word.startswith("passes") else []
    if stands:
        word = f"passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: {', and '.join(stands)}"
    lines = top + [f"# The exam of `{cfg['file']}` with today's council and `{cfg['candidate']}`'s thinking: {word}", "",
                   f"Today's best is `{best}` with the council and " + ("without search" if against == "council" else f"`{against}`'s thinking") + ".", ""]
    lines += [f"Written into the settings after the first hand: \"{k}\" ({x})." for k, x in by.items()] + ([""] if by else [])
    for q, yes, why in questions:
        lines += [f"**{q}: {'yes' if yes else 'NO'}**", "", *[f"- {w}" for w in why], ""]
    lines += [*K.holes(cfg, figs), "", "bb/100 in the same seat on the same cards, one standard error after the ±. The whole bot against today's best is a sum of three pieces: the new file against today's best file, "
              "both without council and thinking (the rented exam's many sessions), plus what council and thinking add to the new file, minus what they add to today's best file. What the council alone adds comes "
              "from these rows at the strong tables, and half from these and half from the rented rows at the weak ones. The first column is the rented page's own figure, with the council on both.", "",
              "| Five of | The file's lead with the council, both | Thinking adds, both | The whole bot, test 1 | Test 2 | Both | Over today's file without search, both |", "| --- " * 7 + "|"]
    for q, words in (("strong", "All strong files"), ("weak", "All weak tables")):
        for x in cfg[q]:
            lines.append(f"| {x}{' (stranger)' if x in cfg['strangers'] else ''} | {both[q][x][2]} | {thinks[x]} | {figs[f'whole {x}-1']} | {figs[f'whole {x}-2']} | {whole[x]} | {bare[x]} |")
        lines.append(f"| **{words}** | {both[q][q][2]} | {thinks[q]} | {whole[q + '-1']} | {whole[q + '-2']} | **{whole[q]}** | {bare[q]} |")
        if q == "strong":
            lines.append(f"| **The strangers alone** | {K.average([both[q][x][2] for x in cfg['strangers']])} | {thinks['strangers']} | | | **{whole['strangers']}** | {bare['strangers']} |")
    lines += ["", "One strong file alone among five of it, what he wins more (less is better, the limit is " + f"{cfg['limits']['alone']:g}, error included), and the attackers:", "", "| | From the thinking on the new file | From the whole bot than from today's best |", "| --- | --- | --- |"]
    lines += [f"| {x} | {thinks['alone-' + x]} | {whole['alone-' + x]} |" for x in cfg["strong"]] + [f"| **{w}** | **{thinks[k]}** | **{whole[k]}** |" for k, w in (("alone", "All of them"), ("alone strangers", "The strangers alone"))]
    lines += [f"| {a}, more than from {K.whom({**cfg, 'rival': True}, a)}, the limit is {cfg['limits'][a]:g} | {thinks[a]} | |" for a in ("fcpa6", "wide-t")]
    lines += ["", "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-strong", "check-weak")) + "."]
    if notes:
        name, share = max(notes, key=lambda x: x[1])
        lines += [f"The ten largest hands of a table hold at most {share:.0f}% of its noise ({name})."]
    return "\n".join(lines)


def errors(cfg, got):
    """For the sizes: how far one dealt hand is off, in big blinds, for the thinking on each file, and how much of it the two share on the same cards. No mean is printed."""
    if not K.practice():
        sys.exit("only of a practice: nobody looks into counted rows before they are read")
    print("| Part | Hands | Thinking on the new file | On today's best's | Shared (correlation) | The difference |\n| --- | --- | --- | --- | --- | --- |")
    for name, part in K.parts(cfg, K.small()).items():
        if not part.get("best"):
            continue
        w, of = K.best_way(cfg, part), name[5:]
        a = sessions(got.get(of, ([], {}))[1], K.names_of(cfg, {**part, "best": False}), "both", "council", w)
        b = sessions(got.get(name, ([], {}))[1], K.names_of(cfg, part), "both", "council", w)
        both_ = sorted(set(a) & set(b))
        if len(both_) < 3:
            continue
        x, y = [a[k] for k in both_], [b[k] for k in both_]
        sd = lambda v: math.sqrt(sum((i - sum(v) / len(v)) ** 2 for i in v) / (len(v) - 1))
        cov = sum((i - sum(x) / len(x)) * (j - sum(y) / len(y)) for i, j in zip(x, y)) / (len(x) - 1)
        a_hand = lambda s: s * math.sqrt(part["hands"]) / 100
        print(f"| {of} | {len(both_) * part['hands']:,} | {a_hand(sd(x)):.2f} | {a_hand(sd(y)):.2f} | {cov / sd(x) / sd(y) if sd(x) * sd(y) else 0:+.2f} | {a_hand(sd([i - j for i, j in zip(x, y)])):.2f} |")


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what not in ("read", "errors") or not os.environ.get("EXAM"):
        sys.exit(__doc__)
    cfg = K.settings()
    if what == "errors":
        errors(cfg, K.load())
    else:
        print(read(cfg, K.load(), old_rows(), K.wrote(cfg)))
