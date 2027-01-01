"""THE NEXT EXAM'S KIT (README.md): any candidate against any base, a practice and four rounds, on N free machines, with nobody in between. Python 3.11, standard library only.

Before the machines start, on one that has all files:
    kit.py open                      # what somebody still has to say in settings.json
    kit.py names                     # both bots word for word, as the engine gets them
    kit.py try [all]                 # the engine is built: a few practice hands at seven parts (all: at every part). It says only that everything ran
    kit.py ready-to-go               # checks everything that somebody typed, and says what the exam will cost if the noise is what the settings expect. Then one commit
    kit.py line COMMIT BRANCH ..     # the one line for the machines' list (../../queue/jobs.txt)
Afterwards, once:
    kit.py last BRANCH ..            # the page with the verdict. It says nothing before the exam is over and every row is there
The machines themselves (play.sh): kit.py play 3/17 | watch 3/17 | push 3/17 HEADLINE | ready 3/17, first with KIT_STAGE=practice, then, if that closed the exam (kit.py closed), without it

The practice: every part of the exam on practice cards, and opened once with the counted seeds, without a hand; and every kind of table long enough to measure its noise with this candidate's own words. Then the collector
closes the exam: it sizes the tables and says for every limit how often it would refuse a candidate that is exactly as good as the base. If that is too often, it doesn't close, and no counted hand is played.

The bots' names, the tables, the ruler, the files and the looks at itself are tonight's kit's (../pieces/pieces.py), word for word; the rounds are tools/exam/looks.py's. Here is what joins them: who plays
which piece of which round, and how the rows travel. What reads rows while the exam runs is collector.py, and it can't print a figure."""
import contextlib
import fcntl
import glob
import hashlib
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("kit_pieces", os.path.join(HERE, "..", "pieces", "pieces.py"))
P = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(P)
T, B, K = P.T, P.B, P.K
sys.path.insert(0, K.ROOT)
from tools.exam import looks as L  # noqa: E402
from tools.exam import sizing as S  # noqa: E402

ME = os.path.relpath(HERE, K.ROOT)
PROGRAMS = [os.path.join(HERE, x) for x in ("kit.py", "collector.py")] + [os.path.join(K.ROOT, "tools/exam", x) for x in ("looks.py", "sizing.py", "bars.py")]
OPENING = 1.0, 2.5       # minutes until a program has opened its files: ours and a stranger's, or the four that we ask as well (the night before, measured)
SHOWN, THINKS = "second-thinks", "second thinks"       # a table that decides nothing, and who sits there
PAUSE, DEAD, PATIENCE = (float(os.environ.get(k, v)) for k, v in (("PAUSE", 60), ("DEAD", 2700), ("PATIENCE", 3600)))     # seconds between two looks; of silence, after which a machine counts as gone; without anything that anybody can play


# --- the two halves of a night: the practice, and the exam -------------------------------------------------------

def practising():
    return os.environ.get("KIT_STAGE") == "practice"


def dry():
    """The try of a whole exam, which plays its counted half on practice cards too."""
    return bool(os.environ.get("KIT_DRY")) if practising() else K.practice()


def into_the_practice(cfg):
    """From here on this program is in the practice: practice cards, a folder of its own, and every part with the practice's sessions. Gives its settings."""
    os.makedirs(to := os.path.join(K.work(), "first"), exist_ok=True)
    for x in ("cards", "B"):             # both halves ask the same files
        if x == "cards":
            os.makedirs(os.path.join(K.work(), x), exist_ok=True)
        if not os.path.lexists(at := os.path.join(to, x)):
            with contextlib.suppress(FileExistsError):
                os.symlink(os.path.join("..", x), at)
    os.environ.update(KIT_DRY="1" if K.practice() else "", KIT_STAGE="practice", PRACTICE="1", W=to)
    return {**cfg, "design": {"tables": {name: {"once": p["sessions"], "fixed": True} for name, p in parts(cfg).items()}}}


@contextlib.contextmanager
def in_the_practice(cfg):
    was = {k: os.environ.get(k) for k in ("KIT_DRY", "KIT_STAGE", "PRACTICE", "W")}
    try:
        yield into_the_practice(cfg)
    finally:
        for k, v in was.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)


def closing_at():
    """What the collector said at the end of the practice, as this machine saw it."""
    return os.path.join(K.work(), *([".."] if practising() else []), "closing.json")


def with_closing(cfg, word):
    """The settings of the counted half: the practice's noise and seconds, and the design made from them. They are part of what every row is made by."""
    d = word["design"]
    return {**cfg, "design": d, **{k: {**cfg[k], **d["measured"][k]} for k in ("noise", "seconds")}}


def say(text):
    """Both halves of the night write into one list of steps."""
    said = time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + text
    print(said, flush=True)
    with open(os.path.join(os.path.dirname(closing_at()), "steps.txt"), "a", encoding="utf-8") as f:
        f.write(said + "\n")


# --- the two bots --------------------------------------------------------------------------------------------

def chosen(said, word=None):
    """The settings as the older programs want them: their "candidate" is the thinking D, and our two bots stand in "two"."""
    if "two" in said:
        return said
    cfg = {**said, "two": {k: said[k] for k in ("base", "candidate")}, "base": "next", "candidate": "D", "pieces": said["candidate"]["words"]}
    for word, where in cfg["new words"].items():
        if word != "about":
            where, _, more = where.partition(", ")
            BY_ROUND.update([word] * (more == "by round"))
            place = {"council": "IN_THE_COUNCIL", "thinking": "IN_THE_THINKING", "front": "IN_FRONT"}[where]
            setattr(P, place, tuple(dict.fromkeys((*getattr(P, place), word))))
    mine = cfg["by case"].get(case_of(cfg), {}) if open_name(cfg, "base") != open_name(cfg, "candidate") else {}
    return {**cfg, **{k: {**cfg[k], **mine.get(k, {})} for k in ("sessions", "noise", "seconds")}}


def open_name(cfg, who, form="strong", but=()):
    """A bot's name with the places of its files open. ``form``: the council of the strong tables, or the one that sits where weak players are priced by the old ruler. Where it reads our file otherwise than the
    other bot, {FILE} says so: {FILE+small-fifth}."""
    x = cfg["two"][who]
    name = P.with_pieces(cfg["bots"][x[form]]["name"], [w for w in P.words_in(x["words"]) if not w[0].startswith(but or " ")])
    return name.replace("{FILE}", "{FILE+%s}" % "+".join(reads(cfg, who))) if reads(cfg, who) else name


def reads(cfg, who):
    """How this bot reads our file, beside what "read" says for everybody: the engine's own words, joined by +."""
    out = [x for x in cfg["two"][who].get("reads", "").split("+") if x]
    if bad := [x for x in out if not re.fullmatch(r"[a-z][a-z0-9-]*", x) or out.count(x) > 1 or x in cfg["read"].split("+")]:
        sys.exit(f"the {who} reads {bad[0]}: one word of the engine's read= that isn't there yet, and a + between two")
    return out


_words_in, BY_ROUND = P.words_in, set()


def words_in(line):
    """As before; and a word that says something "by round" (the settings) may come once for each round that it names: lean-ends=hand:flop lean-ends=hand:turn."""
    each, plain, seen = line.split(), [], []
    for x in each:
        word, _, value = x.partition("=")
        what = re.fullmatch(r"([a-z0-9.]+):((?:flop|turn|river)(?:\+(?:flop|turn|river))*)", value) if word in BY_ROUND else None
        if not what:
            plain.append(x)
            continue
        if twice := [r for r in what[2].split("+") if (word, r) in seen or seen.append((word, r))]:
            sys.exit(f"{word}= names the {twice[0]} twice")
    _words_in(" ".join(plain + [f"{w}=on" for w in sorted({w for w, _ in seen} - {x.partition("=")[0] for x in plain})]))
    return [tuple(x.split("=", 1)) for x in each]


_place_in = P.place_in


def place_in(word, value):
    """A book is a file without cards of its own, {AT_ITS_NAME}: what the bot plays before the flop. It stands in the bot's own name alone; everybody else goes on reading us by the plain file."""
    return "{AT_%s}" % value.replace("-", "_") if word == "book" else _place_in(word, value)


def books(cfg):
    """The books that one of the two bots plays before the flop, by their names in the settings."""
    return [f for f in cfg["files"] if any("{AT_%s}" % f.replace("-", "_") in open_name(cfg, who, form) for who in ("base", "candidate") for form in ("strong", "weak"))]


def case_of(cfg):
    """``a``: the council changes, ``b``: the thinking alone, ``both`` (../pieces/PLAN.md, "Three cases"). Books that only count twice, and gears, are no council."""
    def halves(who):
        front, rest = open_name(cfg, who).split("council:", 1)
        council, thinking = rest.split("|over:", 1)
        gears = re.findall(r"gear=[^:]*:", front)
        return re.sub(r"gear=[^:]*:", "", front) + re.sub(r"&(%s)=[^&]*" % "|".join(P.OTHER_BOOKS), "", council), (gears, thinking)
    (council, thinks), (council2, thinks2) = halves("base"), halves("candidate")
    return "b" if council == council2 else "both" if thinks != thinks2 else "a"


def files_in(cfg, name):
    return [f for f in cfg["files"] if "{FILE_%s}" % f.replace("-", "_") in name]


def advisers(cfg):
    """The files that one of the two bots opens beside ours."""
    return list(dict.fromkeys(f for who in ("base", "candidate") for form in ("strong", "weak") for f in files_in(cfg, open_name(cfg, who, form))))


def bare(cfg):
    """Whether the candidate has words that ask another file: then an enemy who holds that file too is shown."""
    return any(w.startswith(("adviser", "lean")) for w, _ in P.words_in(cfg["two"]["candidate"]["words"]))


def bots(cfg, form="strong"):
    """Everybody word for word, by the names of ../pieces/pieces.py: ``rival`` is the base and ``both`` the candidate."""
    said = T.pieces_of_name(cfg)
    said.update({"FILE_" + x.replace("-", "_"): "{}?tables={}".format(*K.place_of(cfg, x)) for x in cfg["files"] if x != "about" and K.place_of(cfg, x)[1]})
    said.update({"AT_" + x.replace("-", "_"): K.place_of(cfg, x)[0] for x in cfg["files"] if x != "about"})
    for who in ("base", "candidate"):
        if more := reads(cfg, who):
            said["FILE+" + "+".join(more)] = said["FILE"].replace(f"read={cfg['read']}&", "read=" + "+".join([cfg["read"], *more]) + "&")
    fill = lambda name: re.sub(r"\{([^{}]+)\}", lambda m: said[m[1]] if m[1] in said else sys.exit(f"{{{m[1]}}} stands in a bot's name, and the settings have no such file" + " with cards" * m[1].startswith("FILE")), name)
    old, new = (fill(open_name(cfg, who, form)) for who in ("base", "candidate"))
    books = lambda who: [x for x in P.words_in(cfg["two"][who]["words"]) if x[0] in P.OTHER_BOOKS]
    how = "apart" if books("base") != books("candidate") else "more"
    price = cfg["price on"]
    on = fill(cfg["bots"][price["bot"]]["name"]).split("|over:")[0]
    on = on[on.index("council:"):]
    for x in price["without"]:
        if on.count("&" + x) != 1:
            sys.exit(f"{price['bot']}'s name doesn't have {x} once, so nobody knows its council without it")
        on = on.replace("&" + x, "")
    dice = old.replace("&salt=1&", "&salt=2&")
    if dice == old:
        sys.exit("the base's name doesn't have salt=1, so nobody can throw other dice for it")
    plain = "blueprint:" + said["FILE"]
    return {"on": on, "file or council": f"more:file:{plain} than {on}", "other dice": f"more:{dice} than {old}", "file": plain, "rival": old, "both": new, "bare": fill(open_name(cfg, "candidate", form, ("adviser", "lean"))),
            "more": f"{how}:{new} than {old}", "same": "same", "thinker": "player:think:" + said["FILE"], "minds": "over:" + fill(cfg["bots"][cfg["thinkers"]]["name"]).split("|over:")[1]}


def names_of(cfg, part):
    if part.get("priced"):
        return [part.get("bots", "more")]
    return {"attack": ["both", "rival"] + ["bare"] * bare(cfg), "check": ["thinker"], "strong": ["more"]}.get(part["kind"], ["more", "same"])


_needs = {}


def needs(cfg, part):
    """The files that a part's own command names: nothing has to be kept in step by hand."""
    key = part["name"], hashlib.sha256(json.dumps([cfg["two"], cfg["bots"], cfg["files"]], sort_keys=True).encode()).hexdigest()
    if key not in _needs:
        said = " ".join(P.command({**cfg, "deals of a price": 0}, part, 0, 1, {"deals": 0, "players": [0, 0]}, "", 4))
        _needs[key] = [f for f in cfg["files"] if f != "about" and K.place_of(cfg, f)[0] in said]
    return _needs[key]


# --- the tables and the design ---------------------------------------------------------------------------------

_plan = P.parts


def _parts(cfg):
    """The plan's parts, and one table that is only shown (the manager, 1 January 2027): five of `second` who think as our own bot does, without a council and without leaning. What the candidate wins by expecting our
    books of the others it may not win from them, and no figure of the rule says so. It gets as many evenings as its error asks for."""
    key, want = f"strong {THINKS}", cfg["shown"][THINKS]
    sessions = 4 * min(math.ceil((100 * cfg["noise"][key] / want["error"]) ** 2 / cfg["session"] / 4), max(1, int(want["core hours at most"] * 900 / cfg["session"] / cfg["seconds"][key])))
    return {**_plan(cfg), SHOWN: {"name": SHOWN, "place": 30, "from": 0, "hands": cfg["session"], "test": 1, "first": True, "kind": "strong", "by": THINKS, "table": THINKS, "sessions": sessions}}


_command = P.command


def command(cfg, part, *more):
    """The plan's commands. Who thinks at the shown table has our own bot's thinking over the stranger's file."""
    if part["table"] != THINKS:
        return _command(cfg, part, *more)
    out, (at, cards) = _command(cfg, {**part, "table": "think"}, *more), K.place_of(cfg, "second")
    out[out.index("--table") + 1] = f"minds:{bots(cfg)['minds'].split('@')[0]}@blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1"
    return out


def parts(cfg, small=None):
    """Tonight's parts. What the design sizes has the design's sessions; everything else keeps the plan's. In the practice: each kind of table once as long as its noise needs, the others a few hands."""
    out, tables = _parts(cfg), (cfg.get("design") or {}).get("tables", {})
    if practising():
        return {k: {**p, **({"sessions": cfg["first"]["sessions"][p["by"] if p["kind"] == "attack" else p["kind"]]} if is_measured(p) else {"sessions": 4, "hands": cfg["first"]["hands elsewhere"]})} for k, p in out.items()}
    return {k: {**p, "sessions": max(tables[k].get("win", 0), tables[k].get("once", 0))} if k in tables else p for k, p in out.items()}


def is_measured(p):
    """Each kind of table in the design, once."""
    return p["kind"] in ("strong", "weak", "attack") and p["test"] == 1 and "again" not in p


def noise_of(cfg, rows):
    """Of the practice: {"noise": big blinds that one hand is off by, "seconds": core seconds a hand}, by kind of table. Never a mean. An attacker's hands are fixed before the first counted one, so nobody can put his noise
    right later: it counts one error up. And nothing counts for less than half of what the settings expect, since a practice may not have seen the rare huge pot."""
    out = {"noise": {}, "seconds": {}}
    for name, r in rows.items():
        if is_measured(p := _parts(cfg)[name]):
            y, n, key = [f * math.sqrt(h) / 100 for f, _, h in r], len(r), P.key_of(cfg, p)
            var = sum((v - sum(y) / n) ** 2 for v in y) / (n - 1)
            if p["kind"] == "attack":
                var += math.sqrt(max(0.0, sum((v - sum(y) / n) ** 4 for v in y) / n - var * var) / n)
            out["noise"][key] = float(f"{max(math.sqrt(var), S.LEAST * cfg['noise'][key]):.6g}")         # the last digits of a sum depend on the mean: they stay here
            out["seconds"][key] = float(f"{sum(s for _, s, _ in r) / sum(h for _, _, h in r):.6g}")
    return out


def closing(cfg, got):
    """The design for this noise and these seconds, or None if a candidate as good as the base would be refused too often; the page; and one line for everybody."""
    new = {**cfg, **{k: {**cfg[k], **got[k]} for k in got}}
    d, said, words = S.closing(design_of(new))
    p = _parts(new)[SHOWN]
    return d and {**d, "measured": got}, f"{said}\n\nShown, no limit hangs on it: five of `second` who think, {p['sessions'] * p['hands']:,} hands for an error of {100 * new['noise'][P.key_of(new, p)] / math.sqrt(p['sessions'] * p['hands']):.2f} bb/100, {4 * P.hours_of(new, p):.0f} core hours.", words


def design_of(cfg):
    """What the exam asks (../pieces/PLAN.md, "The rule"), as tools/exam/looks.py wants it: two win questions in two tests each, and the limits. The attackers are limits whose hands nobody changes."""
    all_, lim, lead, weak = _parts(cfg), cfg["limits"], cfg["leads"], cfg["weak"]
    at = lambda p, k: cfg[k][P.key_of(cfg, p)]
    tables, kinds = {}, {}
    for name, p in all_.items():
        if p["by"] in ("strong", *weak) and "again" not in p:
            tables[name] = {"kind": P.key_of(cfg, p), "win": p["sessions"], "once": p["sessions"]}
            kinds[P.key_of(cfg, p)] = {"noise": at(p, "noise"), "seconds": at(p, "seconds")}
        elif p["kind"] == "attack":     # his sessions are shorter: noise and seconds as if they were as long as the others
            share = p["hands"] / cfg["session"]
            tables[name], kinds[name] = {"kind": name, "once": p["sessions"], "fixed": True, "hands": p["hands"]}, {"noise": at(p, "noise") / share ** 0.5, "seconds": at(p, "seconds") * share}
    even = lambda names: {n: 1 / len(names) for n in names}
    of = lambda keep, tests=(1, 2): even([n for n, p in all_.items() if n in tables and p["kind"] != "attack" and p["test"] in tests and keep(p)])
    strong, alone, mean = (lambda p: p["by"] == "strong"), (lambda p: p["by"] == "strong" and p["table"] != "think"), [lead[k] for k in weak]
    mean = sum(mean) / len(mean) if None not in mean else None
    said = lambda **x: {k: v for k, v in x.items() if v is not None}
    wins = {"strong tables": {str(t): [said(name="the four strong tables", tables=of(strong, (t,)), errors=K.CLEAR, looks=True, lead=lead["strong"]),
                                       said(name="the three strangers alone", tables=of(alone, (t,)), errors=K.STRANGER, lead=lead["strong"])] for t in (1, 2)},
            "weak tables": {str(t): [said(name="the three weak kinds", tables=of(lambda p: p["by"] in weak, (t,)), errors=K.CLEAR, looks=True, lead=mean)] for t in (1, 2)}}
    limits = [said(name=name, tables=of(keep), above=lim["strong"], errors=K.Z95, lead=lead["strong"]) for name, keep in (("the four strong tables", strong), ("the three strangers alone", alone))]
    limits += [said(name=f"{P.NAMES[t]}, not two errors behind", tables=of(lambda p, t=t: strong(p) and p["table"] == t), above=0.0, errors=-2.0, lead=lead["strong"]) for t in P.STRONG]
    limits += [said(name=f"five of {k}", tables=of(lambda p, k=k: p["by"] == k), above=lim["weak"], errors=K.Z95, lead=lead[k]) for k in weak]
    limits += [{"name": a["name"], "tables": {a["table"]: 1.0}, "below": lim[a["table"]], "errors": K.ATTACK, "known": a["known"]} for a in cfg["attackers"]]
    return {"session": cfg["session"], "noise look": True, "futility": cfg["futility"], "one win is enough": cfg["one win is enough"], "hours": cfg["hours"], "level": {k: v for k, v in cfg["level"].items() if k != "about"}, "kinds": kinds, "tables": tables, "wins": wins, "limits": limits}


def figure(cfg, part, r):
    """What one session says, in bb/100: what the candidate wins more, and of an attacker what he wins more from it."""
    who, w = names_of(cfg, part), P.best_way(cfg, part)
    a = lambda bot: r["arms"][who.index(bot)]["ways"][w]
    return (a("both") - a("rival") if part["kind"] == "attack" else a(who[0])) / r["hands"]


# --- the pieces of a round ---------------------------------------------------------------------------------------

def minutes(cfg, piece):
    p = parts(cfg)[piece[0]]
    return math.ceil(piece[2] / 4) * p["hands"] * cfg["seconds"][P.key_of(cfg, p)] / 60


def lasts(cfg, piece):
    """Its minutes on a machine, with the files that its program opens first. In the practice a part is opened once more, with the counted seeds."""
    files = OPENING[bool(set(advisers(cfg)) & set(needs(cfg, parts(cfg)[piece[0]])))]
    return minutes(cfg, piece) + files * (1 + (practising() and piece[1] == 0))


def pieces(cfg, name, upto):
    """The sessions 0 to ``upto``, in pieces that lie on one grid for the whole exam: whatever a look says, everybody speaks of the same pieces. They are four sessions or a multiple, one for each core, and at least
    ten minutes, or 25 where a program has to open more files (in the practice 7 and 15): what a program opens is about a tenth of its time. Where the hands are the plan's they end with the plan; elsewhere the last piece may go a few sessions further."""
    p = parts(cfg)[name]
    least = ((400, 900) if practising() else (600, 1500))[bool(set(advisers(cfg)) & set(needs(cfg, p)))]
    size = 4 * math.ceil(least / (p["hands"] * cfg["seconds"][P.key_of(cfg, p)]))
    table = (cfg.get("design") or {}).get("tables", {}).get(name, {"fixed": True})
    return [(name, a, min(size, p["sessions"] - a) if table.get("fixed") else size) for a in range(0, upto, size)]


def beside(cfg, shown=False):
    """What isn't in the design and is played whole: the crossed seats and the exam's looks at itself. ``shown``: what only stands on the page."""
    return [name for name, p in parts(cfg).items() if name not in cfg["design"]["tables"] and ("shown" in p) == shown]


def all_of(cfg, upto):
    return [x for name, n in upto.items() for x in pieces(cfg, name, n)]


def whole(cfg, names):
    return [x for name in names for x in pieces(cfg, name, parts(cfg)[name]["sessions"])]


def speed(cfg, j):
    """How fast machine ``j`` is, 1 being the machines that the seconds were measured on."""
    return cfg.get("speed", {}).get(str(j), 1.0)


def shares(cfg, some, n, can, alive=None):
    """The pieces dealt to the machines: what few can play first, then the longest ones, each to whoever would be through with it first."""
    load, out, numbers = dict.fromkeys(range(1, n + 1), 0.0), {j: [] for j in range(1, n + 1)}, sorted(alive or range(1, n + 1))
    able = {name: [j for j in numbers if can(j, name)] for name in {p[0] for p in some}}
    for p in sorted(some, key=lambda p: (len(able[p[0]]) or n + 1, -lasts(cfg, p), p)):
        then = {j: load[j] + lasts(cfg, p) / speed(cfg, j) for j in able[p[0]] or numbers}
        j = min(then, key=lambda j: (round(then[j], 6), j))
        load[j] = then[j]
        out[j].append(list(p))
    return {str(j): x for j, x in out.items()}


def spoken(cfg, n, can, there=None, alive=None, **state):
    """What everybody has to know after a round: what it takes now, what is needed whatever the next look says, and who plays what. No figure is in it. ``state``: stage, round, split, play, ahead, over."""
    left = lambda some: [p for p in some if not set(range(p[1], p[1] + p[2])) <= (there or {}).get(p[0], set())]
    now = left(whole(cfg, beside(cfg)) if state["over"] else all_of(cfg, state["play"]))
    later = [] if state["over"] else left([x for x in all_of(cfg, state["ahead"]) + whole(cfg, beside(cfg)) if x not in now])
    return {**state, "of": K.made_by(cfg), "shares": shares(cfg, now, n, can, alive), "later": shares(cfg, later, n, can, alive)}


def first_said(cfg, n, where=""):
    """Before any look: the first quarter (of the practice: all of it), by the settings alone, so that nobody has to wait for anybody. ``where``: which machines have which file, as "bot=1,2 second=3,4"; who isn't named there has it, if the file isn't."""
    has = {k: {int(x) for x in v.split(",")} for k, v in (x.split("=") for x in where.split())}
    d, all_ = cfg["design"], parts(cfg)
    play = {t: x["once"] if practising() else max(L.ends(x)[0], L.once_by(x, 1)) for t, x in d["tables"].items()}
    return spoken(cfg, n, lambda j, name: all(j in has.get(f, {j}) for f in needs(cfg, all_[name])), stage=0, round=0, split=None, over=False, play=play,
                  ahead={t: x["once"] for t, x in d["tables"].items() if x.get("fixed")})


def union(lists):
    out = {}
    for x in lists:
        for name, first, count in x["done"]:
            out.setdefault(name, set()).update(range(first, first + count))
    return out


def there(done, p):
    return set(range(p[1], p[1] + p[2])) <= done.get(p[0], set())


def gone(lists, j, now, began):
    """A machine that nobody has heard of for a while, or never."""
    return now - max(lists.get(j, {}).get("at", 0), began if j not in lists else 0) > DEAD


def given_up(lists, p):
    died = [d for x in lists for d in x["died"] if d == list(p)]
    return len(died) >= 4


def needed(cfg, said):
    """The pieces without which it doesn't go on."""
    return whole(cfg, beside(cfg)) if said["over"] else all_of(cfg, said["play"])


def next_piece(cfg, said, i, mine, lists, now, began, able):
    """What machine i plays next: (piece, whose), or "wait", or None at the end. ``lists``: the other machines', by number. First its own share of the round; then the share of a machine that is gone; then what is
    needed whatever the next look says; then it helps whoever owes the most, from his end. What is only shown comes last, and nobody waits for it."""
    if said.get("stopped"):
        return None
    every, shares_ = {**lists, i: mine}, [{int(j): [tuple(p) for p in x] for j, x in said[k].items()} for k in ("shares", "later")]
    done, others = union(every.values()), [j for j in map(int, said["shares"]) if j != i]
    taken = {tuple(x["playing"][:3]) for j, x in lists.items() if x["playing"] and not gone(lists, j, now, began)}
    mine_died = lambda p: mine["died"].count(list(p))

    def twin(p):
        """Whether this machine has played the same sessions already, as the part or as its repeat: the two belong on two machines."""
        q = parts(cfg)[p[0]].get("again") or f"again-{p[0]}"
        return any(name == q and first < p[1] + p[2] and p[1] < first + count for name, first, count in mine["done"])
    left = lambda some: [p for p in some if not there(done, p) and not given_up(every.values(), p)]
    free = lambda some: sorted((p for p in left(some) if p not in taken and able(p[0]) and mine_died(p) < 2), key=lambda p: (twin(p), mine_died(p) > 0))
    debt = lambda share, j: sum(lasts(cfg, p) for p in free(share[j])) / speed(cfg, j)
    owes = lambda share: [x for j in sorted(others, key=lambda j: -debt(share, j)) if (x := free(share[j]))]
    now_, later = shares_
    if x := free(now_[i]):
        return x[0], "own"
    if x := [p for j in others if gone(lists, j, now, began) for p in free(now_[j])]:
        return x[(i - 1) % len(x)], "a machine's that is gone"
    if x := [p for p in free(later[i]) if not twin(p)]:
        return x[0], "own, ahead"
    for what, share in (("somebody else's", now_), ("somebody else's, ahead", later)):
        for x in owes(share):
            if y := [p for p in x if not twin(p)]:
                return y[-1], what
    if x := free(p for share in shares_ for some in share.values() for p in some) or free(needed(cfg, said)):
        return x[-1], "what is left"
    if left(needed(cfg, said)) or not said["over"]:
        return "wait"
    x = free(whole(cfg, beside(cfg, shown=True)))
    return (x[(i - 1) % len(x)], "only shown") if x else None


def stuck(cfg, said, every):
    """Words, if something that is missing can't be played by anybody who is known: it crashed twice wherever its files are, or nobody has them."""
    for p in needed(cfg, said):
        if not there(union(every), p) and (given_up(every, p) or all(p[0] in x["cannot"] or x["died"].count(list(p)) >= 2 for x in every)):
            return f"{p[0]}, sessions {p[1]} to {p[1] + p[2] - 1}, " + ("crashed wherever it was tried" if any(list(p) in x["died"] for x in every) else "needs a file that no machine has")
    return ""


# --- what lies here, and how it travels --------------------------------------------------------------------------

def rows_path(cfg):
    """The folder in the repository: one for each exam and half."""
    return f"{ME}/rows/{cfg['exam']}" + ("-try" if dry() else "") + ("-first" if practising() else "")


def packed():
    return os.path.join(K.work(), "packed")


def write(path, x):
    with open(part := f"{path}.{os.getpid()}", "w", encoding="utf-8") as f:
        f.write(x if isinstance(x, str) else json.dumps(x) + "\n")
    os.replace(part, path)


def read_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def cannot(cfg):
    """The parts whose files aren't here, or are others. Asked once; a file that comes later is seen at the next start."""
    at = os.path.join(K.work(), "cannot.json")
    return (read_json(at) or {}).get("parts", [])


def my_list(cfg, i):
    """What this machine has, plays and has given up: one small file beside its rows."""
    rows, clock = K.rows_at(), os.path.join(K.work(), "clock.txt")
    done = [[m[1], int(m[2]), int(m[3])] for f in sorted(os.listdir(rows)) if (m := re.fullmatch(r"([\w-]+)\.(\d+)-(\d+)\.jsonl", f))] if os.path.isdir(rows) else []
    return {"machine": i, "of": K.made_by(cfg), "at": int(time.time()), "playing": (T.lines_of("playing.jsonl") or [None])[-1], "died": [x["piece"] for x in T.lines_of("died.jsonl")], "cannot": cannot(cfg), "done": done,
            **({"clock": open(clock, encoding="utf-8").read()} if os.path.exists(clock) else {})}


def pack(cfg, i):
    """One archive for every piece, unread, and never written again; and this machine's list. The list is taken once, before the packing: a piece that ends meanwhile belongs to the next push. Somebody who read of it here and
    found no rows would never play it again, and if this machine were gone by then, nobody would."""
    os.makedirs(packed(), exist_ok=True)
    mine = my_list(cfg, i)
    for name, first, count in mine["done"]:
        path = os.path.join(packed(), f"{name}.{first}-{count}.tar.xz")
        if not os.path.exists(path):
            with tarfile.open(part := f"{path}.part", "w:xz") as tar:
                for g in (f"{name}.json", f"{name}.{first}-{count}.jsonl"):
                    tar.add(os.path.join(K.rows_at(), g), g)
            os.replace(part, path)
    write(os.path.join(packed(), f"machine-{i}.json"), mine)


def git(*what, **env):
    try:
        out = subprocess.run(["git", "-C", K.ROOT, "-c", "gc.auto=0", "-c", "maintenance.auto=false", *what], capture_output=True, text=True, timeout=600, env={**os.environ, **env})
    except subprocess.TimeoutExpired:
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def _push(cfg, message, headline):
    """The packed files on top of what the branch holds, without touching a checkout. True only if the branch really holds them."""
    branch, remote, keep, index = os.environ["BRANCH"], os.environ.get("REMOTE") or "origin", f"refs/kit/exam-{cfg['exam']}-{os.environ['BRANCH'].replace('/', '-')}", {"GIT_INDEX_FILE": os.path.join(K.work(), "index")}
    heads = git("ls-remote", remote, f"refs/heads/{branch}")
    if heads is None or (git("fetch", "-q", remote, f"+refs/heads/{branch}:{keep}") if heads else git("update-ref", keep, K.commit())) is None:
        return False
    was = dict(reversed(x.split(None, 2)[2].split("\t")) for x in (git("ls-tree", "-r", keep, rows_path(cfg) + "/") or "").splitlines())
    new = []
    for f in sorted(os.listdir(packed())):
        to = f"{rows_path(cfg)}/{f}"
        if re.search(r"\.(json|md|tar\.xz)$", f) and (blob := git("hash-object", "-w", os.path.join(packed(), f))) != was.get(to):
            new.append(f"100644,{blob},{to}")
    if not new and (not headline or git("log", "-1", "--format=%s", keep) == headline):
        return True
    if git("read-tree", keep, **index) is None or new and git("update-index", "--add", *(y for x in new for y in ("--cacheinfo", x)), **index) is None:
        return False
    made = git("commit-tree", git("write-tree", **index) or "none", "-p", keep, "-m", headline or message)
    return bool(made) and git("push", "-q", remote, f"{made}:refs/heads/{branch}") is not None and (git("ls-remote", remote, f"refs/heads/{branch}") or "").split("\t")[0] == made


def title(cfg, i=None, n=None):
    return f"THE NEXT EXAM ({cfg['exam']})" + (", A TRY" if dry() else "") + (", ITS PRACTICE" if practising() else "") + (f", MACHINE {i} OF {n}" if i else "")


def push(cfg, i, n, headline=None, tries=(2, 4, 8, 16, 0)):
    """Everything that is new here to this machine's own branch, unread. One at a time: the player and the watch may meet. A push that doesn't go through stops nothing; the next one takes it along."""
    with open(os.path.join(K.work(), "lock"), "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        for wait in tries:
            pack(cfg, i)
            if _push(cfg, f"{title(cfg, i, n)}: rows, unread", headline):
                return True
            time.sleep(wait * PAUSE / 60)
    K.say("a push didn't go through; the rows are here, and the next one takes them along")
    return False


class Others:
    """What the other machines' branches say: their lists and the newest word of the collector. Rows are fetched only by ``rows``. A branch that isn't there yet, or a net that is down, changes nothing."""

    def __init__(self, cfg, i, branches):
        self.cfg, self.of, self.i, self.branches, self.lists, self.states, self.seen = cfg, K.made_by(cfg), i, branches, {}, {}, {}
        self.git_, self.at = os.path.join(K.work(), f"seen-{os.getpid()}.git"), rows_path(cfg)
        for old in glob.glob(os.path.join(K.work(), "seen-*.git")):      # of a program that ended
            if not os.path.exists(f"/proc/{re.search(r'seen-([0-9]+)', old)[1]}"):
                subprocess.run(["rm", "-rf", old])

    def git(self, *what, **env):
        try:
            out = subprocess.run(["git", "-C", self.git_, *what], capture_output=True, text=True, timeout=600, env={**os.environ, **env})
        except subprocess.TimeoutExpired:
            return None
        return out.stdout if out.returncode == 0 else None

    def look(self):
        if not os.path.isdir(self.git_):
            subprocess.run(["git", "init", "-q", "--bare", self.git_], check=True)
            where = os.environ.get("REMOTE") or "origin"
            for k, v in (("remote.origin.url", K.git("remote", "get-url", where) or where), ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none"), ("gc.auto", "0")):
                self.git("config", k, v)
        heads = dict(reversed(x.split("\t")) for x in (self.git("ls-remote", "origin", *(f"refs/heads/{b}" for b in self.branches)) or "").splitlines())
        for j, b in enumerate(self.branches, 1):
            now = heads.get(f"refs/heads/{b}")
            if j == self.i or not now or self.seen.get(j) == now or self.git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{b}:refs/seen/{j}") is None:
                continue
            self.seen[j] = now
            for name, to in ((f"machine-{j}.json", self.lists), ("state.json", self.states)):
                try:
                    x = json.loads(self.git("show", f"refs/seen/{j}:{self.at}/{name}") or "null")
                except ValueError:
                    x = None
                if x and x["of"] == self.of:         # rows of other settings or another engine are no rows of this exam
                    to[j] = x
        return self

    def newest(self, n):
        """The collector's newest word, on any branch or here; of two of the same age the smaller number's. Without one: the first quarter."""
        said = [(-x["stage"], j, x) for j, x in {**self.states, self.i: read_json(os.path.join(packed(), "state.json")) or {"of": None}}.items() if x["of"] == self.of]
        return min(said, key=lambda x: x[:2])[2] if said else first_said(self.cfg, n, os.environ.get("WHERE", ""))

    def rows(self, folder):
        """The packed rows of all branches into ``folder``, unread: in one go for each branch, and only what isn't here yet."""
        for j in self.lists:
            os.makedirs(to := os.path.join(folder, str(j)), exist_ok=True)
            if self.git("ls-tree", "--name-only", f"refs/seen/{j}", self.at + "/"):
                self.git(f"--work-tree={to}", "checkout", "-q", "-f", f"refs/seen/{j}", "--", self.at, GIT_INDEX_FILE=os.path.join(folder, f"index-{j}"))


def load(cfg, folder):
    """The rows of a folder and everything under it, by part, with their sessions counted from 0. A session that was played twice has to be the same in both."""
    all_, out = parts(cfg), {}
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.tar.xz"), recursive=True)):
        name = os.path.basename(path).split(".")[0]
        if name not in all_:
            continue
        from_ = all_[name]["from"] + (all_[name]["place"] * 40 * P.FAR if K.practice() else 0)
        heads, rows = out.setdefault(name, ([], {}))
        with tarfile.open(path) as tar:
            for m in tar.getmembers():
                text = tar.extractfile(m).read().decode()
                if m.name.endswith(".json"):
                    heads.append(json.loads(text))
                    continue
                for r in map(json.loads, text.splitlines()):
                    at = r["number"] - from_
                    if at in rows and K.told(rows[at]) != K.told(r):
                        sys.exit(f"{name}: session {at} was played twice and came out different")
                    rows.setdefault(at, r)
    return out


def in_a_row(got, name):
    """A part's sessions from 0 on, as far as there is no gap."""
    rows, out = got.get(name, ([], {}))[1], []
    while len(out) in rows:
        out.append(rows[len(out)])
    return out


# --- before the first hand -----------------------------------------------------------------------------------------

def spent(cfg):
    """Which of its seeds have dealt an exam before: what the settings say, and every other exam's own settings."""
    old = [cfg["seeds spent"]]
    for path in glob.glob(os.path.join(HERE, "..", "*", "settings.json")):
        if os.path.realpath(path) != os.path.join(HERE, "settings.json"):
            old.append([x for x in ((read_json(path) or {}).get("judging") or {}).values()])
    flat = lambda x: {y for z in x for y in flat(z)} if isinstance(x, list) else {x}
    return sorted(flat(list((cfg["judging"] or {}).values())) & flat(old))


def still_open(cfg):
    two, out = cfg["two"], []
    out += ["the exam's name (small letters, numbers and -)"] * (not re.fullmatch(r"[a-z0-9][a-z0-9-]*", cfg["exam"]) or cfg["exam"].endswith("-practice"))
    out += [f"the {who}'s name" for who in two if not two[who]["name"]]
    out += ["what the candidate has that the base hasn't"] * (open_name(cfg, "base") == open_name(cfg, "candidate"))
    out += ["the seeds"] * (not cfg["judging"]) + [f"other seeds: {', '.join(f'{x:,}' for x in spent(cfg))} dealt an exam before"] * bool(spent(cfg)) + ["the attackers' known figures against this base (README.md, \"Another base\")"] * (cfg["attackers of"] != two["base"])
    out += [f"the sha256 of {k}" for k, f in cfg["files"].items() if k != "about" and not re.fullmatch("[0-9a-f]{64}", f.get("sha256") or "")]
    if "what the candidate has that the base hasn't" not in out:
        out += [f"the {what} of {k}" for what in ("seconds", "noise") for k in sorted({P.key_of(cfg, p) for p in _parts(cfg).values() if what == "seconds" or p["by"] in ("strong", *cfg["weak"]) or p["kind"] == "attack"} - set(cfg[what]))]
    return out


def right(cfg):
    """The names hold what somebody typed and nothing else; the frozen pages have the bots that they are made from; the engine knows every word; nobody carries the file of somebody at a counted table."""
    for who, x in cfg["two"].items():
        for form in ("strong", "weak"):
            words = P.words_in(x["words"])
            if re.sub(r"\{FILE\+[^{}]*\}", "{FILE}", P.without(open_name(cfg, who, form), words)) != cfg["bots"][x[form]]["name"]:
                sys.exit(f"without its words the {who} isn't {x[form]} any more")
    plain = {"COUNCIL": cfg["council"], "SEARCH": cfg["searchers"]["D"]["search"], "FILE": f"FILE?tables=DIR&read={cfg['read']}&map=1", "MEND": f"MEND?from={cfg['patch from']:g}"}
    for name in {x[form] for x in cfg["two"].values() for form in ("strong", "weak")}:
        if page := cfg["bots"][name].get("page"):
            with open(os.path.join(HERE, page), encoding="utf-8") as f:
                if re.sub(r"\{(\w+)\}", lambda m: plain.get(m[1], m[0]), cfg["bots"][name]["name"]) not in f.read().splitlines():
                    sys.exit(f"{page} doesn't have {name}'s whole name")
    for f in (cfg["file"], *advisers(cfg)):
        if at := [t for t in cfg["strangers"] if cfg["files"][f]["sha256"] in (cfg["files"][t]["sha256"], *cfg["other forms"].get(t, []))]:
            sys.exit(f"NOT PLAYED: one of our bots would carry the file of somebody who sits at a counted table: {', '.join(at)}")
        if f != cfg["file"] and cfg["files"][f]["sha256"] == cfg["files"][cfg["file"]]["sha256"]:
            sys.exit("a second file is our own: two files that are one always agree")
    def code(*paths):
        return "".join(open(at, encoding="utf-8").read() for x in paths for at in sorted(glob.glob(os.path.join(K.ROOT, "engine/crates", x))))
    knows = {"thinking": code(*(f"search/src/{x}.rs" for x in ("over", "adviser", "lean"))), "council": code("council/src/*.rs"), "front": code("search/src/gears.rs", "search/src/both.rs")}
    own = {x: code(f"search/src/{x}.rs") for x in ("adviser", "lean")}         # these two know their words by what comes after the -
    for word in sorted({w for x in cfg["two"].values() for w, _ in P.words_in(x["words"])}):
        where, (family, _, short) = "council" if word in P.IN_THE_COUNCIL else "front" if word in P.IN_FRONT else "thinking", word.partition("-")
        if not any(x in knows[where] for x in (f'"{word}"', f'"{word}=', f"`{word}=")) and f'"{short}"' not in own.get(family, ""):
            sys.exit(f"the engine of this commit doesn't know {word}= in the {where}")
    for word in {x for who in cfg["two"] for x in reads(cfg, who)}:
        if f'"{word}"' not in code("blueprint/src/*.rs"):
            sys.exit(f"the engine of this commit can't read a file with {word}")
    L.checked(design_of(cfg))


def tried(cfg):
    return {"two": cfg["two"], "engine": K.made_by(cfg)["engine"]}


def with_stand_ins(cfg):
    """For a try on a machine that lacks some of the files: STAND_INS names a JSON file with others of the same kind, {"near": {"at": .., "sha256": .., "cards": ..}}. It shows that the engine knows every word, which is all
    that a try is for; the real files are met in the practice, on all machines, before any counted hand. Who stood in is written down with the try."""
    if not (at := os.environ.get("STAND_INS")):
        return cfg
    them = read_json(at)
    if bad := [f for f in them if f not in cfg["files"] or f in (cfg["file"], "patch") or set(them[f]) - {"at", "sha256", "cards"}]:
        sys.exit(f"{bad[0]} can't have a stand-in: only a file of the settings that isn't our bot's own, with at, sha256 and cards")
    return {**cfg, "files": {**cfg["files"], **them}, "other forms": {k: v for k, v in cfg["other forms"].items() if k not in them}, "stand-ins": sorted(them)}


def ready_to_go(said):
    """The settings with nothing open any more, and what the exam will cost if the noise is what they expect; or why not. ``said``: as they stand in the file. The sizes themselves come after the practice."""
    cfg = chosen(said)
    if left := still_open(cfg):
        sys.exit("still open: " + "; ".join(left))
    right(cfg)
    if {k: (cfg.get("tried") or {}).get(k) for k in tried(cfg)} != tried(cfg):
        sys.exit("these two bots haven't been tried on this engine: build it, kit.py try, and then this")
    if left := cfg["tried"].get("not tried"):
        sys.exit(f"tried, but for want of a file not at {', '.join(left)}: once more on a machine that has all files")
    if tried(cfg)["engine"].endswith("+"):
        sys.exit("the engine has changes that aren't committed")
    design, page_, words = closing(cfg, {"noise": {}, "seconds": {}})
    beside_ = sum(4 * P.hours_of(cfg, p) for name, p in _parts(cfg).items() if name not in design_of(cfg)["tables"])
    return {**said, "open": []}, ("**Estimated, with the noise that the settings expect.** The collector does this once more after the practice, with this candidate's own noise, and only that counts.\n\n"
                                  + ("" if design else "**IT WOULDN'T CLOSE:** ") + f"{words}.\n\n{page_}\n\nBeside them the crossed seats and the looks at itself, {beside_:.0f} core hours, and the practice before, {practice_hours(cfg):.0f}."
                                  + (f"\n\nIn the try others stood in for {', '.join(them)}: the practice is the first to meet the real ones." if (them := cfg["tried"].get("stand-ins")) else ""))


def practice_hours(cfg):
    with in_the_practice(cfg) as first:
        return sum(lasts(first, x) for x in all_of(first, {t: x["once"] for t, x in first["design"]["tables"].items()})) / 15


def checked(cfg):
    if cfg["open"]:
        sys.exit(f"still open: {', '.join(cfg['open'])}. kit.py ready-to-go, then one commit")
    if left := still_open(cfg):
        sys.exit("still open: " + "; ".join(left))
    right(cfg)


def door(cfg, part, bins, threads):
    """Opens a part just as the exam will, with the counted seeds, and deals nothing. The engine refuses here what it refuses on counted seeds alone: on the night before, two parts that had run on practice cards."""
    was = os.environ.pop("PRACTICE", None)
    try:
        asked = P.command(cfg, {**part, "hands": 0}, 0, 1, cfg["judging"], os.path.join(bins, "examples/forks"), threads)
    finally:
        os.environ.update({"PRACTICE": was} if was else {})
    out = subprocess.run(asked, capture_output=True, text=True)
    if out.returncode or [r for x in out.stdout.splitlines() if x.strip() and "hands" in (r := json.loads(x)) and r["hands"]]:
        raise B.Crashed(f"{part['name']} doesn't open with the counted seeds: " + (out.stderr[-300:].strip() or "it dealt a hand, though it was asked for none"))


def try_folder(cfg):
    """A new one after every change of the settings: rows that were begun otherwise are refused, and a try is quickly done again."""
    return "try-" + hashlib.sha256(json.dumps([tried(cfg), K.made_by(cfg)], sort_keys=True).encode()).hexdigest()[:8]


def try_all(cfg, every=False):
    """A few practice hands, both bots word for word, by the engine that lies here. Seven parts show that it knows every word, before seventeen machines begin; that every part can be played is shown by the practice of the
    night. ``every``: all parts here, and each is opened with the counted seeds too."""
    bins, left, short, threads = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), [], {**cfg, "session": 12, "attack session": 1}, int(os.environ.get("T", 4))
    for name in _parts(short) if every else ("think-1", "small-1", f"{cfg['weak'][0]}-1", f"{cfg['weak'][0]}-3-small-1", "fcpa6", "check-bad", "check-mixed"):
        p = {**_parts(short)[name], "sessions": 4}
        if away := [f for f in needs(short, p) if not os.path.exists(K.place_of(short, f)[0])]:
            left.append(name)
            print(f"{name}: NOT TRIED, {', '.join(away)} isn't here", flush=True)
            continue
        try:
            K.begin(short, [name], bins)
            if every:
                door(short, p, bins, threads)
            P.a_piece(short, p, 0, 4, bins, threads)
            print(f"{name}: ran", flush=True)
        except (K.Waits, B.Crashed) as why:
            sys.exit(f"{name}: {why}")
    return left


def ready(cfg, bins):
    """Asked before anything starts here. The bots' own files have to be here; a stranger's that isn't makes his parts somebody else's."""
    wrong, no = {}, []
    for f in {x for p in parts(cfg).values() for x in needs(cfg, p)}:
        at = K.place_of(cfg, f)[0]
        if not os.path.exists(at):
            wrong[f] = f"MISSING: {f}, it isn't at {at}"
        elif (sha := K.sha256(at)) not in [cfg["files"][f]["sha256"], *K.small_forms(f)]:
            wrong[f] = f"{at} is another file or another form of {f}: its sha256 is {sha[:8]}... and not {cfg['files'][f]['sha256'][:8]}..."
    for why in wrong.values():
        print(why)
    if ours := [f for f in (cfg["file"], "patch", *advisers(cfg), *books(cfg)) if f in wrong]:
        sys.exit(f"MISSING: {', '.join(ours)}. Without that nothing can be played here")
    no = [name for name, p in parts(cfg).items() if set(needs(cfg, p)) & set(wrong)]
    for at in (K.work(), os.path.join(K.work(), "first")):        # for both halves of the night
        os.makedirs(at, exist_ok=True)
        write(os.path.join(at, "cannot.json"), {"parts": no})


# --- playing ---------------------------------------------------------------------------------------------------------

def turns(cfg, i, n):
    """Piece after piece until this half of the night is over and every row is somewhere. Gives why it ended, if it ended before."""
    bins, threads, branches, began, since = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), int(os.environ.get("T", 4)), os.environ["BRANCHES"].split(), time.time(), None
    others, waits = Others(cfg, i, branches), set(cannot(cfg))
    os.makedirs(K.rows_at(), exist_ok=True)
    if not practising():
        P.clock(cfg, i, n)
    while True:
        said, mine = others.look().newest(n), my_list(cfg, i)
        what = next_piece(cfg, said, i, mine, others.lists, time.time(), began, lambda name: name not in waits)
        if what is None:
            if practising() and not said.get("stopped"):
                write(closing_at(), said)
            return said.get("stopped", "")
        if what == "wait":
            if not (why := stuck(cfg, said, [mine, *others.lists.values()])):
                since = None
            elif time.time() - (since := since or time.time()) > PATIENCE / (6 if "crashed" in why else 1):       # a file may still come
                return why
            time.sleep(PAUSE)
            continue
        since, (piece, whose) = None, what
        name, first, count = piece
        try:
            K.begin(cfg, [name], bins)
        except K.Waits as why:
            waits.add(name)
            write(os.path.join(K.work(), "cannot.json"), {"parts": sorted(waits)})
            K.say(f"{name} WAITS, and the others go on: {why}")
            continue
        T.note("playing.jsonl", [*piece, int(time.time())], fresh=True)
        if not whose.startswith("own"):       # said before it is played, and looked at once more: of two that took the same piece the one with the smaller number keeps it
            push(cfg, i, n)
            if any(j < i and x["playing"] and tuple(x["playing"][:3]) == piece and not gone(others.lists, j, time.time(), began) for j, x in others.look().lists.items()):
                continue
        try:
            if practising() and first == 0:
                door(cfg, parts(cfg)[name], bins, threads)
            P.a_piece(cfg, parts(cfg)[name], first, count, bins, threads)
        except B.Crashed as why:
            T.note("died.jsonl", {"piece": list(piece)})
            K.say(f"CRASHED: {why}. It is tried once more here, and then elsewhere")
        T.note("playing.jsonl", None, fresh=True)
        push(cfg, i, n)


# --- the last page -----------------------------------------------------------------------------------------------------

def last(cfg, branches):
    """The page with the verdict, from every branch's rows. Nothing before the exam is over and whole."""
    with in_the_practice(cfg) as first:
        word = Others(first, 0, branches).look().newest(len(branches))
    if not word["over"] or word.get("stopped"):
        sys.exit("the practice isn't over: no counted hand was played")
    if not word["design"]:
        sys.exit(f"NOT CLOSED, and no counted hand was played: {word['closed']}")
    cfg = with_closing(cfg, word)
    others = Others(cfg, 0, branches).look()
    said = others.newest(len(branches))
    if not said["over"]:
        sys.exit("the exam isn't over: no figure is read")
    if left := [p for p in needed(cfg, said) if not there(union(others.lists.values()), p)]:
        sys.exit(f"the looks are over, but {len(left)} pieces of the looks at itself and of the crossed seats aren't on any branch yet: no figure is read")
    folder = os.path.join(K.work(), "last")
    others.rows(folder)
    got = load(cfg, folder)
    rows = L.Rows({t: [figure(cfg, parts(cfg)[t], r) for r in in_a_row(got, t)] for t in cfg["design"]["tables"]})
    state = L.follow(said["split"], rows, cfg["the owner's yes to looks at limits"])
    return page(cfg, {**said, "closed": word["closed"]}, state, rows, got, {j: x["clock"] for j, x in sorted(others.lists.items()) if "clock" in x})


def page(cfg, said, state, rows, got, clocks):
    got = {k: v for k, v in got.items() if k in cfg["design"]["tables"] or k in beside(cfg) or len(in_a_row(got, k)) == parts(cfg)[k]["sessions"]}
    all_ = {k: {**p, "sessions": len(in_a_row(got, k))} for k, p in parts(cfg).items() if k in got}
    got = {k: (hs, {n: r for n, r in x.items() if n < all_[k]["sessions"]}) for k, (hs, x) in got.items()}
    top = ["# DRY RUN on practice cards: no figure here means anything", ""] if K.practice() else []
    verdict, won, refused = L.verdict(state)
    all_ = {k: p for k, p in all_.items() if p["sessions"] > 1}
    figs, wrong = P.measured(cfg, got, all_)
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", "", *[f"- {w}" for w in wrong]])
    sick = P.looks(cfg, figs)
    two, over = cfg["two"], lambda by, what="", **has: P.over(cfg, figs, by, what, **has)
    mixed = over("mixed")
    head = "the exam says nothing" if sick else {"passes": "passes: it may become our best bot, on the owner's word"}.get(verdict, verdict)
    lines = top + [f"# The exam of {two['candidate']['name']}: {head}" + (f". CLEARLY BEHIND AT THE CROSSED SEATS: {mixed}" if not sick and mixed.z <= -2 else ""), "",
                   f"Against {two['base']['name']}. bb/100, one standard error after the ±. " + "; ".join(f"The {who}: `{two[who]['strong']}`" + (f" with `{two[who]['words']}`" if two[who]["words"] else "") + (f", and it reads our file with `{'+'.join(reads(cfg, who))}` too" if reads(cfg, who) else "") for who in ("candidate", "base")) + ".", "",
                   *K.played_from(cfg, got), T.reader_changed(got), "", "Before it: " + "; ".join(cfg["tries before"]) + ".", "",
                   f"Said before the first counted hand, from the practice's noise: {said['closed']}.", ""]
    if sick:
        lines += ["**Why it says nothing:**", "", *[f"- {w}" for w in sick], "", "What follows would have been its rule's word.", ""]
    lines += [L.last_page(state, rows), "", f"Rounds held: {state.round} of {L.ROUNDS}. Every figure's hands: " + ", ".join(f"{t} {rows.have(t) * parts(cfg)[t]['hands']:,}" for t in cfg["design"]["tables"]) + ".", "",
              f"**The crossed seats,** two or three weak ones among strangers, decide nothing: **{mixed}**, in plain chips {over('mixed', ' chips')}."]
    if case_of(cfg) != "b":
        lines += ["", f"**In plain chips,** each bot by itself through the first evenings of test 1 at the three weak kinds: {over('chips', tests=(1,))} more; the prices of the same evenings are {over('chips', ' apart', tests=(1,))} away. The base with other dice reads {over('dice', tests=(1,))}; the plain file in the council's place {figs['check-ruler']}, in plain chips {figs['check-ruler-chips']}."]
    elif all(n in figs for n in P.of(cfg, "shown", (1,))):
        lines += ["", f"Shown, and it decides nothing: the council of the strong tables in both chairs at five weak ones, by the prices on new deals: **{over('shown', tests=(1,))}**."]
    if "fcpa6 both files" in figs:
        lines += ["", f"**A clever enemy who holds our file and the others that we ask or lean on** (it decides nothing): from the candidate he wins {figs['fcpa6 both files']} more than from the same bot without them, with the file's bets"
                  + (f", and {figs['wide-t both files']} with wide ones" if "wide-t both files" in figs else "") + "."]
    hands = lambda *names: sum(all_[n]["sessions"] * all_[n]["hands"] for n in names if n in all_)
    lines += ["", "## Shown, no limit hangs on it", "", "What the candidate wins by expecting that the others play like our books it wins from bots that play from a file. The second line says what is left of it against somebody strong who thinks at every street, as our own bot does.", "",
              "| Five of these around our chair | Hands | The candidate wins more | In plain chips |", "| --- | ---: | ---: | ---: |",
              f"| `second`, playing from its file (this line is in the rule) | {hands('second-1', 'second-2'):,} | {over('strong', table='second')} | {over('strong', ' chips', table='second')} |",
              f"| **`second`, who thinks** | {hands(SHOWN):,} | **{figs[SHOWN]}** | {figs[SHOWN + ' chips']} |"]
    lines += ["", "**How long a move takes** (both bots at the same moves; the middle, 95 and 99 of 100, the slowest, in seconds; BOT 1 is the base, BOT 2 the candidate):", ""]
    lines += [f"Machine {j}:\n\n```\n{x.rstrip()}\n```" for j, x in clocks.items()] or ["No machine's clock is here."]
    return "\n".join(lines + ["", "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-mixed", "check-strong")) + "."])


def line(cfg, commit, branches, where=""):
    """The line for the machines' list. ``where``: who has which stranger's file, e.g. "bot=1,2 second=3,4"."""
    checked(cfg)
    if len(set(branches)) < len(branches) or any(not re.fullmatch(r"[\w./-]+", b) or b == "main" for b in branches):
        sys.exit("every machine's own branch, in the order of their numbers, none twice and none of them main")
    n, words = len(branches), lambda x: x.replace(" ", "~~")
    return f"exam-{cfg['exam']} | {' '.join(str(j) for j in range(1, n + 1))} | {commit} | MACHINE={{N}}/{n} COMMIT={{COMMIT}} BRANCHES={words(' '.join(branches))}" + (f" WHERE={words(where)}" if where else "") + f" kit {ME}/play.sh"


# The older programs ask their own modules for these names: here they get this kit's.
for name_, own_ in {"HERE": HERE, "chosen": chosen, "case_of": case_of, "advisers": advisers, "bots": bots, "base_of": lambda cfg, part: "weak" if part["kind"] in ("weak", "mixed") and not part.get("priced") else "strong", "names_of": names_of, "parts": parts, "needs": needs, "command": command, "place_in": place_in, "words_in": words_in,
                    "line_of": lambda cfg: cfg["pieces"], "checked": checked, "say": say, "my_list": my_list, "READERS": PROGRAMS + P.READERS, "KIT": [*PROGRAMS, os.path.join(HERE, "settings.json"), *P.KIT]}.items():
    for module in (P, T, B, K):
        if hasattr(module, name_) and not (name_ == "my_list" and module is P):
            setattr(module, name_, own_)


def settings():
    """What somebody typed; and for a machine's night what its half needs: the practice's sessions, or the closing that came out of the practice."""
    half = practising()
    cfg = K.settings()
    os.environ.update(W=os.environ.get("KIT_W") or os.path.expanduser(f"~/exam-kit/{cfg['exam'] or 'open'}"), KIT_STAGE="")
    os.makedirs(K.work(), exist_ok=True)
    return into_the_practice(cfg) if half else cfg


def older_cards():
    """What the exams before have made here: the card tables and the outside bot's folder. Every file is checked before it plays."""
    homes = [os.path.expanduser(f"~/{w}-exam") for w in ("pieces", "told", "braver", "thinker")]
    for x, old in (("cards", [f"{w}/cards" for w in homes]), ("B", [f"{w}/B" for w in homes] + [os.path.dirname(at) for at in sorted(glob.glob(os.path.expanduser("~/*/B/B-small.plcp")))])):
        if (at := next((at for at in old if os.path.isdir(at)), None)) and not os.path.lexists(to := os.path.join(K.work(), x)):
            os.symlink(os.path.realpath(at), to)


def main(what="", *rest):
    path = os.environ.get("SETTINGS") or os.path.join(HERE, "settings.json")
    cfg = settings()
    if what == "open":
        print("still open: " + ("; ".join(still_open(cfg)) or "nothing"))
    elif what == "names":
        clean = lambda s: s.replace(os.path.expanduser("~"), "~").replace(K.work(), "{W}")
        for form in ("strong", "weak") if case_of(cfg) == "b" else ("strong",):
            print(f"{form} tables, the base:\n{clean(bots(cfg, form)['rival'])}\n\nthe candidate:\n{clean(bots(cfg, form)['both'])}\n")
        print(f"Case {case_of(cfg)}. Files beside ours: {', '.join(advisers(cfg)) or 'none'}")
    elif what == "try" and rest in ((), ("all",)):
        if not cfg["judging"]:
            sys.exit("still open: the seeds")
        right(cfg)
        cfg = with_stand_ins(cfg)
        os.environ.update(PRACTICE="1", W=os.path.join(K.work(), try_folder(cfg)))
        os.makedirs(K.work(), exist_ok=True)
        older_cards()
        left = try_all(cfg, bool(rest))
        now = read_json(path)
        B.write({**now, "tried": {**tried(cfg), "not tried": left, "stand-ins": cfg.get("stand-ins", [])}}, path)
        print("everything that was asked ran, and it is written down" + (f". NOT TRIED, for want of a file: {', '.join(left)}" if left else ""))
    elif what == "ready-to-go":
        new, said = ready_to_go(read_json(path))
        B.write(new, path)
        print(said + "\n\nNothing is open any more. Now one commit, and the line for the machines' list: kit.py line COMMIT BRANCH ..")
    elif what == "closed":          # between the two halves: how the practice ended
        if not (word := read_json(closing_at())):
            sys.exit("the practice isn't over")
        print(("CLOSED, " if word["design"] else "NOT CLOSED, and no counted hand is played: ") + word["closed"])
        sys.exit(0 if word["design"] else 4)
    elif what == "line" and len(rest) > 1:
        print(line(cfg, K.git("rev-parse", rest[0]), rest[1:], os.environ.get("WHERE", "")))
    elif what == "last" and rest:
        print(last(cfg, list(rest)))
    elif what in ("ready", "play", "watch", "push") and rest and re.fullmatch(r"\d+/\d+", rest[0]):
        i, n = map(int, rest[0].split("/"))
        B.numbered(i, n)
        checked(cfg)
        if what == "ready":
            older_cards()
            ready(cfg, "")
            return
        if not practising():
            if (word := read_json(closing_at())) and word["design"]:
                cfg = with_closing(cfg, word)
            elif what == "push":        # what stopped it is said beside the practice's rows
                cfg = into_the_practice(cfg)
            else:
                sys.exit("the exam isn't closed: first its practice (KIT_STAGE=practice)")
        if what == "push":
            sys.exit(0 if push(cfg, i, n, f"{title(cfg, i, n)}: {' '.join(rest[1:])}" if rest[1:] else None) else 1)
        elif what == "play":
            if why := turns(cfg, i, n):
                K.say(f"IT CAN'T GO ON: {why}")
                sys.exit(3)
            K.say("the practice is over, and every row is on a branch" if practising() else "the exam is over, and every row is on a branch")
        else:
            spec = importlib.util.spec_from_file_location("next_exam_collector", os.path.join(HERE, "collector.py"))
            collector = importlib.util.module_from_spec(spec)
            sys.modules["next_exam_kit"] = sys.modules[__name__]
            spec.loader.exec_module(collector)
            collector.watch(cfg, i, n)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(*sys.argv[1:])
