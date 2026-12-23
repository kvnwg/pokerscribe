"""Made-up exam results with known answers: a config, and the files the job would have written for
versions with these true gains and errors."""
import copy

from tools.exam import read as R

SESSIONS = {"strong": 15000, "weak": 18000}
SHA = "0" * 64


def config(rows=None, **more):
    """An exam of one version, ``new``, against ``best`` and the fixed file ``rplus``."""
    new = {"agent": "new", "group": "versions", "attack": True, "br6": True, "sessions": dict(SESSIONS)}
    files = {n: {"file": n + ".bps", "bytes": 1, "sha256": SHA, "cards": "k200", "read": "never-all-in"}
             for n in ("new", "best", "rplus", "cousin")}
    cfg = {
        "format": "exam/1", "name": "made-up", "engine": {}, "python": {}, "trainer": {}, "cargo": {}, "threads": 2, "at_once": 2,
        "cards": {"k200": {"dir": "/k200", "files": {}}}, "files": files,
        "trained": {"stranger": {"groups": 10, "cards_seed": 1, "seed": 1, "seconds": 2, "threads": 2, "linear": "1,2",
                                 "read": "never-all-in"}},
        "likeliest": {"likeliest": "rplus"},
        "agents": {**{n: "blueprint:{%s}&map=1" % n for n in (*files, "stranger", "likeliest")},
                   "thinker": "think:{rplus}&map=1"},
        "best": "best", "fixed": "rplus", "pool": ["rplus", "cousin", "stranger"], "strangers": ["stranger"],
        "rows": {"new": new, "likeliest": bad("likeliest", "br6", attack=True, br6=True), **(rows or {})},
        "attack": {"fcpa6": 1000, "wide-t": 1000}, "br6": {"iterations": 10, "linear": "1,2", "value_hands": 10},
        "known": {"setting": "fcpa6", "agent": "best", "fixed": "rplus", "deals": 10, "seed": 5, "mean": "+1.00", "se": "0.33"},
        "seeds": {"test": [1316621, 1316622], "attack": 1316623}, "faulty": [],
    }
    cfg.update(more)
    return cfg


def bad(agent, check, **more):
    return {"agent": agent, "bad": check, "best": "rplus", "pool": [], "weak": [], "attack": "not asked",
            "br6": "not asked", "sessions": {"strong": 2, "weak": 2}, **more}


def sums(mean, se, n):
    """The sums over n sessions that read as this mean and standard error."""
    return [n * mean, (n - 1) * n * se * se + n * mean * mean]


def played(cfg, name, gains, se=0.35, got=None):
    """The played tables of a version. ``gains``: over today's best, by table (or ``strong``, ``weak``, ``all``);
    a number, or one for each test. ``("fixed", table)`` for the gain over the fixed file, if it isn't the same."""
    from tools.exam import job as J
    got = {} if got is None else got
    r = R.row_config(cfg, name)

    def of(table, part, test, who):
        for key in ((who, table), table, (who, part), part, (who, "all"), "all"):
            if key in gains:
                g = gains[key]
                return g[test - 1] if isinstance(g, (list, tuple)) else g
        return 0.0

    for x in J.plays(cfg):
        if x["group"] != r["group"]:
            continue
        n, names = x["sessions"], x["arms"]
        level = {r["agent"]: 0.0, r["best"]: -of(x["table"], x["part"], x["test"], "best"),
                 r["fixed"]: -of(x["table"], x["part"], x["test"], "fixed")}
        got[R.play_name(x["group"], x["test"], x["table"])] = {
            "names": names, "sessions": n, "hands": 300, "illegal": [0] * len(names),
            "arms": [sums(level.get(a, 0.0), 0.4, n) for a in names],
            "minus": [{"a": i, "b": k, "sums": sums(level.get(names[i], 0.0) - level.get(names[k], 0.0), se, n)}
                      for i in range(len(names)) for k in range(i + 1, len(names))]}
    return got


def attacked(cfg, setting, agent, excess, sd, got, *, looks=5, known=False):
    """The attackers' deals: ``excess`` more from the agent than from its fixed file, with this
    spread from deal to deal."""
    from tools.exam import job as J
    fixed = next((R.row_config(cfg, n)["fixed"] for n in cfg["rows"] if R.row_config(cfg, n)["agent"] == agent), "rplus")
    for k, (first, n) in enumerate(J.looks(cfg["attack"][setting])[:looks]):
        got[R.attack_name(setting, fixed, k)] = {"deals": [0.0] * n}
        got[R.attack_name(setting, agent, k)] = {"deals": [excess + (sd if (first + i) % 2 else -sd) for i in range(n)]}
    return got


def good_exam(cfg, gains, *, se=0.35, fcpa6=0.0, wide=0.0, br6=0.0):
    """A sound exam, whole, in which ``new`` has these gains."""
    got = played(cfg, "new", gains, se)
    for agent, f, w in (("new", fcpa6, wide), ("likeliest", 30.3, -11.0)):
        attacked(cfg, "fcpa6", agent, f, 40.0, got)
        attacked(cfg, "wide-t", agent, w, 70.0, got)
    for who, v in (("rplus", 5.0), ("new", 5.0 + br6), ("likeliest", 5.0 + 254.0)):
        got[R.br6_name(who)] = {"value": v, "se": 0.4}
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
