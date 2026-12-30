"""The prices of the braver councils and one of ours alone, on one machine (README.md): the first rented job's own program (../rented/play.py) with another queue.

    play.py build | play | list             # as there
    play.py gather FROM TO [BEFORE]         # at home: the archives in FROM beside the first job's rows (BEFORE: its gathered folder; without it ../rented/rows.tar.xz). It stops if the plain file
                                            # did anything else on the same cards, at the tables or in the search. The archives of the notes-* pieces must be there: the reader needs their .odds
"""
import csv
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("first_job", os.path.join(HERE, "..", "rented", "play.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
R.SAFETY = HERE         # its run.sh: the safety worker's steps with one way more
FORMS = os.path.join(HERE, "forms.txt")
PRICED = ["trap6", "trap-all"]
NOTES = [("fitted", "early"), ("fitted", "late"), ("agreed", "late"), ("agreed", "early")]
HOW = {"small:1": "small1", "gives:6": "gives6"}
R.LOOKS = ("search-", "notes-small1-fitted-late")
R.RENTED = 0.62         # so many minutes of a rented core for one of ours, as the first job was measured


def queue():
    S, C = R.SMALL, R.COST
    notes = [R.safety(f"notes-{n}-{way}-{when}", f"notes:{how}:{way}:{when}", cost=6 if when == "early" else 9) for way, when in NOTES for how, n in HOW.items() if (way, when, n) != ("agreed", "early", "small1")]
    few, slots, look, deals = (2, 2, 4, 6) if S else (8, 16, 100, 300)
    search, price, best = [], [], []
    who = f"{R.OLD}+{R.NEW}"
    for k, n in R.parts(few, 2):
        at = {"FIRST": str(k)}
        search += [R.safety(f"search-file-{k:02d}", f"plainfile:{who}:{R.SEARCH}:{look}:{n}", env=at, cost=C["strike"] * n * look * 8),
                   R.safety(f"search-fitted-{k:02d}", f"strike:small1-fitted-late:fitted:{who}:{R.SEARCH}:{look}:{n}", needs=["notes-small1-fitted-late"], env=at, cost=C["strike"] * n * look * 8)]
    for k, n in R.parts(slots, 2):
        at = {"FIRST": str(k)}
        strike = lambda name, notes, way, them: R.safety(f"price-{name}-{k:02d}", f"strike:{notes}:{way}:{'+'.join(them)}:{R.PRICES}:{deals}:{n}", needs=[f"notes-{notes}"], env=at, cost=C["strike"] * 1.3 * n * deals * len(them))
        price += [strike(f"{way}-{when}-{how}", f"{how}-{way}-{when}", way, PRICED + (["fcpa6"] if how == "small1" else [])) for way, when in NOTES[:3] for how in HOW.values()]
        # The other ways with fitted models: the fitted notes are theirs too (a player's notes don't ask how the council decides). Two of ours: after the way to look weak that was the worst for both.
        price += [strike(f"{way}-early-{how}", f"{how}-fitted-early", way, PRICED) for way in ("averagefitted", "todayfitted") for how in HOW.values()]
        price += [strike(f"{way}two-early-gives6", f"gives6-{way}-early", f"{way}two", PRICED) for way in ("fitted", "agreed")]
        # the search's best, only if it is a new one: else these pieces are empty and take no time
        best.append(R.safety(f"best-file-{k:02d}", f"plainfile:{{best}}:{R.PRICES}:{deals}:{n}", needs=["search"], env=at, cost=0))
        best += [R.safety(f"best-{way}-{when}-{how}-{k:02d}", f"strike:{how}-{way}-{when}:{way}:{{best}}:{R.PRICES}:{deals}:{n}", needs=[f"notes-{how}-{way}-{when}", "search"], env=at, cost=0)
                 for way, when in NOTES[:3] for how in HOW.values()]
    # today's and `agreed` go on after the first job's 8 sessions
    lone = [R.safety(f"lone-{way}-{kind}-{k:02d}", f"lone:{way}:{R.OLD}+trap-all:{4 if S else 300}:{n} --first {k} --books 1", env={"KINDS": kind}, cost=C["lone"] * n)
            for k, n in R.parts(4 if S else 32, 2 if S else 4) for way in ("fitted", "today", "agreed", "averagefitted", "todayfitted") for kind in R.KINDS[:3]
            if (k >= (2 if S else 8) if way in ("today", "agreed") else k < 16 or way == "fitted")]
    forms = [R.tables("prices", kind, k, FORMS, C[kind] * 2.5 * 8 / 7) for k in range(1 if S else 20) for kind in R.KINDS]
    seen, first = set(), list(notes)
    for x in forms[:5] + search[:2] + price + lone:       # one piece of everything at once: what can't be played shows early
        if (what := x["name"].rsplit("-", 1)[0]) not in seen and not (x["name"].startswith("lone") and "formula" not in x["name"]):
            seen.add(what)
            first.append(x)
    every = first + [x for x in search + price + best + lone + forms if x not in first]
    return [x for x in every if x["name"] in TRIED] if S else every


# In miniature: one piece of every kind
TRIED = """notes-small1-fitted-late notes-gives6-fitted-early notes-gives6-agreed-early notes-gives6-agreed-late prices-formula-00 prices-folk-00 search-file-00 search-fitted-00
price-fitted-late-small1-00 price-agreed-late-gives6-00 price-averagefitted-early-gives6-00 price-todayfitted-early-gives6-00 price-fittedtwo-early-gives6-00 price-agreedtwo-early-gives6-00
best-file-00 lone-fitted-formula-00 lone-averagefitted-formula-00 lone-todayfitted-formula-00 lone-today-formula-02 lone-agreed-formula-02""".split()


def chosen():
    """The best strike of the search at the late fitted council. ../rented/play.py asks for it by the word `search`."""
    with R.CHOICE:
        at = R.out("work", "choice")
        if not os.path.exists(os.path.join(at, "choice.json")):
            shutil.rmtree(at, ignore_errors=True)
            for n in ("notes-small1-fitted-late", *(y["name"] for y in R.ALL if y["name"].startswith("search-"))):
                R.unpack(n, at)
            code = "import sys, json; sys.path.insert(0, sys.argv[1]); from read import R; s = R.Strikes(sys.argv[2]); print(json.dumps(max(s.rows, key=lambda k: s.worth(k)['worth'][0])[2]))"
            folder = os.path.join(at, "strikes", os.listdir(os.path.join(at, "strikes"))[0])
            best = json.loads(subprocess.run([sys.executable, "-c", code, HERE, folder], check=True, capture_output=True, text=True).stdout)
            with open(os.path.join(at, "choice.json"), "w", encoding="utf-8") as f:
                json.dump({"best": best}, f)
            R.say("the search has its best strike")
        with open(os.path.join(at, "choice.json"), encoding="utf-8") as f:
            return json.load(f)


notes_there = R.with_notes


def with_notes(step, at, first):
    """No step for the search's best where it is priced anyway."""
    if os.path.basename(at).startswith("best-") and step.split(":")[3 if step.startswith("strike:") else 1] in [*PRICED, "fcpa6"]:
        return None
    return notes_there(step, at, first)


whole_there = R.whole


def whole(x, at, made, code):
    """The notes are looked at as the first job's were."""
    whole_there({**x, "name": "weak"} if x["name"].startswith("notes-") else x, at, made, code)


# --- at home ------------------------------------------------------------------------------------------------------

def gather(from_, to, before=None):
    with tempfile.TemporaryDirectory() as tmp:
        if before is None:
            with tarfile.open(os.path.join(HERE, "..", "rented", "rows.tar.xz")) as tar:
                tar.extractall(tmp)
            before = os.path.join(tmp, "rented")
        new = os.path.join(tmp, "new")
        os.makedirs(new)
        R.gather(from_, new)
        shutil.copytree(os.path.join(before, "safety"), os.path.join(to, "safety"), ignore=shutil.ignore_patterns("._*"))
        for d, _, fs in os.walk(os.path.join(new, "safety")):
            for f in fs:
                if os.path.basename(d) == "notes" and f.endswith(".txt"):
                    continue            # what the strikes were dealt against: large, and no reader asks for it
                a = os.path.join(d, f)
                b = os.path.join(to, os.path.relpath(a, new))
                os.makedirs(os.path.dirname(b), exist_ok=True)
                if not os.path.exists(b):
                    shutil.copy(a, b)
                elif os.path.basename(d) == "lone" and f.endswith(".csv"):      # the sessions after the first job's
                    head, *rows = open(a, encoding="utf-8").read().splitlines(True)
                    was = open(b, encoding="utf-8").read().splitlines(True)
                    if head != was[0] or {r.split(",")[1] for r in rows} & {r.split(",")[1] for r in was[1:]}:
                        sys.exit(f"{f}: another head, or a session that was there")
                    open(b, "a", encoding="utf-8").writelines(rows)
                elif f.endswith((".csv", ".books")) and open(a, "rb").read() != open(b, "rb").read():
                    sys.exit(f"{f}: the plain file did something else than in the first job")
        together(new, before, to)


def together(new, before, to):
    """The new forms beside the first job's, at the same tables."""
    os.makedirs(os.path.join(to, "together"))
    for f in sorted(os.listdir(os.path.join(new, "prices")) if os.path.isdir(os.path.join(new, "prices")) else ()):
        if not f.endswith(".csv"):
            continue
        a, b = (list(csv.reader(open(os.path.join(x, f), encoding="utf-8"))) for x in (os.path.join(before, "forms"), os.path.join(new, "prices")))
        arm = a[0].index("arm")
        plain = lambda rows: [r for r in rows[1:] if r[arm] == "plain"]
        if a[0] != b[0] or not plain(a) or plain(a) != plain(b):
            sys.exit(f"{f}: the plain file's rows differ from the first job's")
        with open(os.path.join(to, "together", f), "w", encoding="utf-8", newline="") as g:
            csv.writer(g, lineterminator="\n").writerows(a + [r for r in b[1:] if r[arm] != "plain"])
    with open(os.path.join(to, "forms.txt"), "w", encoding="utf-8") as g:
        for p in (os.path.join(R.FIELDED, "forms.txt"), FORMS):
            g.writelines(x for x in open(p, encoding="utf-8") if x.strip())


R.queue, R.chosen, R.with_notes, R.whole, R.beside = queue, chosen, with_notes, whole, lambda to: None

if __name__ == "__main__":
    what = sys.argv[1:]
    if what == ["build"]:
        subprocess.run(["cargo", "build", "--release", "--locked", "-p", "council", "--examples"], cwd=os.path.join(R.ROOT, "engine"), check=True)
    elif what == ["play"]:
        R.play()
    elif what == ["list"]:
        R.listed()
    elif what[:1] == ["gather"] and len(what) in (3, 4):
        gather(*what[1:])
    else:
        sys.exit(__doc__)
