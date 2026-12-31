"""The two-player exam (PLAN.md): who sits, the pieces, and the one reading.

    python3 duel.py play       plays what isn't there yet, piece by piece; goes on after a stop
    python3 duel.py left       which pieces are missing, no figure
    python3 duel.py read       refuses until every piece is there, then prints the page's tables

FILES (a folder) holds five.bps, five.patch and two.bps, the bots' files; k200, k200-second; stranger.bps, small.bps. OUT: the rows. BIN: the engine's
programs. PY: a python with the engine's module, for B0. Nothing of FILES ever goes into the repository."""
import hashlib
import json
import math
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
S = json.load(open(os.path.join(HERE, "settings.json"), encoding="utf-8"))
env = lambda k, usual="": os.path.expanduser(os.environ.get(k, usual))  # noqa: E731
FILES, OUT, BIN, PY = env("FILES"), env("OUT"), env("BIN"), env("PY", sys.executable)


# --- who sits ---------------------------------------------------------------------------------------------

def names() -> dict:
    """Today's best bot is read from its frozen page, so nobody types it. The new forms are made from it."""
    page = open(os.path.join(ROOT, "docs/research/runs/exam/told/FROZEN_NEXT.md"), encoding="utf-8").read()
    today = next(x for x in page.split("```")[1::2] if x.strip().startswith("both:")).strip()
    file, mend, cards = f"{FILES}/five.bps", f"{FILES}/five.patch", f"{FILES}/k200"
    today = today.replace("FILE", file).replace("MEND", mend).replace("tables=DIR", f"tables={cards}")
    council, thinks = today.split("|over:")
    head, words = council.split(f"council:{file}?")
    words = "&".join(w for w in words.split("&") if w.split("=")[0] not in ("tables", "read", "map", "patch"))
    thinks, five = thinks.split("@", 1)
    how = "&".join(five.split("|")[0].split("?")[1].split("&")[1:])                      # how a bet and a card are read: the same for every book
    book = f"over:{S['thinks']}@blueprint:{FILES}/two.bps?tables={cards}&{how}"
    shelf = os.path.join(OUT, "exam.shelf")
    with open(shelf, "w", encoding="utf-8") as f:
        f.write(f"# the six-player file with its mend, and the two-player book, which has thinking words of its own\n{five}\n{book}\n")
    plain = lambda name, groups: f"blueprint:{FILES}/{name}.bps?tables={FILES}/{groups}&{how}"  # noqa: E731
    return {
        "today": today,
        "whole": f"{head}council:shelf:{shelf}?{words}|over:{thinks}@shelf:{shelf}",
        "careful": book,
        "stranger": f"over:{S['thinks']}@{plain('stranger', 'k200-second')}",
        "small": plain("small", "k200"),
    }


def files() -> None:
    for name, (size, sha) in S["files"].items():
        path = f"{FILES}/{name}"
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for block in iter(lambda: f.read(1 << 22), b""):
                h.update(block)
        if (os.path.getsize(path), h.hexdigest()) != (size, sha):
            raise SystemExit(f"FAILED: {name} is another file")


# --- the pieces -------------------------------------------------------------------------------------------

def pieces() -> list:
    """In the order in which they are played: the evenings of test 1, those of test 2, the attacker."""
    out = []
    for test in ("1", "2"):
        for kind, t in S["tables"].items():
            for who in ("new", "today"):
                step = S["piece"][who if kind != "b0" else "b0"]
                for first in range(0, t[who], step):
                    n = min(step, t[who] - first)
                    out.append({"name": f"{kind}-{test}-{who}-{first:03}", "kind": kind, "test": test, "who": who, "first": first, "sessions": n, "stream": t["stream"][int(test) - 1]})
    return out + [{"name": f"attack-{test}-{a}", "attack": a, "test": test, **S["attack"][a]} for test in ("1", "2") for a in S["attack"]]


def arms(who: str) -> list:
    return ["today"] if who == "today" else ["whole", "careful"]


def command(p: dict, bots: dict) -> list:
    if "attack" in p:
        return [f"{BIN}/examples/heads_up_attack", bots[p["attack"]], "fcpa14", str(p["hands"]), str(p["seeds"][int(p["test"]) - 1]), "100", f"{OUT}/{p['name']}.deals"]
    common = {"seed": S["people"][int(p["test"]) - 1], "stream": p["stream"], "first": p["first"], "sessions": p["sessions"]}
    if p["kind"] == "b0":
        return [PY, os.path.join(HERE, "duel.py"), "b0", json.dumps({**common, "against": [bots[a] for a in arms(p["who"])]})]
    table = p["kind"] if p["kind"] in S["weak"] else "strong:" + bots[p["kind"]]
    words = [x for k, v in common.items() for x in (f"--{k}", str(v))]
    return [f"{BIN}/exam", "play", "--table", table, "--arms", ",".join(bots[a] for a in arms(p["who"])), "--chairs", "2", "--hands", "300", "--threads", "0", "--keep", str(p["sessions"]), *words]


def b0(work: dict) -> None:
    """Whole evenings of B0 against each bot, on the same cards. B0's chair is the counted one, so what the bot won is the other sign of it."""
    sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]
    import b0_arena
    import pokerscribe_engine as pe

    from tools.exam import b0 as B
    lines = []
    with B.fast():
        for name in work["against"]:
            player = b0_arena.B0Player()
            line = json.loads(pe.exam_play("strong:" + name, work["seed"], [player], work["sessions"], stream=work["stream"], first=work["first"], keep=work["sessions"], chairs=2))
            lines.append((line, sum(player.illegal.values())))
    print(json.dumps({"kept": [[-x for x in line["kept"][0]] for line, _ in lines], "illegal": [line["illegal"][0] for line, _ in lines], "corrected": [c for _, c in lines],
                      "hands": 300, "chairs": 2, "first": work["first"], "seconds": sum(line["seconds"] for line, _ in lines)}))


def there(p: dict) -> bool:
    return os.path.exists(f"{OUT}/{p['name']}.json")


def play() -> int:
    """An evening is one long thought after another, so more cores hardly help it: evenings go one core a piece, as many side by side as `side` says. The
    attacker spreads his hands over all cores, so he goes alone, at the end."""
    files()
    bots, going = names(), []

    def said(x):
        now = subprocess.run(["date", "-u", "+%FT%TZ"], capture_output=True, text=True).stdout.strip()
        with open(f"{OUT}/steps.txt", "a", encoding="utf-8") as f:
            f.write(f"{now} {x}\n")

    def until(few):
        while len(going) > few:
            for p, run in going[:]:
                if run.poll() is not None:
                    going.remove((p, run))
                    if run.returncode == 0:
                        os.replace(f"{OUT}/{p['name']}.part", f"{OUT}/{p['name']}.json")
                    said(f"{p['name']} {'is there' if run.returncode == 0 else 'BROKE, code ' + str(run.returncode)}")
            time.sleep(0.5)

    for p in [p for p in pieces() if not there(p)]:
        alone = "attack" in p
        until(0 if alone else S["side"] - 1)
        with open(f"{OUT}/{p['name']}.part", "w") as out, open(f"{OUT}/{p['name']}.err", "w") as err:
            run = subprocess.Popen(command(p, bots), stdout=out, stderr=err, env=None if alone else {**os.environ, "RAYON_NUM_THREADS": "1"})
        going.append((p, run))
    until(0)
    left = sum(not there(p) for p in pieces())
    said(f"THE END, {left} pieces are missing")
    return int(left > 0)


# --- the reading ------------------------------------------------------------------------------------------

def mean(x: list) -> tuple:
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def pooled(parts: list) -> tuple:
    """Every table counts the same."""
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(e * e for _, e in parts)) / len(parts)


def evenings() -> dict:
    """What each bot won in each evening, bb/100: [kind][test][bot][evening]."""
    if any(not there(p) for p in pieces()):
        raise SystemExit("NOT READ: " + str(sum(not there(p) for p in pieces())) + " pieces are missing")
    got = {}
    for p in pieces():
        if "attack" in p:
            continue
        line = json.load(open(f"{OUT}/{p['name']}.json", encoding="utf-8"))
        assert sum(line["illegal"]) == 0 and line["chairs"] == 2 and line["hands"] == 300 and line["first"] == p["first"], p["name"]
        for bot, kept in zip(arms(p["who"]), line["kept"], strict=True):
            assert len(kept) == p["sessions"], p["name"]
            got.setdefault(p["kind"], {}).setdefault(p["test"], {}).setdefault(bot, []).extend(kept)
    return got


def minus(got: dict, kind: str, test: str, a: str, b: str) -> tuple:
    return mean([x - y for x, y in zip(got[kind][test][a], got[kind][test][b])])               # on the evenings that both have


def attack(p: dict) -> tuple:
    line = json.load(open(f"{OUT}/{p['name']}.json", encoding="utf-8"))
    assert line["hands"] == p["hands"], p["name"]
    return line["bb_per_100"], line["std_err"]


def reading() -> dict:
    got = evenings()
    weak, strong = S["weak"], [k for k in S["tables"] if k not in S["weak"]]
    say = {"forms": {}, "alone": {k: {b: pooled([mean(got[k][t][b]) for t in "12"]) for b in ("today", "whole", "careful")} for k in S["tables"]}}
    clear = lambda x: x[0] > 2.5 * x[1]  # noqa: E731
    hold = lambda x: x[0] - 1.96 * x[1] > -2.0  # noqa: E731
    takes = {(p["attack"], p["test"]): attack(p) for p in pieces() if "attack" in p}
    say["takes"] = {a: pooled([takes[a, t] for t in "12"]) for a in S["attack"]}
    say["attacker"] = (say["takes"]["careful"][0] - say["takes"]["today"][0], math.hypot(say["takes"]["careful"][1], say["takes"]["today"][1]))
    attacked = say["attacker"][0] + 1.96 * say["attacker"][1] <= 0
    for form in ("whole", "careful"):
        by = {k: [minus(got, k, t, form, "today") for t in "12"] for k in S["tables"]}
        groups = {g: [pooled([by[k][t] for k in those]) for t in (0, 1)] for g, those in (("strong", strong), ("weak", weak))}
        kinds = {k: pooled(v) for k, v in by.items()}
        wins = {g: all(clear(x) for x in v) for g, v in groups.items()}
        say["forms"][form] = {"kinds": kinds, "groups": groups, "wins": wins, "behind": [k for k, x in kinds.items() if not hold(x)],
                              "passes": any(wins.values()) and all(hold(x) for x in kinds.values()) and attacked}
    by = {k: [minus(got, k, t, "whole", "careful") for t in "12"] for k in S["tables"]}
    c = {"kinds": {k: pooled(v) for k, v in by.items()}, "weak": [pooled([by[k][t] for k in weak]) for t in (0, 1)], "strong": pooled([pooled(by[k]) for k in strong])}
    c["stays"] = all(clear(x) for x in c["weak"]) and hold(c["strong"])
    say["council"] = c
    f = say["forms"]
    say["form"] = "whole" if f["whole"]["passes"] and (c["stays"] or not f["careful"]["passes"]) else "careful" if f["careful"]["passes"] else None
    return say


def show() -> None:
    r, pm = reading(), lambda x: f"{x[0]:+.2f} ± {x[1]:.2f}"
    n = lambda k: S["tables"][k]  # noqa: E731
    print("| Against | Evenings a test, new; today's | Today's bot wins | The whole new form | The careful one | Whole less today's | Careful less today's | Whole less careful |\n|---|---:|---:|---:|---:|---:|---:|---:|")
    for k in S["tables"]:
        a = r["alone"][k]
        print(f"| {k} | {n(k)['new']}; {n(k)['today']} | {pm(a['today'])} | {pm(a['whole'])} | {pm(a['careful'])} | {pm(r['forms']['whole']['kinds'][k])} | {pm(r['forms']['careful']['kinds'][k])} | {pm(r['council']['kinds'][k])} |")
    for form, f in r["forms"].items():
        for g, tests in f["groups"].items():
            print(f"{form} less today's, {g} ones together: test 1 {pm(tests[0])}, test 2 {pm(tests[1])}: {'a clear win twice' if f['wins'][g] else 'NOT clear twice'}")
        print(f"{form} less today's, strong ones without our own kin (stranger, b0): {pm(pooled([f['kinds'][k] for k in ('stranger', 'b0')]))}")
        print(f"{form}: over 2 behind, with its error: {', '.join(f['behind']) or 'nobody'}")
    print(f"the attacker takes {pm(r['takes']['today'])} from today's bot and {pm(r['takes']['careful'])} from the new ones; difference {pm(r['attacker'])}")
    c = r["council"]
    print(f"the council: weak ones {pm(c['weak'][0])} and {pm(c['weak'][1])}, strong ones {pm(c['strong'])}: {'it stays' if c['stays'] else 'it is silent at two chairs'}")
    print("THE RULE SAYS: " + ({"whole": "PASSED, the whole form", "careful": "PASSED, the careful form", None: "NOT PASSED"}[r["form"]]))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else ""
    if what == "b0":
        b0(json.loads(sys.argv[2]))
    elif what == "play":
        sys.exit(play())
    elif what == "left":
        print(" ".join(p["name"] for p in pieces() if not there(p)) or "nothing is missing")
    elif what == "read":
        show()
    elif what == "names":
        print(json.dumps(names(), indent=1))
    else:
        sys.exit(__doc__)
