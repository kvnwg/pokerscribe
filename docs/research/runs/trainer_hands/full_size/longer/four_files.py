"""Did the first run's file still get better after its first hour, among strangers and at the weak tables? (../LONGER.md, "Before any money".) Its four files sit in the same
seat on the same cards, by the exam's own program (``exam play``). $0 on any machine that has the files; a step of a rented job otherwise.

    python3 four_files.py play EXAM AGENTS.json OUT [THREADS]      # EXAM: the built program; plays what isn't in OUT yet
    python3 four_files.py commands EXAM AGENTS.json [THREADS]      # only prints the nine commands
    python3 four_files.py answer OUT [OUT2]                        # the figures and the rule's word. OUT2: after a CAN'T TELL, the same tables with SECOND=1

AGENTS.json: {"files": [the four, in the order they were written], "strangers": {"small": ..., "second": ..., "bot": ...}}, each as ``exam play`` takes an agent, for example
"blueprint:/data/hands-file-1.bps?tables=/data/k200&read=never-all-in+near-all-in&map=1" or "plcp:/data/b-small.plcp?tables=/data/buckets-200". Another job calls ``play`` and ``answer``."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))
from tools.exam import read as R  # noqa: E402

SEED = 1316680 if os.environ.get("SECOND") else 1316658     # from the exam's tuning range, never the judging one
STRANGERS, WEAK = ("small", "second", "bot"), ("formula", "amateur", "learned")
SESSIONS = {"strong": 240000, "lone": 240000, "weak": 120000}       # of 300 hands, a table
AT_ONCE = 5                                     # as the exam: what is won is the time each program takes to open its files
FILES = ("first", "second", "third", "last")    # after 409, 818, 1,128 and 1,438 million rounds
BUY, WEAK_BUY = 0.20, 0.5                       # bb/100 that the last file must be ahead of the second


def tables() -> list:
    """(name, part, table) in the order played. A table's place is its stream, so no two share cards."""
    return [(f"{part}-{t}", part, t) for part, ts in (("strong", STRANGERS), ("lone", STRANGERS), ("weak", WEAK)) for t in ts]


def commands(exam: str, agents: dict, threads: int = 0) -> dict:
    if len(agents["files"]) != len(FILES) or set(agents["strangers"]) != set(STRANGERS):
        raise SystemExit(f"four files and the strangers {', '.join(STRANGERS)}")
    return {name: [exam, "play", "--seed", str(SEED), "--stream", str(k), "--table", t if part == "weak" else f"{part}:{agents['strangers'][t]}", "--arms", ",".join(agents["files"]),
                   "--first", "0", "--sessions", str(SESSIONS[part]), "--threads", str(threads)] for k, (name, part, t) in enumerate(tables())}


def path(out: str, name: str) -> str:
    return os.path.join(out, f"four-files-{name}.json")


def play(exam: str, agents: dict, out: str, threads: int = 0) -> None:
    os.makedirs(out, exist_ok=True)
    left = [(n, c) for n, c in commands(exam, agents, threads).items() if not os.path.exists(path(out, n))]
    for some in (left[i:i + AT_ONCE] for i in range(0, len(left), AT_ONCE)):
        running = [(n, subprocess.Popen(c, stdout=subprocess.PIPE, text=True)) for n, c in some]
        said = [(n, p.communicate()[0], p.returncode) for n, p in running]
        for n, text, code in said:
            if code == 0:
                line = {**json.loads(text), "names": list(FILES)}
                with open(path(out, n) + ".part", "w", encoding="utf-8") as f:
                    json.dump(line, f)
                os.replace(path(out, n) + ".part", path(out, n))
        if failed := [n for n, _, code in said if code]:
            raise SystemExit(f"FAILED: {', '.join(failed)}. Run it again: what is done stays")


def load(out: str) -> dict:
    got = {}
    for name, part, _ in tables():
        if not os.path.exists(path(out, name)):
            raise SystemExit(f"NOT FINISHED: {name} is missing")
        with open(path(out, name), encoding="utf-8") as f:
            got[name] = json.load(f)
        if got[name]["sessions"] != SESSIONS[part] or sum(got[name]["illegal"]):
            raise SystemExit(f"{name}: another number of sessions, or an illegal move")
    return got


def ahead(gots: list, a: str, b: str, strangers=STRANGERS) -> R.Fig:
    """File ``a`` over ``b`` among strangers, bb/100: half of it alone among five of each, less half of what each wins alone among five of it."""
    return R.average([x for got in gots for t in strangers for x in (R.minus(got[f"strong-{t}"], a, b), R.minus(got[f"lone-{t}"], b, a))])


def weak(gots: list, a: str, b: str, kinds=WEAK) -> R.Fig:
    return R.average([R.minus(got[f"weak-{t}"], a, b) for got in gots for t in kinds])


def word(strong: R.Fig, late: R.Fig, soft: R.Fig) -> str:
    """The rule in ../LONGER.md. ``strong``, ``soft``: the last file over the second, among strangers and at the weak tables. ``late``: the last over the third."""
    if late.mean < -2 * late.se:
        return "DON'T BUY: the last file is behind the third"
    if strong.mean >= BUY and strong.mean >= 2 * strong.se:
        return "BUY the four hours, with the bigger exam (../LONGER.md): still better among strangers"
    if soft.mean >= WEAK_BUY and soft.mean >= 2 * soft.se and strong.mean > -2 * strong.se:
        return "BUY the four hours: still better at the weak tables"
    return "DON'T BUY: no gain worth the money" if strong.mean + 2 * strong.se < BUY else "CAN'T TELL: don't buy on this. Play the nine tables once more on the second seed, or leave it"


def answer(gots: list) -> str:
    lines = ["| Over the second file (818M rounds), bb/100 | first (409M) | third (1,128M) | last (1,438M) | The last over the third |", "| --- | --- | --- | --- | --- |"]
    pairs = (("first", "second"), ("third", "second"), ("last", "second"), ("last", "third"))
    for what, f, over in (("**The three strangers**", ahead, STRANGERS), *((t, ahead, (t,)) for t in STRANGERS), ("**The three weak kinds**", weak, WEAK), *((f"`{t}`", weak, (t,)) for t in WEAK)):
        lines.append(f"| {what} | " + " | ".join(R.show(f(gots, a, b, over)) for a, b in pairs) + " |")
    return "\n".join(lines) + "\n\n**" + word(ahead(gots, "last", "second"), ahead(gots, "last", "third"), weak(gots, "last", "second")) + "**"


def main(argv: list) -> None:
    if argv[0] == "answer":
        return print(answer([load(x) for x in argv[1:]]))
    with open(argv[2], encoding="utf-8") as f:
        agents = json.load(f)
    if argv[0] == "play":
        return play(argv[1], agents, argv[3], int(argv[4]) if len(argv) > 4 else 0)
    print("\n".join(" ".join(c) for c in commands(argv[1], agents, int(argv[3]) if len(argv) > 3 else 0).values()))


if __name__ == "__main__":
    main(sys.argv[1:])
