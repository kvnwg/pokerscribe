"""THE PIECES' EXAM (PLAN.md): our best bot `next`, and the same bot with every piece that has passed its own test. Standard library only.

    pieces.py open                      # what is still open before the first counted hand
    pieces.py names                     # all bots word for word, as the engine gets them, and where each word of "pieces" went
    pieces.py try                       # after the words are in and the engine is built: a few practice hands at every kind of table. It says only that everything ran
    pieces.py measure [SESSIONS] [PART ..]   # on practice cards: noise, seconds and moves that differ, never a mean. Writes them into the settings
    pieces.py sizes                     # PLAN.md's tables: hands, errors, hours, and how likely a pass is
    pieces.py close                     # on the day: checks everything but the choice of the words, and closes the settings and free.sh. Then one commit
    pieces.py start COMMIT BRANCH ..    # the one text that starts all machines
    pieces.py read                      # the page with the verdict, once, when every row is there. It says nothing before
    pieces.py plan | errors | free PART .. | machines 17 | machine 3/17 | help 3/17 | files 3/17 | collect BRANCH .. | missing FROM | pack | closed      # as ../told/told.py says

It is told.py with other tables, other bots and another rule: who plays which piece, the pushes, the helping, the files and the ruler are that program's, word for word. PRACTICE=1 plays practice cards,
SMALL=2 sessions a part."""
import ast
import hashlib
import importlib.util
import json
import math
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOLD = os.path.normpath(os.path.join(HERE, "..", "told"))
_spec = importlib.util.spec_from_file_location("pieces_told", os.path.join(TOLD, "told.py"))
T = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T)
B, K = T.B, T.K
ME = "docs/research/runs/exam/pieces"
KIT = [os.path.join(HERE, "pieces.py"), os.path.join(HERE, "settings.json"), *T.KIT]
READERS = [os.path.join(HERE, "pieces.py"), *T.READERS]
B.SIZES["four-flopturn"] = "1.3 GB"
B.SIZES.update(near="0.23 GB", elder="0.18 GB", other="0.05 GB", coarse="0.12 GB")
FAR = T.FAR
CLOCKS = 6          # so many machines ask the clock before they play


# --- the words of the pieces ---------------------------------------------------------------------------

# Where a word stands in the bot's name. A word that isn't here is refused: then somebody has to say here where it belongs.
IN_THE_THINKING = ("adviser", "adviser-plays", "adviser-lead", "adviser-least", "adviser-streets", "adviser-salt", "adviser-when", "adviser-form", "adviser-and", "lean", "lean-on", "lean-streets", "lean-known", "lean-when", "many", "more-turn", "more-river")
IN_THE_COUNCIL = ("doubles", "deals", "margin", "fits")
INSTEAD = {"fits": "fits=10:0.2"}      # a word that takes the place of the one in next's council. The council of 30 December doesn't have it
OTHER_BOOKS = ("doubles",)          # with these the two bots don't keep the same books
FILES = ("adviser", "adviser-and", "lean-on")  # their value is a file's name in the settings
AGAIN = ("adviser-and", "lean-on")  # these may come again, once for each file
IN_FRONT = ("gear",)


def line_of(cfg):
    """The one line of settings.json. In a practice without it, the practice's."""
    return cfg["pieces"].strip() or (cfg["practice pieces"] if K.practice() else "")


def words_in(line):
    """[(word, value)] of the line, in its order."""
    out = []
    for x in line.split():
        word, sign, value = x.partition("=")
        if not sign or not value or word not in (*IN_THE_THINKING, *IN_THE_COUNCIL, *IN_FRONT):
            sys.exit(f"{x}: no piece that this exam knows. There are {', '.join((*IN_THE_THINKING, *IN_THE_COUNCIL, *IN_FRONT))}, each as WORD=VALUE")
        if word in dict(out) and word not in AGAIN or (word, value) in out:
            sys.exit(f"{word}= stands twice in the line")
        if re.search(r"[|,@{}~]", value) or word not in ("gear", "fits") and re.search(r"[&:=?]", value) or word == "fits" and not re.fullmatch(r"\d+(\.\d+)?:\d+(\.\d+)?", value) or ":" in value and word != "fits" or value.startswith("/"):
            sys.exit(f"{x}: a sign that would end the word in the bot's name. A file is named by its name in the settings, not by its path")
        out.append((word, value))
    if any(w.startswith("adviser-") for w, _ in out) and "adviser" not in dict(out):
        sys.exit("a word about the adviser, and no adviser=")
    if any(w.startswith("lean-") for w, _ in out) and "lean" not in dict(out):
        sys.exit("a word about leaning, and no lean=")
    return out


def advisers(cfg):
    """The files that are asked beside ours, by their names in the settings."""
    words = words_in(line_of(cfg))
    names = list(dict.fromkeys(v for w, v in words if w in FILES))
    for name in names:
        if name not in cfg["files"]:
            sys.exit(f"adviser={name}: no file of this name stands in the settings (\"files\")")
    if len({v for w, v in words if w.startswith("adviser") and w in FILES}) < sum(w.startswith("adviser") and w in FILES for w, _ in words):
        sys.exit("a file is asked twice")
    return names


def case_of(cfg):
    """Which of the three exams it is (PLAN.md, "Three cases"): ``a``: the council changes, ``b``: the thinking alone, ``both``."""
    words = {w for w, _ in words_in(line_of(cfg))}
    council = words & set(IN_THE_COUNCIL) - set(OTHER_BOOKS)
    return "b" if not council else "both" if words - set(IN_THE_COUNCIL) else "a"


def chosen(cfg, word=None):
    """The settings with the sizes, the noise and the seconds of the case that the line makes."""
    mine = cfg.get("by case", {}).get(case_of(cfg), {})
    return {**cfg, **{k: {**cfg[k], **mine.get(k, {})} for k in ("sessions", "noise", "seconds")}}


def place_in(word, value):
    """What stands in the bot's name for a word's value: a file has a place of its own, {FILE_ITS_NAME}."""
    return "{FILE_%s}" % value.replace("-", "_") if word in FILES else value


def with_pieces(name, words):
    """The bot's name with its places open, and these words in it."""
    def once(was, now, name):
        if name.count(was) != 1:
            sys.exit(f"the bot's name has {was!r} {name.count(was)} times and not once, so nobody knows where a piece belongs")
        return name.replace(was, now)
    for word, value in words:
        if word in IN_FRONT:
            name = once("both:", f"both:{word}={value}:", name)
        elif word in INSTEAD:
            name = once(f"&{INSTEAD[word]}&", f"&{word}={value}&", name)
        elif word in IN_THE_COUNCIL:
            if re.search(rf"[&?]{word}=", name):
                sys.exit(f"{word}= stands in the bot's name already")
            name = once("|over:", f"&{word}={value}|over:", name)
        else:
            name = once("@patched:", f"&{word}={place_in(word, value)}@patched:", name)
    return name


def without(name, words):
    """The same name, the words taken out again: it has to be the bot that it was made from, letter for letter."""
    for word, value in words:
        if word in INSTEAD:
            name = name.replace(f"&{word}={value}&", f"&{INSTEAD[word]}&", 1)
            continue
        name = name.replace(f"{word}={value}:" if word in IN_FRONT else f"&{word}={place_in(word, value)}", "", 1)
    return name


# --- who sits ----------------------------------------------------------------------------------------

def base_of(cfg, part):
    """Whose name is in both chairs of a part: next, or, where weak players sit and the old ruler prices them, the best bot of 30 December (PLAN.md, Who sits)."""
    return "B" if part["kind"] in ("weak", "mixed") and not part.get("priced") else "next"


def bots(cfg, base="next"):
    """Everybody word for word. ``rival``: the bot of ours without the pieces. ``both``: with them. ``bare``: with them but without the second file, for the enemy who holds both. ``more``: what the
    second wins more than the first. Where the pieces leave the council alone the two keep the same books, so both judge the same hands (``more:``); else each plays an evening of its own (``apart:``)."""
    said, was, words = T.pieces_of_name(cfg), cfg["bots"][base]["name"], words_in(line_of(cfg))
    said.update({"FILE_" + x.replace("-", "_"): "{}?tables={}".format(*K.place_of(cfg, x)) for x in advisers(cfg)})
    fill = lambda name: re.sub(r"\{(\w+)\}", lambda m: said[m[1]], name)
    old, new = fill(was), fill(with_pieces(was, words))
    bare = fill(with_pieces(was, [x for x in words if not x[0].startswith(("adviser", "lean"))]))
    how = "apart" if any(w in OTHER_BOOKS for w, _ in words) else "more"
    council = fill(cfg["bots"]["next"]["name"]).split("|over:")[0]
    on = council[council.index("council:"):]
    for x in ("&ahead=12:2", "&trust=10:0.2"):
        if on.count(x) != 1:
            sys.exit(f"next's name doesn't have {x} once, so nobody knows its council without the plan")
        on = on.replace(x, "")
    dice = old.replace("&salt=1&", "&salt=2&")
    if dice == old:
        sys.exit("next's name doesn't have salt=1, so nobody can throw other dice for it")
    return {"on": on, "file or council": f"more:file:{'blueprint:' + said['FILE']} than {on}", "other dice": f"more:{dice} than {old}",
            "file": "blueprint:" + said["FILE"], "rival": old, "both": new, "bare": bare, "more": f"{how}:{new} than {old}", "same": "same", "thinker": "player:think:" + said["FILE"],
            "minds": "over:" + fill(cfg["bots"]["next"]["name"]).split("|over:")[1]}


# --- the tables --------------------------------------------------------------------------------------

STRONG = ("small", "second", "bot", "think")


def parts(cfg, small=None):
    """Every part. ``by``: which line of the rule reads it. ``shown``: it stands on the page and decides nothing. ``priced``: the ruler with new deals (PLAN.md, "The ruler for the weak tables");
    ``plain``: the same two bots by themselves in plain chips."""
    out, s, priced = {}, cfg["sessions"], {"priced": True} if case_of(cfg) != "b" else {}

    def add(name, place, from_=0, **x):
        out[name] = {"name": name, "place": place, "from": from_ * FAR, "hands": cfg["session"], "test": 1, "first": True, **x}

    for test in (1, 2):
        at = 10 * (test - 1)
        for k, t in enumerate(STRONG):
            add(f"{t}-{test}", at + k, kind="strong", by="strong", table=t, test=test, sessions=s[f"strong {t}"])
        for k, kind in enumerate(cfg["weak"]):
            add(f"{kind}-{test}", at + 4 + k, kind="weak", by=kind, table=kind, of=kind, test=test, sessions=s[f"weak {kind}"], **priced)
            for n in (2, 3):
                t = cfg["strangers"][(k + n) % 3]
                add(f"{kind}-{n}-{t}-{test}", at + 7, 10 * n + k, kind="mixed", by="mixed", weak=n, of=kind, table=t, test=test, sessions=s["mixed"], **priced)
    for k, a in enumerate(("fcpa6", "wide-t")):
        add(a, 20, k, kind="attack", by=a, table=a, sessions=s[a], hands=cfg["attack session"])
    for i, (name, n, of, t) in enumerate((("check-bad", 3, "amateur", "small"), ("check-mixed", 2, "formula", "second"), ("check-strong", 0, None, "bot"))):
        add(name, 21 + i, kind="check", by="itself", weak=n, of=of, table=t, sessions=s["chips"])
    for k, kind in enumerate(cfg["weak"]):
        if priced:          # the same evenings as the first test's, in plain chips
            add(f"chips-{kind}", 4 + k, kind="plain", by="chips", table=kind, of=kind, sessions=s["plain"], priced=True, plain=True)
        else:
            add(f"next-{kind}", 24 + k, kind="shown", by="shown", table=kind, of=kind, sessions=s["shown"], shown=True, priced=True)
    if priced:
        add("check-ruler", 24, kind="ruler", by="itself", table="learned", of="learned", sessions=s["ruler"], priced=True, bots="file or council")
        add("check-ruler-chips", 24, kind="ruler chips", by="itself", table="learned", of="learned", sessions=s["ruler chips"], priced=True, plain=True, bots="file or council")
        for k, kind in enumerate(cfg["weak"]):
            add(f"check-dice-{kind}", 25 + k, kind="dice", by="dice", table=kind, of=kind, sessions=s["dice"], priced=True, bots="other dice")
    for name in cfg["again"]:
        out["again-" + name] = {**out[name], "name": "again-" + name, "again": name, "sessions": s["again"]}
    return {k: {**p, "sessions": min(small, p["sessions"]) if small else p["sessions"]} for k, p in out.items()}


def names_of(cfg, part):
    if part.get("priced"):      # two bots and nobody beside them. Two that are one read exactly 0 in the engine's own tests
        return [part.get("bots", "more")]
    return _names_of(cfg, part)


def _names_of(cfg, part):
    """The bots of a part, in the order of the rows. ``same``: the file under a second name, which must read exactly 0; not at the strong tables, where the engine plays other last cards for two in one chair alone. For an attacker the bots by themselves."""
    return {"attack": ["both", "rival"] + ["bare"] * bool(advisers(cfg)), "check": ["thinker"], "strong": ["more"]}.get(part["kind"], ["more", "same"])


def key_of(cfg, p):
    """The kind of table, as the settings call it for its noise and its seconds."""
    return {"check": "chips", "attack": p["table"], "strong": f"strong {p['table']}", "weak": f"weak {p.get('of')}", "mixed": "mixed", "shown": f"shown {p.get('of')}", "plain": f"plain {p.get('of')}", "dice": f"dice {p.get('of')}"}.get(p["kind"], p["kind"])


def hours_of(cfg, p):
    """How long a part takes on one free machine with 4 cores."""
    return p["sessions"] * p["hands"] * cfg["seconds"][key_of(cfg, p)] / 3600 / 4


def needs(cfg, p):
    """The files of a part."""
    table = [p["table"]] if p["table"] in cfg["files"] else []
    return list(dict.fromkeys([cfg["file"], *table, *([] if p["kind"] == "check" else ["patch"]), *([] if p["kind"] in ("check", "ruler", "ruler chips", "dice") else advisers(cfg))]))


def line(cfg):
    """Every part that decides something, in one line for the machines: first what needs the outside bot's file, then the two other strangers, then the rest, so that each file lies on few machines."""
    place = lambda p: next((i for i, f in enumerate(("bot", "second", "small")) if f == p["table"]), 3)
    return {p["name"]: p for p in sorted((p for p in parts(cfg, K.small()).values() if "shown" not in p), key=lambda p: (place(p), "again" not in p))}


def machines(cfg, n, left_out=()):
    shown = sum(K.hours_of(cfg, p) for p in parts(cfg, K.small()).values() if "shown" in p) / n
    load, work = K.dealt(cfg, {k: p for k, p in line(cfg).items() if not set(needs(cfg, p)) & set(left_out)}, n, [K.SETUP + shown] * n)
    return list(zip(load, work))


def ways(cfg, part):
    """A check is asked as the tables that it looks like: ``all`` opens the players' books, and nobody looks into the weak ones of a counted table."""
    kind = ("mixed" if part.get("weak") else "strong") if part["kind"] == "check" else part["kind"]
    return cfg["ways"]["weak" if part.get("priced") else kind]


def best_way(cfg, part):
    return max(K.WAYS.index(w) for w in ways(cfg, part).split(","))


def command(cfg, part, first, count, seeds, prog, threads):
    all_, t, kind = bots(cfg, base_of(cfg, part)), part["table"], part["kind"]
    table = t
    if t == "think":        # five of ours, solving on every street as our own chair does without the pieces, their council shut, as among five of its kind
        table = "minds:" + all_["minds"]
    elif t in cfg["files"]:
        at, cards = K.place_of(cfg, t)
        who = f"plcp:{at}?tables={cards}" if at.endswith(".plcp") else f"blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1"
        table = f"mixed:{part['weak']}:{part['of']}:{who}" if part.get("weak") else "strong:" + who
    more = {"--whole-from": None if kind == "check" else cfg["whole_from"].get(part.get("of") or t, cfg["whole_from"]["elsewhere"]), "--each": "no", "--rivers": cfg["rivers"].get(kind), "--own-parts": cfg["own parts"].get(kind), "--last-cards": cfg["last cards"].get(kind)}
    if part.get("priced"):
        more = {"--each": "no", "--price-on": all_["on"], "--deals": 0 if part.get("plain") else cfg["deals of a price"]}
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
    all_, out, late = parts(cfg, K.small()), [], []
    for x in B._missing(kit, cfg, from_).splitlines():
        m = re.fullmatch(r'EXAM=\S* PART="(\S+)" (SHARE=\S+) bash \S+', x)
        (late if m and "shown" in all_[m[1]] else out).append(f"{m[2]} python3 {ME}/pieces.py free {m[1]}" if m else x)
    if not any("SHARE=" in x for x in out):
        out = ["nothing is missing"]
    return "\n".join(out + (["and of what is only shown and decides nothing:", *late] if late else []))


_a_piece = B.a_piece


def a_piece(cfg, part, first, count, bins, threads):
    """The kit's. A bot with two gears makes the engine write one line more at the end, how often each gear thought, and that is no session: it is taken out, so that the rows are sessions alone."""
    _a_piece(cfg, part, first, count, bins, threads)
    at = os.path.join(K.rows_at(), f"{part['name']}.{first}-{count}.jsonl")
    with open(at, encoding="utf-8") as f:
        lines = f.read().splitlines(True)
    if len(kept := [x for x in lines if x.strip() and "number" in json.loads(x)]) < len(lines):
        with open(at + ".new", "w", encoding="utf-8") as f:
            f.writelines(kept)
        os.replace(at + ".new", at)


# --- the clock -------------------------------------------------------------------------------------------

_my_list, _turns = T.my_list, T.turns


def clock(cfg, i, n):
    """The first machines ask both bots the same moves, one after the other, before anything else runs there. Seconds only. It stops nothing: without it the page says so."""
    to, prog = os.path.join(K.work(), "clock.txt"), os.path.join(os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), "examples/whole_clock")
    t = next((x for x in ("second", "small") if os.path.exists(K.place_of(cfg, x)[0])), None)
    if i > min(CLOCKS, n) or os.path.exists(to) or not t or not os.path.exists(prog):
        return
    try:
        K.begin(cfg, [f"{t}-1"], os.path.dirname(os.path.dirname(prog)))
    except K.Waits:
        return
    at, cards = K.place_of(cfg, t)
    seed = (cfg["practice"] if K.practice() else cfg["judging"])["deals"] + (0 if K.practice() else 29)
    K.say("the clock: both bots, the same moves, nothing beside them")
    out = subprocess.run([prog, f"strong:blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1", str(cfg["clock sessions"]), str(seed * 100 + i), "60", bots(cfg)["rival"], bots(cfg)["both"]],
                         capture_output=True, text=True, env={**os.environ, "RAYON_NUM_THREADS": os.environ.get("T", "4")})
    with open(to, "w", encoding="utf-8") as f:
        f.write(out.stdout if out.returncode == 0 else f"the clock didn't run: {out.stderr[-200:]}\n")


def my_list(cfg, i):
    """The machine's list, and what its clock said."""
    at = os.path.join(K.work(), "clock.txt")
    return {**_my_list(cfg, i), **({"clock": open(at, encoding="utf-8").read()} if os.path.exists(at) else {})}


def turns(cfg, i, n, own_only):
    if own_only:
        clock(cfg, i, n)
    return _turns(cfg, i, n, own_only)


def clocks(cfg):
    """What the machines' clocks said, from their lists beside the rows."""
    folder, out = os.path.join(HERE, K.of_exam("rows" + ("-practice" if K.practice() else ""))), []
    for i in range(1, CLOCKS + 1):
        if os.path.exists(at := os.path.join(folder, T.list_name(i))):
            with open(at, encoding="utf-8") as f:
                if x := json.load(f).get("clock"):
                    out.append((i, x))
    return out


def collect(cfg, branches):
    """The rows, and the lists with the clocks, which the kit's own collecting leaves behind."""
    B.collect(cfg, branches)
    folder = os.path.join(HERE, K.of_exam("rows" + ("-practice" if K.practice() else "")))
    for i, b in enumerate(branches[:CLOCKS], 1):
        K.git("fetch", "-q", os.environ.get("REMOTE") or "origin", f"refs/heads/{b}")
        if said := K.git("show", f"FETCH_HEAD:{os.path.relpath(folder, K.ROOT)}/{T.list_name(i)}"):
            with open(os.path.join(folder, T.list_name(i)), "w", encoding="utf-8") as f:
                f.write(said + "\n")


# --- before the first hand --------------------------------------------------------------------------------

def the_app(app=None):
    """The constants of app/play/bots.py."""
    said = {}
    with open(app or os.path.join(K.ROOT, "app/play/bots.py"), encoding="utf-8") as f:
        for x in ast.parse(f.read()).body:
            if isinstance(x, ast.Assign):
                for to, value in zip(x.targets[0].elts, x.value.elts) if isinstance(x.targets[0], ast.Tuple) and isinstance(x.value, ast.Tuple) else [(x.targets[0], x.value)]:
                    if isinstance(to, ast.Name) and isinstance(value, ast.Constant):
                        said[to.id] = value.value
    return said


def right_base(cfg, app=None):
    """Both bots of ours are, word for word, those that the app plays: next where no second one of ours sits (``ALONE``), B where one may (``COUNCIL``). And their frozen pages have those names."""
    said = the_app(app)
    wrong = lambda b, why: sys.exit(f"{b} isn't the bot that the app plays, so nobody is held against it: {why}")
    if no := [k for k in ("BOTH", "GUESS", "ALONE", "COUNCIL", "SEARCH", "REST", "PATCHED", "READ", "MEND_FROM") if k not in said]:
        wrong("next", f"app/play/bots.py has no {', '.join(no)} any more. Look at right_base in pieces.py")
    file, mend = "FILE?tables=DIR&{}&map=1".format, "MEND?{}".format
    here = lambda b: re.sub(r"\{(\w+)\}", lambda m: {"COUNCIL": cfg["council"], "SEARCH": cfg["searchers"]["D"]["search"], "FILE": file("read=" + cfg["read"]), "MEND": mend(f"from={cfg['patch from']:g}")}[m[1]], cfg["bots"][b]["name"])
    f, m = file(said["READ"]), mend(said["MEND_FROM"])
    there = {"next": f"{said['BOTH']}{said['GUESS']}council:{f}&patch={m}&{said['ALONE']}|over:{said['SEARCH']}&{said['REST']}@{said['PATCHED']}blueprint:{f}|{m}",
             "B": f"{said['BOTH']}council:{f}&patch={m}&{said['COUNCIL']}|over:{said['SEARCH']}@{said['PATCHED']}blueprint:{f}|{m}"}
    for b in ("next", "B"):
        if here(b) != there[b]:
            wrong(b, f"app/play/bots.py plays\n{there[b]}\nand here sits\n{here(b)}")
        with open(os.path.join(HERE, cfg["bots"][b]["page"]), encoding="utf-8") as g:
            if here(b) not in g.read().splitlines():
                wrong(b, f"{cfg['bots'][b]['page']} doesn't have its whole name")


def right_pieces(cfg):
    """The one line that somebody typed: every word is known, stands once, and nothing else in the name moves. The second file sits at no table. The engine knows the words."""
    words = words_in(cfg["pieces"])
    if not words:
        sys.exit('"pieces" is empty: nobody has said yet what passed')
    for b in ("next", "B") if case_of(cfg) == "b" else ("next",):
        name = with_pieces(cfg["bots"][b]["name"], words)
        if without(name, words) != cfg["bots"][b]["name"]:
            sys.exit(f"without its pieces the new bot isn't {b} any more: {name}")
    for name in advisers(cfg):
        sha = cfg["files"][name]["sha256"]
        if at := [t for t in cfg["strangers"] if sha in (cfg["files"][t]["sha256"], *cfg["other forms"].get(t, []))]:
            sys.exit(f"NOT PLAYED: our bot would carry the file of somebody who sits at a counted table: {', '.join(at)}")
        if name == cfg["file"]:
            sys.exit("the second file is our own: two files that are one always agree")
    src = lambda path: "".join(open(os.path.join(K.ROOT, "engine/crates", path), encoding="utf-8").read() if os.path.exists(os.path.join(K.ROOT, "engine/crates", path)) else "" for path in path)
    code = {**dict.fromkeys(IN_THE_THINKING, ("search/src/over.rs", "search/src/adviser.rs")), **dict.fromkeys(IN_THE_COUNCIL, ("council/src/agent.rs", "council/src/models.rs")), "gear": ("search/src/gears.rs", "search/src/both.rs")}
    code.update({w: ("search/src/lean.rs", "search/src/over.rs") for w in IN_THE_THINKING if w.startswith("lean")})
    for word, _ in words:
        if f'"{word.removeprefix("adviser-").removeprefix("lean-")}"' not in src(code[word]) and f"{word}=" not in src(code[word]):
            sys.exit(f"the engine of this commit doesn't know {word}=: the pieces' engine has to come first")


def still_open(cfg):
    out = [x for x in cfg["open"] if x not in ("the pieces", "the seeds", "close")]
    if not cfg["pieces"].strip():
        out.append("the pieces")
    if not cfg["judging"]:
        out.append("the seeds")
    if no := [k for k, f in cfg["files"].items() if not re.fullmatch("[0-9a-f]{64}", f.get("sha256") or "")]:
        out.append("the files' sha256s: " + ", ".join(no))
    if no := sorted({key_of(cfg, p) for p in parts(cfg).values()} - set(cfg["seconds"])):
        out.append("the seconds of " + ", ".join(no))
    return out


def tried(cfg):
    """What `try` writes down when everything ran: which words, on which engine."""
    return {"pieces": cfg["pieces"], "engine": K.made_by(cfg)["engine"]}


def close(cfg, app=None):
    """The settings are closed: both bots are ours, the words are right and have been tried on this very engine, and nothing is open."""
    right_base(cfg, app)
    if left := still_open(chosen(cfg)):
        sys.exit("still open: " + "; ".join(left))
    right_pieces(cfg)
    if {k: v for k, v in (cfg.get("tried") or {}).items() if k in tried(cfg)} != tried(cfg):
        sys.exit("these words haven't been tried on this engine: build it, pieces.py try, and then close")
    if left := cfg["tried"].get("not tried"):
        sys.exit(f"tried, but for want of a file not at {', '.join(left)}: once more on a machine that has all files")
    if tried(cfg)["engine"].endswith("+"):
        sys.exit("the engine has changes that aren't committed")
    return {**cfg, "open": []}


def checked(cfg):
    if cfg["open"]:
        sys.exit(f"the exam isn't closed: {', '.join(cfg['open'])}. pieces.py close, then one commit")
    if left := still_open(cfg):
        sys.exit("still open: " + "; ".join(left))
    right_pieces(cfg)


def start_script():
    """free.sh: the told exam's own, as it is on the day, with this folder's names. So whatever is mended there is mended here."""
    with open(os.path.join(TOLD, "free.sh"), encoding="utf-8") as f:
        said = f.read()
    for was, now in (("docs/research/runs/exam/told", ME), ("told.py", "pieces.py"), ("told-exam", "pieces-exam"), ("TOLD EXAM", "PIECES' EXAM"), ("# The told exam on one", "# The pieces' exam on one"),
                     ("# It builds the engine,", "# ../told/free.sh with this folder's names, made by pieces.py. It builds the engine,"), ("--example forks", "--example forks && cargo build --release -p exam --example whole_clock"),
                     ('KIT="engine ', 'KIT="engine docs/research/runs/exam/told/told.py '), ("for old in ", 'for old in "$HOME/told-exam" ')):
        if was not in said:
            sys.exit(f"the told exam's free.sh has changed: {was!r} isn't in it any more. Look at start_script in pieces.py")
        said = said.replace(was, now)
    return said


def start_text(cfg, commit_, branches):
    """The one text for all machines. Files that no bot of this line and no table uses aren't in it."""
    asked = {x for p in line(cfg).values() for x in needs(cfg, p)}
    return T.start_text({**cfg, "files": {k: v for k, v in cfg["files"].items() if k in asked}}, commit_, branches).replace("~/told-exam", "~/pieces-exam")


# --- reading ---------------------------------------------------------------------------------------------

MENDED = ("check-bad", "check-mixed")      # the closed kit couldn't play them (PLAN.md, "Mended while the exam was played"); they alone may come from the mended commit


def mended_commit():
    """The one commit that may have played these two, or None. It can't name itself, so it stands in a file that came one commit later."""
    at = os.path.join(HERE, "mended.json")
    if not os.path.exists(at):
        return None
    with open(at, encoding="utf-8") as f:
        return json.load(f)["commit"]


def not_mended(got):
    return {name: x for name, x in got.items() if name not in MENDED}


def measured(cfg, got, all_):
    """The figures, and what is wrong with the rows."""
    figs, wrong = {}, []
    without = lambda parts_: [{k: v for k, v in h.items() if k != "files"} for hs, _ in parts_.values() for h in hs]
    heads, two = without(not_mended(got)), without({n: x for n, x in got.items() if n in MENDED})
    if any(h != heads[0] for h in heads) or heads and any(h not in (heads[0], {**heads[0], "commit": mended_commit()}) for h in two):
        wrong.append("the rows were made with different settings or engines")
    if heads and heads[0]["settings"] != K.made_by(cfg)["settings"]:
        wrong.append("the rows were made with other settings than these")
    for name, files in K.played_with(got).items():
        if len(files) > 1 or files - {cfg["files"][name]["sha256"]}:
            wrong.append(f"{name}: rows of {' and '.join(sorted(x[:8] for x in files))}, and only one file of its own may have played")
    for name, part in all_.items():
        rows = got.get(name, ([], {}))[1]
        if sorted(rows) != list(range(part["sessions"])):
            if "shown" not in part:
                wrong.append(f"{name}: {len(rows)} of {part['sessions']} sessions are here")
            continue
        if "again" in part:
            both, other = K.twice(got, part)
            if other:
                wrong.append(f"{part['again']}: {other} of {both} sessions came out different on another machine")
            continue
        rows, who, w = [rows[n] for n in sorted(rows)], names_of(cfg, part), best_way(cfg, part)
        arm, fig = lambda r, bot: r["arms"][who.index(bot)], lambda get: K.of_sessions(rows, get)
        if odd := sum(a["odd"] for r in rows for a in r["arms"]):
            wrong.append(f"{name}: {odd} times a bot said something else about its hand than it played")
        if "same" in who and any(arm(r, "same")[k] != v for r in rows for k, v in (("chips", 0), ("ways", [0, 0, 0]), ("forks", 0))):
            wrong.append(f"{name}: the file under a second name didn't read exactly 0")
        if part["kind"] == "attack":
            figs[name] = fig(lambda r: arm(r, "both")["ways"][w] - arm(r, "rival")["ways"][w])
            if "bare" in who:
                figs[name + " both files"] = fig(lambda r: arm(r, "both")["ways"][w] - arm(r, "bare")["ways"][w])
            continue
        a = who[0]
        if part.get("plain"):      # held against the prices of the same evenings, one by one
            other = got.get("check-ruler" if part["kind"] == "ruler chips" else f"{part['of']}-1", ([], {}))[1]
            apart = [{"hands": r["hands"], "x": other[n]["arms"][0]["ways"][w] - r["arms"][0]["ways"][w]} for n, r in got[name][1].items() if n in other]
        figs[name], figs[name + " chips"], figs[name + " apart"] = fig(lambda r: arm(r, a)["ways"][w]), fig(lambda r: arm(r, a)["chips"]), fig(lambda r: arm(r, a)["ways"][w] - arm(r, a)["chips"])
        if part.get("plain"):
            figs[name + " apart"] = K.of_sessions(apart, lambda r: r["x"]) if len(apart) > 1 else K.Fig(0.0, math.inf)
        figs[name + " forks"] = 100 * sum(arm(r, a)["forks"] for r in rows) / sum(r["hands"] for r in rows)
    return figs, wrong


def of(cfg, by, tests=(1, 2), **has):
    """The names of the parts that a line of the rule reads."""
    return [n for n, p in (cfg.get("parts") or parts(cfg)).items() if p["by"] == by and p["test"] in tests and "again" not in p and all(p.get(k) == v for k, v in has.items())]


def over(cfg, figs, by, what="", tests=(1, 2), **has):
    """The mean of these tables, each counting the same."""
    return K.average([figs[n + what] for n in of(cfg, by, tests, **has)])


def weak(cfg, figs, what="", tests=(1, 2)):
    return K.average([over(cfg, figs, k, what, tests) for k in cfg["weak"]])


def strangers(cfg, figs, what="", tests=(1, 2)):
    """The strong tables without our own five, each counting the same."""
    return K.average([over(cfg, figs, "strong", what, tests, table=t) for t in STRONG if t != "think"])


NAMES = {"small": "`small`", "second": "`second`", "bot": "the outside bot", "think": "five of ours, thinking"}


def looks(cfg, figs):
    """The exam's look at itself: what failed. Then it says nothing."""
    sick, bad = [], figs["check-bad"]
    if not (bad.z <= -K.CLEAR and bad.low <= cfg["limits"]["weak"]):
        sick.append(f"the bot that is bad for certain wasn't refused ({bad})")
    if case_of(cfg) != "b":
        bad = figs["check-ruler"]
        if not (bad.z <= -K.CLEAR and bad.low <= cfg["limits"]["weak"]):
            sick.append(f"at the weak tables the plain file wasn't refused in the council's place ({bad})")
        sick += [f"{c}: the prices and the plain chips of the same evenings are {figs[c + ' apart']} apart" for c in ("check-ruler-chips", *(f"chips-{k}" for k in cfg["weak"])) if abs(figs[c + " apart"].z) >= 3]
        if abs((f := over(cfg, figs, "chips", " apart", tests=(1,))).z) >= 3:
            sick.append(f"the three weak kinds: the prices and the plain chips of the same evenings are {f} apart")
        if abs((f := over(cfg, figs, "dice", tests=(1,))).z) >= 3:
            sick.append(f"the same bot with other dice isn't level with itself: {f}")
    sick += [f"{c}: the changed moves and the chips are {figs[c + ' apart']} apart" for c in ("check-bad", "check-mixed", "check-strong") if abs(figs[c + " apart"].z) >= 3]
    groups = [("the strong tables", over(cfg, figs, "strong", " apart")), ("the mixed tables", over(cfg, figs, "mixed", " apart")), ("the weak tables", weak(cfg, figs, " apart"))]
    return sick + [f"{words}: the ruler and the plain chips are {f} apart" for words, f in groups if abs(f.z) >= 3]


def judged(cfg, figs):
    """PLAN.md, "The rule". Gives the verdict and the reasons."""
    lim, sick, fails = cfg["limits"], looks(cfg, figs), []
    if (f := over(cfg, figs, "strong")).low <= lim["strong"]:
        fails.append(f"the four strong tables: {f}, the limit is {lim['strong']:g}, error included")
    if (f := strangers(cfg, figs)).low <= lim["strong"]:
        fails.append(f"the three strangers alone: {f}, the limit is {lim['strong']:g}, error included")
    fails += [f"{NAMES[t]}: {f}, two errors or more behind" for t in STRONG if (f := over(cfg, figs, "strong", table=t)).z <= -2]
    fails += [f"five of {k}: {f}, the limit is {lim['weak']:g}, error included" for k in cfg["weak"] if (f := over(cfg, figs, k)).low <= lim["weak"]]
    for a, whom, f in attackers(cfg, figs):
        if K.too_much(cfg, a, f):
            fails.append(f"{a}: he wins {f} more than from {whom}, the limit is {lim[a]:g}, error included")
    strong, alone, five = ([get(cfg, figs, tests=(t,)) for t in (1, 2)] for get in (lambda *a, **k: over(*a, "strong", **k), strangers, weak))
    clear = ["a clear win among strong players, in both tests"] if all(f.z >= K.CLEAR for f in strong) and all(f.z >= 2 for f in alone) else []
    clear += ["a clear win at the weak tables, in both tests"] if all(f.z >= K.CLEAR for f in five) else []
    said = "the exam says nothing" if sick else "don't adopt" if fails or not clear else "passes"
    both = lambda two: "{} and {}".format(*two)
    return said, sick + fails + (clear or [f"no clear win: among strong players {both(strong)}, the three strangers alone {both(alone)}; at the weak tables {both(five)}"])


def attackers(cfg, figs):
    """(attacker, whom he is held against, how much more he wins from the new bot). R+ by way of what is known: the told exam's figure of next, and the exams before it."""
    told, thinking, file = cfg["next over B"], B.known(cfg, "today's best over the bot without its thinking"), B.known(cfg, "that bot over the fixed file")
    return [("fcpa6", "today's best", figs["fcpa6"]), ("fcpa6", B.WITHOUT, figs["fcpa6"] + K.Fig(*told["fcpa6"]) + thinking["fcpa6"]),
            ("wide-t", B.FIXED, figs["wide-t"] + K.Fig(*told["wide-t"]) + thinking["wide-t"] + file["wide-t"])]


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
    head = {"passes": "passes: the bot with the pieces may become our best bot, on the owner's word"}.get(said, said)
    if said != "the exam says nothing" and (f := over(cfg, figs, "mixed")).z <= -2:
        head += f". CLEARLY BEHIND AT MIXED TABLES: {f}"
    hands = lambda names: f"{sum(all_[n]['sessions'] * all_[n]['hands'] for n in names):,}"
    forks = lambda names: f"{sum(figs[n + ' forks'] for n in names) / len(names):.1f}"

    def row(words, get, names):
        return f"| {words} | {hands([n for n in names if all_[n]['test'] == 1])} | {get('', (1,))} | {get('', (2,))} | **{get('', (1, 2))}** | {get(' chips', (1, 2))} | {forks(names)} |"
    lines = top + [f"# The pieces' exam: {head}", "", "Our best bot `next` against itself with these pieces" + (" (where weak players sit, the best bot of 30 December in both chairs)" if case_of(cfg) == "b" else "") + ": `" + line_of(cfg) + "`. bb/100, one standard error after the ±.", "", *K.played_from(cfg, got),
                   T.reader_changed(not_mended(got)), "", "Before it: " + "; ".join(cfg["tries before"]) + ".", "", "Why this verdict:", "", *[f"- {w}" for w in why], "",
                   "| Table | Hands a test | Test 1 | Test 2 | Both: the pieces win more | In plain chips | Moves that differ in 100 hands |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    lines.append(row("**Strong players, four tables**", lambda w, t: over(cfg, figs, "strong", w, t), of(cfg, "strong")))
    lines += [row(f"- five of {NAMES[t]}" if t != "think" else f"- {NAMES[t]}", lambda w, x, t=t: over(cfg, figs, "strong", w, x, table=t), of(cfg, "strong", table=t)) for t in STRONG]
    lines.append(row("The three strangers alone", lambda w, t: strangers(cfg, figs, w, t), [n for t in STRONG if t != "think" for n in of(cfg, "strong", table=t)]))
    lines.append(row("**Five weak ones, all three kinds**", lambda w, t: weak(cfg, figs, w, t), [n for k in cfg["weak"] for n in of(cfg, k)]))
    lines += [row(f"- `{k}`", lambda w, t, k=k: over(cfg, figs, k, w, t), of(cfg, k)) for k in cfg["weak"]]
    lines.append(row("Two or three weak ones among strangers", lambda w, t: over(cfg, figs, "mixed", w, t), of(cfg, "mixed")))
    if case_of(cfg) != "b":
        lines += ["", "**The prices at weak tables are about 2 bb/100 too strict with the new bot** (an estimate made before the exam, claude/council-judge-1, THE_EXAMS_RULER.md): a third, weaker bot plays on, and the new one stays in more hands. Nothing here is corrected for it."]
        lines += ["", f"**In plain chips,** each bot by itself through the first evenings of test 1, {hands([f'chips-{k}' for k in cfg['weak']])} hands: the pieces win **{over(cfg, figs, 'chips', tests=(1,))}** more; " + ", ".join(f"`{k}` {figs['chips-' + k]}" for k in cfg["weak"])
                  + f". The prices of the same evenings are {over(cfg, figs, 'chips', ' apart', tests=(1,))} away. The same bot with other dice reads {over(cfg, figs, 'dice', tests=(1,))}; the plain file in the council's place {figs['check-ruler']}, in plain chips {figs['check-ruler-chips']}."]
    elif all(n in figs for n in of(cfg, "shown", (1,))):
        lines += ["", f"Shown, and it decides nothing: `next` in both chairs at five weak ones, by the prices on new deals, {hands(of(cfg, 'shown', (1,))[:1])} hands of each kind: **{over(cfg, figs, 'shown', tests=(1,))}**; " + ", ".join(f"`{k}` {figs['next-' + k]}" for k in cfg["weak"]) + "."]
    lines += ["", "**The attackers** win this much more from the new bot: " + "; ".join(f"{a} {f} than from {whom} (at most {cfg['limits'][a]:g})" for a, whom, f in attackers(cfg, figs)) + "."]
    if "fcpa6 both files" in figs:
        lines += ["", f"**A clever enemy who holds our file and the others that we ask or lean on** (it decides nothing): from our bot with the new thinking he wins {figs['fcpa6 both files']} more than from the same bot without it, with the file's bets, and {figs['wide-t both files']} with wide ones."]
    lines += ["", "**How long a move takes** (both bots at the same moves; the middle, 95 and 99 of 100, the slowest, in seconds; BOT 1 is `next`, BOT 2 has the pieces):", ""]
    lines += [f"Machine {i}:\n\n```\n{x.rstrip()}\n```" for i, x in clocks(cfg)] or ["No machine's clock is here."]
    return "\n".join(lines + ["", "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-mixed", "check-strong")) + "."])


def errors(cfg, got):
    """Of a practice alone: how far one dealt hand is off, by the ruler and by the plain chips, and the seconds a hand. No mean."""
    if not K.practice():
        sys.exit("only of a practice: nobody looks into counted rows before they are read")
    print(HEAD)
    for name, part in parts(cfg, K.small()).items():
        if len(rows := list(got.get(name, ([], {}))[1].values())) > 1:
            print(spread_of(cfg, part, rows)[0])


# --- measuring -------------------------------------------------------------------------------------------

HEAD = "| Part | Hands | One hand is off by, bb | In plain chips | Moves that differ in 100 hands | Core seconds a hand |\n| --- | ---: | ---: | ---: | ---: | ---: |"


def looked_at(cfg):
    """The parts that `measure` plays: each kind of table once."""
    return ["small-1", "second-1", "bot-1", "think-1", *(f"{k}-1" for k in cfg["weak"]), "formula-2-bot-1", "learned-2-second-1", *(n for n, p in parts(cfg).items() if p["kind"] in ("shown", "plain", "dice", "ruler", "ruler chips")), "fcpa6", "wide-t"]


def spread_of(cfg, p, rows):
    """A line of the table, the noise and the seconds. Never a mean."""
    n, w = sum(r["hands"] for r in rows), best_way(cfg, p)
    worth = (lambda r: r["arms"][0]["ways"][w] - r["arms"][1]["ways"][w]) if p["kind"] == "attack" else (lambda r: r["arms"][0]["ways"][w])
    off, chips = (K.of_sessions(rows, x).se * n ** 0.5 / 100 for x in (worth, lambda r: r["arms"][0]["chips"]))
    took = sum(r["seconds"] for r in rows) / n
    return f"| {p['name']} | {n:,} | {off:.2f} | {chips:.2f} | {100 * sum(r['arms'][0]['forks'] for r in rows) / n:.1f} | {took:.2f} |", off, took


def measure(cfg, sessions, only=()):
    """On practice cards. A part whose file isn't here is left out and said."""
    bins, threads, noise, seconds = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), int(os.environ.get("T", 4)), {}, {}
    print(HEAD, flush=True)
    for name in only or looked_at(cfg):
        p = {**parts(cfg)[name], "sessions": sessions}
        try:
            K.begin(cfg, [name], bins)
        except K.Waits as why:
            print(f"| {name} | left out: {why} | | | | |", flush=True)
            continue
        a_piece(cfg, p, 0, sessions, bins, threads)
        with open(os.path.join(K.rows_at(), f"{name}.0-{sessions}.jsonl"), encoding="utf-8") as f:
            said, off, took = spread_of(cfg, p, [json.loads(x) for x in f if x.strip()])
        key = key_of(cfg, p)
        noise[key], seconds[key] = max(noise.get(key, 0), round(off, 2)), max(seconds.get(key, 0), round(took, 3))
        print(said, flush=True)
    return noise, seconds


def not_here(cfg):
    """The files beside ours that aren't on this machine."""
    return [name for name in advisers(cfg) if not os.path.exists(K.place_of(cfg, name)[0])]


def try_all(cfg):
    """A few practice hands at every kind of table, all bots word for word, by the engine that lies here. A file that isn't here is said: that kind of table hasn't been tried."""
    bins, left = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), []
    cfg = {**cfg, "session": 12, "attack session": 1}
    if away := not_here(cfg):
        there = [x for x in cfg["stand-ins"]["files"] if os.path.exists(os.path.expanduser(x["at"]))]
        if not there:
            sys.exit(f"{', '.join(away)} isn't here, nor a stand-in")
        cfg["files"] = {**cfg["files"], **{name: there[i % len(there)] for i, name in enumerate(away)}}
    for name in ["think-1", "small-1", "second-1", "bot-1", *(f"{k}-1" for k in cfg["weak"]), "formula-2-bot-1", "learned-2-second-1", *(["chips-learned", "check-ruler", "check-ruler-chips", "check-dice-learned"] if case_of(cfg) != "b" else ["next-learned"]), "fcpa6"]:
        p = {**parts(cfg)[name], "sessions": 4}
        try:
            K.begin(cfg, [name], bins)
            a_piece(cfg, p, 0, 4, bins, int(os.environ.get("T", 4)))
            print(f"{name}: ran", flush=True)
        except K.Waits as why:
            left.append(name)
            print(f"{name}: NOT TRIED, {why}", flush=True)
        except B.Crashed as why:
            sys.exit(f"{name} CRASHED: {why}")
    return left


# --- how many hands, how long, how likely a pass is ------------------------------------------------------------

def errors_of(cfg):
    """What a part's error should be, from how far one hand is off."""
    return {n: 100 * cfg["noise"][key_of(cfg, p)] / (p["sessions"] * p["hands"]) ** 0.5 for n, p in parts(cfg).items() if key_of(cfg, p) in cfg["noise"] and "again" not in p}


def made_up(cfg, se, true, rng):
    """The figures of one exam. ``true``: what the pieces truly win more, by the line of the rule, or by a strong table's name."""
    all_ = cfg["parts"]
    f = {n: K.Fig(rng.gauss(true.get(all_[n]["table"] if all_[n]["by"] == "strong" and all_[n]["table"] in true else all_[n]["by"], 0.0), e), e) for n, e in se.items()}
    f.update({n + " apart": K.Fig(0.0, 1.0) for n in all_})
    return {**f, "check-bad": K.Fig(-50.0, 2.0), "check-mixed": K.Fig(0.0, 1.0), "check-strong": K.Fig(0.0, 1.0), "check-ruler": K.Fig(-30.0, 2.0)}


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


def sizes(cfg, free=(17, 16, 12)):
    se, all_ = {n: K.Fig(0.0, e) for n, e in errors_of(cfg).items()}, parts(cfg)
    hands = lambda names: sum(all_[n]["sessions"] * all_[n]["hands"] for n in names)
    print("| | Hands a test | One hand is off by | Error in one test | Both tests |\n| --- | ---: | ---: | ---: | ---: |")
    line_ = lambda words, names, noise, one, both: print(f"| {words} | {hands(names):,} | {noise} | {one:.2f} | {both:.2f} |")
    line_("**strong players, four tables**", of(cfg, "strong", (1,)), "", over(cfg, se, "strong", tests=(1,)).se, over(cfg, se, "strong").se)
    for t in STRONG:
        line_(f"- {NAMES[t]}", of(cfg, "strong", (1,), table=t), f"{cfg['noise']['strong ' + t]:.1f} bb", over(cfg, se, "strong", tests=(1,), table=t).se, over(cfg, se, "strong", table=t).se)
    line_("the three strangers alone", [n for t in STRONG if t != "think" for n in of(cfg, "strong", (1,), table=t)], "", strangers(cfg, se, tests=(1,)).se, strangers(cfg, se).se)
    line_("**five weak ones, all three kinds**", [n for k in cfg["weak"] for n in of(cfg, k, (1,))], "", weak(cfg, se, tests=(1,)).se, weak(cfg, se).se)
    for k in cfg["weak"]:
        line_(f"- five of `{k}`", of(cfg, k, (1,)), f"{cfg['noise']['weak ' + k]:.1f} bb", over(cfg, se, k, tests=(1,)).se, over(cfg, se, k).se)
    line_("- two or three weak ones among strangers", of(cfg, "mixed", (1,)), f"{cfg['noise']['mixed']:.1f} bb", over(cfg, se, "mixed", tests=(1,)).se, over(cfg, se, "mixed").se)
    if case_of(cfg) != "b":
        for words, by, noise in (("the same evenings in plain chips", "chips", "plain "), ("the same bot with other dice", "dice", "dice ")):
            print(f"| {words} | {hands(of(cfg, by, (1,))):,} (once) | {' and '.join(format(cfg['noise'][noise + k], '.1f') for k in cfg['weak'])} bb | {over(cfg, se, by, tests=(1,)).se:.2f} | |")
        print(f"| the plain file in the council's place, by the prices and in chips | {hands(['check-ruler']):,} and {hands(['check-ruler-chips']):,} | {cfg['noise']['ruler']:.1f} and {cfg['noise']['ruler chips']:.1f} bb | {se['check-ruler'].se:.2f} and {se['check-ruler-chips'].se:.2f} | |")
    else:
        print(f"| shown: `next` at the three weak kinds | {hands(of(cfg, 'shown', (1,))):,} (once) | {' and '.join(format(cfg['noise']['shown ' + k], '.1f') for k in cfg['weak'])} bb | {over(cfg, se, 'shown', tests=(1,)).se:.2f} | |")
    for a in ("fcpa6", "wide-t"):
        print(f"| {a} | {hands([a]):,} (once) | {cfg['noise'][a]:.1f} bb | {se[a].se:.2f} | |")
    h = {}
    for p in all_.values():
        words = f"strong: {NAMES[p['table']]}" if p["by"] == "strong" else {**{k: "five weak ones" for k in cfg["weak"]}, "mixed": "weak ones among strangers", "shown": "shown: `next` at five weak ones", "chips": "the same evenings in plain chips", "dice": "the same bot with other dice", "itself": "looks at itself"}.get(p["by"], p["by"])
        h[words] = h.get(words, 0) + 4 * hours_of(cfg, p)
    print("\n| Table | Core hours | Hours of 17 machines |\n| --- | ---: | ---: |\n" + "\n".join(f"| {k} | {v:.1f} | {v / 68:.2f} |" for k, v in h.items()) + f"\n| **all** | **{sum(h.values()):.0f}** | **{sum(h.values()) / 68:.1f}** |")
    print("\n| Free machines | Hours from the start to the last row |\n| ---: | ---: |\n" + "\n".join(f"| {n} | {max(x for x, _ in machines(cfg, n)):.1f} |" for n in free))
    print("\n| The pieces truly win this much more, bb/100 | Chance of a pass | What refuses them most often |\n| --- | ---: | --- |")
    case, weak_ = case_of(cfg), lambda v: dict.fromkeys(cfg["weak"], v)
    true = []
    if case != "b":
        # In case a the two bots are one at nearly every strong table; with both they win there what the thinking's piece wins.
        there = {"a": (0.0,), "both": (1.0, 0.5, 0.0)}[case]
        among = lambda x: f"{x:+g} at each strong table" if x else "level among strong players"
        true += [(f"as the council's piece did: `formula` +21, `learned` +11, `amateur` +4, mixed +5; {among(x)}", {"formula": 21.0, "learned": 11.0, "amateur": 4.0, "mixed": 5.0, "strong": x}) for x in there]
        true += [(f"half of that; {among(x)}", {"formula": 10.5, "learned": 5.5, "amateur": 2.0, "mixed": 2.5, "strong": x}) for x in there]
        true += [(f"{v:+g} at every weak and mixed table, {among(there[0])}", {"mixed": v, "strong": there[0], **weak_(v)}) for v in (4.0, 3.0, 2.0, 1.0)]
        true += [("+4 at every weak one, -1 at each strong table", {**weak_(4.0), "strong": -1.0})]
    if case == "b":
        true += [(f"{v:+g} at each strong table, level elsewhere", {"strong": v}) for v in (3.0, 2.0, 1.5, 1.0, 0.5)] + [("the same +2 in the mean, all of it at two tables: `small` and `second` +4", {"small": 4.0, "second": 4.0})]
        true += [(f"+2 at each strong table, {v:+g} at every weak and mixed one", {"strong": 2.0, "mixed": v, **weak_(v)}) for v in (-0.5, -1.0, -2.0)]
    for words, x in (*true, ("nothing anywhere", {})):
        p, why = chance(cfg, {"fcpa6": 0.0, "wide-t": 0.0, **x})
        print(f"| {words} | {p:.0%} | {why} |")


_in_pieces = T.in_pieces


def in_pieces(cfg, part, threads, share="1/1", seconds=400):
    """As the told exam's. A program that opens the other files too needs about two and a half minutes before its first hand, so its pieces are longer."""
    return _in_pieces(cfg, part, threads, share, 1500 if set(advisers(cfg)) & set(needs(cfg, part)) else seconds)


for name_, own_ in {"HERE": HERE, "KIT": KIT, "READERS": READERS, "bots": bots, "words_of": lambda cfg, which="A": line_of(cfg) if which == "A" else None, "called": lambda cfg, which="A": "the bot with the pieces", "parts": parts, "names_of": names_of,
                    "key_of": key_of, "hours_of": hours_of, "needs": needs, "line": line, "machines": machines, "ways": ways, "best_way": best_way, "command": command, "load": load, "missing": missing, "checked": checked, "my_list": my_list, "a_piece": a_piece,
                    "chosen": chosen, "in_pieces": in_pieces, "differs": lambda cfg, rows: False, "sitting": lambda cfg: [], "typed": lambda cfg, words: None, "base": lambda cfg: "next"}.items():
    for module in (T, B, K):
        if hasattr(module, name_) and not (name_ == "load" and module is K):
            setattr(module, name_, own_)
B.P.missing = missing


if __name__ == "__main__":
    os.environ["W"] = os.environ.get("W") or os.path.expanduser("~/pieces-exam")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    os.makedirs(K.work(), exist_ok=True)
    mine = os.environ.get("SETTINGS") or os.path.join(HERE, "settings.json")

    def practice_folder(name):
        os.environ.update(PRACTICE="1", W=os.path.join(K.work(), name))
        os.makedirs(K.work(), exist_ok=True)
        for x in ("cards", "B"):        # what the exams before have made; every file is checked before it plays
            if (there := next((os.path.join(w, x) for w in map(os.path.expanduser, ("~/pieces-exam", "~/told-exam", "~/braver-exam", "~/thinker-exam")) if os.path.isdir(os.path.join(w, x))), None)) and not os.path.lexists(to := os.path.join(K.work(), x)):
                os.symlink(os.path.realpath(there), to)
    if what == "open":
        print("still open: " + ("; ".join(still_open(K.settings())) or "nothing"))
    elif what == "names":
        clean, cfg_ = lambda s: s.replace(os.path.expanduser("~"), "~").replace(K.work(), "{W}"), K.settings()
        if not line_of(cfg_):
            sys.exit('"pieces" is empty. PRACTICE=1 shows the practice\'s')
        for b_ in ("next", "B") if case_of(cfg_) == "b" else ("next",):
            print(f"{b_}:\n{clean(bots(cfg_, b_)['rival'])}\n\nwith the pieces:\n{clean(bots(cfg_, b_)['both'])}\n")
        print(f"held against each other by {bots(cfg_)['more'].split(':')[0]}:")
    elif what == "try":
        with open(mine, encoding="utf-8") as f_:
            now = json.load(f_)
        right_pieces(now)
        practice_folder(f"try-{K.git('rev-parse', '--short', 'HEAD')}-{hashlib.sha256(now['pieces'].encode()).hexdigest()[:6]}")  # another line of words is another try
        given = K.settings()
        away = not_here(given)
        left_ = try_all(given)
        with open(mine, encoding="utf-8") as f_:        # the line may have been filled in meanwhile
            B.write({**json.load(f_), "tried": {**tried(now), "not tried": left_, "stand-in": f"other files of ours in the place of {', '.join(away)}, which this machine doesn't have" if away else None}}, mine)
        print("everything that could be tried ran, and it is written down" + (f". NOT TRIED, for want of a file: {', '.join(left_)}" if left_ else "") + (f". With stand-ins for {', '.join(away)}" if away else ""))
    elif what == "close":
        with open(mine, encoding="utf-8") as f_:
            B.write(close(json.load(f_)), mine)
        with open(os.path.join(HERE, "free.sh"), "w", encoding="utf-8") as f_:
            f_.write(start_script())
        print("closed. Now one commit, and its start text: pieces.py start COMMIT BRANCH ..")
    elif what == "sizes":
        given = K.settings()
        sizes(chosen({**given, "pieces": " ".join(given["lines"][rest[0]] if rest[0] in given["lines"] else rest)}) if rest else given)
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
        practice_folder("measure")
        found = measure(K.settings(), int(rest[0]) if rest else 8, rest[1:])
        if not os.environ.get("LOOK"):
            with open(mine, encoding="utf-8") as f_:
                now = json.load(f_)
            case, by = case_of(K.settings()), now["by case"]
            it = by.get(case, {})
            B.write({**now, "by case": {**by, case: {**it, "noise": {**it.get("noise", {}), **found[0]}, "seconds": {**it.get("seconds", {}), **found[1]}}}}, mine)
            print("written into the settings")
    elif what == "free" and rest:
        K.play(K.settings(), rest)
    elif what in ("machine", "help") and len(rest) == 1:
        cfg_, (i_, n_) = K.settings(), map(int, rest[0].split("/"))
        B.numbered(i_, n_)
        left, died_ = turns(cfg_, i_, n_, what == "machine")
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
        collect(K.settings(), rest)
    elif what == "missing" and len(rest) == 1:
        print(missing(K, K.settings(), rest[0]))
    elif what == "plan":
        K.plan(K.settings())
    else:
        sys.exit(__doc__)
