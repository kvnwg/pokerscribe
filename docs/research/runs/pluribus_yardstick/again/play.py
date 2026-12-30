"""Plays rows of table.py: python3 play.py ROW [ROW ...]   (the names in table.py). Standard library only.

    FORKS= the program, OUT= the folder of the rows, T= threads, FOUR=, BIG= the files as FILE?tables=DIR, BOT= the outside bot's name
    PRACTICE=1: a practice seed and other people, COUNT= numbers a row (4), HANDS= hands in each (the row's own)

The rows given play at once (AT_ONCE= at most so many: each holds its files in memory, about 3 GB). The first one goes before the others (nice), so the later ones only take the cores that it leaves: no core waits at a row's end. A table number is one
share: it is played by one core, and what is finished is written down every minute, in a file of its own that is never opened again. The same command goes on after a stop: a number
that is there isn't played again. It never prints who won."""
import glob
import json
import os
import signal
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bots
import table as T

EVERY = 60.0      # seconds between two files of a row


def say(text):
    line = time.strftime("%Y-%m-%dT%H:%M:%SZ ", time.gmtime()) + text
    print(line, flush=True)
    with open(os.path.join(OUT, "steps.txt"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def lines_of(folder, name):
    """Every finished number of a row, by its number."""
    out = {}
    for f in sorted(glob.glob(os.path.join(folder, f"{name}.*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            r = json.loads(line)
            if r["number"] in out:
                sys.exit(f"{name}: number {r['number']} was played twice")
            out[r["number"]] = line
    return out


class Row:
    def __init__(self, name, place):
        x, self.name = T.ROWS[name], name
        first, count, seed, hands = x.get("first", 0), x["count"], x["seed"], x["hands"]
        if PRACTICE:
            first, count = T.PRACTICE_FIRST if "players" in x else 0, int(os.environ.get("COUNT", 4))
            seed, hands = T.PRACTICE + list(T.TWINS).index(name.removesuffix("-files")) % 5, int(os.environ.get("HANDS", hands))
        here = {n: bots.name(n, FILES) for n in {*x["arms"], x["plain"], *(n for n in bots.OF if f"{{{n}}}" in x["table"])}}
        arms = [("free:" if n.startswith("plain-") else "") + here[n] for n in x["arms"]]      # another file plays otherwise before the flop too
        seat = x["table"].replace("{BOT}", os.environ.get("BOT", "")).format(**here)
        self.folder = os.path.join(OUT, "practice" if PRACTICE else "rows")
        os.makedirs(self.folder, exist_ok=True)
        self.count, self.fresh, self.lock, self.last = count, [], threading.Lock(), time.time()
        had = lines_of(self.folder, name)
        self.there = len(had)
        self.over = self.there >= count
        # What played the row: its finished numbers may only go on with the same.
        page, told = os.path.join(self.folder, f"{name}.json"), {"seed": seed, "hands": hands, "table": seat, "arms": arms, "plain": here[x["plain"]], "pairs": T.PAIRS, "whole from": x["whole"]}
        if os.path.exists(page) and json.load(open(page)) != told:
            sys.exit(f"{page}: this row was begun with other bots. Nothing is mixed")
        with open(page + ".part", "w", encoding="utf-8") as f:
            json.dump(told, f, indent=1)
        os.replace(page + ".part", page)
        if self.over:
            return
        done = os.path.join(self.folder, f".{name}.done")
        with open(done, "w", encoding="utf-8") as f:
            f.writelines(json.dumps({"number": n}) + "\n" for n in had)
        cmd = [FORKS, "--plain", here[x["plain"]], "--arms", ",".join(arms), "--table", seat, "--seed", seed, "--hands", hands, "--first", first, "--count", count, "--pairs", T.PAIRS,
               "--whole-from", x["whole"], "--ways", x["ways"], "--threads", THREADS, "--done", done, "--each", "no", *(["--players", x["players"]] if "players" in x else [])]
        self.err = open(os.path.join(self.folder, f".{name}.err"), "w+", encoding="utf-8")
        self.run = subprocess.Popen([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=self.err, text=True, preexec_fn=lambda: os.nice(min(19, 7 * place)))
        self.lane = threading.Thread(target=self.listen, daemon=True)
        self.lane.start()

    def listen(self):
        for line in self.run.stdout:
            if line.endswith("\n"):
                with self.lock:
                    self.fresh.append(line)

    def write(self):
        """What is finished and not yet written, as one more file."""
        with self.lock:
            some, self.fresh, self.last = self.fresh, [], time.time()
        if some:
            at = os.path.join(self.folder, f"{self.name}.{json.loads(some[0])['number']}.jsonl")
            with open(at + ".part", "w", encoding="utf-8") as f:
                f.writelines(some)
            os.replace(at + ".part", at)
            self.there += len(some)


def main(names):
    if wrong := [n for n in names if n not in T.ROWS]:
        sys.exit(f"no row is called {', '.join(wrong)}. There are: {', '.join(T.ROWS)}")
    rows, going, waiting = [], [], list(enumerate(names))

    def begin():
        """The next rows, as many as may play at once."""
        while waiting and len(going) < AT_ONCE:
            i, n = waiting.pop(0)
            rows.append(Row(n, i))
            if not rows[-1].over:
                going.append(rows[-1])
        say(("practice: " if PRACTICE else "") + ", ".join(f"{r.name} {r.there} of {r.count}" for r in rows))

    def stop(*_):
        for r in going:
            r.run.kill()
            r.write()
        say("stopped: " + ", ".join(f"{r.name} {r.there} of {r.count}" for r in rows))
        os._exit(75)

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    begin()
    bad = []
    while going:
        time.sleep(0.5)
        for r in list(going):
            code = r.run.poll()
            if code is None and time.time() - r.last < EVERY:
                continue
            if code is not None:
                r.lane.join()
            r.write()
            if code is not None:
                going.remove(r)
                r.err.seek(0)
                ok = code == 0 and r.there == r.count
                bad += [] if ok else [r.name]
                say(f"{r.name}: {r.there} of {r.count}" + ("" if ok else f" FAILED ({code}): {r.err.read()[-400:]}"))
                if waiting:
                    begin()
    return 1 if bad else 0


if __name__ == "__main__":
    PRACTICE, OUT, FORKS = bool(os.environ.get("PRACTICE")), os.environ["OUT"], os.environ["FORKS"]
    AT_ONCE = int(os.environ.get("AT_ONCE", 99))
    THREADS, FILES = int(os.environ.get("T", 4)), {x: bots.split(os.environ[x]) for x in ("FOUR", "BIG")}
    os.makedirs(OUT, exist_ok=True)
    sys.exit(main(sys.argv[1:]) if sys.argv[1:] else __doc__)
