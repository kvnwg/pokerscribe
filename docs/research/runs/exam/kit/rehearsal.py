"""A REHEARSAL in pretended time: how long N machines need for the exam in settings.json, how much of it they wait, and how often each round is reached. The kit's own program says who plays what (kit.next_piece,
collector.step); only the hands are made up, from the noise and the seconds in the settings. Nothing is played and nothing is read.

    python3 docs/research/runs/exam/kit/rehearsal.py 17 [leads as shares of the expected ones, e.g. 0,0.5,1] [machine that dies:hour, e.g. 4:3]        # SETTINGS=... settings that kit.py ready-to-go has passed"""
import importlib.util
import os
import random
import sys


def program(name, file):
    spec = importlib.util.spec_from_file_location(name, os.path.join(os.path.dirname(os.path.abspath(__file__)), file))
    sys.modules[name] = made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


X, C = program("next_exam_kit", "kit.py"), program("next_exam_collector", "collector.py")

START, BETWEEN, JOIN = 1500, 15, 150      # seconds, estimated: building and checking (20 to 30 minutes on the night before); packing and pushing a piece; joining a round's rows


def truth(cfg, name, share):
    """(what the candidate truly wins more here, the error of one session), made up."""
    p = X.parts(cfg)[name]
    lead = -1.0 if p["kind"] == "attack" else share * (cfg["leads"].get(p["by"]) or 0.0)
    return lead, 100 * cfg["noise"].get(X.P.key_of(cfg, p), 1.0) / p["hands"] ** 0.5


def half(cfg, n, share, seed, now, dies, can, speed):
    """The practice or the exam, from ``now`` on, in seconds since the start line."""
    dice, all_, began = random.Random(seed), X.parts(cfg), now
    said = X.first_said(cfg, n)
    said = X.spoken(cfg, n, can, **{k: said[k] for k in ("stage", "round", "split", "play", "ahead", "over")})
    lists = {j: {"machine": j, "at": now, "playing": None, "died": [], "cannot": [x for x in all_ if not can(j, x)], "done": []} for j in range(1, n + 1) if now < dies.get(j, 9e9)}
    free, busy, waits, rows, core, words = dict.fromkeys(lists, now), dict.fromkeys(lists, 0.0), dict.fromkeys(lists, 0.0), {}, 0.0, []
    ends, due = {}, None         # machine -> (when its piece ends, the piece); when the collector speaks
    while free or ends:
        alive = [j for j in lists if now < dies.get(j, 9e9)]
        for j in alive:
            lists[j]["at"] = now          # the watch's signs of life
        for j in sorted(ends):
            at, piece = ends[j]
            if j not in alive:
                del ends[j]
            elif at <= now:
                lists[j]["done"].append(piece)
                lists[j]["playing"] = None
                (lead, err), p = truth(cfg, piece[0], share), all_[piece[0]]
                for s in range(piece[1], piece[1] + piece[2]):
                    r = random.Random(f"{seed} {X.practising()} {piece[0]} {s}")
                    rows.setdefault(piece[0], {})[s] = [r.gauss(lead, err), p["hands"] * cfg["seconds"][X.P.key_of(cfg, p)], p["hands"]]
                free[j] = now
                del ends[j]
        whole = all(X.there(X.union(lists.values()), p) for p in X.needed(cfg, said))
        if whole and said["over"]:
            break
        if whole and due is None:
            due = now + JOIN + C.LATE * min(C.rank(cfg, lists, i, n, now, began) for i in alive)
        if due is not None and now >= due:
            got = {t: [x[s] for s in range(next(s for s in range(len(x) + 1) if s not in x))] for t, x in rows.items()}
            said, _, headline = C.step(cfg, said, got, n=n, can=can, there=X.union(lists.values()), alive=[j for j in lists if not X.gone(lists, j, now, began)])
            words.append((now / 3600, headline))
            due = None
            continue
        for j in [j for j in alive if free.get(j, 9e9) <= now]:
            others = {k: v for k, v in lists.items() if k != j}
            what = X.next_piece(cfg, said, j, lists[j], others, now, began, lambda name, j=j: can(j, name))
            if what is None or what == "wait":
                free[j] = now + X.PAUSE
                waits[j] += X.PAUSE
                continue
            piece = list(what[0])
            took = X.lasts(cfg, piece) * 60 / speed.get(j, 1.0) * dice.uniform(0.9, 1.1) + BETWEEN
            lists[j]["playing"] = [*piece, now]
            ends[j], busy[j], core = (now + took, piece), busy[j] + took, core + X.lasts(cfg, piece) / 15
            del free[j]
        then = [at for at, _ in ends.values()] + [at for j, at in free.items() if j in alive] + ([due] if due is not None else [])
        now = max(now + 0.01, min(then)) if then else now + X.PAUSE
    return {"now": now, "busy": sum(busy.values()), "waits": sum(waits.values()), "core": core, "said": said, "words": words, "lists": lists}


def exam(cfg, n, share, seed=1, dies=None, can=lambda j, name: True, speed=None):
    """One whole night. ``dies``: {machine: hour}. ``speed``: {machine: how fast, 1 as measured}, else as the settings say. ``can``: who has which part's files."""
    dies, speed = {j: h * 3600 for j, h in (dies or {}).items()}, speed or {j: X.speed(cfg, j) for j in range(1, n + 1)}
    with X.in_the_practice(cfg) as first:
        one = half(first, n, share, seed, float(START), dies, can, speed)
    if not one["said"]["design"]:
        sys.exit(f"NOT CLOSED: {one['said']['closed']}")
    two = half(X.with_closing(cfg, one["said"]), n, share, seed, one["now"] + X.PAUSE, dies, can, speed)
    both = lambda k: one[k] + two[k]
    return {"first hand": one["now"] / 3600, "hours": two["now"] / 3600, "waited": both("waits") / (both("waits") + both("busy")), "core hours": both("core"), "round": two["said"]["round"], "words": both("words"), "lists": two["lists"], "said": two["said"],
            "closed": one["said"]["closed"]}


def main(n="17", shares="0,0.25,0.5,1", dies=""):
    cfg = X.settings()
    X.checked(cfg)
    print(f"{n} machines of 4 cores. Estimated from the noise and the seconds of the settings; nothing was played.\n\n| The candidate truly has | The first counted hand, hours after the start line | The last page | Machines waited | Core hours | Rounds |\n| --- | --- | --- | --- | --- | --- |")
    for share in map(float, shares.split(",")):
        got = [exam(cfg, int(n), share, seed, {int(j): float(h) for j, h in (x.split(":") for x in dies.split())}) for seed in range(1, 6)]
        mean = lambda k: sum(x[k] for x in got) / len(got)
        print(f"| {share:g} of its leads | {mean('first hand'):.1f} | {mean('hours'):.1f} ({min(x['hours'] for x in got):.1f} to {max(x['hours'] for x in got):.1f}) | {100 * mean('waited'):.0f}% | {mean('core hours'):.0f} | {', '.join(str(x['round']) for x in got)} |", flush=True)
    print(f"\nAt the closing of the first: {got[0]['closed']}.")


if __name__ == "__main__":
    main(*sys.argv[1:])
