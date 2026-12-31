"""The exam of our best bot with a braver council (PLAN.md): who sits where, who plays which piece, and the one reading. Standard library only.

    braver.py choose 'WORDS' [NAME ..]  # on the day: the council's words into settings.json, and nothing else. Then one commit. NAME: each of the words that stands in NOT_IN_AN_EXAM
    braver.py choose 'WORDS' [NAME ..] 'WORDS' [NAME ..]    # two candidates on the same cards, each read by itself with the same rules. For free machines alone
    braver.py names                     # the two bots word for word, as the engine gets them
    braver.py plan                      # the parts, their hands and core hours
    braver.py read                      # the page with the verdict, once, when every row is there. It says nothing before
    braver.py errors                    # of a practice alone (PRACTICE=1): how far one hand is off at each table, and the seconds a hand. Never a figure
    braver.py lab FOLDER                # settings.json for the job in miniature, with the lab files in FOLDER (lab.sh)
    braver.py free PART ..              # on a free machine (braver.sh builds the engine first): plays them and packs the rows unread into rows/
    braver.py machines 18               # what each of 18 free machines with 4 cores plays, its hours and the files that it needs
    braver.py start 18 [COMMIT]         # the one text that starts all of them (START.md, filled in). free.sh does the rest: machine 3/18, then second 3/18, its neighbour's from the end
    braver.py files 3/18                # are machine 3's files the exam's own, to the byte? A second form is refused, before anything starts (free.sh asks it)
    braver.py collect BRANCH ..         # the rows of all machines' branches into rows/, unread, and what is still missing
    braver.py build | play PART[:MINUTES] .. | closed | times | look | missing FROM | gather FROM TO      # as ../thinker/rented/play.py says, on a rented machine and on a free one

It is the kit of ../thinker/kit with four answers of its own: which bots sit in a part, which parts there are, what the engine is told, and how the rows are read. Two councils with other
prices keep other accounts, so the lead is counted by the engine's word `apart:NEW than OLD`: each plays its own sessions, and each hand is judged in one chair (exam::forks::Plays::Apart).
While the council's words aren't set (`"open"` in settings.json), every counted hand is refused. PRACTICE=1 plays the practice words on practice seeds; WORDS=, WORDS_B= others (WORDS_B= nothing: one candidate)."""
import glob
import importlib.util
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
THINKER = os.path.join(HERE, "..", "thinker")


def program(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(THINKER, *path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


K, P = program("braver_kit", "kit", "kit.py"), program("braver_play", "rented", "play.py")
K.HERE = HERE           # its settings and its rows are this folder's
P.CALLED = {"five": "five-small", "big-tree": "big-tree-small", "small": "stranger", "second": "second-small"}
MEND = "five-mend"
TODAY = "pays=0.06&credit=7.5"
STREETS = ("before the flop", "flop", "turn", "river")
WITHOUT, FIXED = "today's bot without its thinking", "the fixed file"


# --- the council's words -------------------------------------------------------------------------

def kept_out():
    """The council's words that no exam takes yet (tools/exam/make_config.py). Asked at home alone: a rented machine doesn't have that file."""
    with open(os.path.join(K.ROOT, "tools", "exam", "make_config.py"), encoding="utf-8") as f:
        return set(re.findall(r'"(\w+)"', re.search(r"^NOT_IN_AN_EXAM = \{([^}]*)\}", f.read(), re.M)[1]))


def right_words(cfg, words):
    """The new council's words in the place of today's price and credit. Everything else of the council stays, so a word that stands there already is refused."""
    if not isinstance(words, str) or not re.fullmatch(r"\w+=[\w.:+-]+(&\w+=[\w.:+-]+)*", words):
        sys.exit(f"the council's words are word=value&word=value, and not {words!r}")
    said, stands = [x.split("=")[0] for x in words.split("&")], {x.split("=")[0] for x in cfg["council"].split("&")}
    if len(set(said)) < len(said) or stands & set(said):
        sys.exit(f"said twice, or it isn't the words' to change: {', '.join(sorted({x for x in said if said.count(x) > 1} | stands & set(said)))}")
    if not {"pays", "credit"} <= set(said):
        sys.exit("a council without a price and a credit is safe against nobody: pays=X&credit=X belong to the words")
    if words == TODAY:
        sys.exit("these are today's words, so there is no new bot and no exam")
    return words


def words_of(cfg, which="A"):
    """The council's words of the new bot, or of the second one, B, which may sit beside it on the same cards. None where there is no B."""
    if "the one" in cfg:        # the reader looks at one of two
        return cfg["the one"] if which == "A" else None
    if not cfg["words"] and not K.practice():
        sys.exit("the council's words aren't set yet: braver.py choose WORDS")
    if which == "A":
        said = cfg["words"] or os.environ.get("WORDS") or cfg["practice words"]
    else:
        said = cfg["words B"] if cfg["words"] else os.environ.get("WORDS_B", cfg["practice words B"])
    return right_words(cfg, said) if said else None


def two(cfg):
    """Whether two candidates sit there. While no words are set, there is one."""
    return "the one" not in cfg and bool(cfg["words"] or K.practice()) and words_of(cfg, "B") is not None


def off_the_list(words):
    """Which of these words stand in NOT_IN_AN_EXAM."""
    return kept_out() & {x.split("=")[0] for x in words.split("&")}


def named_right(cfg, words, off):
    if no := off_the_list(right_words(cfg, words)) ^ set(off):
        need = " ".join(sorted(off_the_list(words)))
        sys.exit(f"{', '.join(sorted(no))}: these words stand in NOT_IN_AN_EXAM (tools/exam/make_config.py): {need or 'none'}. Whoever has read their safety test says so by naming exactly them: choose WORDS {need}")


def choose(cfg, words, off=(), words_b=None, off_b=()):
    """``off``: the words that come off the list NOT_IN_AN_EXAM for this one exam, each by its name: exactly those that are among ``words`` and on the list. The list itself stays as it is
    for every other exam. ``words_b``: a second candidate on the same cards, with names of its own."""
    if not cfg["open"]:
        sys.exit("the words are set already: git checkout settings.json first")
    named_right(cfg, words, off)
    if words_b is not None:
        named_right(cfg, words_b, off_b)
        if words_b == words:
            sys.exit("two candidates with the same words")
    return {**cfg, "words": words, "off the list": sorted(off), "words B": words_b, "off the list B": sorted(off_b), "open": []}


def write(cfg, path):
    """One line for every key, as kit.wrote wants it."""
    with open(path, "w", encoding="utf-8") as f:
        f.write("{\n" + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in cfg.items()) + "\n}\n")


# --- what this exam answers itself ------------------------------------------------------------------

LONG = "fcpa6-long"     # fcpa6 in sessions of 300 hands, beside the exam


def small_forms(name):
    """None: one file for each name, the one in the settings. With two forms of one stranger on two machines the reader would refuse the whole night."""
    return []


def chosen(cfg, word=None):
    """The settings with the sessions that the hands ask for."""
    n = {k: math.ceil(x / cfg["session"]) for k, x in cfg["hands"].items()}
    return {**cfg, "sessions": {**cfg["sessions"], **n}}


def parts(cfg, small=None):
    """Every part: the table, the test, the sessions of 300 hands, its place among the seeds. The order is the seeds' and stays."""
    out = {}

    def add(name, **x):
        out[name] = {"name": name, "place": len(out), "hands": cfg["session"], "test": 1, "first": True, **x}

    s = cfg["sessions"]
    for test in (1, 2):
        for t in cfg["weak"]:
            add(f"{t}-{test}", kind="weak", table=t, test=test, sessions=s[t])
        for t in cfg["strong"]:
            add(f"{t}-{test}", kind="strong", table=t, test=test, sessions=s["strong"])
        for t in cfg["strong"]:
            add(f"alone-{t}-{test}", kind="alone", table=t, test=test, sessions=s["alone"])
    for a in ("fcpa6", "wide-t"):
        add(a, kind="attack", table=a, sessions=s[a], hands=cfg["attack session"])
    for name, t in (("check-bad", cfg["bad"]), ("check-strong", cfg["full strangers"][-1]), ("check-weak", cfg["weak"][0])):
        add(name, kind="check", table=t, sessions=s["chips"])
    add("tiny", kind="beside", table="folk:tiny", sessions=s["tiny"])
    add("check-direct", kind="direct", table=cfg["direct"]["checked at"], sessions=s["direct"])
    add(LONG, kind="long", table="fcpa6", sessions=s[LONG])
    for name in cfg["again"]:
        out["again-" + name] = {**out[name], "name": "again-" + name, "again": name, "sessions": s["again"]}
    return {k: {**p, "sessions": min(small, p["sessions"]) if small else p["sessions"]} for k, p in out.items()}


def names_of(cfg, part):
    """The bots of a part, in the order of the rows. ``more``: what the bot with the braver council wins more than today's best, each in its own sessions, each hand judged in one chair.
    ``both`` and ``rival``: the two by themselves, where one chair can't be had. ``same``: the file under a second name, which must read exactly 0. ``more`` of ``check-direct``: today's best against
    itself without its thinking, and beside it the two by themselves."""
    who = {"weak": ["more", "same"], "strong": ["more", "same"], "beside": ["more", "same"], "alone": ["both", "rival", "same"], "attack": ["both", "rival"], "long": ["both", "rival"], "check": ["thinker"],
           "direct": ["more", "rival", "council"]}[part["kind"]]
    return [who[0], who[0] + " B", *who[1:]] if two(cfg) and part["kind"] not in ("check", "direct") else who


_hours_of = K.hours_of


def hours_of(cfg, p):
    """As the kit's. With two candidates each has sessions of its own; where today's best sits by himself, he is played once for both."""
    return _hours_of(cfg, p) * (1 if not two(cfg) else {"alone": 1.5, "attack": 1.5, "long": 1.5, "check": 1, "direct": 1}.get(p["kind"], 2))


def bots(cfg):
    """Everybody word for word, as ../thinker/FROZEN_FIVE.md has today's best."""
    read = lambda name, how: "{}?tables={}&read={}&map=1".format(*K.place_of(cfg, name), how)
    file, mend = read(cfg["file"], cfg["read"]), f"{K.place_of(cfg, 'patch')[0]}?from={cfg['patch from']:g}"
    council = lambda words: f"council:{file}&patch={mend}&{cfg['council']}&{words}"
    whole = lambda words: f"both:{council(words)}|over:{cfg['searchers']['D']['search']}@patched:blueprint:{file}|{mend}"
    new, old = whole(words_of(cfg)), whole(TODAY)
    more = {"both B": whole(words_of(cfg, "B")), "more B": f"apart:{whole(words_of(cfg, 'B'))} than {old}"} if two(cfg) else {}
    return {"file": f"blueprint:{file}", "both": new, "rival": old, "council": council(TODAY), "same": "same", "thinker": f"player:think:{file}", "more": f"apart:{new} than {old}",
            "direct": f"apart:{old} than {council(TODAY)}", **more}


def ways(cfg, part):
    """The ways of averaging that a part works out; K.best_way takes the calmest of them."""
    return cfg["ways"]["weak" if part["table"] in cfg["weak"] else "strong" if part["kind"] == "check" else part["kind"]]


def command(cfg, part, first, count, seeds, prog, threads):
    all_, t, kind = bots(cfg), part["table"], part["kind"]
    arms = [all_["direct" if kind == "direct" and n == "more" else n] for n in names_of(cfg, part)]
    if kind in ("strong", "alone", "direct") or t in cfg["files"]:
        at, cards = K.place_of(cfg, t)
        who = f"plcp:{at}?tables={cards}" if at.endswith(".plcp") else f"blueprint:{at}?tables={cards}&read={cfg['strangers read']}&map=1"
        table = ("lone:" if kind == "alone" else "strong:") + who
    else:
        table = t
    seat = seeds["people"] if kind == "beside" else seeds["players"][part["test"] - 1]
    more = {"--whole-from": None if kind == "check" else cfg["whole_from"].get(t, cfg["whole_from"]["elsewhere"]), "--awake": "yes" if cfg["awake"] and "more" in names_of(cfg, part) else None, "--each": "no",
            "--rivers": "whole" if "more" in names_of(cfg, part) and kind != "beside" else None}
    return [str(x) for x in [prog, "--plain", all_["file"], "--arms", ",".join(arms), "--table", table, "--players", seat, "--seed", seeds["deals"] + (part["place"] % 4 if K.practice() else part["place"]),
                             "--hands", part["hands"], "--first", first, "--count", count, "--pairs", 100 if kind in ("check", "attack", "long") else cfg["pairs"].get(kind, cfg["pairs"]["elsewhere"]), "--ways", ways(cfg, part), "--threads", threads,
                             *(y for k, v in more.items() if v is not None for y in (k, v))]]


def commit():
    """As the kit's, with this folder's files: the commit stays the one it began with as long as the engine and the kit are the same."""
    if K.made_from()[0]:
        return K.made_from()[0]
    at, now = os.path.join(K.work(), "commit"), K.git("rev-parse", "HEAD")
    if os.path.exists(at):
        began, own = open(at).read().strip(), os.path.relpath(HERE, K.ROOT)
        same = not K.git("diff", "--stat", began, now, "--", "engine", *(os.path.join(own, x) for x in ("braver.py", "settings.json")), *(os.path.join(own, "..", "thinker", x) for x in ("kit/kit.py", "rented/play.py")))
        if same and K.git("cat-file", "-t", began) == "commit":
            return began
    with open(at, "w") as f:
        f.write(now + "\n")
    return now


_lay_out, _missing, _begin = P.lay_out, P.missing, K.begin


def line(cfg):
    """Every part that decides something, in one line: first what needs the outside bot's file, then the large stranger, the small one, `big-tree`, and then what needs our own bot alone.
    A line cut into equal lengths gives each file to as few machines as can be. The twice played parts stand far from the parts that they repeat."""
    def place(p):
        needs = set(K.needs(cfg, p))
        return next((i for i, f in enumerate(("bot", "second", "small", "big-tree")) if f in needs), 3 if p.get("again") else 4)
    all_ = [p for p in parts(cfg, K.small()).values() if p["kind"] not in ("beside", "long")]
    return {p["name"]: p for p in sorted(all_, key=place)}


def machines(cfg, n, left_out=()):
    """What each of n free machines with 4 cores plays, so that all end together: its hours and its (part, share)s. What decides nothing comes last on each. FETCH=0.9: the first machines have to
    make the outside bot's file themselves. The seconds in the settings are a rented core's, and a free one is slower; the rows say nothing of it."""
    slow = {**cfg, "seconds": {k: v if k == "about" else v * cfg["free machine"]["slower"] for k, v in cfg["seconds"].items()}}
    main = {k: p for k, p in line(slow).items() if not set(K.needs(cfg, p)) & set(left_out)}
    for few in range(n + 1):
        load, work = K.dealt(slow, main, n, [K.SETUP + float(os.environ.get("FETCH", 0)) * (i < few) for i in range(n)])
        if sum(any("bot" in K.needs(cfg, main[name]) for name, _ in w) for w in work) <= few:
            break
    # Hardly anybody has the outside bot's file. If a third machine would need it only for a little, two take it all, and the night is a few minutes longer.
    of_bot = {k: p for k, p in main.items() if "bot" in K.needs(cfg, p)}
    if few > 2 and sum(hours_of(slow, p) for p in of_bot.values()) / 2 + K.SETUP + float(os.environ.get("FETCH", 0)) < 1.1 * max(load):
        two_, first = K.dealt(slow, of_bot, 2, [K.SETUP + float(os.environ.get("FETCH", 0))] * 2)
        others, then = K.dealt(slow, {k: p for k, p in main.items() if k not in of_bot}, n - 2, [K.SETUP] * (n - 2))
        load, work = two_ + others, first + then
    load, end = K.dealt(slow, {k: p for k, p in parts(slow, K.small()).items() if p["kind"] in ("beside", "long")}, n, load)
    return list(zip(load, [a + b for a, b in zip(work, end)]))


def files_for(cfg, work):
    """The files that a machine's parts need."""
    all_ = parts(cfg)
    return sorted({f for name, _ in work for f in K.needs(cfg, all_[name])}, key=list(cfg["files"]).index)


def second(cfg, i, n):
    """What the i-th machine plays once it is through: its neighbour's share from the end backwards, ten minutes at a time. The neighbour needs the same files, and goes on forwards. The exam is
    whole as soon as every row is there, whoever played it; a session that both played has to be the same in both, and `load` holds them against each other."""
    all_, out = parts(cfg, K.small()), []
    for name, share in reversed(machines(cfg, n)[(i if i < n else n - 2)][1]):
        out += [(name, f"{first}-{first + count - 1}") for first, count in reversed(K.in_pieces(cfg, all_[name], int(os.environ.get("T", 4)), share))]
    return out


class Crashed(Exception):
    """The game program died at a piece."""


def a_piece(cfg, part, first, count, bins, threads):
    """The kit's, but a dead program's exit status is named, and it doesn't end the machine's night. A file of rows is whole or isn't there."""
    name, to = part["name"], os.path.join(K.rows_at(), f"{part['name']}.{first}-{count}.jsonl")
    if os.path.exists(to):
        return
    K.say(f"{name}: sessions {first} to {first + count - 1}")
    with open(to + ".new", "w") as out, open(to + ".err", "w") as err:
        code = subprocess.run(command(cfg, part, first, count, cfg["practice"] if K.practice() else cfg["judging"], os.path.join(bins, "examples/forks"), threads), stdout=out, stderr=err).returncode
    if code:
        with open(to + ".err") as f:
            raise Crashed(f"{name}, sessions {first} to {first + count - 1}, " + (f"killed by signal {-code}" + (" (too little memory?)" if code == -9 else "") if code < 0 else f"exit status {code}") + f". {f.read()[-300:].strip()}")
    os.replace(to + ".new", to)
    os.remove(to + ".err")


def play_all(cfg, work):
    """Part after part, piece after piece. A part whose file isn't here waits, a piece at which the program dies is tried once more at the end, and neither stops anything else. Gives the names of the
    parts that wait and of the pieces that died twice."""
    bins, threads, waiting = os.environ.get("BIN") or os.path.join(K.ROOT, "engine/target/release"), int(os.environ.get("T", 4)), []

    def through(work, then):
        dead = []
        for name, share in work:
            try:
                for part in K.begin(cfg, [name], bins):
                    for first, count in K.in_pieces(cfg, part, threads, share):
                        try:
                            a_piece(cfg, part, first, count, bins, threads)
                        except Crashed as why:
                            dead.append((name, f"{first}-{first + count - 1}"))
                            K.say(f"CRASHED: {why} {then}")
                K.say(f"{name}: done" + (", but for what crashed" if any(x == name for x, _ in dead) else ""))
            except K.Waits as why:
                waiting.extend([name] * (name not in waiting))
                K.say(f"{name} WAITS, and the others go on: {why}")
            pack()
        return dead
    dead = through(work, "The others go on, and it is tried once more at the end")
    return waiting, [f"{name} {share}" for name, share in (through(dead, "Twice now") if dead else [])]


def pack():
    """The kit's: one archive a part and share, unread. But each is written beside its place and moved there whole, since two may pack at once."""
    rows, to = os.path.join(K.work(), K.of_exam("practice" if K.practice() else "rows")), os.path.join(HERE, K.of_exam("rows" + ("-practice" if K.practice() else "")))
    os.makedirs(to, exist_ok=True)
    for head in sorted(glob.glob(os.path.join(rows, "*.json"))):
        name = os.path.basename(head)[:-5]
        got = sorted(glob.glob(os.path.join(rows, name + ".*.jsonl")))
        if not got:
            continue
        first = min(int(os.path.basename(g)[len(name) + 1:].split("-")[0]) for g in got)
        path = os.path.join(to, f"{name}.from-{first}.tar.xz")
        with tarfile.open(half := f"{path}.{os.getpid()}", "w:xz") as tar:
            for g in [head, *got]:
                tar.add(g, os.path.basename(g))
        os.replace(half, path)
        print(f"packed {len(got)} pieces: {os.path.relpath(path, K.ROOT)}")


SIZES = {"five": "0.75 GB", "patch": "18 MB", "big-tree": "1 GB", "small": "0.4 GB", "second": "0.42 GB", "bot": "4.2 GB"}


def numbered(i, n):
    if not 1 <= i <= n:
        sys.exit(f"machines are numbered 1 to {n}, and there is no {i}")


def right_files(cfg, i, n):
    """Asked before anything starts on machine i of n: every file of its share and of its second share that is here is the exam's own, to the byte. What isn't here yet makes its parts wait."""
    numbered(i, n)
    seen, wrong = os.path.join(K.work(), "seen.json"), []
    known = json.load(open(seen)) if os.path.exists(seen) else {}
    for name in dict.fromkeys(files_for(cfg, machines(cfg, n)[i - 1][1]) + files_for(cfg, second(cfg, i, n))):
        at = K.place_of(cfg, name)[0]
        if not os.path.exists(at):
            print(f"{name} isn't at {at} yet. " + ("The program makes it before its first part" if name == "bot" else "Its parts wait, the others play"))
            continue
        mark = f"{at} {os.path.getsize(at)} {os.stat(at).st_mtime_ns}"
        known[mark] = known.get(mark) or K.sha256(at)
        if known[mark] != cfg["files"][name]["sha256"]:
            wrong.append(f"{at} is another file or another form of it: its sha256 is {known[mark][:8]}..., and `{name}` is {cfg['files'][name]['sha256'][:8]}... here ({SIZES[name]})")
    os.makedirs(K.work(), exist_ok=True)
    with open(seen, "w") as f:
        json.dump(known, f)
    if wrong:
        sys.exit("; ".join(wrong) + ". Move it away and ask for the right one")


def start_text(cfg, n, commit_, page="START.md"):
    """START.md for n machines, the same text for all of them: the commit, who needs which file, and the files with their sums."""
    if os.environ.get("FETCH"):
        sys.exit("no FETCH= here: the machines would cut the shares without it, and other files would be needed than this text says")
    if not K.practice():
        checked(cfg)
    with open(os.path.join(HERE, page), encoding="utf-8") as f:
        text = f.read()
    all_ = machines(cfg, n)
    who = "\n".join(f"   - {i} of {n} ({h:.1f} hours): {', '.join(f'`{x}`' for x in files_for(cfg, work))}" for i, (h, work) in enumerate(all_, 1))
    has = {x: [str(i) for i, (_, work) in enumerate(all_, 1) if x in files_for(cfg, work)] for x in cfg["files"]}
    files = "   | File | Where it lies | Size | sha256 | Machines |\n   | --- | --- | ---: | --- | --- |\n" + "\n".join(
        f"   | `{x}` | `{f['at'].replace('{W}', '~/braver-exam')}` | {SIZES[x]} | `{f['sha256']}` | {'all' if len(has[x]) == n else ', '.join(has[x])} |" for x, f in cfg["files"].items())
    files += ("\n\n   `bot` comes with its card groups in the folder `buckets-200` beside it. A folder `~/thinker-exam/B` or `~/thinker-exam/cards` from an earlier exam is found by itself. Where `bot` isn't there, the "
              "program makes it: 28.3 GB fetched twice, about 50 minutes, 20 GB more disk for a while.")
    for k, v in {"{N}": str(n), "{COMMIT}": commit_, "{HOURS}": f"{max(h for h, _ in all_) - K.SETUP:.1f}", "{MACHINES}": who, "{FILES}": files}.items():
        text = text.replace(k, v)
    return text


def collect(cfg, branches):
    """The rows of all branches into one folder, unread, and what is still missing."""
    folder = K.of_exam("rows-practice" if K.practice() else "rows")
    at, to, tmp = os.path.relpath(os.path.join(HERE, folder), K.ROOT), os.path.join(HERE, folder), tempfile.mkdtemp()
    for i, b in enumerate(branches):
        subprocess.run(["git", "-C", K.ROOT, "fetch", "-q", "origin", f"refs/heads/{b}"], check=True)
        got = subprocess.run(["git", "-C", K.ROOT, "archive", "FETCH_HEAD", at], capture_output=True)
        names = []
        if got.returncode == 0:
            with tarfile.open(fileobj=io.BytesIO(got.stdout)) as tar:
                for m in tar.getmembers():
                    if m.isfile() and re.fullmatch(r"[\w-]+\.from-\d+\.tar\.xz", name := os.path.basename(m.name)):
                        names.append(name)
                        with open(os.path.join(tmp, name.replace(".tar.xz", f".branch-{i}.tar.xz")), "wb") as f:
                            f.write(tar.extractfile(m).read())
        print(f"{b}: {len(names)} archives" + ("" if names else ", NO ROWS YET"))
    for old in glob.glob(os.path.join(to, "*.tar.xz")):
        os.remove(old)
    P.gather(K, tmp, to)
    shutil.rmtree(tmp)
    print(P.missing(K, cfg, to))


def missing(kit, cfg, from_):
    """As play.py's, with this exam's own words for a free machine."""
    return re.sub(r"EXAM=\S* (.*) bash \S+", r"\1 bash docs/research/runs/exam/braver/braver.sh", _missing(kit, cfg, from_))


def begin(cfg, which, bins):
    """No hand before the words are set. The kit asks everything else."""
    words_of(cfg)
    return _begin(cfg, which, bins)


def lay_out(kit, cfg):
    """The job's files where the kit looks for them. The mend has no card tables of its own."""
    _lay_out(kit, cfg)
    if os.path.exists(mend := os.path.join(os.environ["NAMES"], MEND + ".bps")):
        P.link(mend, K.place_of(cfg, "patch")[0])
    if os.environ.get("LAB") and K.practice() and os.environ.get("BOT"):      # in the miniature the stranger sits for the outside bot, so there is nothing to make small
        P.link(os.environ["BOT"], K.place_of(cfg, "bot")[0])


K.small_forms, K.chosen, K.parts, K.names_of, K.hours_of, K.command, K.commit, K.begin, K.machines, K.pack, P.lay_out, P.missing = small_forms, chosen, parts, names_of, hours_of, command, commit, begin, machines, pack, lay_out, missing


# --- reading ---------------------------------------------------------------------------------------

def measured(cfg, got, all_):
    """The figures, and what is wrong with the rows. Of the new bot less today's best; of the attackers what they win more from it."""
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
            if part["kind"] not in ("beside", "long"):      # nothing waits for what decides nothing
                wrong.append(f"{name}: {len(rows)} of {part['sessions']} sessions are here")
            continue
        if "again" in part:
            both, other = K.twice(got, part)
            if other:
                wrong.append(f"{part['again']}: {other} of {both} sessions came out different on another machine")
            continue
        rows, who, w = [rows[n] for n in sorted(rows)], names_of(cfg, part), K.best_way(cfg, part)
        arm, fig = lambda r, bot: r["arms"][who.index(bot)], lambda get: K.of_sessions(rows, get)
        if odd := sum(a["odd"] for r in rows for a in r["arms"]):
            wrong.append(f"{name}: {odd} times a bot said something else about its hand than it played")
        if "same" in who and any(arm(r, "same")[k] != v for r in rows for k, v in (("chips", 0), ("ways", [0, 0, 0]), ("forks", 0))):
            wrong.append(f"{name}: the file under a second name didn't read exactly 0")
        if part["kind"] in ("attack", "long"):
            figs[name] = fig(lambda r: arm(r, "both")["ways"][w] - arm(r, "rival")["ways"][w])
            figs[name + " alike"] = all({k: v for k, v in arm(r, "both").items() if k not in ("thinking", "pricing")} == {k: v for k, v in arm(r, "rival").items() if k not in ("thinking", "pricing")} for r in rows)
        elif part["kind"] == "alone":
            figs[name] = fig(lambda r: arm(r, "both")["ways"][w] - arm(r, "rival")["ways"][w])
        else:
            a = who[0]
            figs[name], figs[name + " chips"], figs[name + " apart"] = fig(lambda r: arm(r, a)["ways"][w]), fig(lambda r: arm(r, a)["chips"]), fig(lambda r: arm(r, a)["ways"][w] - arm(r, a)["chips"])
            if a == "more":
                figs.update({f"{name} street {i}": fig(lambda r: arm(r, a)["streets"][i]) for i in range(4)})
        if part["kind"] == "direct":
            two = lambda r: arm(r, "rival")["ways"][w] - arm(r, "council")["ways"][w]
            figs[name + " by two counts"], figs[name + " apart"] = fig(two), fig(lambda r: arm(r, "more")["ways"][w] - two(r))
    return figs, wrong


def known(cfg, which):
    return {k: K.Fig(*v) for k, v in cfg[which].items() if k != "about"}


def looks(cfg, figs):
    """The exam's look at itself: what failed. Then it says nothing."""
    sick, bad = [], figs["check-bad"]
    if not (bad.z <= -K.CLEAR and bad.low <= cfg["limits"]["weak"]):
        sick.append(f"the bot that is bad for certain wasn't refused ({bad})")
    sick += [f"{c}: the changed moves and the chips are {figs[c + ' apart']} apart" for c in ("check-bad", "check-strong", "check-weak") if abs(figs[c + " apart"].z) >= 3]
    if figs["check-direct"].z < K.CLEAR or abs(figs["check-direct apart"].z) >= 3:
        sick.append(f"check-direct: by this exam's ruler today's best wins {figs['check-direct']} more than without its thinking, by two counts {figs['check-direct by two counts']}, {figs['check-direct apart']} apart")
    for q, words in (("weak", "at the weak tables"), ("strong", "among strong files")):
        apart = whole(cfg, figs, q, " apart")
        if abs(apart.z) >= 3:
            sick.append(f"{words} the ruler and the plain chips of the two bots' own sessions are {apart} apart")
    return sick


def judged(cfg, figs, elsewhere=()):
    """The rule of ../thinker/PLAN.md, word for word, as NEXT.md uses it. Gives the verdict, the reasons, and the lead over today's best and over the bot without its thinking. ``elsewhere``: what a look
    at the exam found wrong with the other candidate on the same cards. It is one ruler, so neither gets a verdict."""
    lim, over, fixed = cfg["limits"], known(cfg, "today's best over the bot without its thinking"), known(cfg, "that bot over the fixed file")
    out = K.pooled(cfg, figs)
    bare = {x: out[x] + f for x, f in over.items() if x in out}
    each = lambda x: [("today's best", out[x]), (WITHOUT, bare[x]), (FIXED, bare[x] + fixed[x])]
    sick = looks(cfg, figs) + list(elsewhere)
    fails = K.broken(cfg, figs, out, each=each)
    for a in ("fcpa6", "wide-t"):
        for f, whom in [(figs[a], "today's best"), (figs[a] + over[a], WITHOUT)] if a == "fcpa6" else [(figs[a] + over[a] + fixed[a], FIXED)]:
            if K.too_much(cfg, a, f):
                fails.append(f"{a}: he wins {f} more than from {whom}, the limit is {lim[a]:g}, error included")
    wins = K.clear_wins(cfg, out)
    said = "the exam says nothing" if sick else "don't adopt" if fails or not wins else "passes: adopted on the owner's word"
    return said, sick + fails + ([f"a clear win against {w}, in both tests" for w in wins] or ["no clear win over today's best"]), out, bare


def whole(cfg, figs, q, what=""):
    """All tables of a kind, both tests, each counting the same."""
    return K.average([figs[f"{x}-{t}{what}"] for x in cfg[q] for t in (1, 2)])


def only(cfg, got, which):
    """The exam of one of two candidates: its words, and rows without the other one's arm. From here on everything is read as if it sat there alone."""
    one = {**cfg, "the one": words_of(cfg, which), "tries before": cfg["tries before"] + (["the first of the two candidates on these very cards"] if which == "B" else [])}
    stamp, mine, out = K.made_by(cfg)["settings"], K.made_by(one)["settings"], {}
    for name, (heads, rows) in got.items():
        who = names_of(cfg, parts(cfg, K.small())[name])
        i = [k for k, x in enumerate(who) if x.endswith(" B") == (which == "B") or not (x.endswith(" B") or x + " B" in who)]
        out[name] = ([{**h, "settings": mine if h["settings"] == stamp else h["settings"]} for h in heads], {n: {**r, "arms": [r["arms"][k] for k in i], "each": [r["each"][k] for k in i if r["each"]]} for n, r in rows.items()})
    return one, out


def read(cfg, got):
    """The page: one exam, or one for each of two candidates on the same cards, by the same rules and the same lines of this program."""
    if not two(cfg):
        return read_one(cfg, got)
    alone, failed = {x: only(cfg, got, x) for x in "AB"}, {}
    for x, (one, rows) in alone.items():
        figs, wrong = measured(one, rows, parts(one, K.small()))
        failed[x] = [] if wrong else looks(one, figs)
    each = {x: read_one(*alone[x], [f"candidate {y}: {w}" for w in failed[y] if w not in failed[x]]) for x, y in ("AB", "BA")}
    if "**No verdict." in each["A"] + each["B"]:
        return each["A"] if "**No verdict." in each["A"] else each["B"]
    said = {x: re.search(r"^# The exam of the braver council: (.+)$", t, re.M)[1] for x, t in each.items()}
    all_ = parts(cfg, K.small())

    def between(tables):
        figs = []
        for name in (f"{t}-{test}" for t in tables for test in (1, 2)):
            rows, w = got[name][1], K.best_way(cfg, all_[name])
            figs.append(K.of_sessions([rows[n] for n in sorted(rows)], lambda r: r["arms"][0]["ways"][w] - r["arms"][1]["ways"][w]))
        return K.average(figs)
    top = ["# Two braver councils on the same cards", "", "| Candidate | Its council's words | Verdict |", "| --- | --- | --- |", *[f"| **{x}** | `{words_of(cfg, x)}` | **{said[x]}** |" for x in "AB"], "",
           "Each is read by itself, with the same limits, against today's best. Two tries on one set of cards: a bot without any lead still needs 2.5 errors twice.", "",
           "What A wins more than B, bb/100, from the same sessions. It decides nothing:", "", "| Five of | A less B |", "| --- | --- |", *[f"| {t} | {between([t])} |" for t in cfg["weak"]],
           f"| **All weak tables** | **{between(cfg['weak'])}** |", f"| **All strong files** | **{between(cfg['strong'])}** |", ""]
    return "\n".join(top + [f"---\n\n{each[x].replace('# The exam of the braver council:', f'# Candidate {x}:', 1)}\n" for x in "AB"])


def moves(cfg, got, part):
    """How many moves of the new bot were found to differ, in 100 hands. At a table where nearly none did, a lead of 0 says that the council hardly did anything, not that what it did was right."""
    rows, first = got[part][1].values(), 0
    return f"{100 * sum(r['arms'][first]['forks'] for r in rows) / sum(r['hands'] for r in rows):.1f}"


def reader_changed(got):
    """The rows say which commit played them. The rule itself stands in two programs, so the page says it if they aren't that commit's any more."""
    commit_, changed = next(h["commit"] for hs, _ in got.values() for h in hs), []
    for path in (os.path.join(HERE, "braver.py"), K.__file__):
        name = os.path.relpath(path, K.ROOT)
        was = subprocess.run(["git", "-C", K.ROOT, "show", f"{commit_}:{name}"], capture_output=True)
        with open(path, "rb") as f:
            if was.returncode:
                return f"**The reader couldn't be held against the rows' commit:** {commit_[:12]} isn't here (`git fetch origin {commit_}`)."
            if was.stdout != f.read():
                changed.append(f"`{os.path.basename(path)}`")
    return f"**The reader was changed after the rows were played:** {' and '.join(changed)}. `git diff {commit_[:12]} -- {' '.join(os.path.relpath(p, K.ROOT) for p in (os.path.join(HERE, 'braver.py'), K.__file__))}` shows it." if changed else "The reader is the one of that commit, to the letter."


def read_one(cfg, got, elsewhere=()):
    """The page of one candidate."""
    all_ = parts(cfg, K.small())
    top = ["# DRY RUN on practice seeds: no figure here means anything", ""] if K.practice() else []
    figs, wrong = measured(cfg, got, all_)
    if cfg["open"] and not K.practice():
        wrong.append(f"not chosen yet: {', '.join(cfg['open'])}")
    if wrong:
        return "\n".join(top + ["**No verdict. Nothing is read until this is right:**", "", *[f"- {w}" for w in wrong]])
    said, why, out, bare = judged(cfg, figs, elsewhere)
    faker, said_of_him = K.found(cfg, "somebody who fakes weakness")
    if said.startswith("passes") and not faker:
        said = "passes the tables and the attackers, BUT NOT TO BE ADOPTED YET: " + ("somebody who fakes weakness wins too much by his own test" if said_of_him else "the test against somebody who fakes weakness isn't read")
    hands = lambda n: f"{all_[n]['sessions'] * all_[n]['hands']:,}"
    over = known(cfg, "today's best over the bot without its thinking")
    lines = top + [f"# The exam of the braver council: {said}", "", f"Today's best is `five` with its mend, the council and `D`'s thinking. The new bot is the same, and its council's words are `{words_of(cfg)}` instead of `{TODAY}`.", "",
                   *K.played_from(cfg, got), reader_changed(got), "", f"Try number {len(cfg['tries before']) + 1} of a bot that thinks. Before it: {'; '.join(cfg['tries before'])}.", "", "Why this verdict:", "", *[f"- {w}" for w in why], "",
                   "**Somebody who fakes weakness** doesn't sit here. How safe is safe enough is the owner's to say. " + (said_of_him or "His own test isn't read yet."), "",
                   f"**Hidden holes:** nobody has looked for them in this very bot. {cfg['holes']}", "",
                   *([f"**People who bet the least, beside the exam; it decides nothing:** the new bot wins {figs['tiny']} more from them than today's best."] if "tiny" in figs else ["**People who bet the least, beside the exam: not played whole, so not read.** They decide nothing."]), "",
                   f"**fcpa6 in sessions of 300 hands, beside the exam; it decides nothing:** " + (f"he wins {figs[LONG]} more from the new bot than from today's best{', and the two are one bot to him' if figs[LONG + ' alike'] else ''}. In the exam's own sessions of 20 hands a council has hardly begun to know him." if LONG in figs else "not played whole, so not read."), "",
                   "bb/100 that the new bot wins more than today's best, one standard error after the ±. Each plays its own sessions, and each hand is judged in one chair. The last two columns: the plain chips of the "
                   "same sessions, and the lead over today's bot without its thinking, for which how far today's best stood over that one in its own exam is added.", "",
                   "| Five of | Hands a test | Moves that differ in 100 hands, test 1; 2 | Test 1 | Test 2 | Both | In plain chips, both | Over the bot without thinking |", "| --- " * 8 + "|"]
    for q, words in (("weak", "All weak tables"), ("strong", "All strong files")):
        for x in cfg[q]:
            lines.append(f"| {x}{' (stranger)' if x in cfg['strangers'] else ''} | {hands(x + '-1')} | {moves(cfg, got, x + '-1')}; {moves(cfg, got, x + '-2')} | {figs[x + '-1']} | {figs[x + '-2']} | {out[x]} | {K.average([figs[f'{x}-{t} chips'] for t in (1, 2)])} | {bare.get(x, '')} |")
        lines.append(f"| **{words}** | | | {out[q + '-1']} | {out[q + '-2']} | **{out[q]}** | {whole(cfg, figs, q, ' chips')} | {bare.get(q, '')} |")
        if q == "strong":
            lines.append(f"| **The strangers alone** | | | | | **{out['strangers']}** | | {bare['strangers']} |")
    lines += ["", "Where the lead comes from, by the street of the move. It decides nothing:", "", "| | " + " | ".join(STREETS) + " |", "| --- " * 5 + "|",
              *[f"| {words} | " + " | ".join(str(K.average([figs[f'{x}-{t} street {i}'] for x in tables for t in (1, 2)])) for i in range(4)) + " |" for words, tables in (*((x, [x]) for x in cfg["weak"]), ("Strong files", cfg["strong"]))]]
    def limit(a):
        fixed = "" if a == "fcpa6" else f" over the fixed file, from which he wins {figs[a] + over[a] + known(cfg, 'that bot over the fixed file')[a]} more"
        return f"{cfg['limits'][a]:g}{fixed}"

    lines += ["", "What one strong file wins more when it sits alone among five of the new bot (less is better), and what the attackers win more:", "", "| | More than from today's best | More than from today's bot without its thinking | Limit, error included |",
              "| --- " * 4 + "|", *[f"| {x} | {out['alone-' + x]} | | |" for x in cfg["strong"]],
              *[f"| **{words}** | **{out[k]}** | {bare[k]} | {cfg['limits']['alone']:g} |" for k, words in (("alone", "All of them"), ("alone strangers", "The strangers alone"))],
              *[f"| {a} ({hands(a)} hands) | {figs[a]}{', the two bots are one to him' if figs[a + ' alike'] else ''} | {figs[a] + over[a]} | {limit(a)} |" for a in ("fcpa6", "wide-t")]]
    lines += ["", "The exam's look at itself: " + ", ".join(f"{c} {figs[c]} (chips {figs[c + ' chips']})" for c in ("check-bad", "check-strong", "check-weak")) + ".",
              f"The ruler on what `D`'s thinking adds, at {cfg['direct']['checked at']}: {figs['check-direct']}, by two counts {figs['check-direct by two counts']}, {figs['check-direct apart']} apart.",
              f"The ruler beside the plain chips of the same sessions: {whole(cfg, figs, 'weak', ' apart')} apart at the weak tables, {whole(cfg, figs, 'strong', ' apart')} among strong files."]
    return "\n".join(lines)


def errors(cfg, got):
    """Of a practice alone: how far one dealt hand is off, in big blinds, by the ruler and by the plain chips, and the seconds a hand. No mean."""
    if not K.practice():
        sys.exit("only of a practice: nobody looks into counted rows before they are read")
    if two(cfg):
        for x in "AB":
            print(f"Candidate {x}")
            errors(*only(cfg, got, x))
        return
    print("| Part | Hands | One hand is off by | In plain chips | Core seconds a hand |\n| --- | ---: | ---: | ---: | ---: |")
    for name, part in parts(cfg, K.small()).items():
        rows, who = list(got.get(name, ([], {}))[1].values()), names_of(cfg, part)
        if len(rows) < 2:
            continue
        n, w = sum(r["hands"] for r in rows), K.best_way(cfg, part)
        less = (lambda r, k: 0.0) if who[0] in ("more", "thinker") else (lambda r, k: k(r["arms"][1]))
        off = lambda k: K.of_sessions(rows, lambda r: k(r["arms"][0]) - less(r, k)).se * n ** 0.5 / 100
        print(f"| {name} | {n:,} | {off(lambda a: a['ways'][w]):.3f} | {off(lambda a: a['chips']):.3f} | {sum(r['seconds'] for r in rows) / n:.3f} |")


def names(cfg):
    clean = lambda s: s.replace(os.path.expanduser("~"), "~").replace(K.work(), "{W}")
    all_ = bots(cfg)
    return {"the new bot": clean(all_["both"]), **({"the second new bot": clean(all_["both B"])} if two(cfg) else {}), "today's best": clean(all_["rival"])}


def lab(cfg, folder):
    """The settings for the job in miniature: the same with the small lab files of ``folder`` (lab.sh) in the places of the real ones, and sessions of 20 hands. The stranger sits for the outside bot too."""
    at = {"five": ("B.bps", "k10"), "big-tree": ("B.bps", "k10"), "small": ("S.bps", "k10s"), "second": ("S.bps", "k10s"), "bot": ("S.bps", "k10s"), "patch": ("mend.patch", None)}
    files = {n: {"at": "{W}/files/" + n, "sha256": K.sha256(os.path.join(folder, f)), **({"cards": "lab-" + n} if c else {}), "how": "a lab file"} for n, (f, c) in at.items()}
    write({**cfg, "session": 20, "files": {**cfg["files"], **files}, "cards": {}}, os.path.join(folder, "settings.json"))


def checked(cfg):
    """The words are set, and the names that came off the list are exactly theirs."""
    if cfg["open"]:
        sys.exit(f"the exam isn't closed: {', '.join(cfg['open'])}. braver.py choose WORDS, then one commit")
    for words, off in ((cfg["words"], cfg["off the list"]), (cfg["words B"], cfg["off the list B"])):
        if no := off_the_list(right_words(cfg, words) if words else "") ^ set(off):
            sys.exit(f"{', '.join(sorted(no))}: not the words that were taken off NOT_IN_AN_EXAM for this exam (tools/exam/make_config.py)")


def closed(cfg):
    """Asked before a machine is paid for (lab.py ready)."""
    checked(cfg)
    if cfg["words B"]:
        sys.exit("two candidates don't fit into this job's cap: the free machines play them, or the job plays one")
    if (tried := os.environ.get("ENGINE")) and (now := K.git("rev-parse", "HEAD:engine")) != tried:
        sys.exit(f"this checkout's engine is {now[:12]}, and the one that was tried here is {tried[:12]}: try the job once more with this one and put it into plan.json")
    return f"closed: `{cfg['words']}`, judging seeds from {cfg['judging']['deals']}"


if __name__ == "__main__":
    what, rest = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if os.environ.get("OUT"):
        os.environ["W"] = os.environ["OUT"]
    if os.environ.get("LAB") and K.practice():      # the job in miniature: its settings lie beside the lab files
        os.environ["SETTINGS"] = os.path.join(os.path.dirname(os.path.realpath(os.path.join(os.environ["NAMES"], P.CALLED["five"] + ".bps"))), "settings.json")
    os.makedirs(K.work(), exist_ok=True)
    if what == "choose" and rest:
        with open(os.path.join(HERE, "settings.json"), encoding="utf-8") as f_:
            at = [i for i, x in enumerate(rest) if "=" in x] + [len(rest)]
            if at[0] or len(at) > 3:
                sys.exit("choose 'WORDS' NAME .., and once more for a second candidate")
            write(choose(json.load(f_), *(y for i, j in zip(at, at[1:]) for y in (rest[i], rest[i + 1:j]))), os.path.join(HERE, "settings.json"))
        print("written. One commit, and then the try of the job once more: PLAN.md, \"On the day\"")
    elif what == "lab" and len(rest) == 1:
        with open(os.path.join(HERE, "settings.json"), encoding="utf-8") as f_:
            lab(json.load(f_), os.path.expanduser(rest[0]))
    elif what == "build":
        P.build(K)
    elif what == "play" and rest:
        P.play(K, K.settings(), rest)
    elif what == "free" and rest:
        K.play(K.settings(), rest)
    elif what in ("machine", "second") and len(rest) == 1:
        cfg_, (i_, n_) = K.settings(), map(int, rest[0].split("/"))
        numbered(i_, n_)
        words_of(cfg_)
        left, died = play_all(cfg_, machines(cfg_, n_)[i_ - 1][1] if what == "machine" else second(cfg_, i_, n_))
        if died:        # free.sh makes the headline of it
            with open(os.path.join(K.work(), "crashed.txt"), "w") as f_:
                f_.write(", ".join(died) + (f". And {', '.join(left)} waits for a file" if left else ""))
            sys.exit(3)
        if left:
            K.say(f"DONE BUT FOR {', '.join(left)}: the same command again when the file is here")
            sys.exit(4)
        K.say(f"machine {rest[0]}: ALL DONE" + (", and its second share too" if what == "second" else ""))
    elif what == "files" and len(rest) == 1:
        right_files(K.settings(), *map(int, rest[0].split("/")))
    elif what == "machines" and len(rest) == 1:
        cfg_ = K.settings()
        for i, (h, work) in enumerate(machines(cfg_, int(rest[0])), 1):
            print(f"{i}/{rest[0]}: {h:.2f} hours, files {' '.join(files_for(cfg_, work))}: " + ", ".join(name + ("" if share == "1/1" else f" {share}") for name, share in work))
    elif what == "start" and rest:
        print(start_text(K.settings(), int(rest[0]), K.git("rev-parse", rest[1] if len(rest) > 1 else "HEAD")))
    elif what == "pack":
        K.pack()
    elif what == "collect" and rest:
        collect(K.settings(), rest)
    elif what == "closed":
        print(closed(K.settings()))
    elif what in ("times", "look"):
        print(P.times(K, *(["after-lab--times.txt"] if what == "look" else [])))
    elif what == "missing" and len(rest) == 1:
        print(P.missing(K, K.settings(), rest[0]))
    elif what == "gather" and len(rest) == 2:
        P.gather(K, *rest)
    elif what == "plan":
        K.plan(K.settings())
    elif what == "names":
        print("\n\n".join(f"{k}:\n{v}" for k, v in names(K.settings()).items()))
    elif what == "errors":
        errors(K.settings(), K.load())
    elif what == "read":
        print(read(K.settings(), K.load()))
    else:
        sys.exit(__doc__)
