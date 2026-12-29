"""The exam of a bot that thinks, on free machines: README.md. Standard library only.

    python3 kit.py plan                 # the parts, their hands and how long each takes
    python3 kit.py machines 10 [LEFT OUT ..]  # who plays what on ten machines, and how long it takes. LEFT OUT: attackers, or a file's name (small, second, bot)
    python3 kit.py hours [10 15 18]     # the same for every candidate in the settings: only how long. WORD=C before plan or machines: another candidate's than the settings'
    python3 kit.py machine 3/10 [LEFT OUT ..] # plays what the third of ten machines has to (kit.sh does it with MACHINE=3/10)
    python3 kit.py play PART [PART ..]  # plays them (kit.sh builds the engine first). SHARE=1/3: the first third of each part, SHARE=40-79: those sessions
    python3 kit.py cards small second   # the card tables of these files, before the files come (kit.sh does it with CARDS="small second")
    python3 kit.py pack                 # the rows so far into rows/, unread. Also in the middle of a part
    python3 kit.py times                # what is there and how long it took, never a result (of a practice also how noisy the tables are)
    python3 kit.py read                 # the page with the verdict. It says nothing until every row is there
    python3 kit.py read --strangers-missing  # once, before our own two strangers have played: a page that can say no and can't say yes (README.md, "How it is read at the end")

EXAM=D: another exam than C's, with settings-D.json and rows-D/ of its own (D's: ../README.md). Every command takes it.
PRACTICE=1: a dry run on practice seeds, SMALL=4 sessions a part, whose page says so. W: the folder for files and rows (~/thinker-exam).
SETTINGS: another settings.json (a dry run on lab files). T: threads. LATE="15=0.5", FETCH=0: a machine that begins later, the outside bot's file is there already
(before machine and machines, the same on every machine).
"""
import datetime
import glob
import hashlib
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../../../.."))
CLEAR, STRANGER, Z95, ATTACK = 2.5, 2.0, 1.96, 2.06     # tools/exam/read.py: WIN, STRANGER, Z95, and the z of the attackers' last look
WAYS = ["dealt", "own", "all"]


def of_exam(name):
    """``name`` in the exam that EXAM says: rows, or rows-D for EXAM=D."""
    return name + (f"-{os.environ['EXAM']}" if os.environ.get("EXAM") else "")


def settings(path=None):
    with open(path or os.environ.get("SETTINGS") or os.path.join(HERE, of_exam("settings") + ".json"), encoding="utf-8") as f:
        return chosen(json.load(f))


def chosen(cfg, word=None):
    """The settings with what the candidate's own entry brings: how many hands a table and test gets (`amateur` twice as many) and its seconds. A word that isn't there is
    refused by ``searcher``, which everything asks."""
    cfg = {**cfg, "candidate": word or cfg["candidate"]}
    mine = words(cfg).get(cfg["candidate"]) if isinstance(cfg["candidate"], str) else None
    if mine:
        n = {k: math.ceil(x / cfg["session"]) for k, x in sizes(mine).items()}
        cfg.update(sessions={"tiny": n["weak"], **cfg["sessions"], **n, "amateur": 2 * n["weak"]}, seconds=mine["seconds"])
    return cfg


def sizes(mine):
    """How many hands a table and test gets: one number for all, or three (`../sizes.py apart`): the strong tables, the weak ones, the seating with one strong file among five of the bot."""
    x = mine["hands"]
    return {k: x[k] if isinstance(x, dict) else x for k in ("strong", "weak", "alone")}


def words(cfg):
    return {k: v for k, v in cfg["searchers"].items() if k != "about"}


def small_forms(name):
    """The sha256 of a stranger's small form, which may come in after the first hand and before any row of his parts. It stands beside the settings, not in them."""
    x = json.load(open(os.path.join(HERE, "small_forms.json"), encoding="utf-8")).get(name)
    return [x] if x else []


# --- the parts -----------------------------------------------------------------------------------

def parts(cfg, small=None):
    """Every part by its name: the table it plays, the test, who sits there, how many sessions of how many hands, its place among the seeds."""
    out, place = {}, 0

    def add(name, **x):
        nonlocal place
        out[name] = {"name": name, "place": place, "hands": cfg["session"], "test": 1, "first": True, **x}
        if small:
            out[name]["sessions"] = min(small, out[name]["sessions"])
        place += 1

    for test in (1, 2):
        for t in cfg["strong"]:
            add(f"{t}-{test}", kind="strong", table=t, test=test, sessions=cfg["sessions"]["strong"])
        for t in cfg["weak"]:
            add(f"{t}-{test}", kind="weak", table=t, test=test, sessions=cfg["sessions"].get(t, cfg["sessions"]["weak"]))
        for t in cfg["strong"]:
            add(f"alone-{t}-{test}", kind="alone", table=t, test=test, sessions=cfg["sessions"]["alone"])
    for a in ("fcpa6", "wide-t"):
        add(a, kind="attack", table=a, sessions=cfg["sessions"][a], hands=cfg["attack session"])
    # The exam's look at itself, with a quick bot whose chips can be played in numbers. At `cfg["bad"]` it is bad for certain (../README.md, part 6).
    checked = cfg["full strangers"][-1] if cfg["full strangers"] else cfg["strong"][-1]
    add("check-bad", kind="check", table=cfg["bad"], sessions=cfg["sessions"]["chips"])
    add("check-strong", kind="check", table=checked, sessions=cfg["sessions"]["chips"])
    add("check-weak", kind="check", table=cfg["weak"][0], sessions=cfg["sessions"]["chips"])
    # Beside the exam: ordinary people who bet one big blind after the flop instead of checking. The verdict doesn't look at it.
    add("tiny", kind="beside", table="folk:tiny", sessions=cfg["sessions"]["tiny"])
    # The next version's exam (../NEXT.md) counts its bot's lead directly, both bots in one chair. Here that count stands beside the two counts of before, for a lead that is known to be there.
    if cfg.get("direct"):
        add("check-direct", kind="direct", table=cfg["direct"]["checked at"], sessions=cfg["sessions"]["direct"])
    # The first sessions of two parts once more, on another machine: every figure must come out the same, digit for digit.
    for name in cfg["again"]:
        sessions = cfg["sessions"]["again"]
        out["again-" + name] = {**out[name], "name": "again-" + name, "again": name, "sessions": min(small or sessions, sessions)}
    # A new file's exam (../FIVE.md): today's best stands on another file, and what thinking adds to that one is measured by itself, in the same seats on the same cards.
    # ``hands``: a number for every table of the kind, or {table: number} where only some lack rows (../FOUR.md).
    for kind, hands in cfg.get("best", {}).get("hands", {}).items():
        for test in (1, 2):
            for t in cfg["weak" if kind == "weak" else "strong"]:
                each = hands.get(t, 0) if isinstance(hands, dict) else hands
                if not each:
                    continue
                of = out[("alone-" if kind == "alone" else "") + f"{t}-{test}"]
                n = math.ceil(each / cfg["session"]) * (2 if t == "amateur" else 1)
                out["best-" + of["name"]] = {**of, "name": "best-" + of["name"], "best": True, "first": False, "sessions": min(small, n) if small else n}
    return out


def own(cfg, part):
    """The file under the bots of a part: the candidate's, or today's best's, where that one stands on another."""
    return cfg["best"]["file"] if part.get("best") else cfg["file"]


def searcher(cfg):
    """What the candidate has and today's best hasn't: search, and nothing else, and before it the word that says where search rests. A mend of its own (another reading, another council) could carry bad thinking through."""
    word, known_ = cfg["candidate"], words(cfg)
    mine = known_.get(word) if isinstance(word, str) else None
    if not mine or any(x in mine["search"] for x in ("read=", "@", "|", "council")) or mine.get("rest") not in (None, "open", "late"):
        sys.exit(f"the candidate has to be one word ({' or '.join(known_)}): this exam judges the thinking alone. With a reading or a council of its own, what the mend wins could carry bad thinking "
                 "through (REVIEW.md on claude/exam-thinker-review-1, 05:55 UTC). A mend is a change of the file: it sits by itself first, and then in both bots (\"read\", \"council\")")
    return mine["search"], f"rest={mine['rest']}:" if mine.get("rest") else ""


def names_of(cfg, part):
    """The bots of a part, in the order of the rows. ``council`` is our best file with the council and ``both`` the candidate, the same with search. ``rival``, if there is one: another
    thinker that may be today's best by the time this is read. ``still``, where the candidate alone has the patch: the candidate without its thinking, patch and all. ``second``: the
    candidate with one word more for its council (``second``)."""
    if part.get("best"):        # the thinkers that may be today's best, each beside its file with the council
        return ["council", *["both", "rival"][:len(cfg["best"]["words"])], "same"]
    if cfg.get("direct"):       # ``more``: what the new version wins more than today's best, counted in one chair. That count can't seat five of each, so there both sit by themselves.
        return {"attack": ["both"] + ["council"] * (cfg.get("patch") == "everybody"), "check": ["thinker"], "direct": ["more", "rival", "council"], "beside": ["council", "more", "same"],
                "alone": ["council", "both", "rival", "same", "cut"]}.get(part["kind"], ["council", "more", "same", "cut"])
    rival = ["rival"] * bool(cfg.get("rival"))
    # The second candidate sits right behind the first: what the first has thought about, it needn't. An attacker is a stranger to the council, so there it would be the first once more.
    more = ["second"] * bool(cfg.get("second")) + ["still"] * (cfg.get("patch") == "candidate")
    # An attacker is counted from the plain file, without the patch. Where today's best has the patch, it sits there too: what he wins more from the patch isn't the thinking's fault.
    return {"attack": ["both", *rival] + ["council"] * (cfg.get("patch") == "everybody"), "check": ["thinker"]}.get(part["kind"], ["council", "both", *more, *rival, "same"] + ["cut"] * (part["kind"] != "beside"))


def best_of(cfg):
    """Which arm is today's best: ``council``, or the ``rival`` if the settings say so (``against``)."""
    if not cfg.get("rival"):
        return "council"
    if cfg["against"] not in ("council", cfg["rival"]):
        sys.exit(f'"against" in the settings: "council" or "{cfg["rival"]}", whichever is today\'s best when this is read. It is written down before any row is opened')
    return "council" if cfg["against"] == "council" else "rival"


def needs(cfg, part):
    t, mine = part["table"], own(cfg, part)
    return [mine] + ([t] if t in cfg["files"] and t != mine else []) + ([cfg["his"]] if t == "fcpa6" and cfg["his"] else []) + ([patch_of(cfg, mine)] if patched(cfg) and part["kind"] != "check" else [])


def patch_of(cfg, file):
    """The big-raise patch that belongs to this file. Each file has its own."""
    return "patch" if file == cfg["file"] else f"patch of {file}"


def patched(cfg):
    """Who has the big-raise patch (``runs/preflop_search``, part 7): nobody, the ``candidate``, or ``everybody`` once today's best has it."""
    who = cfg.get("patch")
    if who not in (None, "candidate", "everybody"):
        sys.exit('"patch" in the settings: null, "candidate", or "everybody" once today\'s best has it')
    return who


def place_of(cfg, name):
    """A file's path and that of its card tables."""
    w = work()
    f = cfg["files"][name]
    at = os.path.expanduser(f["at"].replace("{W}", w))
    if "cards" not in f:        # the patch: answers before the flop, for the file it was learned beside
        return at, None
    cards = f["cards"].replace("{W}", w)
    return at, cards if os.path.isabs(cards) else os.path.join(w, "cards", cards)


def work():
    return os.environ.get("W") or os.path.expanduser("~/thinker-exam")


def command(cfg, part, first, count, seeds, program, threads):
    ours = {cfg["file"], cfg.get("best", {}).get("file")}
    at = lambda name: "{}?tables={}&read={}&map=1".format(*place_of(cfg, name), cfg["read" if name in ours else "strangers read"])
    # One file, one reading and one council for both bots. The plain file plays on in every play-out, and it is the attackers' other half.
    mine_ = own(cfg, part)
    file, t = at(mine_), part["table"]
    who = patched(cfg)
    patch = patch_name(cfg, mine_) if who else None
    on = lambda has: f"&patch={patch}" if has else ""

    def council(has, more=""):
        """The council on our file, with the patch or without."""
        return f"council:{file}{on(has)}&{cfg['council']}{more}"

    def thinks(has, word, more=""):
        """The same with that word's search under it. The search stands on the same file: what it takes the others to hold comes from the patch too, where that answers."""
        search, rests = searcher({**cfg, "candidate": word})
        guess = words(cfg)[word].get("guess")       # the council's guess of the others' hands, for the search: on which streets
        more = words(cfg)[word].get("council", "") + more       # what this bot's council has more than today's
        return f"both:{rests}" + (f"hands={guess}:" if guess else "") + f"{council(has, more)}|over:{search}@" + (f"patched:blueprint:{file}|{patch}" if has else f"blueprint:{file}")

    mine, all_ = cfg["candidate"], who == "everybody"
    bots = {"council": council(all_), "both": thinks(who, mine), "still": council(who), "same": "same", "cut": f"cut:{council(all_)}", "thinker": f"player:think:{file}"}
    if cfg.get("rival"):
        bots["rival"] = thinks(all_, cfg["rival"])
    if part.get("best"):
        bots.update({arm: thinks(all_, word) for arm, word in zip(("both", "rival"), cfg["best"]["words"])})
    if cfg.get("second"):
        bots["second"] = thinks(who, mine, "&" + second(cfg))
    if cfg.get("direct"):
        bots["more"] = f"more:{bots['rival']} than {bots['council']}" if part["kind"] == "direct" else f"more:{bots['both']} than {bots['rival']}"
    given = t in cfg["weak"] or part["kind"] in ("attack", "beside")
    who = t if given else "same" if t in ("copies", mine_) else \
        "plcp:{}?tables={}".format(*place_of(cfg, t)) if place_of(cfg, t)[0].endswith(".plcp") else "blueprint:" + at(t)
    table = who if given else ("lone:" if part["kind"] == "alone" else "strong:") + who
    ways = cfg["ways"].get("weak" if t in cfg["weak"] else "strong" if part["kind"] == "check" else part["kind"])
    whole = [] if part["kind"] == "check" else ["--whole-from", cfg["whole_from"]]
    each = ["--each", "no"] if part["kind"] in ("check", "direct") else []
    # On the last card a move is the whole pot or nothing. Two bots in one chair are held against each other there over every hand of both, instead of by one hand played on (../NEXT.md).
    rivers = ["--rivers", cfg["rivers"]] if cfg.get("rivers") and "more" in names_of(cfg, part) else []
    # What fcpa6 plays before the flop: today's best file's play, in both halves of his figure, unless "his" names another file.
    his = ["--his", "blueprint:{}?read={}&map=1".format(place_of(cfg, cfg["his"])[0], cfg["read"])] if t == "fcpa6" and cfg["his"] else []
    pairs = 100 if part["kind"] in ("check", "attack") else cfg["pairs"]
    players = seeds["people"] if part["kind"] == "beside" else seeds["players"][part["test"] - 1]
    return [str(x) for x in [program, "--plain", "blueprint:" + file, "--arms", ",".join(bots[n] for n in names_of(cfg, part)), "--table", table,
                             "--players", players, "--seed", seeds["deals"] + (part["place"] % 4 if practice() else part["place"]), "--hands", part["hands"],
                             "--first", first, "--count", count, "--pairs", pairs, "--ways", ways, "--threads", threads, *whole, *each, *rivers, *his]]


def patch_name(cfg, file=None):
    """The patch as the engine wants it: its file, and from how much larger than ours a raise has to be for it to answer."""
    return f"{place_of(cfg, patch_of(cfg, file or cfg['file']))[0]}?from={cfg['patch from']:g}"


def second(cfg):
    """The word that the second candidate's council has more. It stands in the settings before the first hand; whether the second one is judged follows from that word's own test."""
    word = cfg["second"]
    if not isinstance(word, str) or word not in ("raises=average",):
        sys.exit('"second" in the settings: null or "raises=average" (runs/council/own_plan)')
    return word


def practice():
    return bool(os.environ.get("PRACTICE"))


def small():
    return int(os.environ.get("SMALL", 4)) if practice() else None


# --- playing -------------------------------------------------------------------------------------

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 24):
            h.update(block)
    return h.hexdigest()


def say(text):
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + text
    print(line, flush=True)
    with open(os.path.join(work(), "steps.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


class Waits(SystemExit):
    """A file that isn't here yet, or isn't known yet. What needs it waits, and the machine goes on with its other parts."""


def ready(cfg, name, bins):
    """Makes sure that a file and its card tables are here and are the right ones. Gives the file's sha256."""
    f, (at, cards) = cfg["files"][name], place_of(cfg, name)
    if not f["sha256"]:
        sys.exit(f"{name}: its sha256 isn't in the settings yet: {f['how']}")
    if at.endswith(".plcp") and not os.path.exists(at) and "get.sh" in f["how"]:
        say(f"{name}: fetching and making it, about 50 minutes")
        subprocess.run(["bash", os.path.join(ROOT, "docs/research/runs/outside_bot/small/get.sh"), os.path.dirname(at), "4"], env={**os.environ, "BIN": bins})
    if not os.path.exists(at):
        raise Waits(f"{name}'s file isn't at {at}: {f['how']}")
    seen = os.path.join(work(), "seen.json")
    known = json.load(open(seen)) if os.path.exists(seen) else {}
    mark = f"{at} {os.path.getsize(at)} {os.stat(at).st_mtime_ns}"
    right = [f["sha256"]] + small_forms(name)
    if known.get(mark) not in right:
        known[mark] = sha256(at)
        if known[mark] not in right:
            raise Waits(f"{at} is another file: its sha256 is {known[mark][:8]}... and isn't {' or '.join(x[:8] for x in right)}...")
        json.dump(known, open(seen, "w"))
    make_cards(cfg, name, bins)
    return known[mark]


def make_cards(cfg, name, bins):
    """The card tables that a file needs, made if they aren't here and held against their sha256s. They need no file, so they can be made before it comes."""
    card_tables(cfg, cfg["files"][name].get("cards"), place_of(cfg, name)[1], bins)


def card_tables(cfg, called, cards, bins):
    """The tables of this name in the folder ``cards``, by their recipe in the settings: ``build``, what the program is asked for; ``over``: the tables that lie there already, whose
    finer streets are built on; or ``copy``: each street's file from other tables, if nothing new is built."""
    how = cfg["cards"].get(called)
    if how and not os.path.exists(os.path.join(cards, "right")):
        for other in {how["over"]} if "over" in how else set(how.get("copy", {}).values()):
            card_tables(cfg, other, beside_them(cards, other), bins)
        if not os.path.exists(os.path.join(cards, "flop.abs")):
            say(f"card tables {called}")
            os.makedirs(cards, exist_ok=True)
            for x, other in how.get("copy", {}).items():
                shutil.copyfile(os.path.join(beside_them(cards, other), x), os.path.join(cards, x))
            if "build" in how:
                over = ["--over", beside_them(cards, how["over"])] if "over" in how else []
                subprocess.run([os.path.join(bins, "abstraction-build"), "build", "--out", cards, *how["build"], *over, "--threads", os.environ.get("T", "4")], check=True, stdout=subprocess.DEVNULL)
        for x, want in how["sha256"].items():
            if want and sha256(os.path.join(cards, x)) != want:
                sys.exit(f"{cards}/{x} came out another: its sha256 isn't {want[:8]}...")
        open(os.path.join(cards, "right"), "w").close()


def beside_them(cards, other):
    return os.path.join(os.path.dirname(cards), other)


# What stands beside the verdict on the page and may come in after the rows were played.
BESIDE = ("cut and the attackers", "hole finder", "somebody who fools the notes")


def made_by(cfg):
    """What two rows must have in common to be read together: the settings and the engine's code."""
    cfg = {k: v for k, v in cfg.items() if k not in BESIDE and k not in cfg.get("later", ())}
    engine = made_from()[1] or git("rev-parse", "HEAD:engine") + ("+" if git("status", "--porcelain", "engine") else "")
    return {"settings": hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:16], "engine": engine}


def made_from():
    """The commit and its engine on a rented machine, which has the files and no git: lab.py writes them into the job from the launched commit, and that job holds every file against its
    checksum before it plays (../rented/README.md). Where there is git, git is asked and nobody else."""
    said = os.environ.get("MADE_FROM", "").split()
    if said and os.path.exists(os.path.join(ROOT, ".git")):
        sys.exit("MADE_FROM is for a machine without git")
    return said if len(said) == 2 and all(re.fullmatch("[0-9a-f]{40}", x) for x in said) else [None, None] if not said else sys.exit("MADE_FROM: the commit and its engine, both whole")


def git(*what):
    return subprocess.run(["git", "-C", ROOT, *what], capture_output=True, text=True).stdout.strip()


def commit():
    """The commit that this machine plays from. It stays the one it began with when rows are committed on top of it, as long as the engine and the kit are still the same."""
    if made_from()[0]:
        return made_from()[0]
    at, now = os.path.join(work(), of_exam("commit")), git("rev-parse", "HEAD")
    if os.path.exists(at):
        began = open(at).read().strip()
        if not git("diff", "--stat", began, now, "--", "engine", "docs/research/runs/exam/thinker/kit/kit.py", "docs/research/runs/exam/thinker/kit/kit.sh",
                   f"docs/research/runs/exam/thinker/kit/{of_exam('settings')}.json") and git("cat-file", "-t", began) == "commit":
            return began
    with open(at, "w") as f:
        f.write(now + "\n")
    return now


def pieces(n, size, share):
    """A share of the sessions 0 to n-1, cut into pieces: "2/3" is the second third, "40-79" are those sessions."""
    if "-" in share:
        from_, to = map(int, share.split("-"))
        to = min(n, to + 1)
    else:
        k, of = map(int, share.split("/"))
        from_, to = n * (k - 1) // of, n * k // of
    return [(i, min(size, to - i)) for i in range(from_, to, size)]


def begin(cfg, which, bins):
    """Everything that has to be right before a hand of these parts is played, and the head of each part's rows. Gives the parts."""
    searcher(cfg)
    if not (cfg["practice"] if practice() else cfg["judging"]):
        sys.exit("no judging seeds yet: they are filled in after the owner's yes. PRACTICE=1 plays a dry run")
    all_ = parts(cfg, small())
    if wrong := [p for p in which if p not in all_]:
        sys.exit(f"no part is called {', '.join(wrong)}. There are: {', '.join(all_)}")
    rows = rows_at()
    os.makedirs(rows, exist_ok=True)
    mine = {**made_by(cfg), "commit": commit()}
    if not practice() and (os.environ.get("BIN") or mine["engine"].endswith("+")):
        sys.exit("a counted hand is played by the programs that kit.sh builds from the commit named in README.md, unchanged: no BIN=, and nothing of engine/ edited")
    if not practice() and cfg.get("open"):
        sys.exit(f"this exam isn't closed: {', '.join(cfg['open'])} can't be known yet, and no counted hand is played before the settings' list of them is empty")
    for name in which:
        mine["files"] = {f: ready(cfg, f, bins) for f in needs(cfg, all_[name])}
        head = os.path.join(rows, name + ".json")
        if os.path.exists(head) and json.load(open(head)) != mine:
            sys.exit(f"{name} was begun with other settings or another engine: {head}. Nothing is mixed")
        with open(head + ".new", "w") as f:
            json.dump(mine, f)
        os.replace(head + ".new", head)
    return [all_[p] for p in which]


def rows_at():
    return os.path.join(work(), of_exam("practice" if practice() else "rows"))


def in_pieces(cfg, part, threads, share="1/1", seconds=600):
    """A part cut into calls of about ten minutes: a stop costs one."""
    a_session = hours_of(cfg, part) * 3600 * 4 / part["sessions"]
    return pieces(part["sessions"], threads * math.ceil(seconds / a_session), share)


def a_piece(cfg, part, first, count, bins, threads):
    """Plays these sessions, if their rows aren't there. A file of rows is whole or isn't there. Gives what the program used, or None."""
    name, to = part["name"], os.path.join(rows_at(), f"{part['name']}.{first}-{count}.jsonl")
    if os.path.exists(to):
        return None
    say(f"{name}: sessions {first} to {first + count - 1}")
    with open(to + ".new", "w") as out, open(to + ".err", "w") as err:
        p = subprocess.Popen(command(cfg, part, first, count, cfg["practice"] if practice() else cfg["judging"], os.path.join(bins, "examples/forks"), threads), stdout=out, stderr=err)
        _, status, used = os.wait4(p.pid, 0)
        p.returncode = os.waitstatus_to_exitcode(status)
    if p.returncode:
        with open(to + ".err") as f:
            sys.exit(f"{name} FAILED: {f.read()[-500:]}")
    os.replace(to + ".new", to)
    os.remove(to + ".err")
    return used


def play(cfg, which):
    bins, threads = os.environ.get("BIN") or os.path.join(ROOT, "engine/target/release"), int(os.environ.get("T", 4))
    for name in which:
        for part in begin(cfg, [name], bins):
            for first, count in in_pieces(cfg, part, threads, os.environ.get("SHARE", "1/1")):
                a_piece(cfg, part, first, count, bins, threads)
        say(f"{name}: done")
    pack()


def pack():
    """One archive a part and share, unread. Packing twice gives the same names, so a commit in between is no harm."""
    rows, to = os.path.join(work(), of_exam("practice" if practice() else "rows")), os.path.join(HERE, of_exam("rows" + ("-practice" if practice() else "")))
    os.makedirs(to, exist_ok=True)
    for head in sorted(glob.glob(os.path.join(rows, "*.json"))):
        name = os.path.basename(head)[:-5]
        got = sorted(glob.glob(os.path.join(rows, name + ".*.jsonl")))
        if not got:
            continue
        first = min(int(os.path.basename(g)[len(name) + 1:].split("-")[0]) for g in got)
        path = os.path.join(to, f"{name}.from-{first}.tar.xz")
        with tarfile.open(path, "w:xz") as tar:
            for g in [head, *got]:
                tar.add(g, os.path.basename(g))
        print(f"packed {len(got)} pieces: {os.path.relpath(path, ROOT)}")


# --- reading -------------------------------------------------------------------------------------

def told(row):
    """A row without its times: what must come out the same on every machine, to the last digit."""
    arms = [{k: v for k, v in a.items() if k not in ("thinking", "pricing")} for a in row["arms"]]
    return row["number"], row["hands"], arms, [[[x for i, x in enumerate(h) if i != 1] for h in arm] for arm in row["each"]]


def twice(got, part):
    """Of a part that is played again: how many sessions are here from both, and how many of them came out different."""
    first, again = got.get(part["again"], ([], {}))[1], got.get(part["name"], ([], {}))[1]
    both = [n for n in again if n in first]
    return len(both), sum(told(again[n]) != told(first[n]) for n in both)


def load():
    """Everything packed, by part: what made it, and its rows by session number. The attackers' rows (attackers.py) lie in the same folder and aren't the exam's."""
    folder, out = os.path.join(HERE, of_exam("rows" + ("-practice" if practice() else ""))), {}
    for path in sorted(glob.glob(os.path.join(folder, "*.from-*.tar.xz"))):
        name = os.path.basename(path).split(".from-")[0]
        heads, rows = out.setdefault(name, ([], {}))
        with tarfile.open(path) as tar:
            for m in tar.getmembers():
                text = io.TextIOWrapper(tar.extractfile(m), encoding="utf-8").read()
                if m.name.endswith(".json"):
                    heads.append(json.loads(text))
                    continue
                for line in text.splitlines():
                    r = json.loads(line)
                    if r["number"] in rows and told(rows[r["number"]]) != told(r):
                        sys.exit(f"{name}: session {r['number']} was played twice and came out different")
                    rows[r["number"]] = r
    return out


def first_ready():
    """The piece that was finished first, by the clock of the machine that played it (the archives keep it): when, and which. Nothing of what is in it."""
    seen = []
    for path in glob.glob(os.path.join(HERE, of_exam("rows"), "*.from-*.tar.xz")):
        with tarfile.open(path) as tar:
            seen += [(m.mtime, m.name) for m in tar.getmembers() if m.name.endswith(".jsonl")]
    if not seen:
        return ""
    at, name = min(seen)
    return f"The first piece was finished on {datetime.datetime.fromtimestamp(at, datetime.timezone.utc):%d %B %Y, %H:%M:%S} UTC: {name}"


class Fig:
    """bb/100 and its standard error."""

    def __init__(self, mean, se):
        self.mean, self.se = mean, se

    z = property(lambda s: s.mean / s.se if s.se > 0 else 0.0 if s.mean == 0 else math.copysign(math.inf, s.mean))
    low = property(lambda s: s.mean - Z95 * s.se)
    high = property(lambda s: s.mean + Z95 * s.se)
    __add__ = lambda s, o: Fig(s.mean + o.mean, math.hypot(s.se, o.se))
    __str__ = lambda s: f"{s.mean:+.2f} ± {s.se:.2f}"


def average(figs):
    return Fig(sum(f.mean for f in figs) / len(figs), math.sqrt(sum(f.se ** 2 for f in figs)) / len(figs))


def of_sessions(rows, get):
    """A chip a hand is one bb/100. The session is the unit."""
    x = [get(r) / r["hands"] for r in rows]
    n, m = len(x), sum(x) / len(x)
    return Fig(m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n) if n > 1 else math.inf)


def best_way(cfg, part):
    """The calmest way of averaging that the part has worked out."""
    kind = "weak" if part["table"] in cfg["weak"] else "strong" if part["kind"] == "check" else part["kind"]
    return max(WAYS.index(w) for w in cfg["ways"][kind].split(","))


def played_with(got):
    """The files that the rows were played with: their sha256s by name."""
    out = {}
    for name, x in ((n, x) for hs, _ in got.values() for h in hs for n, x in h.get("files", {}).items()):
        out.setdefault(name, set()).add(x)
    return out


def measured(cfg, got, all_, played=None):
    """The figures, and what is wrong with the rows. ``played``: the settings that the rows were played with, if these leave tables out. The figures are of both minus today's best
    (the council, where there is no rival), with "plain " before the name of both minus the council, of the attackers what they win more from both than from the file."""
    best = best_of(cfg)
    figs, wrong, notes = {}, [], []
    heads = [{k: v for k, v in h.items() if k != "files"} for hs, _ in got.values() for h in hs]
    if any(h != heads[0] for h in heads):
        wrong.append("the rows were made with different settings or engines")
    for name, files in played_with(got).items():
        if len(files) > 1 or name in cfg["files"] and files - {cfg["files"][name]["sha256"], *small_forms(name)}:
            wrong.append(f"{name}: rows of {' and '.join(sorted(x[:8] for x in files))}, and only one file of its own may have played")
    if heads and heads[0]["settings"] != made_by(played or cfg)["settings"]:
        wrong.append("the rows were made with other settings than these")
    for name, part in all_.items():
        rows = got.get(name, ([], {}))[1]
        if part["kind"] == "beside" and sorted(rows) != list(range(part["sessions"])):
            continue        # It decides nothing, so nothing waits for it. The page says that it isn't whole.
        if sorted(rows) != list(range(part["sessions"])):
            wrong.append(f"{name}: {len(rows)} of {part['sessions']} sessions are here")
            continue
        if "again" in part:
            both, other = twice(got, part)
            if other:
                wrong.append(f"{part['again']}: {other} of {both} sessions came out different on another machine")
            continue
        rows, bots, w = [rows[n] for n in sorted(rows)], names_of(cfg, part), best_way(cfg, part)
        arm = lambda r, bot: r["arms"][bots.index(bot)]
        if odd := sum(a["odd"] for r in rows for a in r["arms"]):
            wrong.append(f"{name}: {odd} times a bot said something else about its hand than it played")
        if "same" in bots and any(arm(r, "same")[k] != v for r in rows for k, v in (("chips", 0), ("ways", [0, 0, 0]), ("forks", 0))):
            wrong.append(f"{name}: the file under a second name didn't read exactly 0")
        if part.get("best"):
            continue        # What they say goes into the whole bot's figures (new_file.py).
        if "more" in bots:      # both bots in one chair (next_version.py)
            less = lambda a, b: of_sessions(rows, lambda r: arm(r, a)["ways"][w] - arm(r, b)["ways"][w])
            figs[name], figs[name + " chips"] = (of_sessions(rows, get) for get in (lambda r: arm(r, "more")["ways"][w], lambda r: arm(r, "more")["chips"]))
            figs.update({f"{name} street {i}": of_sessions(rows, lambda r: arm(r, "more")["streets"][i]) for i in range(4)})
            if "cut" in bots:
                figs[f"cut {name}"] = less("cut", "council")
            if part["kind"] == "direct":
                figs[name + " by two counts"] = less("rival", "council")
                figs[name + " apart"] = of_sessions(rows, lambda r: arm(r, "more")["ways"][w] - arm(r, "rival")["ways"][w] + arm(r, "council")["ways"][w])
            continue
        if "both" in bots and part["kind"] != "attack":
            figs[name] = of_sessions(rows, lambda r: arm(r, "both")["ways"][w] - arm(r, best)["ways"][w])
            figs[name + " chips"] = of_sessions(rows, lambda r: arm(r, "both")["chips"] - arm(r, best)["chips"])
            less = lambda a, b: of_sessions(rows, lambda r: arm(r, a)["ways"][w] - arm(r, b)["ways"][w])
            figs.update({f"{whose} {name}": less("both", x) for whose, x in (("plain", "council"), ("rival", "rival"), ("still", "still")) if x in bots and ("rival" in bots or x != "council")})
            if "second" in bots:
                figs.update({f"second{whose} {name}": less("second", x) for whose, x in (("", best), (" plain", "council"), (" still", "still"), (" first", "both")) if x in bots})
            figs[name + " council"] = of_sessions(rows, lambda r: arm(r, "council")["ways"][w])
            if "cut" in bots:
                figs[f"cut {name}"] = of_sessions(rows, lambda r: arm(r, "cut")["ways"][w] - arm(r, "council")["ways"][w])
            if part["kind"] == "beside":
                figs[name + " file"] = of_sessions(rows, lambda r: r["file"])
                figs.update({f"{name} {k} whole": of_sessions(rows, lambda r: r["file"] + arm(r, bot)["ways"][w]) for k, bot in (("council", best), ("both", "both"))})
            whole = [h[2] for r in rows for h in r["each"][1]]
            if whole and (total := sum(x * x for x in whole)):
                ten = sum(x * x for x in sorted(whole, key=abs)[-10:])
                notes.append((name, 100 * ten / total))
        else:
            # Against the fixed file he is counted from the plain file, as what is known is; against today's best from that one, if it isn't the plain file for him.
            from_ = "council" if "council" in bots and name not in known(cfg) else None
            figs[name] = of_sessions(rows, lambda r: r["arms"][0]["ways"][w] - (arm(r, from_)["ways"][w] if from_ else 0.0))
            figs[name + " chips"] = of_sessions(rows, lambda r: r["arms"][0]["chips"])
            figs[name + " apart"] = of_sessions(rows, lambda r: r["arms"][0]["ways"][w] - r["arms"][0]["chips"])
            if "rival" in bots:
                figs["rival " + name] = of_sessions(rows, lambda r: arm(r, "both")["ways"][w] - arm(r, "rival")["ways"][w])
    return figs, wrong, notes


def pooled(cfg, figs, whose=""):
    """The figures of a bot, both tests together and over the tables that are read together. ``whose``: "cut " for the known bad file under the council."""
    both = lambda name: average([figs[f"{whose}{name}-1"], figs[f"{whose}{name}-2"]])
    out = {f"{q}-{t}": average([figs[f"{whose}{x}-{t}"] for x in cfg[q]]) for q in ("strong", "weak") for t in (1, 2)}
    out.update({x: both(x) for x in cfg["strong"] + cfg["weak"]})
    out.update({f"alone-{x}": both(f"alone-{x}") for x in cfg["strong"]})
    out["strong"], out["weak"] = average([out["strong-1"], out["strong-2"]]), average([out["weak-1"], out["weak-2"]])
    out["strangers"] = average([out[x] for x in cfg["strangers"]])
    out["alone"], out["alone strangers"] = average([out[f"alone-{x}"] for x in cfg["strong"]]), average([out[f"alone-{x}"] for x in cfg["strangers"]])
    return out


def others(cfg, figs, whose=""):
    """Whom the limits hold against beside today's best: who that is in words, and the bot's figures. The bot without search, where today's best is another thinker, or the limits
    would creep from thinker to thinker. And where the candidate alone has the patch, the candidate without its thinking: bad thinking can't hide behind a good patch.
    ``whose``: "second " for the second candidate, for whom the first one stands there too."""
    out = [("the same bot without search", pooled(cfg, figs, whose + "plain "))] if best_of(cfg) == "rival" else []
    if patched(cfg) == "candidate":
        out.append((STILL, pooled(cfg, figs, whose + "still ")))
    return out + ([("the first candidate", pooled(cfg, figs, "second first "))] if whose else [])


STILL = "itself without its thinking, patch and all"


def held(cfg, figs, out, x, whose=""):
    """The figures at ``x`` that a limit there holds for: against today's best, against the others, and against the fixed file. What is known over the fixed file is the council's."""
    beside_ = others(cfg, figs, whose)
    council = next((f for words, f in beside_ if words == "the same bot without search"), out)
    return [("today's best", out[x])] + [(words, f[x]) for words, f in beside_] + [("the fixed file", council[x] + known(cfg)[x])]


def known(cfg):
    return {k: Fig(*v) for k, v in cfg["known"].items() if k not in ("about", "read")}


def whom(cfg, attacker):
    """Against whom an attacker's limit stands: the fixed file, where it is known how our file stands to it, or our file. That is today's best without its council, who says nothing
    against an attacker, but not today's best any more where another thinker may be that."""
    return "the fixed file" if attacker in cfg["known"] else "our file without search" if cfg.get("rival") else "today's best"


def too_much(cfg, attacker, f):
    """An attacker's limit, error included."""
    return cfg["limits"][attacker] - f.mean < ATTACK * f.se


def broken(cfg, figs, out, whose="", each=None):
    """The limits that a bot with these figures breaks at the tables. ``each``: whom they hold against, where it isn't as usual: a table's name to (who in words, the figure)s."""
    fails, lim = [], cfg["limits"]
    each = each or (lambda x: held(cfg, figs, out, x, whose) if whose != "cut " else [("today's best", out[x]), ("the fixed file", out[x] + known(cfg)[x])])
    for x in cfg["weak"]:
        for against, f in each(x):
            if f.low <= lim["weak"]:
                fails.append(f"{x}: {f} against {against}, the limit is {lim['weak']:g}, error included")
    for x, words in (("strong", "all strong files"), ("strangers", "the strangers alone")):
        for against, f in each(x):
            if f.low <= lim["strong"]:
                fails.append(f"{words}: {f} against {against}, the limit is {lim['strong']:g}, error included")
    for x, words in (("alone", "one strong file among five of it"), ("alone strangers", "one stranger among five of it")):
        for against, f in each(x):
            if f.high >= lim["alone"]:
                fails.append(f"{words}: he wins {f} more than from {against}, the limit is {lim['alone']:g}, error included")
    return fails


def clear_wins(cfg, out):
    return [words for q, words in (("strong", "strong players"), ("weak", "weaker players"))
            if all(out[f"{q}-{t}"].z >= CLEAR for t in (1, 2)) and (q == "weak" or out["strangers"].z >= STRANGER)]


def verdict(cfg, figs):
    """The rule, on whole figures: tools/exam/read.py's for a plain file, the second question of ../PLAN.md. Gives the verdict, the reasons and the pooled figures."""
    base, lim, out = known(cfg), cfg["limits"], pooled(cfg, figs)
    # The exam's look at itself.
    sick, bad = [], figs["check-bad"]
    if not (bad.z <= -CLEAR and bad.low <= lim["weak"]):
        sick.append(f"the bot that is bad for certain wasn't refused ({bad})")
    for c in ("check-bad", "check-strong", "check-weak"):
        if abs(figs[c + " apart"].z) >= 3:
            sick.append(f"{c}: the changed moves and the chips are {figs[c + ' apart']} apart")
    fails = broken(cfg, figs, out)
    for a in ("fcpa6", "wide-t"):
        out[a] = figs[a] + base[a] if a in base else figs[a]
        if too_much(cfg, a, out[a]):
            fails.append(f"{a}: he wins {out[a]} more than from {whom(cfg, a)}, the limit is {lim[a]:g}, error included")
    wins = clear_wins(cfg, out)
    if patched(cfg) == "candidate":        # The thinking has to win by itself.
        alone = clear_wins(cfg, pooled(cfg, figs, "still "))
        wins, lost = [w for w in wins if w in alone], [w for w in wins if w not in alone]
        fails += [f"{w}: a clear win over today's best and none over {STILL}, so it may be the patch's" for w in lost if not wins]
    if sick:
        said = "the exam says nothing"
    elif fails or not wins:
        said = "don't adopt"
    elif len(set(cfg["full strangers"]) & set(cfg["strangers"]) & set(cfg["strong"])) < 2:        # those that sat, not those on a list
        said = "ready to adopt, strangers missing"
    else:
        said = "passes: adopted on the owner's word"
    return said, sick + fails + ([f"a clear win against {w}, in both tests" for w in wins] or ["no clear win"]), out


def found(cfg, what):
    """What somebody found beside the exam, put into the settings afterwards: {"holds": true or false, "said": "..."}, or nothing yet. ``holds``: true only if the
    finding's own rule says so; "still open" is false."""
    x = cfg[what]
    if x is None:
        return None, None
    if not isinstance(x, dict) or not isinstance(x.get("holds"), bool) or not x.get("said"):
        sys.exit(f'"{what}" in the settings: {{"holds": true or false, "said": "one sentence with the figure"}}, or null')
    return x["holds"], x["said"]


def beside_it(cfg):
    """What others found beside the exam, or haven't looked for yet, that stands against adopting the bot."""
    (hole, _), (fooled, _) = found(cfg, "hole finder"), found(cfg, "somebody who fools the notes")
    return ["the hole finder doesn't clear it"] * (hole is False) + ["the test against somebody who fools the council's notes isn't passed"] * (fooled is False) + \
        ["the test against somebody who fools the council's notes isn't played"] * (fooled is None)


# --- the first page, before our own two strangers have played -------------------------------------

OURS = ("small", "second")


def without_ours(cfg):
    """The exam as far as it goes without our own two strangers: the same settings, two strong tables fewer."""
    return {**cfg, **{k: [x for x in cfg[k] if x not in OURS] for k in ("strong", "strangers", "full strangers")}}


def for_good(cfg, figs, said, why, out):
    """What the first page says, and why. It can refuse the bot for good and can't let it through: a line that has all its rows (a weak kind, an attacker) is broken by the rule of
    the last page, or a line among strong files is on the wrong side of its limit even with the error counted for the bot."""
    if said == "the exam says nothing":
        return said, why
    lim = cfg["limits"]
    no = [w for w in why if w.startswith(tuple(f"{x}: " for x in (*cfg["weak"], "fcpa6", "wide-t")))]
    for x, words, wrong in (("strong", "the strong files that have played", lambda f: f.high <= lim["strong"]), ("strangers", "the outside bot", lambda f: f.high <= lim["strong"]),
                            ("alone", "one strong file among five of it", lambda f: f.low >= lim["alone"]), ("alone strangers", "the outside bot among five of it", lambda f: f.low >= lim["alone"])):
        for against, f in held(cfg, figs, out, x):
            if wrong(f):
                no.append(f"{words}: {f} against {against}, the limit is {lim['strong' if x in ('strong', 'strangers') else 'alone']:g}, and that is broken even with the error counted for the bot")
    if no:
        return "failed for good", no
    return (said if said.startswith("ready") else "still open"), why


def refused_before(cfg, got):
    """Why the first page refused the bot for good, from the same rows, or nothing. That refusal stays, whatever our own two strangers' rows say (README.md, "How it is read at the
    end", step 3). A bot far behind against the outside bot can pass the last page by what it wins from the other two, so the last page looks back. It looks at that page as it was
    read: against the bot without search, whoever is today's best by now (../D.md, "How it is read", 4). Held against the other thinker it would refuse for what no page has said."""
    few = without_ours({**cfg, "against": "council"})
    figs, wrong, _ = measured(few, got, parts(few, small()), cfg)
    if wrong:
        return []
    said, why, out = verdict(few, figs)
    said, why = for_good(few, figs, said, why, out)
    if said != "failed for good":
        return []
    return [w.replace("today's best", "the bot without search, today's best then") for w in why] if best_of(cfg) == "rival" else why


def headline(cfg, said):
    """The verdict of the tables and the attackers, and beside a yes what still stands against adopting the bot."""
    if not said.startswith(("passes", "ready")):
        return said
    against = beside_it(cfg)
    return f"passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: {', and '.join(against)}" + (" (and strangers are missing)" if said.startswith("ready") else "") if against else said


CUT = "our best file without its rare moves (`cut`), which BR6 refuses in every exam when it is made from the fixed file"


def wrote(cfg):
    """For every line of the settings that may come in after the first hand and is there: the commit that wrote it, and when. Such a line goes in as a commit of its own, before
    anybody reads a row, and the page names it. One that isn't committed, or came together with another line, is refused."""
    path, out = os.path.relpath(os.path.join(HERE, of_exam("settings") + ".json"), ROOT), {}
    if practice() or os.environ.get("SETTINGS"):
        return out
    if git("status", "--porcelain", "--", path):
        sys.exit(f"{path} isn't as it was committed. What comes in after the first hand goes in as a commit of its own, before anybody reads a row")
    for key in cfg.get("later", ()):
        if cfg[key]:
            at = git("log", "-1", "--format=%h %cI", f'-G^ *"{key}": ', "--", path)
            if git("show", "--numstat", "--format=", at.split()[0]).split() != ["1", "1", path]:
                sys.exit(f'"{key}" came in with commit {at.split()[0]} together with something else. It goes in as a commit of its own, one line, before anybody reads a row')
            when = datetime.datetime.fromisoformat(at.split()[1]).astimezone(datetime.timezone.utc)
            out[key] = f"commit {at.split()[0]}, {when.day} {when:%B %Y, %H:%M} UTC"
    return out


def both_cases(cfg, got, by):
    """The first page while it isn't settled which of the two is today's best: whole, once for each case. Which one counts is settled by the other bot's own last page and by
    nothing that stands here. The last page is never read this way. The bot without search comes first and gives this page its word, because it is today's best until the other
    one has passed: whatever limit is broken against it is broken in the other case too, and not the other way round (the reviewer's finding, ../REVIEW.md)."""
    rival = cfg["rival"]
    top = ["# TWO CASES, AND NOBODY CHOOSES BETWEEN THEM", "", f"Whom this bot has to beat is settled by the last page of `{rival}`'s own exam alone: `{rival}` if it passes there, the bot without search if it "
           "doesn't. That page isn't there yet, so here is the first page for each case. `\"against\"` is written into the settings, as a commit of its own, before the last page is read.", "",
           f"**The word of this page is the first case's,** because the bot without search is today's best until `{rival}` has passed. \"Failed for good\" there is final: that refusal stays whatever our own two "
           f"strangers' rows say, and every limit against the bot without search holds in the second case too. \"Failed for good\" in the second case alone refuses nobody yet: it counts only if `{rival}` passes.", ""]
    for case, who, words in (("council", "the bot without search", f"`{rival}` hasn't passed its own exam"), (rival, f"`{rival}`", f"`{rival}` passes its own exam")):
        top += [f"# CASE: {words}", "", re.sub(r"^#", "##", page({**cfg, "against": case}, got, True, {**by, "case": who}), flags=re.M), ""]
    return "\n".join(top)


CAUTION = ("**A word of caution about this one:** nobody has tried to fool its notes. The test against somebody who fools the council's notes was played with bots without this word, and a new rule about "
           "when the council speaks is just what such a cheat would look for. It needs that test for itself before it can become our best bot.")


def of_the_second(cfg, figs, said, first, by=None):
    """What the page says about the second candidate, the first one with a word more for its council. In this order, all written down before the first hand: its own test elsewhere has to
    say yes, the first candidate has to pass, and it has to win clearly over the first one, in both tests, at the weak tables, where it plays otherwise, and to break no limit. So
    a no for it can't pull the first one down, and two candidates aren't two chances: the second is only asked about once the first has passed."""
    if not cfg.get("second"):
        return []
    top = f"**The second candidate, the same bot with `{second(cfg)}` for its council:** "
    holds, what = found(cfg, own := "second's own test")
    from_ = f" ({by[own]})" if own in (by or {}) else ""
    if first:
        return [top + "it is read on the last page alone.", ""]
    if holds is None:
        return [top + "its own test elsewhere isn't read yet, so nothing is said about it here.", ""]
    if not holds:
        return [top + f"its own test elsewhere says no, so it isn't judged. {what}{from_}", ""]
    if not said.startswith("passes"):
        return [top + "it isn't judged, because the first one hasn't passed.", ""]
    over, out = pooled(cfg, figs, "second first "), pooled(cfg, figs, "second ")
    fails = broken(cfg, figs, out, "second ")
    clear = all(over[f"weak-{t}"].z >= CLEAR for t in (1, 2))
    each = ", ".join(f"{x} {over[x]}" for x in cfg["weak"])
    return [top + ("it passes too, and is the better one." if clear and not fails else "it doesn't take the first one's place.")
            + f" It wins {over['weak-1']} and {over['weak-2']} more than the first one at the weak tables ({each}), {over['strong']} among strong files."
            + ("" if clear else " That is no clear win in both tests.") + f" Its own test elsewhere said yes{from_}: {what}", "", *[f"- {w}" for w in fails], *[""] * bool(fails), CAUTION, ""]


def holes(cfg, figs):
    """The first lines of every page: whether anything has looked for hidden holes, and whether anything here can see one. ``cut``, a file with known holes, was put in as if it were a thinker. The attackers
    were asked about it once, beside the exam (attackers.py), and what they won more stands in the settings, against the same file as their limit."""
    out = pooled(cfg, figs, "cut ")
    asked = {a: Fig(*f) for a, f in (cfg["cut and the attackers"] or {}).items()}
    # He has found the holes if he wins more by two errors. A figure that is only rough breaks his limit too, and has found nothing.
    caught = [a for a, f in asked.items() if too_much(cfg, a, f) and f.z >= STRANGER]
    tables, wins = broken(cfg, figs, out, "cut "), clear_wins(cfg, out)
    seen = tables + [f"{a}: he wins {asked[a]} more from it than from {whom(cfg, a)}, the limit is {cfg['limits'][a]:g}, error included" for a in caught]
    won = ", ".join(f"{a} wins {f} more than from {whom(cfg, a)}" for a, f in asked.items())
    figures = f"{out['strong']} among strong files, {out['weak']} at the weak tables"
    holds, looked = found(cfg, "hole finder")
    if looked:
        return [f"**A perfect opponent has looked for hidden holes in this bot{', and by his limit there is none' if holds else ', and his limit does NOT clear it'}:** {looked} The tables of this exam "
                + (f"see some of them: they or the attackers refused {CUT}, sat as if it were a thinker" if seen else f"don't see such holes: no table refused {CUT}, sat as if it were a thinker") + f" ({figures})."]
    if seen:
        return [f"**Our hole finder (BR6) can't play against a bot that thinks.** As a check {CUT}, sat this exam as if it were a thinker, and "
                + ("the exam refused it" if tables else f"no table refused it, but {' and '.join(caught)} did") + f" ({figures}):", "", *[f"- {x}" for x in seen]]
    return [f"**Nobody has looked for hidden holes in this bot.** Our hole finder (BR6) can't play against a bot that thinks, and the tables of this exam don't see such holes: {CUT}, sat it as if it were a thinker, "
            f"and no table refused it ({figures}). " + (f"It even won clearly against {' and '.join(wins)}. " if wins else "")
            + (f"The attackers let it pass too ({won})." if len(asked) == 2 else "Not both attackers have been asked about it.")]


def beside(cfg, figs):
    """What stands under the first lines and decides nothing: the test that isn't this exam's, and the people who bet the least."""
    _, fooled = found(cfg, "somebody who fools the notes")
    lines = ["**Not played yet: somebody who knows this bot and fools the council's notes** (`runs/one_bot/README.md`, \"Safety\"). It has to be played before this bot is adopted." if not fooled
             else f"**Somebody who knows this bot and fools the council's notes:** {fooled}", ""]
    if "tiny" not in figs:
        return lines + ["**People who bet the least, beside the exam: not played whole, so not read.** They decide nothing."]
    now, then, more, file = figs["tiny both whole"], figs["tiny council whole"], figs["tiny"], figs["tiny file"]
    return lines + [f"**People who bet the least, beside the exam; it decides nothing.** Five ordinary people who bet one big blind after the flop whenever they would have checked. This bot wins {now} from them, "
                    f"today's best {then}, the plain file {file}. On the same cards this bot wins **{more}** more than today's best."]


def beside_rival(cfg, by=None, first=False):
    """Whom this exam holds the bot against, where there are two that it may be. And who has the patch."""
    has = {"candidate": ["This bot has the big-raise patch and today's best hasn't. So its thinking has to win by itself too: a clear win over the same bot without thinking, and no limit "
                         "broken against it.", ""],
           "everybody": ["Both bots have the big-raise patch, so this exam judges the thinking alone.", ""],
           None: ["No bot here has the big-raise patch, which is in our best bot since 26 December 2026: its file wasn't on the machines. This exam judges the thinking alone.", ""] if "patch" in cfg else []}[patched(cfg)]
    if not cfg.get("rival"):
        return has
    if "case" in (by or {}):
        return has + [f"In this case today's best is {by['case']}.", ""]
    written = f" ({by['against']})" if "against" in (by or {}) else ""
    if first and best_of(cfg) == "council":
        return has + [f"On this first page today's best is the bot without search, because `{cfg['rival']}` hasn't passed its own exam yet{written}. The last page of "
                      f"`{cfg['rival']}`'s exam is read before the last page of this one, and it alone decides whom that one is held against: `{cfg['rival']}` if it passes there, the bot without search if it "
                      "doesn't, whatever stands here.", ""]
    return has + [f"Today's best is {'`' + cfg['rival'] + '`, the thinker that sat its exam before this one' if best_of(cfg) == 'rival' else 'the bot without search'}. That follows from the last page of `{cfg['rival']}`'s own exam alone, and nothing on a page of this one could change it. Written into the settings before this page was "
                  f"read{written}.", ""]


def against_the_other(cfg, figs):
    """The same bot against the one of the two that isn't today's best. It decides nothing."""
    if not cfg.get("rival"):
        return []
    whose, words = ("plain ", "the bot without search") if best_of(cfg) == "rival" else ("rival ", f"`{cfg['rival']}`")
    out = pooled(cfg, figs, whose)
    return ["", f"Beside the exam, what this bot wins more than {words}, both tests together. It decides nothing:", "", "| | Figure |", "| --- | --- |",
            *[f"| {n} | {out[x]} |" for x, n in [(x, x) for x in cfg["strong"]] + [("strong", "**All strong files**")] + [(x, x) for x in cfg["weak"]] + [("weak", "**All weak tables**")]],
            *[f"| {a} wins more from this bot than from `{cfg['rival']}` | {figs['rival ' + a]} |" for a in ("fcpa6", "wide-t")]]


def played_from(cfg, got):
    """The page's lines on what the rows were played from: the commit, and which strangers sat in a small form that was named later."""
    from_ = sorted({h["commit"] for hs, _ in got.values() for h in hs if "commit" in h})
    commits = [f"Played from commit {' and '.join(from_)} on every machine, by programs built from it.", ""] if from_ else []
    as_small = sorted(n for n, x in played_with(got).items() if n in cfg["files"] and x != {cfg["files"][n]["sha256"]})
    return commits + ([f"{' and '.join(f'`{n}` ({small_forms(n)[0][:8]}...)' for n in as_small)} sat in the small form of the file, named after the exam had begun and before any hand of its own parts.", ""] if as_small else [])


def page(cfg, got, first=False, by=None):
    """The page with the verdict. ``first``: the one without our own two strangers, which is never the last word. ``by``: which commits wrote what came in after the first hand."""
    searcher(cfg)
    played, cfg = cfg, without_ours(cfg) if first else cfg
    all_ = parts(cfg, small())
    if first and all(sorted(got.get(n, ([], {}))[1]) == list(range(p["sessions"])) for n, p in parts(played, small()).items() if p["table"] in OURS):
        return "**Our own two strangers have played: python3 kit.py read, without --strangers-missing.**"
    figs, wrong, notes = measured(cfg, got, all_, played)
    top = ["# DRY RUN on practice seeds: no figure here means anything", ""] if practice() else []
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", ""] + [f"- {w}" for w in wrong])
    said, why, out = verdict(cfg, figs)
    if first:
        said, why = for_good(cfg, figs, said, why, out)
        top += ["# NOT THE LAST WORD: our own two strangers haven't played", "",
                "This page can refuse the bot and can't let it through. Their parts are played whatever it says, and then the whole page is read once: that one alone is the verdict.", ""]
    elif cfg.get("rival") and said != "the exam says nothing" and (before := refused_before(cfg, got)):
        said, why = "don't adopt", [f"the first page refused it for good, and that stays: {w}" for w in before] + [w for w in why if w not in before]
    hands = lambda n: f"{all_[n]['sessions'] * all_[n]['hands']:,}"
    tries = cfg["tries before"]
    whose = "the bot without search" if cfg.get("rival") else "today's best"
    try_ = (f"Try number {len(tries) + 1} of a bot that thinks" if cfg.get("rival") else f"This bot's try number {len(tries) + 1}") + ". Before it: " + "; ".join(tries) + "." if tries else "This bot's first try."
    other = [f"Both bots read the others' bets by `{cfg['read']}`. What is known about {whose} over the fixed file, and about `cut` and the attackers, was played with `{cfg['known']['read']}`"
             + (" and without the big-raise patch." if patched(cfg) else "."), ""] if cfg["read"] != cfg["known"]["read"] else []
    commits = played_from(cfg, got)
    word = headline(cfg, said) if not first else said + (f", but {', and '.join(beside_it(cfg))}" if said.startswith("ready") and beside_it(cfg) else "")
    lines = top + [f"# The exam of our best bot with search (`{cfg['candidate']}`): {word}", "", *commits, *holes(cfg, figs), "", *beside(cfg, figs), "", *other, "Why this verdict:", "", *[f"- {w}" for w in why], "",
                   try_, "",
                   *of_the_second(cfg, figs, said, first, by), *beside_rival(cfg, by, first), "bb/100 that search adds to our best bot in the same seat on the same cards, one standard error after the ±." if best_of(cfg) == "council" else
                   "bb/100 that this bot wins more than today's best in the same seat on the same cards, one standard error after the ±.", "",
                   "| Five of | Hands a test | Test 1 | Test 2 | Both | In plain chips, both |", "| --- | --- | --- | --- | --- | --- |"]
    for q, words in (("strong", "All strong files"), ("weak", "All weak tables")):
        for x in cfg[q]:
            chips = average([figs[f"{x}-{t} chips"] for t in (1, 2)])
            lines.append(f"| {x}{' (stranger)' if x in cfg['strangers'] else ''} | {hands(x + '-1')} | {figs[x + '-1']} | {figs[x + '-2']} | {out[x]} | {chips} |")
        lines.append(f"| **{words}** | | {out[q + '-1']} | {out[q + '-2']} | **{out[q]}** | |")
        if q == "strong":
            lines.append(f"| **The strangers alone** | | | | **{out['strangers']}** | |")
    lines += ["", "What one strong file wins more when it sits alone among five of the thinking bot (less is better), and what each attacker wins more from it than from a plain file:", "",
              "| | Figure | Limit, error included |", "| --- | --- | --- |"]
    lines += [f"| {x} | {out['alone-' + x]} | |" for x in cfg["strong"]]
    lines += [f"| **All of them** | **{out['alone']}** | {cfg['limits']['alone']:g} |", f"| **The strangers alone** | **{out['alone strangers']}** | {cfg['limits']['alone']:g} |"]
    lines += [f"| {a}, more than from {whom(cfg, a)} ({hands(a)} hands) | {out[a]} | {cfg['limits'][a]:g} |" for a in ("fcpa6", "wide-t")]
    lines += ["", "The exam's look at itself:", "", "| | Changed moves | Plain chips | Apart |", "| --- | --- | --- | --- |"]
    lines += [f"| {c} | {figs[c]} | {figs[c + ' chips']} | {figs[c + ' apart']} |" for c in ("check-bad", "check-strong", "check-weak")]
    lines += against_the_other(cfg, figs)
    if notes:
        name, share = max(notes, key=lambda x: x[1])
        lines += ["", f"The ten largest hands of a table hold at most {share:.0f}% of its noise ({name})."]
    return "\n".join(lines)


def spread(cfg, part, rows):
    """A practice's noise, for the size (../sizes.py): one hand's spread of both minus council in big blinds, small pots looked at less often, and of what else may be asked. Never the
    figure itself."""
    bots, w = names_of(cfg, part), best_way(cfg, part)
    if len(rows) > 1 and "more" in bots:
        return f"  spread {of_sessions(rows, lambda r: r['arms'][bots.index('more')]['ways'][w]).se * math.sqrt(sum(r['hands'] for r in rows)) / 100:.3f} in one chair"
    if "both" not in bots or "council" not in bots or len(rows) < 2:
        return ""
    hands = sum(r["hands"] for r in rows)

    def of(a, b):
        a, b = bots.index(a), bots.index(b)
        return f"{of_sessions(rows, lambda r: r['arms'][a]['ways'][w] - r['arms'][b]['ways'][w]).se * math.sqrt(hands) / 100:.2f}"
    more = [f"over {b} {of('both', b)}" for b in ("rival", "still") if b in bots] + [f"second over it {of('second', 'both')}" for x in bots if x == "second"]
    return f"  spread {of('both', 'council')}" + "".join(", " + x for x in more)


def times(cfg):
    all_, got, whole = parts(cfg, small()), load(), 0.0
    for name, part in all_.items():
        rows = got.get(name, ([], {}))[1].values()
        n, s = sum(r["hands"] for r in rows), sum(r["seconds"] for r in rows)
        whole += s / 3600
        print(f"{name:16} {len(rows):6} of {part['sessions']:6} sessions" + (f"  {s / n:7.3f} core seconds a hand  {s / 3600:6.1f} core hours" if n else "") + (spread(cfg, part, rows) if practice() else ""))
        if "again" in part and n:
            both, other = twice(got, part)
            print(f"    {both} sessions are here from both machines, {other or 'none'} came out different")
    print(f"in all {whole:.1f} core hours")
    if not practice() and got:
        print(first_ready())


def plan(cfg):
    whole = 0.0
    print("part | hands | core hours | hours on a machine with 4 cores | files")
    for name, p in parts(cfg, small()).items():
        h = hours_of(cfg, p)
        whole += h
        print(f"{name} | {p['sessions'] * p['hands']:,} | {4 * h:.1f} | {h:.1f} | {', '.join(needs(cfg, p))}")
    print(f"in all {4 * whole:.0f} core hours: {whole:.0f} machine hours")


def hours_of(cfg, p):
    """How long a part takes on one machine with 4 cores."""
    each = cfg["best"]["seconds"] if p.get("best") else cfg["seconds"]
    return p["sessions"] * p["hands"] * each["chips" if p["kind"] == "check" else p["kind"] if p["kind"] in each else p["table"]] / 3600 / 4


SETUP, FETCH = 0.3, 0.9        # hours: the engine and the card tables; the outside bot's file


def begins(n, few, setup=SETUP):
    """When each of n machines can play its first hand, in hours. The first ``few`` need the outside bot's file; FETCH=0 where they have it already. LATE="15=0.5 16=1": these
    machines begin so much later and are dealt less. Both words decide who plays what, so every machine has to be given the same ones."""
    late = {int(i): float(h) for i, h in (x.split("=") for x in os.environ.get("LATE", "").split())}
    if any(not 1 <= i <= n or h < 0 for i, h in late.items()):
        sys.exit(f'LATE="{os.environ["LATE"]}": machines are numbered 1 to {n}, and the hours can\'t be negative')
    fetch = float(os.environ.get("FETCH", FETCH))
    return [setup + fetch * (i <= few) + late.get(i, 0) for i in range(1, n + 1)]


def dealt(cfg, all_, n, start):
    """Lays the parts end to end and cuts the line into n equal lengths, at every fourth session. ``start``: each machine's hours so far. Each machine takes its share of what
    is still left, or what the rounding leaves over would all end on the last one."""
    each = {name: hours_of(cfg, p) / p["sessions"] for name, p in all_.items()}
    load, work_, i, left = list(start), [[] for _ in range(n)], 0, sum(each[name] * p["sessions"] for name, p in all_.items())
    until = (sum(start) + left) / n
    for name, p in all_.items():
        first = 0
        while first < p["sessions"]:
            fits = p["sessions"] - first if i == n - 1 else min(p["sessions"] - first, 4 * round((until - load[i]) / each[name] / 4))
            if fits > 0:
                load[i] += fits * each[name]
                work_[i].append((name, "1/1" if fits == p["sessions"] else f"{first}-{first + fits - 1}"))
                first += fits
                left -= fits * each[name]
            if first < p["sessions"]:
                i += 1
                until = (sum(start[i:]) + left) / (n - i)
    return load, work_


def machines(cfg, n, left_out=()):
    """The parts dealt out to n machines so that all end together: for each its hours and its (part, share)s. The outside bot's parts sit on the first machines, because its
    file takes long to fetch. What needs our own two strangers is dealt out by itself and comes after that on each machine, and what decides nothing comes last."""
    all_ = {k: p for k, p in parts(cfg, small()).items() if not ("attackers" in left_out and p["kind"] == "attack") and not set(needs(cfg, p)) & set(left_out)}
    beside_ = {k: all_.pop(k) for k in list(all_) if all_[k]["kind"] == "beside"}
    ours = {k: p for k, p in all_.items() if {"small", "second"} & set(needs(cfg, p))}
    of_bot = {k: p for k, p in all_.items() if "bot" in needs(cfg, p)}
    first = {**of_bot, **{k: p for k, p in all_.items() if k not in ours}}
    for few in range(n + 1):
        load, work_ = dealt(cfg, first, n, begins(n, few, cfg.get("setup hours", SETUP)))
        if sum(any(name in of_bot for name, _ in w) for w in work_) <= few:
            break
    load, last = dealt(cfg, dict(sorted(ours.items(), key=lambda x: x[1]["table"])), n, load)
    load, end = dealt(cfg, beside_, n, load)
    return list(zip(load, [a + b + c for a, b, c in zip(work_, last, end)]))


def machine(cfg, i, n, left_out=()):
    """Plays what the i-th of n machines has to. A part whose file isn't here waits and stops nobody else; the same command goes on with it later."""
    waiting = []
    for name, share in machines(cfg, n, left_out)[i - 1][1]:
        os.environ["SHARE"] = share
        try:
            play(cfg, [name])
        except Waits as why:
            waiting.append(name)
            say(f"{name} WAITS, and the others go on: {why}")
    if waiting:
        sys.exit(f"DONE BUT FOR {', '.join(waiting)}: the same command again when the file is here")
    say(f"machine {i}/{n}: ALL DONE")


def hours(cfg, numbers):
    """From the start to the last row for every candidate."""
    longest = lambda c, n, *without: max(h for h, _ in machines(c, n, without))
    print("| Candidate | Hands a table and test | Core hours | " + " | ".join(f"{n} machines" for n in numbers) + " |\n| --- | --- | --- |" + " --- |" * len(numbers))
    for word, mine in words(cfg).items():
        c = chosen(cfg, word)
        whole = 4 * sum(hours_of(c, p) for p in parts(c).values())
        print(f"| `{word}` | {' / '.join(f'{x:,}' for x in (sizes(mine).values() if isinstance(mine['hands'], dict) else [mine['hands']]))} | {whole:.0f} | " + " | ".join(f"{longest(c, n):.1f} ({longest(c, n, 'small', 'second'):.1f})" for n in numbers) + " |")


def asked_about():
    """The settings, or those of another candidate for a question that plays nothing."""
    return chosen(settings(), os.environ.get("WORD"))


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    os.makedirs(work(), exist_ok=True)
    if what == "play" and rest:
        play(settings(), rest)
    elif what == "machines" and rest:
        out = machines(asked_about(), int(rest[0]), rest[1:])
        print("| Machine | Hours | Parts, and which of their sessions |\n| --- | --- | --- |")
        for i, (h, jobs) in enumerate(out, 1):
            print(f"| {i} | {h:.1f} | " + ", ".join(f"`{name}`" + ("" if share == "1/1" else " " + share.replace("-", " to ")) for name, share in jobs) + " |")
        print(f"\nFrom the start to the last row: {max(h for h, _ in out):.1f} hours")
    elif what == "machine" and rest:
        i, n = map(int, rest[0].split("/"))
        machine(settings(), i, n, rest[1:])
    elif what == "cards" and rest:
        for name in rest:
            make_cards(settings(), name, os.path.join(ROOT, "engine/target/release"))
    elif what == "pack":
        pack()
    elif what == "plan":
        plan(asked_about())
    elif what == "hours":
        hours(settings(), [int(n) for n in rest] or [10, 15, 18])
    elif what == "times":
        times(settings())
    elif what == "read":
        if rest not in ([], ["--strangers-missing"]):
            sys.exit("read, or read --strangers-missing")
        cfg = settings()
        by = wrote(cfg)
        print(both_cases(cfg, load(), by) if rest and cfg.get("rival") and cfg["against"] is None else page(cfg, load(), bool(rest), by))
    else:
        sys.exit(__doc__)
