"""THE TOLD EXAM (PLAN.md): the braver council, told that nobody else at the table is one of ours, against today's best bot (the settings' "base"). Standard library only.

    told.py choose A [B]                # after the braver exam is read: who sits. Takes their words and what they won at five weak ones from ../braver, and refuses one that didn't pass there
    told.py choose NAME [A]             # a bot that is typed into the settings ("typed") and never sat in the braver exam, alone or beside one. `choose typed`: all that are typed there
    told.py measure [SESSIONS]          # after the choice, before the commit, on a free machine: noise, seconds and moves that differ on practice seeds. Writes them into the settings
    told.py names                       # the bots word for word, as the engine gets them
    told.py plan                        # the parts, their hands and core hours
    told.py read                        # the page with the verdict, once, when every row is there. It says nothing before
    told.py errors                      # of a practice alone (PRACTICE=1): how far one hand is off at each table, and the seconds a hand. Never a figure
    told.py free PART ..                # plays parts on a free machine whose engine is built, and packs the rows unread into rows/. SHARE=40-79: those sessions
    told.py machines 18                 # what each of 18 free machines with 4 cores plays, its hours and the files that it needs
    told.py start COMMIT BRANCH ..      # the one text that starts all of them (START.md, filled in), one branch a machine, in the order of their numbers. free.sh does the rest: machine 3/18, then help 3/18
    told.py machine 3/18 | help 3/18    # its own share, and then whatever is missing on all branches (BRANCHES=), until nothing is
    told.py files 3/18                  # are machine 3's files the exam's own, to the byte?
    told.py collect BRANCH ..           # the rows of all machines' branches into rows/, unread, and what is still missing
    told.py pack | missing FROM | closed
    EXAM=safe told.py second            # a second exam with the same kit right behind the first (PLAN.md, "A second exam behind it"): writes settings-safe.json from settings.json, on the same cards,
                                        # nobody chosen. From then on every command above takes EXAM=safe: settings-safe.json, rows-safe/, ~/told-exam-safe, its own headlines and its own start text

It is ../braver/braver.py with other tables, other bots and another rule: what isn't written here is that program's, word for word (the ruler, the machines, the pushes, the files). PRACTICE=1 plays practice
seeds with both candidates, SMALL=2 sessions a part; WORDS_B= nothing: one alone."""
import ast
import importlib.util
import json
import math
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BRAVER = os.path.join(HERE, "..", "braver")


def program(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(BRAVER, "braver.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


B = program("told_braver")
K = B.K
B.HERE = K.HERE = HERE      # its settings, its START.md and its rows are this folder's
TOLD = "&shared=off"
WHO = "the braver exam"
KIT = [os.path.join(HERE, "told.py"), os.path.join(BRAVER, "braver.py"), K.__file__, os.path.join(B.THINKER, "rented", "play.py")]
READERS = [os.path.join(HERE, "told.py"), os.path.join(BRAVER, "braver.py"), K.__file__]
TYPED = "typed:"            # before a typed bot's name, where the braver exam's bots have their council's words
FAR = 100_000       # sessions between two parts that share a seed: other cards, other people, other chairs


# --- today's best: the bot that everybody is held against ---------------------------------------------

def base(cfg):
    """Which bot is today's best, as the settings say it."""
    if (b := cfg.get("base")) not in cfg["bases"] or b == "about":
        sys.exit(f'"base" is {b!r}, and only these are known: {", ".join(k for k in cfg["bases"] if k != "about")}')
    return b


def base_words(cfg):
    """Its council's words, in the place of the price and the credit."""
    return cfg["bases"][base(cfg)]["words"]


def base_lead(cfg):
    """What it wins more than the best bot of 27 December, whose lead over the bot without its thinking and over the fixed file is known. Nothing where it is that very bot."""
    return {k: K.Fig(*v) for k, v in cfg["bases"][base(cfg)].get("lead", {}).items()}


def without_thinking(cfg):
    """What today's best wins more than the bot without its thinking: the known figure, and on top what a later best bot won more than the one that it was measured with."""
    lead = base_lead(cfg)
    return {k: f + lead[k] if k in lead else f for k, f in B.known(cfg, "today's best over the bot without its thinking").items()}


def right_base(cfg, app=None, had=None):
    """The base is our best bot as the program plays it (app/play/bots.py), its frozen page is there and has its words, and its lead is the one in the braver exam's rows."""
    b, words = base(cfg), base_words(cfg)
    wrong = lambda why: sys.exit(f'the base "{b}" isn\'t our best bot, so nobody is held against it: {why}')
    with open(app or os.path.join(K.ROOT, "app/play/bots.py"), encoding="utf-8") as f:
        said = {}
        for x in ast.parse(f.read()).body:
            if isinstance(x, ast.Assign):
                for to, value in zip(x.targets[0].elts, x.value.elts) if isinstance(x.targets[0], ast.Tuple) and isinstance(x.value, ast.Tuple) else [(x.targets[0], x.value)]:
                    if isinstance(to, ast.Name) and isinstance(value, ast.Constant):
                        said[to.id] = value.value
    ours = {"COUNCIL": f"{cfg['council']}&{words}", "SEARCH": cfg["searchers"]["D"]["search"], "READ": f"read={cfg['read']}", "MEND_FROM": f"from={cfg['patch from']:g}"}
    for k, v in ours.items():
        if said.get(k) != v:
            wrong(f"{k} in app/play/bots.py is {said.get(k)}, and here it is {v}")
    page = os.path.normpath(os.path.join(HERE, cfg["bases"][b]["page"]))
    if not os.path.exists(page):
        wrong(f"its frozen page isn't there: {os.path.relpath(page, K.ROOT)}")
    with open(page, encoding="utf-8") as f:
        if words not in f.read():
            wrong(f"{os.path.relpath(page, K.ROOT)} doesn't have its council's words, {words}")
    if lead := base_lead(cfg):
        there = (had or {}).get(b)
        if not there or there["words"] != words or not there["said"].startswith("passes"):
            wrong("the braver exam has no such bot that passed")
        if off := [k for k, f in lead.items() if max(abs(x - y) for x, y in zip(there["lead"][k], (f.mean, f.se))) > 0.0002]:
            wrong(f"its lead in the settings isn't the braver exam's at {', '.join(off)}")


# --- a bot that is typed into the settings -----------------------------------------------------------

def words_of(cfg, which="A"):
    """What makes this bot another one than today's best: its council's words, or ``typed:NAME``. None where there is no second one."""
    if "the one" in cfg:
        return cfg["the one"] if which == "A" else None
    if not cfg["words"] and not K.practice():
        sys.exit("nobody sits yet: told.py choose")
    if which == "A":
        said = cfg["words"] or os.environ.get("WORDS") or cfg["practice words"]
    else:
        said = cfg["words B"] if cfg["words"] else os.environ.get("WORDS_B", cfg["practice words B"])
    return (said if said.startswith(TYPED) else B.right_words(cfg, said)) if said else None


def sitting(cfg):
    """Everybody who sits, by his words. Nobody, while nobody is chosen."""
    if "the one" not in cfg and not cfg["words"] and not K.practice():
        return []
    return [w for w in (words_of(cfg), words_of(cfg, "B")) if w]


def typed(cfg, words):
    """The settings' entry of a typed bot, or None."""
    if not words or not words.startswith(TYPED):
        return None
    one = cfg["typed"].get(words[len(TYPED):])
    return one if isinstance(one, dict) else sys.exit(f'nobody called {words[len(TYPED):]} is typed into the settings ("typed"). There: {", ".join(names_typed(cfg)) or "nobody"}')


def names_typed(cfg):
    return [k for k in cfg["typed"] if k != "about"]


def template(cfg, one):
    """The whole name with its places still open. ``words`` alone: today's best with these words in the place of its price and credit."""
    return one["name"] if one.get("name") else "both:council:{FILE}&patch={MEND}&{COUNCIL}&" + (one.get("words") or "") + "|over:{SEARCH}@patched:blueprint:{FILE}|{MEND}"


def pieces_of_name(cfg):
    """What the places in capitals stand for: today's best's own file with its card tables and reading, its mend, its council, its thinking."""
    file = "{}?tables={}&read={}&map=1".format(*K.place_of(cfg, cfg["file"]), cfg["read"])
    return {"FILE": file, "MEND": f"{K.place_of(cfg, 'patch')[0]}?from={cfg['patch from']:g}", "COUNCIL": cfg["council"], "SEARCH": cfg["searchers"]["D"]["search"]}


def whole_name(cfg, one):
    """A typed bot word for word, as the engine gets it."""
    said = pieces_of_name(cfg)
    return re.sub(r"\{([\w-]+)( cards)?\}", lambda m: said[m[1]] if m[1] in said else K.place_of(cfg, m[1])[1 if m[2] else 0], template(cfg, one))


def off_the_list(cfg, one):
    """Which words of its name stand in NOT_IN_AN_EXAM."""
    return B.kept_out() & set(re.findall(r"(?:^|[:&?|@])(\w+)=", template(cfg, one)))


def is_told(cfg, words):
    """Whether this bot is told that it sits alone. The braver exam's two are; a typed one is too, unless its entry says ``"told": false``."""
    return (typed(cfg, words) or {}).get("told", True)


ONLY_TOLD = ("shared", "door", "upper", "fits", "shout", "clean")      # words of the council that mean something only if it is told that it sits alone


# The council's words that say what somebody who fakes weakness may take: what a hand costs, how much trust there is, who may share it, and from when on it opens.
SHIELD = ("pays", "credit", "copies", "counts", "lent", "debts", "bold", "sure", "rise", "opens")
# And those that make an open hand win more from the weak, so that it may be worth more to whoever only pretends to be weak: our own file as a plan, planning ahead, and for whom the two are.
BOLDER = ("plans", "ahead", "trust")


def other_shield(cfg, words):
    """The words by which a cheat may take something else from this bot than from today's best. An untold bot goes without the owner's line about a cheat only if there are none."""
    has = lambda text: {w: re.findall(rf"[&?]{w}=([^&|@]*)", "&" + text) for w in (*SHIELD, *BOLDER)}
    mine, best = has(template(cfg, typed(cfg, words))), has(base_words(cfg))
    return [w for w in (*SHIELD, *BOLDER) if mine[w] != best[w]]


def owners_line(cfg):
    """What the owner says about a cheat against this very bot. The settings hold one line, or one for each bot by its name: {"told": {"holds": ..., "said": ...}, ...}.
    One line for two bots is the told ones': an untold bot beside another one needs its own, because somebody who fakes weakness takes something else from it."""
    what = "somebody who fakes weakness"
    line = cfg[what]
    if isinstance(line, dict) and "holds" not in line:
        if strange := set(line) - {called(cfg, x) for x in ("AB" if B.two(cfg) else "A")} - set(cfg.get("who sits") or []):
            sys.exit(f'"{what}" in the settings speaks of {", ".join(sorted(strange))}, who doesn\'t sit here')
        line = line.get(called(cfg))
    elif cfg.get("which") and not is_told(cfg, words_of(cfg)):
        line = None
    return K.found({what: line}, what)


def right_typed(cfg, name):
    """Everything that can be wrong with a typed bot's entry, before a hand is played."""
    one = typed(cfg, TYPED + name)
    wrong = lambda why: sys.exit(f"{name}, as it is typed into the settings: {why}")
    said, carries = template(cfg, one), one.get("carries", {})
    if not re.fullmatch(r"[A-Za-z][\w-]*", name) or name in ("A", "B", "typed"):
        wrong("another name, please: letters, digits, - and _, and not A, B or typed")
    if bool(one.get("name")) == bool(one.get("words")):
        wrong('either "words" (the council\'s, on today\'s best) or "name" (the whole bot)')
    if not one.get("parts") or not isinstance(one["parts"], list):
        wrong('"parts" is missing: a list that says in plain words what is in it. It stands on the page')
    if re.search(r"[\s,]", re.sub(r"\{[\w-]+ cards\}", "", said)) or not re.match(r"(ask:on:)?both:", said):
        wrong("a whole bot's name begins with both:, or with ask:on:both: if it asks the one-blind question, and holds no comma and no space")
    if said.startswith("ask:") != ("|over:tiny=check&{SEARCH}" in said):
        wrong("ask:on: and over:tiny=check&{SEARCH} go together: a searcher has to know its own bet of one blind (council/alone/one_blind/README.md)")
    if re.search(r"~|//|(^|[:=@|&])[/.]|\.(bps|plcp|patch|abs)\b", said):
        wrong("no path stands in the name: {NAME} is a carried file, {NAME cards} its card tables, {FILE} {MEND} {COUNCIL} {SEARCH} are today's best's own")
    open_ = {m[0] for m in re.findall(r"\{([^{} ]*)( cards)?\}", said)}
    if no := open_ - {"FILE", "MEND", "COUNCIL", "SEARCH"} ^ set(carries):
        wrong(f"{', '.join(sorted(no))}: every file that it names has to stand in \"carries\", and nothing else")
    filled = said.replace("{COUNCIL}", cfg["council"])
    told, many = one.get("told", True), {w: len(re.findall(rf"[&?]{w}=", filled)) for w in ("pays", "credit", *ONLY_TOLD)}
    if told not in (True, False):
        wrong('"told" is true or false, without quotes')
    if many["pays"] != 1 or many["credit"] != 1 or told and (many["shared"] != 1 or "&shared=off" not in filled):
        wrong("shared=off, pays= and credit= have to stand in it once each: this is the exam of a bot that is told that it sits alone. A bot that isn't told says so in its entry: \"told\": false")
    if not told and (has := [w for w in ONLY_TOLD if many[w]]):
        wrong(f'its entry says "told": false, and yet {", ".join(has)}= stands in its name: only a told council has that')
    for file, f in carries.items():
        if not re.fullmatch("[0-9a-f]{64}", f.get("sha256") or "") or not f.get("at"):
            wrong(f"{file}: at, sha256 (all 64 digits) and cards")
        if f.get("cards") and "/" not in f["cards"] and f["cards"] not in {**cfg["cards"], **one.get("cards", {})}:
            wrong(f"{file}: nobody knows the card tables {f['cards']}. There are {', '.join(cfg['cards'])}, and \"cards\" of its own entry may hold a recipe")
        if file in cfg["files"] and cfg["files"][file]["sha256"] != f["sha256"]:
            wrong(f"another file is called {file} here already")
    if no := off_the_list(cfg, one) ^ set(one.get("off the list", [])):
        wrong(f"{', '.join(sorted(no))}: the words of its name that stand in NOT_IN_AN_EXAM (tools/exam/make_config.py) are {' '.join(sorted(off_the_list(cfg, one))) or 'none'}. \"off the list\" has to name exactly them")
    knows_its_examiner(cfg, name)
    return one


def knows_its_examiner(cfg, name):
    """A bot that carries the file of somebody who sits at a counted table knows its examiner. Then nothing starts."""
    at_table = {cfg["files"][t]["sha256"]: t for t in cfg["strong"]}
    at_table.update({x: t for t, all_ in cfg["other forms"].items() if t != "about" for x in all_})
    for file, f in typed(cfg, TYPED + name).get("carries", {}).items():
        if t := at_table.get(f["sha256"]):
            sys.exit(f"NOT PLAYED: {name} carries `{file}` ({f['sha256'][:8]}...), and that is `{t}`, who sits at counted tables. It would know its examiner. It needs another file there")


def with_files(cfg, words):
    """The settings with the files that a typed bot carries among the others, so that every machine holds them against their sha256s like the rest."""
    one = typed(cfg, words)
    if not one:
        return cfg
    knows_its_examiner(cfg, words[len(TYPED):])
    for file, f in one.get("carries", {}).items():
        B.SIZES.setdefault(file, f.get("size", "size not given"))
    return {**cfg, "files": {**cfg["files"], **{k: {x: y for x, y in f.items() if x != "size"} | {"how": f.get("how", "carried by the bot that sits here; the manager has to deliver it")} for k, f in one.get("carries", {}).items()}},
            "cards": {**cfg["cards"], **one.get("cards", {})}}


def chosen(cfg, word=None):
    for w in sitting(cfg):
        cfg = with_files(cfg, w)
    mine = cfg["bases"][base(cfg)]
    noise = {} if cfg["words"] else mine.get("noise", {})       # choose writes it down, and from then on measure alone changes it
    return B_chosen({**cfg, "hands": {**cfg["hands"], **mine.get("hands", {})}, "noise": {**cfg["noise"], **noise}}, word)


def needs(cfg, part):
    """The files of a part, those that the bots carry too."""
    out = K_needs(cfg, part)
    return out if part["kind"] == "check" else out + [f for w in sitting(cfg) for f in (typed(cfg, w) or {}).get("carries", {}) if f not in out]


def checked(cfg):
    """It is chosen, and what sits is typed right."""
    if cfg["open"]:
        sys.exit(f"the exam isn't closed: {', '.join(cfg['open'])}. told.py choose, then one commit")
    for words, off in ((cfg["words"], cfg.get("off the list", [])), (cfg["words B"], cfg.get("off the list B", []))):
        if typed(cfg, words):
            right_typed(cfg, words[len(TYPED):])
        elif words:
            B.named_right(cfg, words, off)


# --- who sits where -------------------------------------------------------------------------------

def parts(cfg, small=None):
    """Every part. ``place``: its seed. ``from``: its first table number. Parts that differ only in the strangers, or in how many are weak, share a seed and are far apart in it.
    ``shown``: it stands on the page and decides nothing. ``if``: it is played only if fcpa6 meets another bot than today's best."""
    out, direct = {}, " direct" if any(typed(cfg, w) for w in sitting(cfg)) else ""

    def add(name, place, from_=0, **x):
        out[name] = {"name": name, "place": place, "from": from_ * FAR, "hands": cfg["session"], "test": 1, "first": True, **x}

    s, strong = cfg["sessions"], cfg["strong"]
    for test in (1, 2):
        for i, kind in enumerate(cfg["weak"]):
            for j, n in enumerate(cfg["weak ones"]):
                for k, t in enumerate(strong):
                    add(f"{kind}-{n}-{t}-{test}", 3 * (test - 1) + i, len(strong) * j + k, kind="mixed", weak=n, of=kind, table=t, test=test, sessions=s[f"mixed {kind}"])
        for k, t in enumerate(cfg["strangers"]):
            add(f"{t}-{test}", 5 + test, k, kind="strong", table=t, test=test, sessions=s["strong"])
        for i, kind in enumerate(cfg["weak"]):
            add(f"{kind}-{test}", 3 * (test - 1) + i, 50, kind="weak", table=kind, test=test, sessions=s[f"weak{direct} {kind}"])
    add("fcpa6", 8, kind="attack", table="fcpa6", sessions=s["fcpa6"], hands=cfg["attack session"])
    for i, (name, n, of, t) in enumerate((("check-bad", 3, "amateur", "small"), ("check-mixed", 2, "formula", "second"), ("check-strong", 0, None, "bot"))):
        add(name, 9 + i, kind="check", weak=n, of=of, table=t, sessions=s["chips"])
    for a in ("fcpa6", "wide-t"):
        add(f"{a}-full" if a == "fcpa6" else a, 8, 1 + ("fcpa6", "wide-t").index(a), kind="attack", table=a, sessions=s[a + " full"], hands=cfg["attack session"], **{"if": "fcpa6"})
    for i, (kind, t) in enumerate(zip(cfg["weak"], ("small", "second", "bot"))):
        add(f"{kind}-1-{t}", i, 60, kind="mixed", weak=1, of=kind, table=t, sessions=s["one weak"], shown=True)
    for name in cfg["again"]:
        out["again-" + name] = {**out[name], "name": "again-" + name, "again": name, "sessions": s["again"]}
    return {k: {**p, "sessions": min(small, p["sessions"]) if small else p["sessions"]} for k, p in out.items()}


def names_of(cfg, part):
    """The bots of a part, in the order of the rows. ``more``: what the told bot wins more than today's best, each in its own sessions, each hand judged in one chair; at five weak ones: more than
    itself untold, if its lead there is known from the braver exam (`before`). ``same``: the file under a second name, which must read exactly 0. For the attacker ``both`` and ``rival``, the two by themselves."""
    who = {"attack": ["both", "rival"], "check": ["thinker"]}.get(part["kind"], ["more", "same"])
    return [who[0], who[0] + " B", *who[1:]] if B.two(cfg) and part["kind"] != "check" else who


def key_of(cfg, p):
    """The kind of table, as the settings call it for its noise and its seconds."""
    if p["kind"] in ("check", "attack", "strong"):
        return {"check": "chips", "attack": p["table"], "strong": "strong"}[p["kind"]]
    return f"{p['kind']}{' direct' if p['kind'] == 'weak' and any(typed(cfg, w) for w in sitting(cfg)) else ''} {p.get('of') or p['table']}"


def hours_of(cfg, p):
    """How long a part takes on one free machine with 4 cores. The seconds were measured there, with one bot beside today's best and with two."""
    one, two = cfg["seconds"][key_of(cfg, p)]
    return p["sessions"] * p["hands"] * (two if B.two(cfg) else one) / 3600 / 4


def untold(words):
    if not words.endswith(TOLD):
        sys.exit(f"a told bot's words end with {TOLD}, and not so: {words}")
    return words[:-len(TOLD)]


def bots(cfg):
    """Everybody word for word. Today's best is the one of the settings' "base", as its frozen page has it. ``word``: what is played at five weak ones."""
    words_of(cfg)
    said_ = pieces_of_name(cfg)
    whole_ = lambda words: "both:council:{FILE}&patch={MEND}&{COUNCIL}&WORDS|over:{SEARCH}@patched:blueprint:{FILE}|{MEND}".replace("WORDS", words).format(**said_)
    out = {"file": "blueprint:" + said_["FILE"], "rival": whole_(base_words(cfg)), "same": "same", "thinker": "player:think:" + said_["FILE"]}
    for x, said in zip(("", " B"), sitting(cfg)):
        one = typed(cfg, said)
        out["both" + x] = whole_name(cfg, one) if one else whole_(said)
        out["more" + x] = f"apart:{out['both' + x]} than {out['rival']}"
        if one:         # it sat nowhere before, so it is held against today's best there too
            out["word" + x] = out["more" + x]
            continue
        # The same bot without the word: said once in its name, and nothing else changes.
        whole = out["both" + x]
        assert whole.count(said) == 1
        out["word" + x] = f"apart:{whole} than {whole.replace(said, untold(said))}"
    return out


def ways(cfg, part):
    return cfg["ways"]["mixed" if part.get("weak") else "strong" if part["kind"] == "check" else part["kind"]]


def best_way(cfg, part):
    return max(K.WAYS.index(w) for w in ways(cfg, part).split(","))


def command(cfg, part, first, count, seeds, prog, threads):
    all_, t, kind = bots(cfg), part["table"], part["kind"]
    arms = [all_[n.replace("more", "word") if kind == "weak" else n] for n in names_of(cfg, part)]
    table = t
    if t in cfg["files"]:
        at, cards = K.place_of(cfg, t)
        who = f"plcp:{at}?tables={cards}" if at.endswith(".plcp") else f"blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1"
        table = f"mixed:{part['weak']}:{part['of']}:{who}" if part.get("weak") else "strong:" + who
    whole_from = cfg["whole_from"].get(part.get("of") or t, cfg["whole_from"]["elsewhere"])
    more = {"--whole-from": None if kind == "check" else whole_from, "--awake": "yes" if cfg["awake"] and kind != "attack" else None, "--each": "no", "--rivers": "whole" if "more" in names_of(cfg, part) else None,
            "--own-parts": cfg["own parts"]["mixed" if part.get("weak") else "weak"] if part.get("weak") or kind == "weak" else None}
    return [str(x) for x in [prog, "--plain", all_["file"], "--arms", ",".join(arms), "--table", table, "--players", seeds["players"][part["test"] - 1], "--seed", seeds["deals"] + (part["place"] % 4 if K.practice() else part["place"]),
                             "--hands", part["hands"], "--first", part["from"] + first, "--count", count, "--pairs", 100 if kind in ("check", "attack") else cfg["pairs"].get(kind, cfg["pairs"]["elsewhere"]),
                             "--ways", ways(cfg, part), "--threads", threads, *(y for k, v in more.items() if v is not None for y in (k, v))]]


def settings_at():
    """settings.json, or a second exam's own: settings-safe.json with EXAM=safe."""
    return os.path.join(HERE, K.of_exam("settings") + ".json")


def second(cfg, name):
    """The settings of a second exam behind the first: the same cards, sizes, limits and typed bots, nobody chosen, no line of the owner's, and who sits in the first one among the tries before it."""
    if not cfg.get("who sits") or cfg["open"]:
        sys.exit("first choose who sits in the first exam: a second one is another try, and its page has to name the one before it")
    out = {k: v for k, v in cfg.items() if k not in ("who sits", "off the list", "off the list B")}
    tried = [f"`{x}` in the told exam right before this one, on the same cards and against the same people" for x in cfg["who sits"]]
    return {**out, "open": ["who sits"], "words": None, "words B": None, "somebody who fakes weakness": None, WHO: {**cfg[WHO], "A": None, "B": None}, "tries before": [*cfg["tries before"], *tried],
            "behind": f"This is the exam `{name}`. It is played after the one in settings.json, by the same machines (PLAN.md, \"A second exam behind it\")"}


def commit():
    """As the kit's, with this folder's files: the commit stays the one it began with as long as the engine and the kit are the same."""
    if K.made_from()[0]:
        return K.made_from()[0]
    at, now = os.path.join(K.work(), "commit"), K.git("rev-parse", "HEAD")
    if os.path.exists(at):
        began = open(at).read().strip()
        if K.git("cat-file", "-t", began) == "commit" and not K.git("diff", "--stat", began, now, "--", "engine", *(os.path.relpath(x, K.ROOT) for x in [*KIT, settings_at()])):
            return began
    with open(at, "w") as f:
        f.write(now + "\n")
    return now


def line(cfg):
    """Every part that has to be there, in one line, for the machines: first what needs the outside bot's file, then the large stranger, the small one, `big-tree`, and then what needs our own bot alone."""
    def place(p):
        needs = set(K.needs(cfg, p))
        return next((i for i, f in enumerate(("bot", "second", "small", "big-tree")) if f in needs), 4)
    all_ = {k: p for k, p in parts(cfg, K.small()).items() if "if" not in p and "shown" not in p}
    return {p["name"]: p for p in sorted(all_.values(), key=lambda p: (place(p), "again" not in p))}       # the twice played first, far from what they repeat


def machines(cfg, n, left_out=()):
    """What each of n free machines with 4 cores plays, so that all end together: its hours and its (part, share)s. What is only shown comes after everything else, from one
    heap for all of them, and its hours are in here. The outside bot's file sits on as few of the first ones as can be."""
    main = {k: p for k, p in line(cfg).items() if not set(K.needs(cfg, p)) & set(left_out)}
    shown = sum(K.hours_of(cfg, p) for p in parts(cfg, K.small()).values() if "shown" in p) / n
    load, work = K.dealt(cfg, main, n, [K.SETUP + shown] * n)
    return list(zip(load, work))


def missing(kit, cfg, from_):
    """As play.py's, with this exam's own words for a free machine. The full attackers are missing only if fcpa6 meets another bot, and what is only shown never is."""
    lines, all_ = B._missing(kit, cfg, from_).splitlines(), parts(cfg, K.small())
    asked = differs(cfg, load(cfg).get("fcpa6", ([], {}))[1].values())
    out, late = [], []
    for x in lines:
        m = re.fullmatch(r'EXAM=\S* PART="(\S+)" (SHARE=\S+) bash \S+', x)
        if not m or "if" in all_[m[1]] and not asked:
            out += [] if m else [x]
            continue
        (late if "shown" in all_[m[1]] else out).append((f"EXAM={os.environ['EXAM']} " if os.environ.get("EXAM") else "") + f"{m[2]} python3 docs/research/runs/exam/told/told.py free {m[1]}")
    if not any("SHARE=" in x for x in out):
        out = ["nothing is missing"]
    return "\n".join(out + (["and of what is only shown and decides nothing:", *late] if late else []))


def load(cfg):
    """Everything packed, by part, with its sessions counted from 0."""
    all_, out = parts(cfg, K.small()), {}
    for name, (heads, rows) in K_load().items():
        from_ = all_[name]["from"] if name in all_ else 0
        out[name] = (heads, {n - from_: r for n, r in rows.items()})
    return out


def alike(cfg, r):
    """For each bot that sits: is it one and the same as today's best to this attacker, in this session?"""
    told = lambda a: {k: v for k, v in a.items() if k not in ("thinking", "pricing")}
    *bots_, rival = map(told, r["arms"])
    return [b == rival for b in bots_]


def differs(cfg, rows):
    """Whether fcpa6 met another bot in one of these sessions. A yes or a no: nobody sees a figure."""
    return any(not all(alike(cfg, r)) for r in rows)


def in_pieces(cfg, part, threads, share="1/1", seconds=400):
    """Every machine cuts a share the same way, whatever its cores are, so that all speak of the same pieces: about ten minutes on 4 cores, and never far above."""
    a_session = K.hours_of(cfg, part) * 3600 * 4 / part["sessions"]
    return K.pieces(part["sessions"], 4 * math.ceil(seconds / a_session), share)


K_load, K_needs, B_chosen = K.load, K.needs, B.chosen
for name_, own_ in {"chosen": chosen, "needs": needs, "words_of": words_of, "checked": checked, "in_pieces": in_pieces, "parts": parts, "names_of": names_of, "hours_of": hours_of, "command": command, "commit": commit, "machines": machines, "best_way": best_way}.items():
    setattr(K, name_, own_)
    if hasattr(B, name_):
        setattr(B, name_, own_)
B.P.missing = missing
B.second = lambda cfg, i, n: []         # nobody has a fixed second share here: see "Until nothing is missing"


# --- who sits: from the braver exam ----------------------------------------------------------------

def braver_exam():
    """What the braver exam says of each of its candidates. Its rows are in ../braver/rows, whichever exam of ours asks."""
    now = os.environ.pop("EXAM", None)
    try:
        return _braver_exam()
    finally:
        if now is not None:
            os.environ["EXAM"] = now


def _braver_exam():
    """Read by its own program out of its own rows: the words, the names that came off the list, the verdict, and the lead at five weak ones."""
    U = program("braver_itself")
    cfg = U.K.settings(os.path.join(BRAVER, "settings.json"))
    got, out = U.K.load(), {}
    for x in "AB" if U.two(cfg) else "A":
        one, rows = U.only(cfg, got, x) if U.two(cfg) else (cfg, got)
        figs, wrong = U.measured(one, rows, U.parts(one))
        if wrong:
            sys.exit("the braver exam can't be read yet: " + "; ".join(wrong[:3]))
        said, _, pooled, _ = U.judged(one, figs)
        lead = {k: [round(f.mean, 4), round(f.se, 4)] for k, f in {**{t: pooled[t] for t in ("strangers", *cfg["weak"])}, "fcpa6": figs["fcpa6"], "wide-t": figs["wide-t"]}.items()}
        out[x] = {"lead": lead, "words": U.words_of(cfg, x), "off the list": cfg["off the list" + (" B" if x == "B" else "")], "said": said, "weak": {t: [round(pooled[t].mean, 4), round(pooled[t].se, 4)] for t in cfg["weak"]}}
    if U.two(cfg):      # one against the other, from the same sessions: closer than by way of the old best bot
        all_ = U.parts(cfg)

        def between(table):
            rows = {n: got[n][1] for n in (f"{table}-1", f"{table}-2")}
            f = U.K.average([U.K.of_sessions([r[i] for i in sorted(r)], lambda x, w=U.K.best_way(cfg, all_[n]): x["arms"][0]["ways"][w] - x["arms"][1]["ways"][w]) for n, r in rows.items()])
            return [round(f.mean, 4), round(f.se, 4)]
        less = {t: between(t) for t in cfg["weak"]}
        out["A"]["over"], out["B"]["over"] = {"B": less}, {"A": {t: [-m, e] for t, (m, e) in less.items()}}
    return out


def untold_over(cfg, had, x):
    """What a bot of the braver exam won there more than the base, by weak kind. The base itself, untold, is the base."""
    b = base(cfg)
    return had[x]["weak"] if b == "today" else {t: [0.0, 0.0] for t in cfg["weak"]} if x == b else had[x]["over"][b]


def choose(cfg, who, had=None, app=None):
    """Who sits: one or two bots. A and B are the braver exam's candidates, with their words there and ``shared=off``, and only who passed there; any other name is a bot that is typed into the settings."""
    if not cfg["open"]:
        sys.exit("it is chosen already: git checkout settings.json first")
    who = names_typed(cfg) if who == ["typed"] else who
    if not 1 <= len(who) <= 2 or len(set(who)) < len(who) or set(who) - set("AB") - set(names_typed(cfg)):
        sys.exit(f"choose A, choose B, choose A B, or a bot that is typed into the settings ({', '.join(names_typed(cfg)) or 'there is none'}), and no more than two")
    who = sorted(who, key=lambda x: (x not in "AB", x))
    old = [x for x in who if x in "AB"]
    had = had() if callable(had) and (old or base(cfg) != "today") else {} if callable(had) else had or {}
    right_base(cfg, app, had)
    if no := [x for x in old if x not in had or not had[x]["said"].startswith("passes")]:
        sys.exit(f"{' and '.join(no)} didn't pass the braver exam ({'; '.join(had[x]['said'] if x in had else 'it did not sit there' for x in no)}), so it isn't played here")
    out = {**cfg, "open": [], "who sits": who, "noise": {**cfg["noise"], **cfg["bases"][base(cfg)].get("noise", {})}, WHO: {"about": cfg[WHO]["about"], **{x: untold_over(cfg, had, x) if x in old else None for x in "AB"}}}
    for x, place in zip((*who, None), ("", " B")):
        out["words" + place], out["off the list" + place] = (None, []) if not x else (had[x]["words"] + TOLD, had[x]["off the list"]) if x in old else (TYPED + x, right_typed(cfg, x).get("off the list", []))
        if x in old:
            B.named_right(cfg, out["words" + place], out["off the list" + place])
    if len(who) == 2 and len(set(x[1] for x in bots(chosen(out)).items() if x[0].startswith("both"))) < 2:
        sys.exit("the two are one and the same bot")
    for x in who:
        if x not in old and whole_name(chosen(out), typed(out, TYPED + x)) == bots(chosen(out))["rival"]:
            sys.exit(f"{x} is today's best")
    return out


def called(cfg, which="A"):
    """A bot's own name, whichever place it has here."""
    if typed(cfg, said := words_of(cfg, which)):
        return said[len(TYPED):]
    return cfg["who sits"]["AB".index(cfg.get("which", which))] if cfg.get("who sits") else cfg.get("which", which)


def before(cfg):
    """What the bot, untold, won more than today's best at five weak ones in the braver exam, by kind. In a practice nobody knows, and the page is a dry run."""
    if typed(cfg, words_of(cfg)):       # it is played against today's best itself, so there is nothing to add
        return {t: K.Fig(0.0, 0.0) for t in cfg["weak"]}
    x = cfg[WHO][called(cfg)]
    return {t: K.Fig(*x[t]) if x else K.Fig(0.0, 1.0) for t in cfg["weak"]}


# --- reading ---------------------------------------------------------------------------------------

def measured(cfg, got, all_):
    """The figures of one bot, and what is wrong with the rows."""
    figs, wrong = {}, []
    heads = [{k: v for k, v in h.items() if k != "files"} for hs, _ in got.values() for h in hs]
    if any(h != heads[0] for h in heads):
        wrong.append("the rows were made with different settings or engines")
    if heads and heads[0]["settings"] != K.made_by(cfg)["settings"]:
        wrong.append("the rows were made with other settings than these")
    for name, files in K.played_with(got).items():
        if len(files) > 1 or files - {cfg["files"][name]["sha256"]}:
            wrong.append(f"{name}: rows of {' and '.join(sorted(x[:8] for x in files))}, and only one file of its own may have played")
    for name, part in all_.items():     # fcpa6's short part stands before the full ones
        rows = got.get(name, ([], {}))[1]
        if "if" in part and figs.get("fcpa6", True) or "shown" in part and sorted(rows) != list(range(part["sessions"])):
            continue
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
        if odd := sum(a["odd"] for r in rows for a in r["arms"]):
            wrong.append(f"{name}: {odd} times a bot said something else about its hand than it played")
        if "same" in who and any(arm(r, "same")[k] != v for r in rows for k, v in (("chips", 0), ("ways", [0, 0, 0]), ("forks", 0))):
            wrong.append(f"{name}: the file under a second name didn't read exactly 0")
        if part["kind"] == "attack":
            figs[name] = fig(lambda r: arm(r, "both")["ways"][w] - arm(r, "rival")["ways"][w]) if "if" in part else not differs(cfg, rows)
            continue
        a = who[0]
        figs[name], figs[name + " chips"], figs[name + " apart"] = fig(lambda r: arm(r, a)["ways"][w]), fig(lambda r: arm(r, a)["chips"]), fig(lambda r: arm(r, a)["ways"][w] - arm(r, a)["chips"])
        figs[name + " forks"] = 100 * sum(arm(r, a)["forks"] for r in rows) / sum(r["hands"] for r in rows)
    return figs, wrong


def over(cfg, figs, what="", kinds=None, ones=None, files=None, tests=(1, 2)):
    """The mean of the mixed tables, each counting the same."""
    return K.average([figs[f"{k}-{n}-{t}-{test}{what}"] for k in kinds or cfg["weak"] for n in ones or cfg["weak ones"] for t in files or cfg["strong"] for test in tests])


def strong(cfg, figs, what="", tests=(1, 2)):
    return K.average([figs[f"{t}-{test}{what}"] for t in cfg["strangers"] for test in tests])


def looks(cfg, figs):
    """The exam's look at itself: what failed. Then it says nothing."""
    sick, bad = [], figs["check-bad"]
    if not (bad.z <= -K.CLEAR and bad.low <= cfg["limits"]["weak"]):
        sick.append(f"the bot that is bad for certain wasn't refused ({bad})")
    sick += [f"{c}: the changed moves and the chips are {figs[c + ' apart']} apart" for c in ("check-bad", "check-mixed", "check-strong") if abs(figs[c + " apart"].z) >= 3]
    for apart, words in ((over(cfg, figs, " apart"), "at the mixed tables"), (strong(cfg, figs, " apart"), "among five strong strangers")):
        if abs(apart.z) >= 3:
            sick.append(f"{words} the ruler and the plain chips of the two bots' own sessions are {apart} apart")
    return sick


def behind(cfg, figs):
    """Where at the mixed tables the bot is 2 errors behind today's best. It refuses nothing: it stands in the headline beside the verdict, and the owner decides."""
    some = [(f"with {n} weak ones", over(cfg, figs, ones=[n])) for n in cfg["weak ones"]] + [(f"beside {k}", over(cfg, figs, kinds=[k])) for k in cfg["weak"]]
    return [f"{words} ({f})" for words, f in some if f.z <= -2]


def judged(cfg, figs, elsewhere=()):
    """PLAN.md, "The rule". Gives the verdict and the reasons."""
    lim, sick, fails = cfg["limits"], looks(cfg, figs) + list(elsewhere), []
    wins = [over(cfg, figs, tests=(t,)) for t in (1, 2)]
    known = without_thinking(cfg), B.known(cfg, "that bot over the fixed file")
    among = strong(cfg, figs)
    for whom, f in (("today's best", among), (B.WITHOUT, among + known[0]["strangers"]), (B.FIXED, among + known[0]["strangers"] + known[1]["strangers"])):
        if f.low <= lim["strong"]:
            fails.append(f"five strong strangers: {f} against {whom}, the limit is {lim['strong']:g}, error included")
    untold_ = before(cfg)
    for k in cfg["weak"]:
        word = K.average([figs[f"{k}-1"], figs[f"{k}-2"]])
        for whom, f in (("today's best", word + untold_[k]), (B.WITHOUT, word + untold_[k] + known[0][k]), (B.FIXED, word + untold_[k] + known[0][k] + known[1][k])):
            if f.low <= lim["weak"]:
                fails.append(f"five of {k}: {f} against {whom}, the limit is {lim['weak']:g}, error included")
    if not figs["fcpa6"]:               # else what they win from today's best stands, and nothing is asked
        he, wide = figs["fcpa6-full"], figs["wide-t"]
        for a, whom, f in (("fcpa6", "today's best", he), ("fcpa6", B.WITHOUT, he + known[0]["fcpa6"]), ("wide-t", B.FIXED, wide + known[0]["wide-t"] + known[1]["wide-t"])):
            if K.too_much(cfg, a, f):
                fails.append(f"{a}: he wins {f} more than from {whom}, the limit is {lim[a]:g}, error included")
    clear = all(f.z >= K.CLEAR for f in wins)
    why = ["a clear win at the mixed tables, in both tests" if clear else f"no clear win at the mixed tables ({wins[0]} and {wins[1]})"]
    if not is_told(cfg, words_of(cfg)):         # an ordinary bot: five weak ones are the second question of every exam before this one, so a clear win there counts too
        five = [K.average([figs[f"{k}-{t}"] for k in cfg["weak"]]) for t in (1, 2)]
        there = all(f.z >= K.CLEAR for f in five)
        why.append(f"{'a clear win' if there else 'no clear win'} at five weak ones, the three kinds together ({five[0]} and {five[1]})")
        clear = clear or there
    said = "the exam says nothing" if sick else "don't adopt" if fails or not clear else "passes"
    return said, sick + fails + why


def only(cfg, got, which):
    """The exam of one of two bots: its words, and rows without the other one's arm. From here on everything is read as if it sat there alone."""
    one = {**cfg, "the one": B.words_of(cfg, which), "which": which}
    all_, stamp, mine, out = parts(cfg, K.small()), K.made_by(cfg)["settings"], K.made_by(one)["settings"], {}
    for name, (heads, rows) in got.items():
        who = names_of(cfg, all_[name])
        i = [k for k, x in enumerate(who) if x.endswith(" B") == (which == "B") or not (x.endswith(" B") or x + " B" in who)]
        out[name] = ([{**h, "settings": mine if h["settings"] == stamp else h["settings"]} for h in heads], {n: {**r, "arms": [r["arms"][k] for k in i], "each": []} for n, r in rows.items()})
    return one, out


def read(cfg, got):
    """The page: one bot, or two on the same cards, each by the same rules and the same lines of this program."""
    if not B.two(cfg):
        return read_one(cfg, got)
    alone, failed = {x: only(cfg, got, x) for x in "AB"}, {}
    for x, (one, rows) in alone.items():
        figs, wrong = measured(one, rows, parts(one, K.small()))
        failed[x] = [] if wrong else looks(one, figs)
    each = {x: read_one(*alone[x], [f"bot {called(cfg, y)}: {w}" for w in failed[y] if w not in failed[x]]) for x, y in ("AB", "BA")}
    if any("**No verdict." in t for t in each.values()):
        return next(t for t in each.values() if "**No verdict." in t)
    all_ = parts(cfg, K.small())

    def between(names):
        rows = [[got[n][1][i] for i in sorted(got[n][1])] for n in names]
        return K.average([K.of_sessions(x, lambda r: r["arms"][0]["ways"][best_way(cfg, all_[n])] - r["arms"][1]["ways"][best_way(cfg, all_[n])]) for n, x in zip(names, rows)])
    of = lambda kind: [n for n, p in all_.items() if p["kind"] == kind and "again" not in p and "shown" not in p]
    top = [f"# Two {'told councils' if all(is_told(cfg, w) for w in sitting(cfg)) else 'bots'} on the same cards", "", "| Bot | Verdict |", "| --- | --- |", *[f"| **{called(cfg, x)}** | **{re.search(r'^# The told exam of .*?: (.+)$', each[x], re.M)[1]}** |" for x in "AB"], "",
           "Each is read by itself, with the same limits, against today's best. If both pass, the owner chooses.", "",
           f"What {called(cfg)} wins more than {called(cfg, 'B')}, from the same sessions; it decides nothing: at the mixed tables {between(of('mixed'))}, among five strong strangers {between(of('strong'))}"
           # At five weak ones a typed bot is held against today's best, one of the braver exam against itself untold: only two of a kind can be told apart there.
           + (f", among five weak ones {between(of('weak'))}" if all(typed(cfg, w) for w in sitting(cfg)) else "") + " bb/100.", ""]
    return "\n".join(top + [f"---\n\n{each[x]}\n" for x in "AB"])


def reader_changed(got):
    """The rule stands in three programs, so the page says it if they aren't those of the rows' commit any more."""
    commit_, changed = next(h["commit"] for hs, _ in got.values() for h in hs), []
    for path in READERS:
        name = os.path.relpath(path, K.ROOT)
        was = subprocess.run(["git", "-C", K.ROOT, "show", f"{commit_}:{name}"], capture_output=True)
        with open(path, "rb") as f:
            if was.returncode:
                return f"**The reader couldn't be held against the rows' commit:** {commit_[:12]} isn't here (`git fetch origin {commit_}`)."
            if was.stdout != f.read():
                changed.append(name)
    return f"**The reader was changed after the rows were played:** `git diff {commit_[:12]} -- {' '.join(changed)}` shows it." if changed else "The reader is the one of that commit, to the letter."


def who_it_is(cfg):
    """What today's best is and what the other one has more, in the page's words."""
    best, one, old = "Today's best is `five` with its mend, the council and `D`'s thinking.", typed(cfg, words_of(cfg)), base_words(cfg)
    if base(cfg) != "today":
        best = f"Today's best is `{base(cfg)}` of the braver exam, untold ([its frozen page]({cfg['bases'][base(cfg)]['page']})): `five` with its mend, `D`'s thinking and the council with the words `{old}`. What it won there over the best bot before it is added wherever somebody is held against that bot without its thinking or against the fixed file, with its error."
    if not one:
        return [f"{best} {called(cfg)} is the same, and its council's words are `{words_of(cfg)}` instead of `{old}`."]
    carries = [f"`{k}` ({f['sha256'][:8]}...)" for k, f in one.get("carries", {}).items()]
    return [f"{best} {called(cfg)} is a bot that never sat in the braver exam. **What is in it,** as it was typed into the settings:", "", *[f"- {x}" for x in one["parts"]], "",
            f"Files that it carries: {', '.join(carries) or 'none'}. None of them sits at a counted table.", "", "Its whole name, in which {FILE}, {MEND}, {COUNCIL} and {SEARCH} are today's best's own:", "", f"`{template(cfg, one)}`"]


def read_one(cfg, got, elsewhere=()):
    """The page of one bot."""
    all_ = parts(cfg, K.small())
    top = ["# DRY RUN on practice seeds: no figure here means anything", ""] if K.practice() else []
    figs, wrong = measured(cfg, got, all_)
    if cfg["open"] and not K.practice():
        wrong.append(f"not chosen yet: {', '.join(cfg['open'])}")
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", "", *[f"- {w}" for w in wrong]])
    said, why = judged(cfg, figs, elsewhere)
    (safe, said_of_him), told = owners_line(cfg), is_told(cfg, words_of(cfg))
    other = [] if told else other_shield(cfg, words_of(cfg))
    if said == "passes" and not told and (not other or safe):
        said = "passes: it may be adopted on the owner's word"
    elif said == "passes":
        said = "passes: adopted on the owner's word, for tables where nobody else is ours" if safe else "passes the tables, BUT NOT TO BE ADOPTED YET: " + (
            "the owner's line says that a cheat takes too much" if said_of_him else "the owner's line on what a cheat may take isn't in the settings")
    if said.startswith("passes") and (worse := behind(cfg, figs)):
        said += f". CLEARLY BEHIND AT MIXED TABLES {' AND '.join(worse)}"
    untold_ = before(cfg)
    hands, of_mixed = lambda p: p["sessions"] * p["hands"], [n for n, p in all_.items() if p["kind"] == "mixed" and "again" not in p and "shown" not in p]
    lines = top + [f"# The told exam of {called(cfg)}: {said}", "", *who_it_is(cfg), "",
                   *K.played_from(cfg, got), reader_changed(got), "", f"Try number {len(cfg['tries before']) + (2 if cfg.get('which') == 'B' else 1)} of a bot that thinks. Before it: {'; '.join(cfg['tries before'])}.", "", "Why this verdict:", "",
                   *[f"- {w}" for w in why], "", *(["**The word is right only where nobody else at the table is ours.** Whoever seats the bot says it, and with a second bot of ours at the table it must stay out.", "",
                   "**What a cheat may take** is the owner's to say. " + (said_of_him or "His line isn't there yet."), ""] if told else
                   ["**This bot isn't told that it sits alone.** " + ("It guards itself against a second bot of ours at the table as today's best does, so it may sit anywhere today's best may." if not other else
                    (f"**It doesn't guard itself as today's best does** ({', '.join(w + '=' for w in guard)})" if (guard := [w for w in other if w in SHIELD]) else
                     f"It guards itself against a second bot of ours at the table as today's best does, **but it plays its open hands in another way** ({', '.join(w + '=' for w in other)})")
                    + ", so what a cheat may take is the owner's to say. " + (said_of_him or "His line isn't there yet.")), ""]),
                   f"## Mixed tables: what {called(cfg)} wins more than today's best", "", f"bb/100, one standard error after the ±. {sum(hands(p) for p in all_.values() if p['kind'] == 'mixed' and 'again' not in p and 'shown' not in p and p['test'] == 1):,} hands a test.", "", "| | Test 1 | Test 2 | Both | In plain chips |", "| --- | ---: | ---: | ---: | ---: |"]
    row = lambda words, bold="", **x: f"| {bold}{words}{bold} | {over(cfg, figs, tests=(1,), **x)} | {over(cfg, figs, tests=(2,), **x)} | {bold}{over(cfg, figs, **x)}{bold} | {over(cfg, figs, ' chips', **x)} |"
    lines += [row("All of them", "**"), *[row(f"{n} weak ones of five", ones=[n]) for n in cfg["weak ones"]], *[row(f"Beside `{k}`", kinds=[k]) for k in cfg["weak"]],
              *[row(f"The others are `{t}`{'' if t in cfg['strangers'] else ', our own kin'}", files=[t]) for t in cfg["strong"]], "",
              "| Beside | " + " | ".join(f"{n} of five" for n in cfg["weak ones"]) + " |", "| --- |" + " ---: |" * len(cfg["weak ones"]), *[f"| {k} | " + " | ".join(str(over(cfg, figs, kinds=[k], ones=[n])) for n in cfg["weak ones"]) + " |" for k in cfg["weak"]], "",
              f"Moves that differ in 100 hands: {sum(figs[n + ' forks'] for n in of_mixed) / len(of_mixed):.1f}.", "",
              "## Among five strong strangers: less than today's best?", "", f"{hands(all_[cfg['strangers'][0] + '-1']):,} hands a table and test. The limit is {cfg['limits']['strong']:g}, error included.", "", "| Five of | Test 1 | Test 2 | Both | In plain chips | Moves that differ in 100 hands |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    lines += [f"| {t} | {figs[t + '-1']} | {figs[t + '-2']} | {K.average([figs[t + '-1'], figs[t + '-2']])} | {K.average([figs[t + '-1 chips'], figs[t + '-2 chips']])} | {(figs[t + '-1 forks'] + figs[t + '-2 forks']) / 2:.1f} |" for t in cfg["strangers"]]
    lines += [f"| **All three** | {strong(cfg, figs, tests=(1,))} | {strong(cfg, figs, tests=(2,))} | **{strong(cfg, figs)}** | {strong(cfg, figs, ' chips')} | |", "",
              *(["## Among five weak ones", "", f"Played here against today's best itself, because it never sat in the braver exam. The limit is {cfg['limits']['weak']:g}, error included.", "",
                 "| Five of | Hands a test | Test 1 | Test 2 | Both: more than today's best |", "| --- | ---: | ---: | ---: | ---: |"] if typed(cfg, words_of(cfg)) else
                ["## Among five weak ones: does the word cost anything?", "", f"Played here: the same bot told, less itself untold. The last column adds what it won there untold in its own exam ([`../braver/`](../braver/)). The limit is {cfg['limits']['weak']:g} for the last column, error included.", "",
                 "| Five of | Hands a test | Told less untold | Untold less today's best, its own exam | Told less today's best |", "| --- | ---: | ---: | ---: | ---: |"])]
    for k in cfg["weak"]:
        word = K.average([figs[f"{k}-1"], figs[f"{k}-2"]])
        between = f"{figs[k + '-1']} | {figs[k + '-2']}" if typed(cfg, words_of(cfg)) else f"{word} | {untold_[k]}"
        lines.append(f"| {k} | {hands(all_[k + '-1']):,} | {between} | {word + untold_[k]} |")
    alone_ = [n for n, p in all_.items() if "shown" in p]
    lines += ["", "## One weak one and four strong ones: shown, and it decides nothing", ""]
    lines += ["| Table | Hands | More than today's best | In plain chips |", "| --- | ---: | ---: | ---: |"] if any(n in figs for n in alone_) else []
    lines += [f"| one {all_[n]['of']}, four {all_[n]['table']} | {hands(all_[n]):,} | {figs[n]} | {figs[n + ' chips']} |" if n in figs else f"One {all_[n]['of']}, four {all_[n]['table']}: not played whole, so not read." for n in alone_]
    lines += ["", f"fcpa6, who knows our file and nobody's notes ({hands(all_['fcpa6']):,} hands, five of ours): " + (f"{'the told bot' if told else called(cfg)} and today's best are one bot to him, to the last digit. So what he and wide-T win from today's best stands, and neither was asked again." if figs["fcpa6"] else
              f"**he meets another bot,** so both attackers were played in full. More than from today's best, fcpa6 wins {figs['fcpa6-full']} ({hands(all_['fcpa6-full']):,} hands, the limit is {cfg['limits']['fcpa6']:g}) and wide-T {figs['wide-t']} "
              f"({hands(all_['wide-t']):,} hands; the limit, {cfg['limits']['wide-t']:g}, is over the fixed file)."), "",
              "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-mixed", "check-strong")) + ".",
              f"The ruler beside the plain chips of the same sessions: {over(cfg, figs, ' apart')} apart at the mixed tables, {strong(cfg, figs, ' apart')} among five strong strangers."]
    return "\n".join(lines)


def errors(cfg, got):
    """Of a practice alone: how far one dealt hand is off, in big blinds, by the ruler and by the plain chips, and the seconds a hand. No mean."""
    if not K.practice():
        sys.exit("only of a practice: nobody looks into counted rows before they are read")
    if B.two(cfg):
        for x in "AB":
            print(f"Bot {called(cfg, x)}")
            errors(*only(cfg, got, x))
        return
    print("| Part | Hands | One hand is off by | In plain chips | Moves that differ in 100 hands | Core seconds a hand |\n| --- | ---: | ---: | ---: | ---: | ---: |")
    for name, part in parts(cfg, K.small()).items():
        rows = list(got.get(name, ([], {}))[1].values())
        if len(rows) < 2 or part["kind"] == "attack":
            continue
        n, w = sum(r["hands"] for r in rows), best_way(cfg, part)
        off = lambda k: K.of_sessions(rows, lambda r: k(r["arms"][0])).se * n ** 0.5 / 100
        print(f"| {name} | {n:,} | {off(lambda a: a['ways'][w]):.3f} | {off(lambda a: a['chips']):.3f} | {100 * sum(r['arms'][0]['forks'] for r in rows) / n:.1f} | {sum(r['seconds'] for r in rows) / n:.3f} |")


def start_text(cfg, commit_, branches):
    if len(set(branches)) < len(branches) or not branches or any(not re.fullmatch(r"[\w./-]+", b) or b == "main" for b in branches):
        sys.exit("start COMMIT BRANCH BRANCH ..: every machine's own branch, in the order of their numbers, none twice and none of them main")
    if exam := os.environ.get("EXAM"):
        return B.start_text(cfg, len(branches), commit_, "START_SECOND.md").replace("~/braver-exam", f"~/told-exam-{exam}").replace("{BRANCHES}", " ".join(branches)).replace("{EXAM}", exam)
    return B.start_text(cfg, len(branches), commit_).replace("~/braver-exam", "~/told-exam").replace("{BRANCHES}", " ".join(branches))


# --- until nothing is missing ------------------------------------------------------------------------
#
# Every machine has a share of its own. How long a table takes nobody knows beforehand, so whoever is through looks at all branches, unread, and takes from the machine that owes the most minutes the
# piece that this one would reach last. A small list lies beside the rows of every machine: which pieces are there, which one it is playing, how fast it is. Two that play the same piece do no harm.

STALE = int(os.environ.get("STALE", 3600))            # seconds after which somebody's word that he is playing a piece counts no more: his container may be gone


def list_name(i):
    return f"machine-{i}.json"


def lines_of(name):
    at = os.path.join(K.work(), K.of_exam(name))
    with open(at) if os.path.exists(at) else open(os.devnull) as f:
        return [json.loads(x) for x in f if x.strip()]


def note(name, x, fresh=False):
    with open(os.path.join(K.work(), K.of_exam(name)), "w" if fresh else "a") as f:
        f.write(json.dumps(x) + "\n" if x is not None else "")


def my_list(cfg, i):
    """What this machine has, plays and has given up, by the files that lie here."""
    rows, done = K.rows_at(), []
    for f in sorted(os.listdir(rows)) if os.path.isdir(rows) else ():
        if m := re.fullmatch(r"([\w-]+)\.(\d+)-(\d+)\.jsonl", f):
            done.append([m[1], int(m[2]), int(m[3])])
    seen = []
    for name, first, count in done:
        if name == "fcpa6":
            with open(os.path.join(rows, f"{name}.{first}-{count}.jsonl"), encoding="utf-8") as f:
                seen += [json.loads(x) for x in f if x.strip()]
    speed = {}
    for x in lines_of("speed.jsonl"):
        a = speed.setdefault(x["table"], [0, 0])
        a[0], a[1] = round(a[0] + x["reckoned"]), round(a[1] + x["took"])
    return {"machine": i, "of": K.made_by(cfg), "playing": (lines_of("playing.jsonl") or [None])[-1], "died": [x["piece"] for x in lines_of("died.jsonl")], "fcpa6 differs": differs(cfg, seen), "speed": speed, "done": done}


_pack = B.pack


def pack():
    """One archive for every piece, unread, and never written again: whoever takes pieces from the end of a share would else push all of them anew each time. And this machine's list."""
    rows, to = K.rows_at(), os.path.join(HERE, K.of_exam("rows" + ("-practice" if K.practice() else "")))
    os.makedirs(to, exist_ok=True)
    cfg, i = K.settings(), int((os.environ.get("MACHINE") or "0/0").split("/")[0])
    mine = my_list(cfg, i)
    for name, first, count in mine["done"]:
        path = os.path.join(to, f"{name}.from-{first}.tar.xz")
        if os.path.exists(path):
            with B.tarfile.open(path) as tar:
                if f"{name}.{first}-{count}.jsonl" in tar.getnames():
                    continue
        with B.tarfile.open(half := f"{path}.{os.getpid()}", "w:xz") as tar:
            for g in (f"{name}.json", f"{name}.{first}-{count}.jsonl"):
                tar.add(os.path.join(rows, g), g)
        os.replace(half, path)
        print(f"packed {os.path.relpath(path, K.ROOT)}")
    if i:
        with open(half := os.path.join(to, f"{list_name(i)}.{os.getpid()}"), "w") as f:
            f.write(json.dumps(mine) + "\n")
        os.replace(half, os.path.join(to, list_name(i)))


K.pack = B.pack = pack


class Others:
    """The lists of all other machines, as they stand on their branches. No row is fetched: a branch comes without its files, and then the one small file."""

    def __init__(self, cfg, i, branches):
        self.of, self.i, self.branches, self.lists, self.at = K.made_by(cfg), i, branches, {}, {}
        self.git_ = os.path.join(K.work(), "seen.git")
        self.path = os.path.relpath(os.path.join(HERE, K.of_exam("rows" + ("-practice" if K.practice() else ""))), K.ROOT)

    def git(self, *what):
        try:
            out = subprocess.run(["git", "-C", self.git_, *what], capture_output=True, text=True, timeout=180)
        except subprocess.TimeoutExpired:
            return None
        return out.stdout if out.returncode == 0 else None

    def look(self):
        """A branch that isn't there yet, or a net that is down for a while, changes nothing: what was known stays known."""
        if not os.path.isdir(self.git_):
            subprocess.run(["git", "init", "-q", "--bare", self.git_], check=True)
        where = os.environ.get("REMOTE") or "origin"
        where = K.git("remote", "get-url", where) or where
        for k, v in (("remote.origin.url", where), ("remote.origin.promisor", "true"), ("remote.origin.partialclonefilter", "blob:none")):
            self.git("config", k, v)
        heads = dict(reversed(x.split("\t")) for x in (self.git("ls-remote", "origin", *(f"refs/heads/{b}" for b in self.branches)) or "").splitlines())
        for j, b in enumerate(self.branches, 1):
            now = heads.get(f"refs/heads/{b}")
            if j == self.i or not now or self.at.get(j) == now or self.git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{b}:refs/seen/{j}") is None:
                continue
            said = self.git("show", f"refs/seen/{j}:{self.path}/{list_name(j)}")
            try:
                x = json.loads(said or "")
            except ValueError:
                x = {}
            self.at[j] = now
            if x.get("of") == self.of:          # rows of other settings or another engine are no rows of this exam
                self.lists[j] = x
        return self


def heaps(cfg, n, asked):
    """All pieces: every machine's own, in the order in which it plays them, then the full attackers if they are ``asked`` for, and at the end what is only shown."""
    all_ = parts(cfg, K.small())
    cut = lambda name, share="1/1": [(name, *x) for x in in_pieces(cfg, all_[name], 4, share)]
    own = {j: [x for name, share in sorted(work, key=lambda w: w[0] != "fcpa6") for x in cut(name, share)] for j, (_, work) in enumerate(machines(cfg, n), 1)}
    return own, [x for name, p in all_.items() if "if" in p and asked for x in cut(name)], [x for name, p in all_.items() if "shown" in p for x in cut(name)]


def next_piece(cfg, n, i, mine, lists, now, able=lambda name: True, own_only=False):
    """What machine i plays next, or "wait" (somebody else is at what is left), or None. First its own share from the front. Then, from whoever owes the most minutes, the piece that he reaches last."""
    all_, every = parts(cfg, K.small()), [mine, *lists.values()]
    done, speed = {}, {}
    for x in every:
        for name, first, count in x["done"]:
            done.setdefault(name, set()).update(range(first, first + count))
        for table, (reckoned, took) in x["speed"].items():
            a = speed.setdefault(table, [0, 0])
            a[0], a[1] = a[0] + reckoned, a[1] + took
    died = [tuple(p) for x in every for p in x["died"]]
    taken = {tuple(x["playing"][:3]) for j, x in lists.items() if x["playing"] and now - x["playing"][3] < STALE}
    there = lambda p: set(range(p[1], p[1] + p[2])) <= done.get(p[0], set())
    given_up = lambda p: died.count(p) >= 4 or mine["died"].count(list(p)) >= 2          # two machines tried it twice each; or this one did

    def minutes(p):
        a = speed.get(key_of(cfg, all_[p[0]]), [0, 0])
        return K.hours_of(cfg, all_[p[0]]) * 60 * p[2] / all_[p[0]]["sessions"] * (a[1] / a[0] if a[0] else 1.0)

    def twin(p):
        """A part that is played twice belongs on two machines, so this one takes the second only if nothing else is left."""
        q = all_[p[0]].get("again") or next((k for k, x in all_.items() if x.get("again") == p[0]), None)
        return q and any(name == q and first < all_["again-" + q if "again-" + q in all_ else p[0]]["sessions"] for name, first, _ in mine["done"])
    own, full, shown = heaps(cfg, n, any(x["fcpa6 differs"] for x in every))
    left = lambda heap: [p for p in heap if not there(p) and not given_up(p)]
    free_ = lambda heap: [p for p in left(heap) if p not in taken and able(p[0])]
    if own_only or free_(own[i]):
        return next(iter(sorted(free_(own[i]), key=lambda p: mine["died"].count(list(p)))), None)
    owes = [free_(heap) for heap in [*own.values(), full]]
    for heap in sorted((h for h in owes if h), key=lambda h: -sum(map(minutes, h))):
        if some := [p for p in heap if not twin(p)]:
            return some[-1]
    if some := [p for h in owes for p in h] or free_(shown):
        return some[-1]
    return "wait" if any(p in taken and able(p[0]) for h in [*own.values(), full] for p in left(h)) else None


def push(text):
    """The rows and the list to this machine's branch, by free.sh's own push. A push that doesn't go through stops nothing."""
    if os.environ.get("BRANCH"):
        subprocess.run(["bash", os.path.join(HERE, "free.sh"), "push", text])


def first_is_at_it():
    """Asked by a second exam before every piece: does the first one play on this machine (again)? Two at once don't fit into the memory."""
    if not os.environ.get("EXAM"):
        return False
    try:
        with open(os.path.join(os.environ.get("FIRST") or os.path.expanduser("~/told-exam"), "pid")) as f:
            pid = f.read().strip()
        with open(f"/proc/{int(pid)}/cmdline", "rb") as f:
            said = f.read().replace(b"\0", b" ")
        with open(os.path.join(K.work(), "pid")) as f:
            return b"free.sh run" in said and f.read().strip() != pid
    except (OSError, ValueError):
        return False


def turns(cfg, i, n, own_only):
    """Piece after piece until nothing is left for this machine. Gives the parts of its own share that wait for a file, and the pieces that died here twice."""
    bins, threads, waits = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), int(os.environ.get("T", 4)), {}
    branches = os.environ.get("BRANCHES", "").split()
    others, all_ = Others(cfg, i, branches), parts(cfg, K.small())
    os.makedirs(K.rows_at(), exist_ok=True)
    looked = 0
    able = lambda name: name not in waits and (own_only or all(os.path.exists(K.place_of(cfg, f)[0]) for f in needs(cfg, all_[name])))
    while True:
        while first_is_at_it():
            time.sleep(int(os.environ.get("AGAIN", 60)))
        if branches and (not own_only or time.time() - looked > 600):
            looked = others.look() and time.time()
        piece = next_piece(cfg, n, i, my_list(cfg, i), others.lists, time.time(), able, own_only)
        if piece == "wait":
            time.sleep(5 * int(os.environ.get("AGAIN", 60)))
            continue
        if piece is None:
            break
        name, first, count = piece
        try:
            K.begin(cfg, [name], bins)
        except K.Waits as why:
            waits[name] = str(why)
            K.say(f"{name} WAITS, and the others go on: {why}")
            continue
        note("playing.jsonl", [*piece, int(time.time())], fresh=True)
        if not own_only:            # said before it is played, and looked at once more: of two that took the same piece the one with the smaller number keeps it
            push("a piece of somebody else's share")
            if any(j < i and x["playing"] and tuple(x["playing"][:3]) == piece and time.time() - x["playing"][3] < STALE for j, x in others.look().lists.items()):
                continue
        began = time.time()
        try:
            B.a_piece(cfg, all_[name], first, count, bins, threads)
            a_share = K.hours_of(cfg, all_[name]) * 3600 * count / all_[name]["sessions"]
            note("speed.jsonl", {"table": key_of(cfg, all_[name]), "reckoned": a_share, "took": time.time() - began})
        except B.Crashed as why:
            note("died.jsonl", {"piece": list(piece)})
            K.say(f"CRASHED: {why}. The others go on, and it is tried once more")
        note("playing.jsonl", None, fresh=True)
    pack()
    died = [tuple(x["piece"]) for x in lines_of("died.jsonl")]
    return sorted(waits), [f"{a} {b}-{b + c - 1}" for a, b, c in sorted(set(died)) if died.count((a, b, c)) >= 2]


def nothing_missing(cfg, i, n):
    """After the last turn: is every piece on some branch or here? What is only shown doesn't count."""
    here, others = my_list(cfg, i), Others(cfg, i, os.environ.get("BRANCHES", "").split()).look()
    p = next_piece(cfg, n, i, {**here, "died": []}, {j: {**x, "playing": None, "died": []} for j, x in others.lists.items()}, time.time())
    return p is None or "shown" in parts(cfg, K.small())[p[0]]


# --- everything that hangs on the words, measured in one go -------------------------------------------------

LOOKS = ["formula-2-second-1", "amateur-2-small-1", "learned-3-bot-1", "small-1", "second-1", "bot-1", "formula-1", "amateur-1", "learned-1", "fcpa6"]


def measure(cfg, sessions):
    """On practice seeds, with everybody who sits: how far a hand is off, how many moves differ, the seconds a hand. No mean. Gives the settings with the new noise and seconds."""
    if not cfg["words"]:
        sys.exit("first told.py choose")
    before_ = [K.work(), *map(os.path.expanduser, ("~/told-exam",) * bool(os.environ.get("EXAM")) + ("~/braver-exam", "~/thinker-exam"))]
    os.environ.update(PRACTICE="1", SMALL=str(sessions), W=os.path.join(K.work(), "measure-" + K.made_by(cfg)["settings"]))
    os.makedirs(K.work(), exist_ok=True)
    for x in ("cards", "B"):        # what the exams before have made, as in free.sh. Every file is checked before it plays
        if (there := next((os.path.join(w, x) for w in before_ if os.path.isdir(os.path.join(w, x))), None)) and not os.path.lexists(to := os.path.join(K.work(), x)):
            os.symlink(os.path.realpath(there), to)
    bins, threads = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), int(os.environ.get("T", 4))
    out, two, tables = {**cfg, "noise": dict(cfg["noise"]), "seconds": dict(cfg["seconds"])}, B.two(cfg), {}

    def play(name):
        p = parts(cfg, sessions)[name]
        K.begin(cfg, [name], bins)
        for first, count in in_pieces(cfg, p, threads):
            B.a_piece(cfg, p, first, count, bins, threads)
        rows = []
        for f in sorted(os.listdir(K.rows_at())):
            if re.fullmatch(re.escape(name) + r"\.\d+-\d+\.jsonl", f):
                with open(os.path.join(K.rows_at(), f), encoding="utf-8") as g:
                    rows += [json.loads(x) for x in g if x.strip()]
        hands = sum(r["hands"] for r in rows)
        tables.setdefault(key_of(cfg, p), []).append((name, p, rows, sum(r["seconds"] for r in rows) / hands))
        return rows
    for name in LOOKS:
        rows = play(name)
    if differs(cfg, rows):
        play("wide-t")
    print("| Part | Hands | Bot | One hand is off by, bb | Moves that differ in 100 hands | Core seconds a hand |\n| --- | ---: | --- | ---: | ---: | ---: |")
    for table, some in tables.items():
        off = []
        for name, p, rows, seconds in some:
            n, w = sum(r["hands"] for r in rows), best_way(cfg, p)
            for k in range(1 + two) if p["kind"] != "attack" else ():
                off.append(K.of_sessions(rows, lambda r: r["arms"][k]["ways"][w]).se * n ** 0.5 / 100)
                print(f"| {name} | {n:,} | {called(cfg, 'AB'[k])} | {off[-1]:.2f} | {100 * sum(r['arms'][k]['forks'] for r in rows) / n:.1f} | {seconds:.2f} |")
            if p["kind"] == "attack":
                print(f"| {name} | {n:,} | all | | | {seconds:.2f} |")
        out["seconds"][table] = [round(1.2 * sum(x[3] for x in some) / len(some), 3) if j == two else x for j, x in enumerate(cfg["seconds"][table])]
        if off:
            out["noise"][table] = max(cfg["noise"][table], round(max(off), 2))
    print("\nfcpa6 meets " + ("ANOTHER BOT than today's best: both attackers will be played in full" if differs(cfg, rows) else "one and the same bot: the attackers aren't asked again"))
    return out


def closed(cfg):
    B.checked(cfg)
    return f"closed: {' and '.join(cfg['who sits'])}, judging seeds from {cfg['judging']['deals']}"


if __name__ == "__main__":
    if (exam_ := os.environ.get("EXAM", "")) and (not re.fullmatch("[a-z0-9]+", exam_) or exam_ == "practice"):
        sys.exit("EXAM=safe: a second exam's name, small letters and numbers, and not `practice`, where the practice rows are")
    os.environ["W"] = os.environ.get("W") or os.path.expanduser(K.of_exam("~/told-exam"))
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    os.makedirs(K.work(), exist_ok=True)
    mine = os.environ.get("SETTINGS") or settings_at()
    if what == "second" and not rest and exam_:
        if os.path.exists(mine) and not json.load(open(mine, encoding="utf-8")).get("open"):
            sys.exit(f"{os.path.basename(mine)} is there, and who sits is chosen in it")
        with open(os.path.join(HERE, "settings.json"), encoding="utf-8") as f_:
            B.write(second(json.load(f_), exam_), mine)
        print(f"written: {os.path.basename(mine)}. Next: EXAM={exam_} told.py choose NAME, and one commit")
    elif what == "choose" and rest:
        with open(mine, encoding="utf-8") as f_:
            B.write(choose(json.load(f_), rest, braver_exam), mine)
        print("written. Then told.py measure, and one commit: PLAN.md, \"On the day\"")
    elif what == "measure" and len(rest) < 2:
        out_ = measure(K.settings(), int(rest[0]) if rest else 8)
        with open(mine, encoding="utf-8") as f_:
            B.write({**json.load(f_), "noise": out_["noise"], "seconds": out_["seconds"]}, mine)
        print("written into the settings: the noise (only ever larger than planned) and the seconds, a fifth on top: a tenth for loading the files before every piece, a tenth for a slower machine. sizes.py says what they do to the errors")
    elif what == "free" and rest:
        K.play(K.settings(), rest)
    elif what in ("machine", "help") and len(rest) == 1:
        cfg_, (i_, n_) = K.settings(), map(int, rest[0].split("/"))
        B.numbered(i_, n_)
        B.words_of(cfg_)
        left, died_ = turns(cfg_, i_, n_, what == "machine")
        if what == "help":
            whole_ = nothing_missing(cfg_, i_, n_)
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
        for i, (h, work) in enumerate(machines(cfg_, int(rest[0])), 1):         # the hours hold its part of what is only shown
            print(f"{i}/{rest[0]}: {h:.2f} hours, files {' '.join(B.files_for(cfg_, work))}: " + ", ".join(name + ("" if share == "1/1" else f" {share}") for name, share in work))
    elif what == "start" and rest:
        print(start_text(K.settings(), K.git("rev-parse", rest[0]), rest[1:]))
    elif what == "pack":
        K.pack()
    elif what == "collect" and rest:
        B.collect(K.settings(), rest)
    elif what == "closed":
        print(closed(K.settings()))
    elif what == "missing" and len(rest) == 1:
        print(missing(K, K.settings(), rest[0]))
    elif what == "plan":
        K.plan(K.settings())
    elif what == "names":
        clean = lambda s: s.replace(os.path.expanduser("~"), "~").replace(K.work(), "{W}")
        cfg_ = K.settings()
        all_bots = bots(cfg_)
        print("\n\n".join(f"{words}:\n{clean(all_bots[x])}" for x, words in (*((x, f"{called(cfg_, w)}, {'told' if is_told(cfg_, words_of(cfg_, w)) else 'not told'}") for x, w in (("both", "A"), ("both B", "B")) if w == "A" or B.two(cfg_)), ("rival", "today's best")) if x in all_bots))
    elif what == "errors":
        errors(K.settings(), load(K.settings()))
    elif what == "read":
        cfg_ = K.settings()
        print(read(cfg_, load(cfg_)))
    else:
        sys.exit(__doc__)
