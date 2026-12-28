"""Made-up exam results with known answers: a config, and the files the job would have written for
versions with these true gains and errors."""
import copy
import json
import math
import struct

from tools.exam import make_config as MC
from tools.exam import read as R

SESSIONS = {"strong": 15000, "weak": 18000, "turned": 15000, "old": 3000}
SHA = "0" * 64


def config(rows=None, **more):
    """An exam of one version, ``new``, against ``best`` and the fixed file ``rplus``, with two full-size
    strangers and a row for each thing the exam must catch."""
    new = {"agent": "new", "group": "versions", "attack": True, "br6": True, "sessions": dict(SESSIONS)}
    files = {n: {"file": n + ".bps", "bytes": 1, "sha256": SHA, "cards": "k300" if n == "stranger" else "k200",
                 "read": "never-all-in"} for n in ("new", "best", "rplus", "cousin", "stranger")}
    cfg = {
        "format": "exam/1", "name": "made-up", "engine": {}, "python": {}, "trainer": {}, "cargo": {}, "threads": 2, "at_once": 2,
        "cards": {k: {"dir": "/" + k, "files": {}} for k in ("k200", "k300")}, "files": files,
        "trained": {}, "processed": {"likeliest": {"of": "rplus", "how": "purify"}},
        "agents": {**{n: "blueprint:{%s}&map=1" % n for n in (*files, "likeliest")}, "outsider": "outside",
                   "twin": "blueprint:{rplus}&map=1", "thinker": "think:{rplus}&map=1",
                   "big-pot": MC.FAULTY.replace("small", "cousin")},
        "best": "best", "fixed": "rplus", "pool": ["rplus", "cousin", "stranger", "outsider"], "strangers": ["stranger", "outsider"],
        "rows": {"new": new, "likeliest": bad("likeliest", "br6", attack=True, br6=True),
                 "thinker": bad("thinker", "strangers", pool=["rplus", "stranger"], weak=list(R.WEAK), sessions={"strong": 3000, "weak": 3000}),
                 "big-pot": bad("big-pot", "strong", best="cousin", fixed="cousin", pool=["cousin"], sessions={"strong": 400, "weak": 2}),
                 "twin": {"agent": "twin", "same": "rplus", "best": "rplus", "attack": "not asked", "br6": "not asked",
                          "sessions": {"strong": 300, "weak": 300, "turned": 300}}, **(rows or {})},
        "both_seatings": True, "old_tables": True, "b0": {"sessions": 20},
        "attack": {"fcpa6": 1000, "wide-t": 1000}, "br6": {"iterations": 10, "linear": "1,2", "value_hands": 10},
        "known": {"setting": "fcpa6", "agent": "best", "fixed": "rplus", "deals": 10, "seed": 5, "mean": "+1.00", "se": "0.33"},
        "seeds": {"test": [1316621, 1316622], "attack": 1316623}, "faulty": ["big-pot"],
        "outside": {"servers": 2, "threads": 3, "part": 4000},
    }
    cfg.update(more)
    return cfg


def bad(agent, check, **more):
    return {"agent": agent, "bad": check, "best": "rplus", "pool": [], "weak": [], "attack": "not asked",
            "br6": "not asked", "sessions": {"strong": 2, "weak": 2}, **more}


def strategy(text, menu="lean", **game):
    """A strategy file's header with this betting menu, and ``text`` for its body. ``game``: more of its game."""
    head = json.dumps({"game": {"menu": menu, "players": 6, "buckets": [169, len(text), 10, 10], **game}}).encode()
    return b"PSBLUEP\n" + struct.pack("<II", 1, len(head)) + head + text.encode()


def sums(mean, se, n):
    """The sums over n sessions that read as this mean and standard error."""
    return [n * mean, (n - 1) * n * se * se + n * mean * mean]


def kept(levels, se, n):
    """Every arm's sessions one by one, so that any two of them differ by their levels with about this standard error: each arm has a pattern of ups and downs of its
    own around its level, and no two patterns have anything in common."""
    up, out = se * math.sqrt(n / 2), []
    for i, x in enumerate(levels):
        ups = [1 if bin(k & (i + 1)).count("1") % 2 else -1 for k in range(n)]
        out.append([x + up * (u - sum(ups) / n) for u in ups])
    return out


def played(cfg, name, gains, se=0.35, got=None, under=None):
    """The played tables of a version. ``gains``: over today's best, by table (or ``strong``, ``weak``, ``all``);
    a number, or one for each test. ``("fixed", table)`` for the gain over the fixed file, if it isn't the same.
    ``turned``, or ``("turned", table)``: how much less a strong file alone wins from five of it. ``under``: the same for the one that it sits on, if
    it is read through that one."""
    from tools.exam import job as J
    got = {} if got is None else got
    r = R.row_config(cfg, name)

    def of(table, part, test, who, gains=gains):
        own = (("turned", table), (who, part)) if part == "turned" else ((who, table), table, (who, part))
        for key in (*own, part, (who, "all"), "all"):
            if key in gains:
                g = gains[key]
                return g[test - 1] if isinstance(g, (list, tuple)) else g
        return 0.0

    for x in J.plays(cfg):
        if x["group"] != r["group"]:
            continue
        n, names = x["sessions"], x["arms"]
        side = -1 if x["part"] == "turned" else 1       # there the figures are the lone file's
        level = {r["agent"]: 0.0, r["best"]: -side * of(x["table"], x["part"], x["test"], "best"),
                 r["fixed"]: -side * of(x["table"], x["part"], x["test"], "fixed")}
        if under is not None:
            level[r["base"]] = level[r["best"]] + side * of(x["table"], x["part"], x["test"], "best", under)
        got[J.result_name(x)] = {
            "names": names, "sessions": n, "hands": 300, "seed": cfg["seeds"]["test"][x["test"] - 1], "stream": x["stream"], "illegal": [0] * len(names),
            "arms": [sums(level.get(a, 0.0), 0.4, n) for a in names],
            "minus": [{"a": i, "b": k, "sums": sums(level.get(names[i], 0.0) - level.get(names[k], 0.0), se, n)}
                      for i in range(len(names)) for k in range(i + 1, len(names))]}
    return got


def beside_b0(cfg, got, ahead, spread=2.0):
    """``new`` and B0 session by session at the weak tables: ``new`` wins this much more, by kind."""
    from tools.exam import job as J
    for x in J.plays(cfg):
        if x["part"] == "weak" and x["group"] == "versions":
            line, n = got[J.result_name(x)], cfg["b0"]["sessions"]
            line.update(seed=1000 + x["test"], stream=x["stream"], kept=[[5.0 + ahead[x["table"]] + (spread if s % 2 else -spread)
                                                                         for s in range(n)] for _ in line["names"]])
            got[R.b0_name(x["group"], x["test"], x["table"])] = {"seed": 1000 + x["test"], "stream": x["stream"], "hands": 300, "bb": [5.0] * n}
    return got


def attacked(cfg, setting, agent, excess, sd, got, *, looks=5, known=False):
    """The attackers' deals: ``excess`` more from the agent than from its fixed file, with this
    spread from deal to deal. If it is read in two steps, its base gives nothing more than the fixed file, unless that one has its own deals."""
    from tools.exam import job as J
    row = next((r for n in cfg["rows"] if (r := R.row_config(cfg, n))["agent"] == agent), None)
    fixed, base, mine = (row["fixed"], R.attack_steps(cfg, setting, row)["base"], R.deals_of(cfg, setting, row)) if row else ("rplus", None, cfg["attack"][setting])
    for k, ((_, n), (first, m)) in enumerate(list(zip(J.looks(cfg["attack"][setting]), J.looks(mine)))[:looks]):
        got[R.attack_name(setting, fixed, k)] = {"deals": [0.0] * n}
        if base:
            got.setdefault(R.attack_name(setting, base, k), {"deals": [0.0] * n})
        got[R.attack_name(setting, agent, k)] = {"deals": [excess + (sd if (first + i) % 2 else -sd) for i in range(m)]}
    return got


def good_exam(cfg, gains, *, se=0.35, fcpa6=0.0, wide=0.0, br6=0.0, thinker=None, pot=-24.0, twin=None, likeliest=30.3):
    """A sound exam, whole, in which ``new`` has these gains. The bad versions have the audit's figures
    (APPENDIX.md, sections 5 and 6): the thinking step +33 among copies and -6.4 among strangers, the
    big-pot fault -24, only the likeliest move BR6 +254."""
    got = played(cfg, "new", gains, se)
    played(cfg, "thinker", thinker or {"rplus": 33.0, "stranger": -6.4, "weak": 8.6}, 1.0, got)
    played(cfg, "big-pot", {"cousin": pot}, 1.7, got)
    played(cfg, "twin", twin or {}, 0.0, got)
    for agent, f, w in (("new", fcpa6, wide), ("likeliest", likeliest, -11.0)):
        attacked(cfg, "fcpa6", agent, f, 40.0, got)
        attacked(cfg, "wide-t", agent, w, 70.0, got)
    for who, v in (("rplus", 5.0), ("new", 5.0 + br6), ("likeliest", 5.0 + 254.0)):
        got[R.br6_name(who)] = {"value": v, "se": 0.4}
    got["exam-sources.json"] = {"trees": dict.fromkeys(cfg["files"], "lean")}
    known = [0.0, 0.0, 0.0, 1.0, 1.0, 1.0, 1.0, 2.0, 1.0, 3.0]        # +1.00 and its error 0.298
    got[R.attack_name("fcpa6", "best", 0, True)] = {"deals": known}
    got[R.attack_name("fcpa6", "rplus", 0, True)] = {"deals": [0.0] * 10}
    cfg["known"]["se"] = "0.30"
    return got


def verdict(cfg, got, name="new"):
    row = R.reading(cfg, got)["rows"][name]
    return row["verdict"], [c["text"] for c in row["judged"]["conditions"] if c["state"] == "fails"], row


def without(got, *names):
    out = copy.copy(got)
    for n in names:
        del out[n]
    return out
