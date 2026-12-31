"""THE EXAM AT 50 BLINDS (PLAN.md): our best bot with a second book on its shelf, against itself without. Standard library only.

    exam50.py open                      # what is still open before the first counted hand
    exam50.py close                     # on the day: is the base our best bot, are the seeds and the files named? Then the settings are closed, free.sh is made anew from the told exam's, and one commit follows
    exam50.py names                     # the two bots and the lists of books word for word, as the engine gets them
    exam50.py measure [SESSIONS]        # before the commit, on a free machine: noise, seconds and moves that differ, on practice cards. Never a mean. Writes them into the settings
    exam50.py sizes                     # PLAN.md's tables: hands, errors, hours, and how likely a pass is
    exam50.py read                      # the page with the verdict, once, when every row is there. It says nothing before
    exam50.py plan | errors | free PART .. | machines 16 | start COMMIT BRANCH .. | machine 3/16 | help 3/16 | files 3/16 | collect BRANCH .. | missing FROM | pack | closed      # as ../../exam/told/told.py says

It is told.py with other tables, other bots and another rule: whoever plays which piece, the pushes, the helping, the files and the ruler are that program's, word for word. PRACTICE=1 plays practice
cards, SMALL=2 sessions a part."""
import ast
import importlib.util
import json
import math
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOLD = os.path.normpath(os.path.join(HERE, "..", "..", "exam", "told"))
_spec = importlib.util.spec_from_file_location("exam50_told", os.path.join(TOLD, "told.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
B, K = T.B, T.K
ME = "docs/research/runs/stack_sizes/exam_50"
OWN = {"HERE": HERE}
KIT = [os.path.join(HERE, "exam50.py"), os.path.join(HERE, "settings.json"), *T.KIT[:1], *T.KIT[2:]]
READERS = [os.path.join(HERE, "exam50.py"), *T.READERS]
B.SIZES.update({"free50": "0.16 GB", "mwi50": "0.11 GB", "odd50": "25 MB"})
BASE = "both:council:{FILE}&patch={MEND}&{COUNCIL}&WORDS|over:{SEARCH}@patched:blueprint:{FILE}|{MEND}"
FAR = T.FAR


# --- who sits ---------------------------------------------------------------------------------------

def shelf_at(name):
    return os.path.join(K.work(), "shelves", name + ".txt")


def shelf(cfg, name):
    """The list of books called ``name``, written beside the rows: a book a line, its mend with it. The engine opens a shelf by such a list alone, so every machine writes its own. Gives its path."""
    line = lambda book, read: "blueprint:{}?tables={}&read={}&map=1".format(*K.place_of(cfg, book), read)
    ours, lines = name == "ours", []
    for book in cfg["shelves"][name]:
        said = line(book, cfg["read" if ours else "strangers read"])
        lines.append(f"patched:{said}|{K.place_of(cfg, 'patch')[0]}?from={cfg['patch from']:g}" if ours and book == cfg["file"] else said)
    at, text = shelf_at(name), "\n".join(lines) + "\n"
    if not os.path.exists(at) or open(at, encoding="utf-8").read() != text:
        os.makedirs(os.path.dirname(at), exist_ok=True)
        with open(half := f"{at}.{os.getpid()}", "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(half, at)
    return at


def on_a_shelf(name):
    """The same bot with a shelf in the place of its file and its mend: nothing else in its name changes."""
    if "&second=" in name:
        sys.exit("this bot has a word that the engine refuses on a shelf (second=): that part of the engine has to be built first")
    for was, now in (("council:{FILE}&patch={MEND}&", "council:shelf:{LIST}?"), ("@patched:blueprint:{FILE}|{MEND}", "@shelf:{LIST}")):
        if name.count(was) != 1:
            sys.exit(f"the best bot's name has {was} {name.count(was)} times and not once, so nobody knows how it stands on a shelf")
        name = name.replace(was, now)
    return name


def name_of(cfg):
    """Our best bot's name with its places open."""
    return cfg["bases"][T.base(cfg)].get("name") or BASE.replace("WORDS", T.base_words(cfg))


def in_the_chairs(cfg, part):
    """The settings with the bot of ours that sits in both chairs at this kind of table ("chairs" there, and why in PLAN.md, Who sits)."""
    return {**cfg, "base": cfg["base"] if part["by"] in ("told", "the same") else cfg["chairs"].get("mixed" if part.get("weak") else part["kind"], cfg["base"])}


def bots(cfg):
    """Everybody word for word. ``rival``: our best bot. ``both``: the same on the shelf. ``more``: what the second wins more than the first, each in its own sessions, each hand judged in one chair."""
    said, was = T.pieces_of_name(cfg), name_of(cfg)
    fill = lambda name: re.sub(r"\{(\w+)\}", lambda m: {**said, "LIST": shelf(cfg, "ours")}[m[1]], name)
    old, new = fill(was), fill(on_a_shelf(was))
    return {"file": "blueprint:" + said["FILE"], "rival": old, "both": new, "more": f"apart:{new} than {old}", "same": "same", "thinker": "player:think:" + said["FILE"]}


def words_of(cfg, which="A"):
    """The program below asks for a new council's words. Here nobody has any: what is new is the shelf."""
    return "a second book" if which == "A" else None


def called(cfg, which="A"):
    return "the bot with two books"


# --- the tables --------------------------------------------------------------------------------------

def parts(cfg, small=None):
    """Every part. ``stacks``: everybody's blinds, or a list of which every seat draws its own for every hand. ``of``: the weak kind. ``by``: which line of the rule reads it."""
    out, s = {}, cfg["sessions"]

    def add(name, place, from_=0, **x):
        out[name] = {"name": name, "place": place, "from": from_ * FAR, "hands": cfg["session"], "test": 1, "first": True, "stacks": "50", **x}

    for test in (1, 2):
        at = 10 * (test - 1)
        for k, t in enumerate(cfg["knows 50"]):
            add(f"{t}-{test}", at, k, kind="strong", by="knows 50", table=t, test=test, sessions=s["knows 50"])
            add(f"sixty-{t}-{test}", at + 1, k, kind="strong", by="sixty", table=t, test=test, sessions=s["sixty"], stacks="60")
        for k, t in enumerate(cfg["knows 100"]):
            add(f"{t}-{test}", at + 2, k, kind="strong", by="knows 100", table=t, test=test, sessions=s["the outside bot" if t == "bot" else "knows 100"])
        for k, kind in enumerate(cfg["weak"]):
            add(f"{kind}-{test}", at + 3 + k, kind="weak", by=kind, table=kind, of=kind, test=test, sessions=s[f"weak {kind}"])
        for k, t in enumerate(cfg["with a shelf"]):
            add(f"uneven-{t}-{test}", at + 6, k, kind="strong", by="uneven strong", table=t, test=test, sessions=s["uneven strong"], stacks=cfg["uneven"])
            for j, kind in enumerate(cfg["weak"]):
                add(f"uneven-{kind}-{t}-{test}", at + 7 + j, k, kind="mixed", by="uneven mixed", weak=2, of=kind, table=t, test=test, sessions=s["uneven mixed"], stacks=cfg["uneven"])
    # The bot that is told it sits alone, at five weak ones: too loud there for a limit by kind (PLAN.md, Who sits).
    for k, kind in enumerate(cfg["weak"]):
        add(f"told-{kind}", 27 + k, kind="weak", by="told", table=kind, of=kind, sessions=s["told"])
    for k, a in enumerate(("fcpa6", "wide-t")):
        add(a, 20, k, kind="attack", by=a, table=a, sessions=s[a], hands=cfg["attack session"])
    for i, (name, n, of, t, stacks) in enumerate((("check-bad", 3, "amateur", "mwi50", "50"), ("check-uneven", 2, "formula", cfg["with a shelf"][0], cfg["uneven"]), ("check-strong", 0, None, "odd50", "50"))):
        add(name, 21 + i, kind="check", by="itself", weak=n, of=of, table=t, sessions=s["chips"], stacks=stacks)
    # With 100 and with 75 blinds the shelf has to be the bot without it, to the last chip.
    for i, (name, kind, t, stacks) in enumerate((("same-100-strong", "strong", "second", "100"), ("same-100-weak", "weak", "learned", "100"), ("same-75", "weak", "formula", "75"))):
        add(name, 24 + i, kind=kind, by="the same", table=t, of=t if kind == "weak" else None, sessions=s["the same"], stacks=stacks)
    for name in cfg["again"]:
        out["again-" + name] = {**out[name], "name": "again-" + name, "again": name, "sessions": s["again"]}
    return {k: {**p, "sessions": min(small, p["sessions"]) if small else p["sessions"]} for k, p in out.items()}


def names_of(cfg, part):
    """The bots of a part, in the order of the rows. ``same``: the file under a second name, which must read exactly 0. For an attacker the two bots by themselves."""
    return {"attack": ["both", "rival"], "check": ["thinker"]}.get(part["kind"], ["more", "same"])


def key_of(cfg, p):
    """The kind of table, as the settings call it for its noise and its seconds."""
    if p["table"] == "bot":                 # his table is three times as loud as the other strangers'
        return "the outside bot"
    return {"itself": "chips", "the same": "the same", "sixty": "knows 50", "told": f"told {p.get('of')}", **{k: f"weak {k}" for k in cfg["weak"]}}.get(p["by"], p["by"])


def hours_of(cfg, p):
    """How long a part takes on one free machine with 4 cores."""
    return p["sessions"] * p["hands"] * cfg["seconds"][key_of(cfg, p)] / 3600 / 4


def all_of(cfg):
    """The parts, or those that somebody has made already."""
    return cfg.get("parts") or parts(cfg)


def needs(cfg, p):
    """The files of a part. A stranger with a shelf needs all of his."""
    table = [p["table"]] if p["table"] in cfg["files"] else cfg["shelves"].get(p["table"], [])
    ours = [cfg["file"]] if p["kind"] == "check" else [*cfg["shelves"]["ours"], "patch"]
    return list(dict.fromkeys([cfg["file"], *ours, *table]))


def line(cfg):
    """Every part in one line for the machines: first what needs the outside bot's file, then the two strangers of 100 blinds, then the rest, so that each file lies on few machines."""
    place = lambda p: next((i for i, f in enumerate(("bot", "second", "small")) if f in needs(cfg, p)), 3)
    return {p["name"]: p for p in sorted(parts(cfg, K.small()).values(), key=lambda p: (place(p), "again" not in p))}


def machines(cfg, n, left_out=()):
    load, work = K.dealt(cfg, {k: p for k, p in line(cfg).items() if not set(needs(cfg, p)) & set(left_out)}, n, [K.SETUP] * n)
    return list(zip(load, work))


def ways(cfg, part):
    return cfg["ways"]["mixed" if part.get("weak") else "strong" if part["kind"] == "check" else part["kind"]]


def best_way(cfg, part):
    return max(K.WAYS.index(w) for w in ways(cfg, part).split(","))


def command(cfg, part, first, count, seeds, prog, threads):
    cfg = in_the_chairs(cfg, part)
    all_, t, kind = bots(cfg), part["table"], part["kind"]
    asked = cfg["bases"][T.base(cfg)].get("own parts", {})
    table = t
    if t in cfg["shelves"]:
        table = "shelf:" + shelf(cfg, t)
    elif t in cfg["files"]:
        at, cards = K.place_of(cfg, t)
        table = f"plcp:{at}?tables={cards}" if at.endswith(".plcp") else f"blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1"
    if table != t:
        table = f"mixed:{part['weak']}:{part['of']}:{table}" if part.get("weak") else "strong:" + table
    more = {"--stacks": part["stacks"], "--whole-from": None if kind == "check" else cfg["whole_from"].get(part.get("of") or t, cfg["whole_from"]["elsewhere"]), "--each": "no", "--rivers": "whole" if "more" in names_of(cfg, part) else None,
            "--own-parts": asked.get("mixed" if part.get("weak") else "weak") if part.get("weak") or kind == "weak" else None}
    return [str(x) for x in [prog, "--plain", all_["file"], "--arms", ",".join(all_[n] for n in names_of(cfg, part)), "--table", table, "--players", seeds["players"][part["test"] - 1], "--seed", seeds["deals"] + (0 if K.practice() else part["place"]),
                             "--hands", part["hands"], "--first", part["from"] + first + (part["place"] * 40 * FAR if K.practice() else 0), "--count", count, "--pairs", 100 if kind in ("check", "attack") else cfg["pairs"].get(kind, cfg["pairs"]["elsewhere"]),
                             "--ways", ways(cfg, part), "--threads", threads, *(y for k, v in more.items() if v is not None for y in (k, v))]]


def load(cfg):
    """Everything packed, by part, with its sessions counted from 0."""
    all_, out = parts(cfg, K.small()), {}
    for name, (heads, rows) in T.K_load().items():
        p = all_.get(name, {"from": 0, "place": 0})
        from_ = p["from"] + (p["place"] * 40 * FAR if K.practice() else 0)
        out[name] = (heads, {n - from_: r for n, r in rows.items()})
    return out


def missing(kit, cfg, from_):
    lines = [x for x in B._missing(kit, cfg, from_).splitlines()]
    return "\n".join(re.sub(r'EXAM=\S* PART="(\S+)" (SHARE=\S+) bash \S+', rf"\2 python3 {ME}/exam50.py free \1", x) for x in lines)


# --- before the first hand -------------------------------------------------------------------------------

def still_open(cfg):
    """What has to be known before a counted hand is played."""
    out = [x for x in cfg["open"] if x not in ("the seeds", "the files")]
    if not cfg["judging"]:
        out.append("the seeds")
    if no := [k for k, f in cfg["files"].items() if not re.fullmatch("[0-9a-f]{64}", f.get("sha256") or "")]:
        out.append("the files' sha256s: " + ", ".join(no))
    known = {cfg["files"][k]["sha256"] for k in cfg["shelves"]["ours"]}
    if at := [k for k in (*cfg["knows 50"], *cfg["knows 100"]) if cfg["files"][k]["sha256"] in known]:
        sys.exit(f"NOT PLAYED: our bot carries the file of somebody who sits at a counted table: {', '.join(at)}")
    return out


def start_script():
    """free.sh: the told exam's own, as it is on the day, with this folder's names. So whatever is mended there is mended here."""
    with open(os.path.join(TOLD, "free.sh"), encoding="utf-8") as f:
        said = f.read()
    for was, now in (("docs/research/runs/exam/told", ME), ("told.py", "exam50.py"), ("told-exam", "exam-50"), ("TOLD EXAM", "EXAM AT 50"), ("# The told exam on one", "# The exam at 50 blinds on one"),
                     ("# It builds the engine,", "# ../../exam/told/free.sh with this folder's names, made by exam50.py. It builds the engine,"),
                     ('KIT="engine ', 'KIT="engine docs/research/runs/exam/told/told.py '), ("for old in ", 'for old in "$HOME/told-exam" ')):
        if was not in said:
            sys.exit(f"the told exam's free.sh has changed: {was!r} isn't in it any more. Look at start_script in exam50.py")
        said = said.replace(was, now)
    return said


def right_base(cfg, app=None):
    """The bot in both chairs is, word for word, our best bot where no second one of ours sits, as app/play/bots.py builds it (``ALONE``, not ``COUNCIL``), and its frozen page has that name."""
    b = T.base(cfg)
    wrong = lambda why: sys.exit(f'the base "{b}" isn\'t our best bot, so nobody is held against it: {why}')
    with open(app or os.path.join(K.ROOT, "app/play/bots.py"), encoding="utf-8") as f:
        said = {}
        for x in ast.parse(f.read()).body:
            if isinstance(x, ast.Assign):
                for to, value in zip(x.targets[0].elts, x.value.elts) if isinstance(x.targets[0], ast.Tuple) and isinstance(x.value, ast.Tuple) else [(x.targets[0], x.value)]:
                    if isinstance(to, ast.Name) and isinstance(value, ast.Constant):
                        said[to.id] = value.value
    if no := [k for k in ("BOTH", "GUESS", "ALONE", "SEARCH", "REST", "PATCHED", "READ", "MEND_FROM") if k not in said]:
        wrong(f"app/play/bots.py has no {', '.join(no)} any more. Look at right_base in exam50.py")
    fill = lambda name, **by: re.sub(r"\{(\w+)\}", lambda m: by[m[1]], name)
    file, mend = "FILE?tables=DIR&read={}&map=1", "MEND?from={}"
    here = fill(name_of(cfg), COUNCIL=cfg["council"], SEARCH=cfg["searchers"]["D"]["search"], FILE=file.format(cfg["read"]), MEND=mend.format(f"{cfg['patch from']:g}"))
    there = fill("{BOTH}{GUESS}council:{FILE}&patch={MEND}&{ALONE}|over:{SEARCH}&{REST}@{PATCHED}blueprint:{FILE}|{MEND}",
                 **{**said, "FILE": file.format(said["READ"].removeprefix("read=")), "MEND": mend.format(said["MEND_FROM"].removeprefix("from="))})
    if here != there:
        wrong(f"app/play/bots.py plays\n{there}\nand here sits\n{here}")
    page = os.path.normpath(os.path.join(HERE, cfg["bases"][b]["page"]))
    if not os.path.exists(page):
        wrong(f"its frozen page isn't there: {os.path.relpath(page, K.ROOT)}")
    with open(page, encoding="utf-8") as f:
        if here not in f.read().splitlines():
            wrong(f"{os.path.relpath(page, K.ROOT)} doesn't have its whole name")


def close(cfg, app=None):
    """The settings are closed: our best bot is the one that sits here, and nothing is open."""
    right_base(cfg, app)
    for b in sorted({v for k, v in cfg["chairs"].items() if k != "about"} - {cfg["base"]}):      # the one that sits where a second one of ours may: COUNCIL in the app
        T.right_base({**cfg, "base": b, "bases": {k: v if k == "about" else {x: y for x, y in v.items() if x != "lead"} for k, v in cfg["bases"].items()}}, app)
    if left := [x for x in still_open(cfg) if x not in ("close",)]:
        sys.exit("still open: " + "; ".join(left))
    return {**cfg, "open": []}


def checked(cfg):
    if cfg["open"]:
        sys.exit(f"the exam isn't closed: {', '.join(cfg['open'])}. exam50.py close, then one commit")
    if left := still_open(cfg):
        sys.exit("still open: " + "; ".join(left))


def start_text(cfg, commit_, branches):
    return T.start_text(cfg, commit_, branches).replace("~/told-exam", "~/exam-50")


# --- reading ---------------------------------------------------------------------------------------------

def measured(cfg, got, all_):
    """The figures, and what is wrong with the rows."""
    figs, wrong = {}, []
    heads = [{k: v for k, v in h.items() if k != "files"} for hs, _ in got.values() for h in hs]
    if any(h != heads[0] for h in heads):
        wrong.append("the rows were made with different settings or engines")
    if heads and heads[0]["settings"] != K.made_by(cfg)["settings"]:
        wrong.append("the rows were made with other settings than these")
    for name, files in K.played_with(got).items():
        if len(files) > 1 or files - {cfg["files"][name]["sha256"]}:
            wrong.append(f"{name}: rows of {' and '.join(sorted(x[:8] for x in files))}, and only one file of its own may have played")
    for name, part in all_.items():
        rows = got.get(name, ([], {}))[1]
        if sorted(rows) != list(range(part["sessions"])):
            wrong.append(f"{name}: {len(rows)} of {part['sessions']} sessions are here")
            continue
        if "again" in part:
            both, other = K.twice(got, part)
            if other:
                wrong.append(f"{part['again']}: {other} of {both} sessions came out different on another machine")
            continue
        rows, who, w = [rows[n] for n in sorted(rows)], names_of(cfg, part), best_way(cfg, part)
        arm, fig = lambda r, bot: r["arms"][who.index(bot)], lambda get: K.of_sessions(rows, get)
        nothing = lambda bot: all(arm(r, bot)[k] == v for r in rows for k, v in (("chips", 0), ("ways", [0, 0, 0]), ("forks", 0)))
        if odd := sum(a["odd"] for r in rows for a in r["arms"]):
            wrong.append(f"{name}: {odd} times a bot said something else about its hand than it played")
        if "same" in who and not nothing("same"):
            wrong.append(f"{name}: the file under a second name didn't read exactly 0")
        if part["by"] == "the same":
            figs[name] = nothing("more")
        elif part["kind"] == "attack":
            figs[name] = fig(lambda r: arm(r, "both")["ways"][w] - arm(r, "rival")["ways"][w])
        else:
            a = who[0]
            figs[name], figs[name + " chips"], figs[name + " apart"] = fig(lambda r: arm(r, a)["ways"][w]), fig(lambda r: arm(r, a)["chips"]), fig(lambda r: arm(r, a)["ways"][w] - arm(r, a)["chips"])
    return figs, wrong


def of(cfg, by, tests=(1, 2), **has):
    """The names of the parts that a line of the rule reads."""
    return [n for n, p in all_of(cfg).items() if p["by"] == by and p["test"] in tests and "again" not in p and all(p.get(k) == v for k, v in has.items())]


def over(cfg, figs, by, what="", tests=(1, 2), **has):
    """The mean of these tables, each counting the same."""
    return K.average([figs[n + what] for n in of(cfg, by, tests, **has)])


def weak(cfg, figs, what="", tests=(1, 2)):
    return K.average([over(cfg, figs, k, what, tests) for k in cfg["weak"]])


LINES = (("knows 50", "strong", "strangers who practised with 50 blinds"), ("knows 100", "strong", "strangers who practised with 100, everybody has 50"), ("sixty", "strong", "strangers, everybody has 60"),
         ("uneven strong", "uneven strong", "strangers with a shelf of their own, every seat its own stack"), ("uneven mixed", "uneven mixed", "two weak ones and three such strangers, every seat its own stack"))


def looks(cfg, figs):
    """The exam's look at itself: what failed. Then it says nothing."""
    sick, bad = [], figs["check-bad"]
    if not (bad.z <= -K.CLEAR and bad.low <= cfg["limits"]["weak"]):
        sick.append(f"the bot that is bad for certain wasn't refused ({bad})")
    sick += [f"{c}: the changed moves and the chips are {figs[c + ' apart']} apart" for c in ("check-bad", "check-uneven", "check-strong") if abs(figs[c + " apart"].z) >= 3]
    groups = [(words, over(cfg, figs, by, " apart")) for by, _, words in LINES] + [("the weak tables", weak(cfg, figs, " apart"))]
    return sick + [f"{words}: the ruler and the plain chips of the two bots' own sessions are {f} apart" for words, f in groups if abs(f.z) >= 3]


def judged(cfg, figs):
    """PLAN.md, "The rule". Gives the verdict and the reasons."""
    lim, sick, fails = cfg["limits"], looks(cfg, figs), []
    if no := [n for n in of(cfg, "the same") if not figs[n]]:
        fails.append(f"with 100 or 75 blinds the shelf plays another move than the bot without it ({', '.join(no)}): a fault of the program, not of the book")
    for by, limit, words in LINES:
        if (f := over(cfg, figs, by)).low <= lim[limit]:
            fails.append(f"{words}: {f}, the limit is {lim[limit]:g}, error included")
    for k in cfg["weak"]:
        if (f := over(cfg, figs, k)).low <= lim["weak"]:
            fails.append(f"five of {k}: {f}, the limit is {lim['weak']:g}, error included")
    if (f := over(cfg, figs, "told", tests=(1,))).z <= -2:
        fails.append(f"the bot that is told it sits alone, over all three weak kinds: {f}, two errors or more behind")
    fails += [f"{a}: he wins {figs[a]} more, the limit is {lim[a]:g}, error included" for a in ("fcpa6", "wide-t") if K.too_much(cfg, a, figs[a])]
    wins = {"among strangers who practised with 50 blinds": [over(cfg, figs, "knows 50", tests=(t,)) for t in (1, 2)], "at the weak tables": [weak(cfg, figs, tests=(t,)) for t in (1, 2)]}
    clear = [f"a clear win {k}, in both tests" for k, two in wins.items() if all(f.z >= K.CLEAR for f in two)]
    said = "the exam says nothing" if sick else "don't adopt" if fails or not clear else "passes"
    return said, sick + fails + (clear or ["no clear win: " + "; ".join(f"{k} {a} and {b}" for k, (a, b) in wins.items())])


def read(cfg, got):
    """The page."""
    all_ = parts(cfg, K.small())
    top = ["# DRY RUN on practice cards: no figure here means anything", ""] if K.practice() else []
    figs, wrong = measured(cfg, got, all_)
    if cfg["open"] and not K.practice():
        wrong.append(f"not closed yet: {', '.join(cfg['open'])}")
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", "", *[f"- {w}" for w in wrong]])
    said, why = judged(cfg, figs)
    said = {"passes": "passes: the 50-blind book may go on the shelf, on the owner's word"}.get(said, said)
    hands = lambda names: f"{sum(all_[n]['sessions'] * all_[n]['hands'] for n in names):,}"
    row = lambda words, f, one, two, chips, names: f"| {words} | {hands(names)} | {one} | {two} | **{f}** | {chips} |"
    lines = top + [f"# The exam at 50 blinds: {said}", "", f"Our best bot (`{T.base(cfg)}`{f"; at tables with weak ones `{cfg['chairs']['weak']}`" if cfg["chairs"].get("weak", cfg["base"]) != cfg["base"] else ""}) with two books on its shelf, 100 and 50 blinds, against itself with the first alone. bb/100, one standard error after the ±.", "", *K.played_from(cfg, got), T.reader_changed(got), "",
                   "Why this verdict:", "", *[f"- {w}" for w in why], "", "| Table | Hands a test | Test 1 | Test 2 | Both: the shelf wins more | In plain chips |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for by, _, words in LINES:
        lines.append(row(f"**{words}**", over(cfg, figs, by), over(cfg, figs, by, tests=(1,)), over(cfg, figs, by, tests=(2,)), over(cfg, figs, by, " chips"), of(cfg, by, (1,))))
        for key in ("table", "of") if by == "uneven mixed" else ("table",):
            for x in dict.fromkeys(all_[n][key] for n in of(cfg, by)):
                lines.append(row(f"- `{x}`", over(cfg, figs, by, **{key: x}), over(cfg, figs, by, tests=(1,), **{key: x}), over(cfg, figs, by, tests=(2,), **{key: x}), over(cfg, figs, by, " chips", **{key: x}), of(cfg, by, (1,), **{key: x})))
    lines.append(row("**five weak ones, all three kinds**", weak(cfg, figs), weak(cfg, figs, tests=(1,)), weak(cfg, figs, tests=(2,)), weak(cfg, figs, " chips"), [n for k in cfg["weak"] for n in of(cfg, k, (1,))]))
    lines += [row(f"- `{k}`", over(cfg, figs, k), over(cfg, figs, k, tests=(1,)), over(cfg, figs, k, tests=(2,)), over(cfg, figs, k, " chips"), of(cfg, k, (1,))) for k in cfg["weak"]]
    lines += ["", f"The bot that is told it sits alone, at five weak ones ({hands(of(cfg, 'told')[:1])} hands of each kind; it decides only if it is two errors behind over all three): **{over(cfg, figs, 'told')}**; "
              + ", ".join(f"`{k}` {figs['told-' + k]}" for k in cfg["weak"]) + ".",
              "", f"The attackers win this much more from the shelf: fcpa6 {figs['fcpa6']} (at most {cfg['limits']['fcpa6']:g}), wide-T {figs['wide-t']} (at most {cfg['limits']['wide-t']:g}).", "",
              "With 100 and with 75 blinds: " + ("not one move differed." if all(figs[n] for n in of(cfg, "the same")) else "**moves differed.**"), "",
              "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-uneven", "check-strong")) + "."]
    return "\n".join(lines)


def errors(cfg, got):
    """Of a practice alone: how far one dealt hand is off, by the ruler and by the plain chips, and the seconds a hand. No mean."""
    if not K.practice():
        sys.exit("only of a practice: nobody looks into counted rows before they are read")
    print("| Part | Hands | One hand is off by | In plain chips | Moves that differ in 100 hands | Core seconds a hand |\n| --- | ---: | ---: | ---: | ---: | ---: |")
    for name, part in parts(cfg, K.small()).items():
        rows = list(got.get(name, ([], {}))[1].values())
        if len(rows) > 1 and part["kind"] != "attack":
            n, w = sum(r["hands"] for r in rows), best_way(cfg, part)
            off = lambda k: K.of_sessions(rows, lambda r: k(r["arms"][0])).se * n ** 0.5 / 100
            print(f"| {name} | {n:,} | {off(lambda a: a['ways'][w]):.3f} | {off(lambda a: a['chips']):.3f} | {100 * sum(r['arms'][0]['forks'] for r in rows) / n:.1f} | {sum(r['seconds'] for r in rows) / n:.3f} |")


# --- everything that hangs on the bots, measured in one go ---------------------------------------------------------

LOOKS = ["mwi50-1", "odd50-1", "small-1", "bot-1", "formula-1", "amateur-1", "learned-1", "uneven-{0}-1", "uneven-formula-{0}-1", "uneven-amateur-{1}-1", "same-100-weak", "fcpa6", "wide-t"]


ROOM = 1.25                             # eight sessions know the noise to about a quarter, so the plan reckons with a quarter more than they say


def measure(cfg, sessions, only=()):
    """On practice cards: how far a hand is off, how many moves differ, the seconds a hand. No mean. Gives the noise and the seconds by the kind of table, with some room. A part whose file isn't here is left out."""
    bins, threads, noise, seconds = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), int(os.environ.get("T", 4)), {}, {}
    print("| Part | Hands | One hand is off by, bb | In plain chips | Moves that differ in 100 hands | Core seconds a hand |\n| --- | ---: | ---: | ---: | ---: | ---: |", flush=True)
    for name in only or [x.format(*cfg["with a shelf"]) for x in LOOKS]:
        p = parts(cfg, sessions)[name]
        try:
            K.begin(cfg, [name], bins)
        except K.Waits as why:
            print(f"| {name} | left out: {why} | | | | |", flush=True)
            continue
        B.a_piece(cfg, p, 0, p["sessions"], bins, threads)
        with open(os.path.join(K.rows_at(), f"{name}.0-{p['sessions']}.jsonl"), encoding="utf-8") as f:
            rows = [json.loads(x) for x in f if x.strip()]
        n, w, key = sum(r["hands"] for r in rows), best_way(cfg, p), key_of(cfg, p)
        worth = (lambda r: r["arms"][0]["ways"][w] - r["arms"][1]["ways"][w]) if p["kind"] == "attack" else (lambda r: r["arms"][0]["ways"][w])
        off, chips = (K.of_sessions(rows, x).se * n ** 0.5 / 100 for x in (worth, lambda r: r["arms"][0]["chips"]))
        took = sum(r["seconds"] for r in rows) / n
        noise[key], seconds[key] = max(noise.get(key, 0), round(ROOM * off, 2)), max(seconds.get(key, 0), round(1.2 * took, 3))
        print(f"| {name} | {n:,} | {off:.2f} | {chips:.2f} | {100 * sum(r['arms'][0]['forks'] for r in rows) / n:.1f} | {took:.2f} |", flush=True)
    return noise, seconds


# --- how many hands, how long, how likely a pass is ------------------------------------------------------------

def errors_of(cfg):
    """What a part's error should be, from how far one hand is off."""
    return {n: 100 * cfg["noise"][key_of(cfg, p)] / (p["sessions"] * p["hands"]) ** 0.5 for n, p in parts(cfg).items() if key_of(cfg, p) in cfg["noise"] and "again" not in p}


def made_up(cfg, se, true, rng):
    """The figures of one exam. ``true``: what the shelf truly wins more, by the line of the rule."""
    f = {n: K.Fig(rng.gauss(true.get(all_of(cfg)[n]["by"], 0.0), e), e) for n, e in se.items()}
    f.update({n + " apart": K.Fig(0.0, 1.0) for n in all_of(cfg)})
    f.update({n: True for n in of(cfg, "the same")})
    return {**f, "check-bad": K.Fig(-50.0, 2.0), "check-uneven": K.Fig(0.0, 1.0), "check-strong": K.Fig(0.0, 1.0)}


def chance(cfg, true, tries=2000):
    """How often such a bot passes, and what refuses it most often, by the program that reads the real exam."""
    rng, se, passed, why = random.Random(1), errors_of(cfg), 0, {}
    cfg = {**cfg, "parts": parts(cfg)}
    for _ in range(tries):
        said, reasons = judged(cfg, made_up(cfg, se, true, rng))
        passed += said == "passes"
        for r in {x.split(":")[0] for x in reasons if not x.startswith("a clear win")}:
            why[r] = why.get(r, 0) + 1
    most = max(why, key=why.get) if why else ""
    return passed / tries, f"{most} ({why[most] / tries:.0%})" if why else ""


def sizes(cfg):
    se = {n: K.Fig(0.0, e) for n, e in errors_of(cfg).items()}
    all_ = parts(cfg)
    print("| | Hands a test | One hand is off by | Error in one test | Both tests |\n| --- | ---: | ---: | ---: | ---: |")
    hands = lambda by: sum(all_[n]["sessions"] * all_[n]["hands"] for n in of(cfg, by, (1,)))
    for by, _, words in LINES:
        print(f"| {words} | {hands(by):,} | {' and '.join(f"{x:.2f}" for x in dict.fromkeys(cfg['noise'][key_of(cfg, all_[n])] for n in of(cfg, by)))} bb | {over(cfg, se, by, tests=(1,)).se:.2f} | {over(cfg, se, by).se:.2f} |")
    for k in cfg["weak"]:
        print(f"| five of `{k}` | {hands(k):,} | {cfg['noise']['weak ' + k]:.2f} bb | {over(cfg, se, k, tests=(1,)).se:.2f} | {over(cfg, se, k).se:.2f} |")
    print(f"| the told bot at all three weak kinds | {hands('told'):,} | {' and '.join(f"{cfg['noise']['told ' + k]:.1f}" for k in cfg['weak'])} bb | {over(cfg, se, 'told', tests=(1,)).se:.2f} | |")
    print(f"| all three weak kinds | {sum(map(hands, cfg['weak'])):,} | | {weak(cfg, se, tests=(1,)).se:.2f} | {weak(cfg, se).se:.2f} |")
    for a in ("fcpa6", "wide-t"):
        print(f"| {a} | {hands(a):,} (once) | {cfg['noise'][a]:.1f} bb | {se[a].se:.2f} | |")
    h = {}
    for p in all_.values():
        words = {**{by: w for by, _, w in LINES}, **{k: "five weak ones" for k in cfg["weak"]}, "told": "the told bot at five weak ones", "fcpa6": "the attackers", "wide-t": "the attackers"}.get(p["by"], "looks at itself, 100 and 75 blinds")
        h[words] = h.get(words, 0) + 4 * hours_of(cfg, p)
    print("\n| Part | Core hours |\n| --- | ---: |\n" + "\n".join(f"| {k} | {v:.1f} |" for k, v in h.items()) + f"\n| **all** | **{sum(h.values()):.0f}** |")
    print("\n| Free machines | Hours from the start to the last row |\n| ---: | ---: |\n" + "\n".join(f"| {n} | {max(x for x, _ in machines(cfg, n)):.1f} |" for n in (17, 16, 12, 8)))
    usual = {"knows 50": 1.5, "knows 100": 1.0, "sixty": 1.0, "uneven strong": 0.7, "uneven mixed": 0.4, "formula": 0.0, "amateur": 1.5, "learned": 2.0, "told": 1.0, "fcpa6": -20.0, "wide-t": -50.0}
    print("\n| It truly wins this much more, bb/100 | Chance of a pass | What refuses it most often |\n| --- | ---: | --- |")
    for words, x in (("**as I guess it**: " + ", ".join(f"{k} {v:+g}" for k, v in list(usual.items())[:9]), {}), *((f"the same, `formula` {v:+g}", {"formula": v}) for v in (0.5, -0.5, -1.0, -1.5, -2.0)),
                     *((f"the same, strangers who practised with 50 {v:+g}", {"knows 50": v}) for v in (1.0, 0.75, 0.5)), ("the same, uneven stacks level", {"uneven strong": 0.0, "uneven mixed": 0.0}), ("nothing anywhere", dict.fromkeys(usual, 0.0))):
        p, why = chance(cfg, {**usual, **x})
        print(f"| {words} | {p:.0%} | {why} |")


for name_, own_ in {**OWN, "KIT": KIT, "READERS": READERS, "bots": bots, "words_of": words_of, "called": called, "parts": parts, "names_of": names_of, "key_of": key_of, "hours_of": hours_of, "needs": needs, "line": line, "machines": machines, "ways": ways,
                    "best_way": best_way, "command": command, "load": load, "missing": missing, "checked": checked, "differs": lambda cfg, rows: False, "sitting": lambda cfg: [], "typed": lambda cfg, words: None}.items():
    for module in (T, B, K):
        if hasattr(module, name_) and not (name_ == "load" and module is K):
            setattr(module, name_, own_)
B.P.missing = missing


if __name__ == "__main__":
    os.environ["W"] = os.environ.get("W") or os.path.expanduser("~/exam-50")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    os.makedirs(K.work(), exist_ok=True)
    mine = os.environ.get("SETTINGS") or os.path.join(HERE, "settings.json")
    if what == "open":
        print("still open: " + ("; ".join(still_open(K.settings())) or "nothing"))
    elif what == "close":
        with open(mine, encoding="utf-8") as f_:
            B.write(close(json.load(f_)), mine)
        with open(os.path.join(HERE, "free.sh"), "w", encoding="utf-8") as f_:
            f_.write(start_script())
        print("closed. Now one commit, and its start text: exam50.py start COMMIT BRANCH ..")
    elif what == "names":
        clean, cfg_ = lambda s: s.replace(os.path.expanduser("~"), "~").replace(K.work(), "{W}"), K.settings()
        all_bots = bots(cfg_)
        print(f"our best bot:\n{clean(all_bots['rival'])}\n\nthe same with two books:\n{clean(all_bots['both'])}")
        for b_ in sorted({v for k, v in cfg_["chairs"].items() if k != "about"} - {cfg_["base"]}):
            other_ = bots({**cfg_, "base": b_})
            print(f"\nat tables with weak ones, {b_}:\n{clean(other_['rival'])}\n\nthe same with two books:\n{clean(other_['both'])}")
        for name_ in cfg_["shelves"]:
            if name_ != "about":
                print(f"\nthe list {name_}:\n{clean(open(shelf(cfg_, name_)).read())}", end="")
    elif what == "sizes":
        sizes(K.settings())
    elif what == "read":
        cfg_ = K.settings()
        print(read(cfg_, load(cfg_)))
    elif what == "errors":
        errors(K.settings(), load(K.settings()))
    elif what == "start" and rest:
        print(start_text(K.settings(), K.git("rev-parse", rest[0]), rest[1:]))
    elif what == "closed":
        checked(K.settings())
        print("closed")
    elif what == "measure":
        os.environ.update(PRACTICE="1", W=os.path.join(K.work(), "measure"))
        os.makedirs(K.work(), exist_ok=True)
        for x in ("cards", "B"):        # what the exams before have made; every file is checked before it plays
            if (there := next((os.path.join(w, x) for w in map(os.path.expanduser, ("~/exam-50", "~/told-exam", "~/braver-exam", "~/thinker-exam")) if os.path.isdir(os.path.join(w, x))), None)) and not os.path.lexists(to := os.path.join(K.work(), x)):
                os.symlink(os.path.realpath(there), to)
        found = measure(K.settings(), int(rest[0]) if rest else 8, rest[1:])
        with open(mine, encoding="utf-8") as f_:
            now = json.load(f_)
        if not os.environ.get("LOOK"):      # the noise only ever goes up, the seconds become what they are
            B.write({**now, "noise": {**now["noise"], **{k: max(now["noise"].get(k, 0), v) for k, v in found[0].items()}}, "seconds": {**now["seconds"], **found[1]}}, mine)
            print("written into the settings, the seconds with a fifth on top")
    elif what == "free" and rest:
        K.play(K.settings(), rest)
    elif what in ("machine", "help") and len(rest) == 1:
        cfg_, (i_, n_) = K.settings(), map(int, rest[0].split("/"))
        B.numbered(i_, n_)
        left, died_ = T.turns(cfg_, i_, n_, what == "machine")
        if what == "help":
            whole_ = T.nothing_missing(cfg_, i_, n_)
            K.say("NOTHING IS MISSING on any branch" if whole_ else f"nothing is left that this machine can play{': ' + ', '.join(left) + ' waits for a file' if left else ''}")
            sys.exit(0 if whole_ else 4)
        if died_:       # free.sh makes the headline of it
            with open(os.path.join(K.work(), "crashed.txt"), "w") as f_:
                f_.write(", ".join(died_) + (f". And {', '.join(left)} waits for a file" if left else ""))
            sys.exit(3)
        if left:
            K.say(f"DONE BUT FOR {', '.join(left)}: the same command again when the file is here")
            sys.exit(4)
        K.say(f"machine {rest[0]}: ALL DONE")
    elif what == "files" and len(rest) == 1:
        B.right_files(K.settings(), *map(int, rest[0].split("/")))
    elif what == "machines" and len(rest) == 1:
        cfg_ = K.settings()
        for i, (h, work) in enumerate(machines(cfg_, int(rest[0])), 1):
            print(f"{i}/{rest[0]}: {h:.2f} hours, files {' '.join(B.files_for(cfg_, work))}: " + ", ".join(name + ("" if share == "1/1" else f" {share}") for name, share in work))
    elif what == "pack":
        K.pack()
    elif what == "collect" and rest:
        B.collect(K.settings(), rest)
    elif what == "missing" and len(rest) == 1:
        print(missing(K, K.settings(), rest[0]))
    elif what == "plan":
        K.plan(K.settings())
    else:
        sys.exit(__doc__)
