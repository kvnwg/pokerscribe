"""How far the changed moves and the plain chips are apart, session by session, in the exams of C and D (../../RESULTS_D.md, "Plain chips at `formula`"). Looked at after both
last pages were read; it decides nothing. python3 gap.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "kit"))


def exam(word):
    """The settings and rows of one exam."""
    os.environ.pop("EXAM", None)
    if word == "D":
        os.environ["EXAM"] = "D"
    import kit
    return kit, kit.settings(), kit.load()


def gap(kit, cfg, got, table, one, other):
    """The changed moves less the chips, of ``one`` minus ``other``, over the sessions of both tests."""
    rows = []
    for test in (1, 2):
        part = kit.parts(cfg)[f"{table}-{test}"]
        bots, w = kit.names_of(cfg, part), kit.best_way(cfg, part)
        i, j = bots.index(one), bots.index(other)
        rows += [{"hands": r["hands"], "gap": (r["arms"][i]["ways"][w] - r["arms"][i]["chips"]) - (r["arms"][j]["ways"][w] - r["arms"][j]["chips"])} for r in got[f"{table}-{test}"][1].values()]
    return kit.of_sessions(rows, lambda r: r["gap"])


if __name__ == "__main__":
    d = exam("D")
    for t in d[1]["weak"] + d[1]["strong"]:
        print(f"{t:8} D over C {gap(*d, t, 'both', 'rival')} | D over the council {gap(*d, t, 'both', 'council')} | C over the council, D's rows {gap(*d, t, 'rival', 'council')}")
    c = exam("C")
    for t in c[1]["weak"] + c[1]["strong"]:
        print(f"{t:8} C over the council, its own exam {gap(*c, t, 'both', 'council')}")
