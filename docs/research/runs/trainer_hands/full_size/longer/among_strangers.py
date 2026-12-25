"""Is the first run's last file better than its second one among strangers? (../LONGER.md, "Before any money"). The exam's own job plays them, cut down to the strangers'
tables: no attackers, no BR6, no weak tables, no verdict. ``config DIR OUT`` writes its config from the first run's results, ``answer DIR`` reads this run's."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))
from tools.exam import job as J  # noqa: E402
from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

SEEDS = (1316609, 1316652, 1316659)     # from the exam's tuning range, never the judging one; the third is the attackers', who don't play
SESSIONS = 60000                        # of 300 hands, a table and test: four times the exam's
BAR = 0.15                              # buy from here on: the four hours then bring about 0.18 (0.13 to 0.29)
NOT_ASKED = "this match only asks who is ahead among strangers"


def config(files: list, sessions: int = SESSIONS) -> dict:
    """``files``: the first run's, in the order they were written. The first, the second and the last sit in the same seat on the same cards, and R4 too."""
    ours = {n: {**{k: x[k] for k in ("file", "bytes", "sha256")}, "cards": "k200", "read": MC.READ} for n, x in zip(("first", "early", "last"), (files[0], files[1], files[-1]))}
    cfg = MC.strong("among-strangers", "The first, second and last file of one training among three strangers.", SEEDS[0], {**MC.STRONG, **ours}, [], [], MC.kept(),
                    best="early", old_tables=False)
    row = {"group": "versions", "attack": NOT_ASKED, "br6": NOT_ASKED, "sessions": {"strong": sessions, "turned": sessions, "weak": 2}}
    cfg.update(fixed="r4", seeds={"test": list(SEEDS[:2]), "attack": SEEDS[2]}, processed={}, faulty=[], rows={n: {"agent": n, **row} for n in ("last", "first")},
               trained={"stranger": cfg["trained"]["stranger"]}, agents={n: a for n, a in cfg["agents"].items() if n in (*MC.STRONG, *ours, "stranger")})
    del cfg["b0"]
    cfg = json.loads(json.dumps(MC.read_by_us(MC.with_strangers(cfg, guest=False))))
    J.check_config(cfg)
    return cfg


def over(cfg: dict, got: dict, name: str, other: str = "best") -> R.Fig:
    """What a file wins more than the second one (``best``) or R4 (``fixed``), bb/100: half of it alone among five of each stranger, less half of what each stranger alone wins from five of it."""
    m = R.measured(cfg, got, name)
    a, b = (R.pooled(m, part, other, (1, 2)) for part in ("strong", "turned"))
    if a is None or b is None:
        raise SystemExit(f"NOT FINISHED: {', '.join(m['missing'])}")
    return R.average([a, R.Fig(-b.mean, b.se)])


def answer(cfg: dict, got: dict) -> str:
    if not (R.known_reading(cfg, got) or {}).get("same"):
        return "THE KNOWN READING ISN'T THE SAME: no answer"
    last, first = (over(cfg, got, n) for n in ("last", "first"))
    said = f"BUY: at least {BAR:+.2f} and two errors" if last.mean >= BAR and last.mean >= 2 * last.se else f"DON'T BUY: under {BAR:+.2f}, or under two errors"
    lines = [f"the last file over the second: {R.show(last)} among strangers. {said}", f"the first file over the second: {R.show(first)}",
             "over R4 among the same strangers: " + ", ".join(f"the {n} {R.show(over(cfg, got, n, 'fixed'))}" for n in ("first", "last"))]
    for n in ("last", "first"):
        m = R.measured(cfg, got, n)
        lines += [f"  {n}, {t}: alone among five {R.show(R.average([m['tables'][t]['tests'][k]['best'] for k in (1, 2)]))}, it alone among five of ours "
                  f"{R.show(R.average([m['turned'][t]['tests'][k]['best'] for k in (1, 2)]))} (less is better)" for t in cfg["pool"]]
    return "\n".join(lines)


def main(argv: list) -> None:
    if argv[0] == "config":
        with open(os.path.join(os.path.expanduser(argv[1]), "s1b-bp2-summary.json"), encoding="utf-8") as f:
            files = json.load(f)["training"]["files"]
        with open(os.path.expanduser(argv[2]), "w", encoding="utf-8") as f:
            json.dump(config(files), f, indent=1)
        print("ready: " + ", ".join(f"{x['iterations'] / 1e6:,.0f}M" for x in (files[0], files[1], files[-1])))
    else:
        folder = os.path.expanduser(argv[1])
        with open(os.path.join(os.path.expanduser(argv[2])), encoding="utf-8") as f:
            print(answer(json.load(f), R.load(folder)))


if __name__ == "__main__":
    main(sys.argv[1:])
