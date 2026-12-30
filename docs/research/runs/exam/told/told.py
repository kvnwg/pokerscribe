"""THE TOLD EXAM (PLAN.md): the braver council, told that nobody else at the table is one of ours, against today's best bot. Standard library only.

    told.py choose A [B]                # after the braver exam is read: who sits (A, B, or both). Takes their words and what they won at five weak ones from ../braver, and refuses one that didn't pass there
    told.py names                       # the bots word for word, as the engine gets them
    told.py plan                        # the parts, their hands and core hours
    told.py read                        # the page with the verdict, once, when every row is there. It says nothing before
    told.py errors                      # of a practice alone (PRACTICE=1): how far one hand is off at each table, and the seconds a hand. Never a figure
    told.py free PART ..                # plays parts on a free machine whose engine is built, and packs the rows unread into rows/. SHARE=40-79: those sessions
    told.py machines 18                 # what each of 18 free machines with 4 cores plays, its hours and the files that it needs
    told.py start 18 [COMMIT]           # the one text that starts all of them (START.md, filled in). free.sh does the rest: machine 3/18, then second 3/18, its neighbour's from the end
    told.py files 3/18                  # are machine 3's files the exam's own, to the byte?
    told.py collect BRANCH ..           # the rows of all machines' branches into rows/, unread, and what is still missing
    told.py pack | missing FROM | closed

It is ../braver/braver.py with other tables, other bots and another rule: what isn't written here is that program's, word for word (the ruler, the machines, the pushes, the files). PRACTICE=1 plays practice
seeds with both candidates, SMALL=2 sessions a part; WORDS_B= nothing: one alone."""
import importlib.util
import json
import math
import os
import re
import subprocess
import sys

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
KIT = [os.path.join(HERE, "told.py"), os.path.join(HERE, "settings.json"), os.path.join(BRAVER, "braver.py"), K.__file__, os.path.join(B.THINKER, "rented", "play.py")]
READERS = [os.path.join(HERE, "told.py"), os.path.join(BRAVER, "braver.py"), K.__file__]
FAR = 100_000       # sessions between two parts that share a seed: other cards, other people, other chairs


# --- who sits where -------------------------------------------------------------------------------

def parts(cfg, small=None):
    """Every part. ``place``: its seed. ``from``: its first table number. Parts that differ only in the strangers, or in how many are weak, share a seed and are far apart in it."""
    out = {}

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
            add(f"{kind}-{test}", 3 * (test - 1) + i, 50, kind="weak", table=kind, test=test, sessions=s[f"weak {kind}"])
    add("fcpa6", 8, kind="attack", table="fcpa6", sessions=s["fcpa6"], hands=cfg["attack session"])
    for i, (name, n, of, t) in enumerate((("check-bad", 3, "amateur", "small"), ("check-mixed", 2, "formula", "second"), ("check-strong", 0, None, "bot"))):
        add(name, 9 + i, kind="check", weak=n, of=of, table=t, sessions=s["chips"])
    for name in cfg["again"]:
        out["again-" + name] = {**out[name], "name": "again-" + name, "again": name, "sessions": s["again"]}
    return {k: {**p, "sessions": min(small, p["sessions"]) if small else p["sessions"]} for k, p in out.items()}


def names_of(cfg, part):
    """The bots of a part, in the order of the rows. ``more``: what the told bot wins more than today's best, each in its own sessions, each hand judged in one chair; at five weak ones: more than
    itself untold. ``same``: the file under a second name, which must read exactly 0. For the attacker ``both`` and ``rival``, the two by themselves."""
    who = {"attack": ["both", "rival"], "check": ["thinker"]}.get(part["kind"], ["more", "same"])
    return [who[0], who[0] + " B", *who[1:]] if B.two(cfg) and part["kind"] != "check" else who


def hours_of(cfg, p):
    """How long a part takes on one free machine with 4 cores. The seconds were measured there, with one bot beside today's best and with two."""
    kind = "chips" if p["kind"] == "check" else p["table"] if p["kind"] == "attack" else " ".join([p["kind"], *([p.get("of", p["table"])] if p["kind"] != "strong" else [])])
    one, two = cfg["seconds"][kind]
    return p["sessions"] * p["hands"] * (two if B.two(cfg) else one) / 3600 / 4


def untold(words):
    if not words.endswith(TOLD):
        sys.exit(f"a told bot's words end with {TOLD}, and not so: {words}")
    return words[:-len(TOLD)]


def bots(cfg):
    """Everybody word for word, as ../thinker/FROZEN_FIVE.md has today's best."""
    out, words = B.bots(cfg), {"": B.words_of(cfg), **({" B": B.words_of(cfg, "B")} if B.two(cfg) else {})}
    for x, said in words.items():       # the same bot without the word: said once in its name, and nothing else changes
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
    more = {"--whole-from": None if kind == "check" else whole_from, "--awake": "yes" if cfg["awake"] and kind != "attack" else None, "--each": "no", "--rivers": "whole" if "more" in names_of(cfg, part) else None}
    return [str(x) for x in [prog, "--plain", all_["file"], "--arms", ",".join(arms), "--table", table, "--players", seeds["players"][part["test"] - 1], "--seed", seeds["deals"] + (part["place"] % 4 if K.practice() else part["place"]),
                             "--hands", part["hands"], "--first", part["from"] + first, "--count", count, "--pairs", 100 if kind in ("check", "attack") else cfg["pairs"].get(kind, cfg["pairs"]["elsewhere"]),
                             "--ways", ways(cfg, part), "--threads", threads, *(y for k, v in more.items() if v is not None for y in (k, v))]]


def commit():
    """As the kit's, with this folder's files: the commit stays the one it began with as long as the engine and the kit are the same."""
    if K.made_from()[0]:
        return K.made_from()[0]
    at, now = os.path.join(K.work(), "commit"), K.git("rev-parse", "HEAD")
    if os.path.exists(at):
        began = open(at).read().strip()
        if K.git("cat-file", "-t", began) == "commit" and not K.git("diff", "--stat", began, now, "--", "engine", *(os.path.relpath(x, K.ROOT) for x in KIT)):
            return began
    with open(at, "w") as f:
        f.write(now + "\n")
    return now


def line(cfg):
    """Every part in one line, for the machines: first what needs the outside bot's file, then the large stranger, the small one, `big-tree`, and then what needs our own bot alone."""
    def place(p):
        needs = set(K.needs(cfg, p))
        return next((i for i, f in enumerate(("bot", "second", "small", "big-tree")) if f in needs), 4)
    all_ = parts(cfg, K.small())
    return {p["name"]: p for p in sorted(all_.values(), key=lambda p: (place(p), "again" not in p))}       # the twice played first, far from what they repeat


def machines(cfg, n, left_out=()):
    """What each of n free machines with 4 cores plays, so that all end together: its hours and its (part, share)s. The outside bot's file sits on as few of the first ones as can be."""
    main = {k: p for k, p in line(cfg).items() if not set(K.needs(cfg, p)) & set(left_out)}
    load, work = K.dealt(cfg, main, n, [K.SETUP] * n)
    return list(zip(load, work))


def missing(kit, cfg, from_):
    """As play.py's, with this exam's own words for a free machine."""
    return re.sub(r"EXAM=\S* PART=(\S+) (SHARE=\S+) bash \S+", r"\2 python3 docs/research/runs/exam/told/told.py free \1", B._missing(kit, cfg, from_))


def load(cfg):
    """Everything packed, by part, with its sessions counted from 0."""
    all_, out = parts(cfg, K.small()), {}
    for name, (heads, rows) in K_load().items():
        from_ = all_[name]["from"] if name in all_ else 0
        out[name] = (heads, {n - from_: r for n, r in rows.items()})
    return out


K_load = K.load
for name_, own_ in {"parts": parts, "names_of": names_of, "hours_of": hours_of, "command": command, "commit": commit, "machines": machines, "best_way": best_way}.items():
    setattr(K, name_, own_)
    if hasattr(B, name_):
        setattr(B, name_, own_)
B.P.missing = missing


# --- who sits: from the braver exam ----------------------------------------------------------------

def braver_exam():
    """What the braver exam says of each of its candidates, read by its own program out of its own rows: the words, the names that came off the list, the verdict, and the lead at five weak ones."""
    U = program("braver_itself")
    cfg = U.K.settings(os.path.join(BRAVER, "settings.json"))
    got, out = U.K.load(), {}
    for x in "AB" if U.two(cfg) else "A":
        one, rows = U.only(cfg, got, x) if U.two(cfg) else (cfg, got)
        figs, wrong = U.measured(one, rows, U.parts(one))
        if wrong:
            sys.exit("the braver exam can't be read yet: " + "; ".join(wrong[:3]))
        said, _, pooled, _ = U.judged(one, figs)
        out[x] = {"words": U.words_of(cfg, x), "off the list": cfg["off the list" + (" B" if x == "B" else "")], "said": said, "weak": {t: [round(pooled[t].mean, 4), round(pooled[t].se, 4)] for t in cfg["weak"]}}
    return out


def choose(cfg, who, had):
    """Who sits: one or both of the braver exam's candidates, with their words there and ``shared=off``. Only who passed there."""
    if not cfg["open"]:
        sys.exit("it is chosen already: git checkout settings.json first")
    if not who or len(set(who)) < len(who) or set(who) - set("AB"):
        sys.exit("choose A, choose B, or choose A B")
    who = sorted(who)
    if no := [x for x in who if x not in had or not had[x]["said"].startswith("passes")]:
        sys.exit(f"{' and '.join(no)} didn't pass the braver exam ({'; '.join(had[x]['said'] if x in had else 'it did not sit there' for x in no)}), so it isn't played here")
    out = {**cfg, "open": [], "who sits": who, WHO: {"about": cfg[WHO]["about"], **{x: had[x]["weak"] if x in who else None for x in "AB"}}}
    for x, place in zip((*who, None), ("", " B")):
        out["words" + place], out["off the list" + place] = (had[x]["words"] + TOLD, had[x]["off the list"]) if x else (None, [])
        if x:
            B.named_right(cfg, out["words" + place], out["off the list" + place])
    return out


def called(cfg, which="A"):
    """A bot's own name: A or B of the braver exam, whichever place it has here."""
    return cfg["who sits"]["AB".index(cfg.get("which", which))] if cfg.get("who sits") else cfg.get("which", which)


def before(cfg):
    """What the bot, untold, won more than today's best at five weak ones, by kind. In a practice nobody knows, and the page is a dry run."""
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
        if odd := sum(a["odd"] for r in rows for a in r["arms"]):
            wrong.append(f"{name}: {odd} times a bot said something else about its hand than it played")
        if "same" in who and any(arm(r, "same")[k] != v for r in rows for k, v in (("chips", 0), ("ways", [0, 0, 0]), ("forks", 0))):
            wrong.append(f"{name}: the file under a second name didn't read exactly 0")
        if part["kind"] == "attack":
            told = lambda a: {k: v for k, v in a.items() if k not in ("thinking", "pricing")}
            figs[name] = all(told(arm(r, "both")) == told(arm(r, "rival")) for r in rows)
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
    known = B.known(cfg, "today's best over the bot without its thinking"), B.known(cfg, "that bot over the fixed file")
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
    if not figs["fcpa6"]:
        fails.append("fcpa6 tells the told bot from today's best, and he shouldn't be able to: he knows nobody's notes. Nothing here has judged what he wins from it")
    clear = all(f.z >= K.CLEAR for f in wins)
    said = "the exam says nothing" if sick else "don't adopt" if fails or not clear else "passes"
    return said, sick + fails + ["a clear win at the mixed tables, in both tests" if clear else f"no clear win at the mixed tables ({wins[0]} and {wins[1]})"]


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
    of = lambda kind: [n for n, p in all_.items() if p["kind"] == kind and "again" not in p]
    top = ["# Two told councils on the same cards", "", "| Bot | Verdict |", "| --- | --- |", *[f"| **{called(cfg, x)}** | **{re.search(r'^# The told exam of .*?: (.+)$', each[x], re.M)[1]}** |" for x in "AB"], "",
           "Each is read by itself, with the same limits, against today's best. If both pass, the owner chooses.", "",
           f"What A wins more than B, from the same sessions; it decides nothing: at the mixed tables {between(of('mixed'))}, among five strong strangers {between(of('strong'))} bb/100.", ""]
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
    safe, said_of_him = K.found(cfg, "somebody who fakes weakness")
    if said == "passes":
        said = "passes: adopted on the owner's word, for tables where nobody else is ours" if safe else "passes the tables, BUT NOT TO BE ADOPTED YET: " + (
            "the owner's line says that a cheat takes too much" if said_of_him else "the owner's line on what a cheat may take isn't in the settings")
    if said.startswith("passes") and (worse := behind(cfg, figs)):
        said += f". CLEARLY BEHIND AT MIXED TABLES {' AND '.join(worse)}"
    untold_ = before(cfg)
    hands = lambda p: p["sessions"] * p["hands"]
    lines = top + [f"# The told exam of {called(cfg)}: {said}", "", f"Today's best is `five` with its mend, the council and `D`'s thinking. {called(cfg)} is the same, and its council's words are `{B.words_of(cfg)}` instead of `{B.TODAY}`.", "",
                   *K.played_from(cfg, got), reader_changed(got), "", f"Try number {len(cfg['tries before']) + (2 if cfg.get('which') == 'B' else 1)} of a bot that thinks. Before it: {'; '.join(cfg['tries before'])}.", "", "Why this verdict:", "",
                   *[f"- {w}" for w in why], "", "**The word is right only where nobody else at the table is ours.** Whoever seats the bot says it, and with a second bot of ours at the table it must stay out.", "",
                   "**What a cheat may take** is the owner's to say. " + (said_of_him or "His line isn't there yet."), "",
                   f"## Mixed tables: what {called(cfg)} wins more than today's best", "", f"bb/100, one standard error after the ±. {sum(hands(p) for p in all_.values() if p['kind'] == 'mixed' and 'again' not in p and p['test'] == 1):,} hands a test.", "", "| | Test 1 | Test 2 | Both | In plain chips |", "| --- | ---: | ---: | ---: | ---: |"]
    row = lambda words, bold="", **x: f"| {bold}{words}{bold} | {over(cfg, figs, tests=(1,), **x)} | {over(cfg, figs, tests=(2,), **x)} | {bold}{over(cfg, figs, **x)}{bold} | {over(cfg, figs, ' chips', **x)} |"
    lines += [row("All of them", "**"), *[row(f"{n} weak ones of five", ones=[n]) for n in cfg["weak ones"]], *[row(f"Beside `{k}`", kinds=[k]) for k in cfg["weak"]],
              *[row(f"The others are `{t}`{'' if t in cfg['strangers'] else ', our own kin'}", files=[t]) for t in cfg["strong"]], "",
              "| Beside | " + " | ".join(f"{n} of five" for n in cfg["weak ones"]) + " |", "| --- |" + " ---: |" * len(cfg["weak ones"]), *[f"| {k} | " + " | ".join(str(over(cfg, figs, kinds=[k], ones=[n])) for n in cfg["weak ones"]) + " |" for k in cfg["weak"]], "",
              f"Moves that differ in 100 hands: {sum(figs[n + ' forks'] for n, p in all_.items() if p['kind'] == 'mixed' and 'again' not in p) / sum(p['kind'] == 'mixed' and 'again' not in p for p in all_.values()):.1f}.", "",
              "## Among five strong strangers: less than today's best?", "", f"{hands(all_[cfg['strangers'][0] + '-1']):,} hands a table and test. The limit is {cfg['limits']['strong']:g}, error included.", "", "| Five of | Test 1 | Test 2 | Both | In plain chips | Moves that differ in 100 hands |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    lines += [f"| {t} | {figs[t + '-1']} | {figs[t + '-2']} | {K.average([figs[t + '-1'], figs[t + '-2']])} | {K.average([figs[t + '-1 chips'], figs[t + '-2 chips']])} | {(figs[t + '-1 forks'] + figs[t + '-2 forks']) / 2:.1f} |" for t in cfg["strangers"]]
    lines += [f"| **All three** | {strong(cfg, figs, tests=(1,))} | {strong(cfg, figs, tests=(2,))} | **{strong(cfg, figs)}** | {strong(cfg, figs, ' chips')} | |", "",
              "## Among five weak ones: does the word cost anything?", "", f"Played here: the same bot told, less itself untold. The last column adds what it won there untold in its own exam ([`../braver/`](../braver/)). The limit is {cfg["limits"]["weak"]:g} for the last column, error included.", "",
              "| Five of | Hands a test | Told less untold | Untold less today's best, its own exam | Told less today's best |", "| --- | ---: | ---: | ---: | ---: |"]
    for k in cfg["weak"]:
        word = K.average([figs[f"{k}-1"], figs[f"{k}-2"]])
        lines.append(f"| {k} | {hands(all_[k + '-1']):,} | {word} | {untold_[k]} | {word + untold_[k]} |")
    lines += ["", f"fcpa6, who knows our file and nobody's notes ({hands(all_['fcpa6']):,} hands, five of ours): " + ("the told bot and today's best are one bot to him, to the last digit." if figs["fcpa6"] else "**he meets another bot.**"), "",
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


def start_text(cfg, n, commit_):
    return B.start_text(cfg, n, commit_).replace("~/braver-exam", "~/told-exam")


def closed(cfg):
    B.checked(cfg)
    return f"closed: {' and '.join(cfg['who sits'])}, judging seeds from {cfg['judging']['deals']}"


if __name__ == "__main__":
    os.environ["W"] = os.environ.get("W") or os.path.expanduser("~/told-exam")
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    os.makedirs(K.work(), exist_ok=True)
    mine = os.path.join(HERE, "settings.json")
    if what == "choose" and rest:
        with open(mine, encoding="utf-8") as f_:
            B.write(choose(json.load(f_), rest, braver_exam()), mine)
        print("written. One commit: PLAN.md, \"On the day\"")
    elif what == "free" and rest:
        K.play(K.settings(), rest)
    elif what in ("machine", "second") and len(rest) == 1:
        cfg_, (i_, n_) = K.settings(), map(int, rest[0].split("/"))
        B.numbered(i_, n_)
        B.words_of(cfg_)
        left, died = B.play_all(cfg_, machines(cfg_, n_)[i_ - 1][1] if what == "machine" else B.second(cfg_, i_, n_))
        if died:        # free.sh makes the headline of it
            with open(os.path.join(K.work(), "crashed.txt"), "w") as f_:
                f_.write(", ".join(died) + (f". And {', '.join(left)} waits for a file" if left else ""))
            sys.exit(3)
        if left:
            K.say(f"DONE BUT FOR {', '.join(left)}: the same command again when the file is here")
            sys.exit(4)
        K.say(f"machine {rest[0]}: ALL DONE" + (", and its second share too" if what == "second" else ""))
    elif what == "files" and len(rest) == 1:
        B.right_files(K.settings(), *map(int, rest[0].split("/")))
    elif what == "machines" and len(rest) == 1:
        cfg_ = K.settings()
        for i, (h, work) in enumerate(machines(cfg_, int(rest[0])), 1):
            print(f"{i}/{rest[0]}: {h:.2f} hours, files {' '.join(B.files_for(cfg_, work))}: " + ", ".join(name + ("" if share == "1/1" else f" {share}") for name, share in work))
    elif what == "start" and rest:
        print(start_text(K.settings(), int(rest[0]), K.git("rev-parse", rest[1] if len(rest) > 1 else "HEAD")))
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
        print("\n\n".join(f"{words}:\n{clean(all_bots[x])}" for x, words in (("both", f"{called(cfg_)}, told"), ("both B", f"{called(cfg_, 'B')}, told"), ("rival", "today's best")) if x in all_bots))
    elif what == "errors":
        errors(K.settings(), load(K.settings()))
    elif what == "read":
        cfg_ = K.settings()
        print(read(cfg_, load(cfg_)))
    else:
        sys.exit(__doc__)
