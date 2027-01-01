"""THE COLLECTOR of the next exam's kit (README.md, "The collector"): when every piece of a round is on the branches it joins the rows, lets tools/exam say what is settled, and pushes that and the next round's shares
as one small file. Started by play.sh on every machine, as `kit.py watch 3/17`; the machine that "collector" in the settings names does the work, and the next number that is alive does it if nobody has for a while.

It can't tell anybody a figure: it takes rows in, and what goes out is the words of looks.py, the errors and seconds of sizing.py's look at the noise, and who plays which sessions. Nothing here prints, and a program that
stops for an odd row says which table, not what was in it."""
import os
import shutil
import time

import next_exam_kit as X      # kit.py beside it, which loads this file: older exams have a kit.py too

L, S, K = X.L, X.S, X.K
LATE, EVERY = (float(os.environ.get(k, v)) for k, v in (("LATE", 1200), ("EVERY", 900)))       # seconds that each machine before me has to do the collector's work; between two signs of life


def rank(cfg, lists, i, n, now, began):
    """How many living machines are asked before me: the collector first, then the numbers after it."""
    order = [(cfg["collector"] - 1 + k) % n + 1 for k in range(n)]
    return sum(not X.gone(lists, j, now, began) for j in order[:order.index(i)])


def unsound(cfg, got):
    """What is wrong with the rows, in words: other settings, another engine or another file, or a bot that said something else than it played."""
    heads = [{k: v for k, v in h.items() if k != "files"} for hs, _ in got.values() for h in hs]
    if any(h != heads[0] for h in heads) or heads and heads[0]["settings"] != K.made_by(cfg)["settings"]:
        return "the rows were made with different settings or engines"
    for name, files in K.played_with(got).items():
        if len(files) > 1:
            return f"{name}: two different files have played"
    for name, (_, rows) in got.items():
        if any(a["odd"] for r in rows.values() for a in r["arms"]):
            return f"{name}: a bot said something else about its hand than it played"
    return ""


def joined(cfg, others):
    """The rows of all branches and of this machine, unread: (design tables' sessions as sizing.py wants them, what is wrong)."""
    folder = os.path.join(K.work(), "joined")
    others.rows(folder)
    shutil.rmtree(here := os.path.join(folder, str(others.i)), ignore_errors=True)      # by its number, as the others see it: then a session that was played twice is the same one's for everybody
    shutil.copytree(X.packed(), here, ignore=lambda d, names: [x for x in names if not x.endswith(".tar.xz")])
    try:
        got = X.load(cfg, folder)
    except SystemExit as why:
        return {}, str(why)
    return {t: [[X.figure(cfg, X.parts(cfg)[t], r), r["seconds"], r["hands"]] for r in X.in_a_row(got, t)] for t in cfg["design"]["tables"]}, unsound(cfg, got)


class Short(Exception):
    """Not all rows of the round came: the net, and not the exam. It is tried again."""


def step(cfg, said, rows, **who):
    """The next word after ``said``: first the hours are split anew and nothing else, and only once that is pushed the looks. Gives (the small file, {page: text}, the headline)."""
    if not said["split"] and any(len(rows.get(t, ())) < n for t, n in said["play"].items()):
        raise Short("a row that was pushed didn't come")
    if X.practising():
        design, page, words = X.closing(cfg, X.noise_of(cfg, rows))
        return (X.spoken(cfg, stage=1, round=0, split=None, play={}, ahead={}, over=True, design=design, closed=words, **who), {"closing.md": page + "\n"},
                (f"THE EXAM IS CLOSED, the first counted hand may be played: {words}" if design else f"NOT CLOSED, AND NO COUNTED HAND IS PLAYED: {words}"))
    if not said["split"]:
        new, page = S.noise_look(cfg["design"], rows)
        for k in new["kinds"].values():         # the last digits of a sum depend on the mean: they stay here
            k.update({x: float(f"{k[x]:.6g}") for x in ("noise", "plain", "seconds") if x in k})
        state = L.State(new)
        more = {"round": 0, "split": new, "play": state.to_play(1), "ahead": state.to_play(L.ROUNDS, sure=True), "over": False}
        return X.spoken(cfg, stage=1, **more, **who), {"noise.md": page + "\n"}, "ROUND 1 IS WHOLE. The hours are split anew, and nobody has looked at who is ahead"
    state = L.follow(said["split"], L.Rows({t: [x[0] for x in r] for t, r in rows.items()}), cfg["the owner's yes to looks at limits"])
    if state.round <= said["round"]:
        raise Short("a row that was pushed didn't come")
    over = state.over()
    more = {"round": state.round, "split": said["split"], "play": {} if over else state.to_play(state.round + 1), "ahead": {} if over else state.to_play(L.ROUNDS, sure=True), "over": over}
    words = [f"{q} {state.question(q)}" for q in said["split"]["wins"]] + [f"REFUSED by {', '.join(no)}" if (no := state.refused()) else "no limit refuses"]
    which = f"LOOK {state.round}" if state.round == said["round"] + 1 else f"LOOKS {said['round'] + 1} TO {state.round}"       # one after the other, each by its own rows; more than one where the machines had played so far ahead
    return X.spoken(cfg, stage=said["stage"] + 1, **more, **who), {"words.md": L.words(state, cfg["the owner's yes to looks at limits"]) + "\n"}, f"{which} OF {L.ROUNDS}: " + "; ".join(words) + (". THE LOOKS ARE OVER" if over else "")


def watch(cfg, i, n):
    """Until the exam is over and every row is there: a sign of life now and then, and the collector's work when it is mine."""
    others, began, beat, since = X.Others(cfg, i, os.environ["BRANCHES"].split()), time.time(), 0, None
    while True:
        now, said, mine = time.time(), others.look().newest(n), X.my_list(cfg, i)
        every, first = [mine, *others.lists.values()], rank(cfg, others.lists, i, n, now, began)
        left = [p for p in X.needed(cfg, said) if not X.there(X.union(every), p)]
        if said.get("stopped") or not left and said["over"]:
            if not first and not said.get("stopped"):
                X.push(cfg, i, n, f"{X.title(cfg)} IS OVER" + ("" if X.practising() else ", AND EVERY ROW IS THERE: kit.py last may be read, once"))
            return
        since = None if left else since or now
        # No look before the split is on a branch: a push that is good says so, for what lay here before a stop too.
        if (not left and now - since >= LATE * first or now - beat > EVERY) and X.push(cfg, i, n):
            beat = now
            if not left and now - since >= LATE * first:
                new, pages, headline = word(cfg, said, others, i, n, every, now, began)
                for name, text in {**pages, "state.json": new}.items():
                    X.write(os.path.join(X.packed(), name), text)
                if headline:
                    K.say(headline)
                    since = None if X.push(cfg, i, n, f"{X.title(cfg)}: {headline}") else since
        time.sleep(X.PAUSE)


def word(cfg, said, others, i, n, every, now, began):
    """The rows joined, and what the next step says: the small file, the pages, the headline. Nothing new and no headline if a row didn't come."""
    rows, wrong = joined(cfg, others)
    if wrong:
        return {**said, "stage": said["stage"] + 1, "stopped": wrong}, {}, f"THE COLLECTOR STOPS THE EXAM, {wrong}"
    lists = {**others.lists, i: X.my_list(cfg, i)}
    try:
        return step(cfg, said, rows, n=n, can=lambda j, name: name not in lists.get(j, {"cannot": []})["cannot"], there=X.union(every),
                    alive=[j for j in range(1, n + 1) if j == i or not X.gone(others.lists, j, now, began)])
    except Short as why:
        K.say(f"{why}; once more")
        return said, {}, ""
