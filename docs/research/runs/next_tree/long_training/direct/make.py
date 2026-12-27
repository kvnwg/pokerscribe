"""Writes steps.json: `five` after 204, 409 and 818 million rounds in the same seat on the same cards, at nine tables of the exam (../DIRECT.md). The commands are those of
../../../trainer_hands/full_size/longer/four_files.py, word for word but for the files, the seed and the sizes. Nothing new runs on the rented machine.

    python3 docs/research/runs/next_tree/long_training/direct/make.py"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUN, RECORD = "one-tree-1", "~/one-tree-1/results/s1b-bp2-summary.json"
FILES = ("five-204", "five-409", "five")        # after 204.25, 408.75 and 817.75 million rounds
SEED = 1316680          # the exam's program takes no seeds but its own. This one was kept for a repeat of big-tree's test, which wasn't needed
STRANGERS = {"small": "stranger", "second": "second", "bot": "b"}
WEAK = ("formula", "amateur", "learned")
SESSIONS = {"strong": 240000, "lone": 240000, "weak": 240000}
AT_ONCE = 5


def tables() -> list:
    """(name, part, table) in the order played; a table's place is its stream."""
    return [(f"{part}-{t}", part, t) for part, ts in (("strong", STRANGERS), ("lone", STRANGERS), ("weak", WEAK)) for t in ts]


def runs() -> list:
    arms = ",".join("{agent:%s}" % f for f in FILES)
    return [{"to": f"{name}.json", "cmd": ["{program:exam}", "play", "--seed", str(SEED), "--stream", str(k), "--table", t if part == "weak" else "%s:{agent:%s}" % (part, STRANGERS[t]), "--arms", arms,
                                           "--first", "0", "--sessions", str(SESSIONS[part]), "--threads", "{threads}"]} for k, (name, part, t) in enumerate(tables())]


def job() -> dict:
    return {"about": "Written by make.py. The direct test: does practice still pay for `five` at full size? (../DIRECT.md; a job of ../../../exam/after/prepare.py)", "start": 17, "an hour": 1.61,
            "files": {**{name: {"run": RUN, "file": f"one-tree-{n}.bps", "cards": "k200", "record": RECORD, "at": k} for k, (name, n) in enumerate((("five-204", 204250000), ("five-409", 408750000)))},
                      "five": {"run": RUN, "file": "one-tree-817750000.bps", "bytes": 10993913278, "sha256": "836d65675576004277efe0c12a0a2ad554f00750efb26f654220a176e46afe7f", "cards": "k200"}},
            "agents": {f: "blueprint:{%s}&map=1" % f for f in FILES},
            "steps": [{"name": "early", "about": "`five` after 204, 409 and 818 million rounds in the same seat on the same cards: three strangers in both seatings, three weak kinds", "on": "yes", "expects": 13, "minutes": 20,
                       "limit": 35, "needs": [*FILES, "stranger", "second", "b"], "build": [["exam", "bin", "exam"]], "at_once": AT_ONCE, "runs": runs()}]}


if __name__ == "__main__":
    with open(os.path.join(HERE, "steps.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(job(), indent=1) + "\n")
