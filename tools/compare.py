"""Compare two strategy variants on exactly the same hands (paired simulation).

    python tools/compare.py '{"pot_control": 0.08}' [hands] [--tables mixed,stations,maniacs,fish247]
    python tools/compare.py '{}' 2000 --base '{"texture_sizing": true}'
    python tools/compare.py '{"bully": true}' 1000 --stacks uneven
    python tools/compare.py '{"ev_sizing": true}' 3000 --method classic   # as before 26 Nov 2026
    python tools/compare.py '{"bet_size": 0.5}' 2000 --players 2           # heads-up

Each hand is dealt from a seed, and the bots' choices come from a seed too, so both
variants see the same cards and the same opponents. The seed is made from --seed, the table and
the deal's number, so each table has its own cards and the pooled SE can take the tables as
independent. Until 23 Dec 2026 the table was not in it: every table of a run on one seed played
the same cards. --shared-cards deals them that way, to play a finished run again to the same
numbers; never for a new run. The hand is played with the base
variant; at each of the app's decisions the other variant is asked as well. If they
never disagree the result is the same and the hand counts as a difference of zero; if
they do, the hand is replayed with the other variant from the start. The win-rate
difference and its standard error come from these per-hand differences, which removes
most of the luck of the cards from the comparison.

Two ways to deal (--method):
  duplicate (default)  each deck is played six times with the players rotated one seat
                       each time, so the app and every bot hold each seat's cards from
                       that seat's position once; each bot decision has its own seed, so
                       when the variants part ways the bots still draw the same numbers.
                       Heads-up (--players 2) each deal is played twice with the seats
                       swapped: the app holds the button's cards once and the big blind's
                       once, against the same bot
  classic              one hand per deck and one random stream for the bots (every result
                       in experiments.md before Phase 1 was made this way)
  keyed                one hand per deck, a seed per bot decision (to measure the two parts
                       of duplicate separately)

Each hand where the variants differ is also played five more times from the first decision
where they part (--resample, 6 plays in all by default), with fresh bot random numbers and
board cards, and the bots still in dealt fresh hands they could have held given what they
did before (tools/hidden.live_classes; --no-redeal keeps their cards). The luck of board
cards after which nobody can bet again is taken out (tools/luck.py; --full-luck corrects
every board card after the split). The "replayed 6 times" figure is the estimate to use: in
Phase 1 gate run 4 its standard error was 0.42 of the classic one (geometric mean over 8
comparisons) for 1.17 times the CPU (docs/research/experiments.md). Standard errors count
the six hands of a deck (two heads-up) as one unit. Variants are overrides of
app.poker.advice.TUNING, given as JSON. --jobs 4 splits the hands over four processes with
identical results. --players 2 plays heads-up (tools/simulate.py): the app against one bot
of each table at a time.

A variant can also be a Rust strategy in the app's seat (Phase 8, B8): `blueprint:<file>`
(a strategy file, `?tables=<dir>` as in the arena), Mark 4's six-max searcher on a table
file, `search6:<file>[?options]` (Phase 8b; its leaf tables `<file>.leaf` must be there; the
options as engine/crates/search's `seat6` reads them: `tables=`, `leaf=`, `read=`, `map=`,
`iters=F/T/R`, `work=F/T/R`, `min=`; seconds a decision after the flop in a pot of two), or one
of LBR's chumps (`lbr-call`, ...):

    python tools/compare.py blueprint:six.bps 20000 --tables heldout,regulars,switchers,wildcards --jobs 8

compares B0 (the base, `{}`) with the blueprint in the same seat on the same seeds. At each of
the app's decisions the strategy is asked at the hand replayed in the rules engine
(simulate.engine_state) and its move drawn with keyed randomness, so a replay with it draws
the same up to where the variants part; the variants part where their moves differ. Each
table's line counts the strategy's decisions and those the engine could not replay (the
simulator reopens the betting after an all-in for less than a full raise; the strategy then
checks or folds). Play a blueprint at its own depth and table size (100 big blinds, even
stacks, six-max for Phase 8's). With --jobs the strategy is loaded once, before the workers
start, and shared with them where processes fork (Linux). Mark 4's searcher (`search6:`) and
the table preflop search (`pfsearch:`) are the exceptions: their workers start fresh (spawn)
and load the strategies themselves, since a forked worker would wait forever at its first
search (`_worker_context`); give their files `map=1` so that the workers share their pages.

A long run can be played in shards: `--first-hand H` with N hands plays hands H to H + N - 1
of the seed's run at each table (whole decks: H a multiple of the players), each the hand the
whole run plays there, so the shards' --save files put end to end hold the whole run's hands,
hand for hand. tools/shards.py tables checks that they hold every hand once and prints every
figure from them as the whole run's lines print them (not with --profiles, where a hand
depends on the ones before).

The session mode (--sessions M; L3, docs/research/runs/l3/DESIGN.md, section 9) plays the same
hands reordered: a session is M decks, and stream r plays rotation r of the session's decks in
deck order, the six streams (two heads-up) one after another. Hands are numbered by their
deck's place in the run (the same for its rotations), so the held-out switcher changes style
every 30 hands of a stream as it does in a long session. For L3's X, the opponent-adapting
searcher (`search6:<file>?adapt=on&...`), which must be the base variant here: each stream
starts from an empty book (or the name's book=), X is told each hand's ids (`sim:<bot name>`)
before it, and it learns each hand once, after every play of it (its own, the other variant's
replay and the resample plays), from its own first play, seeing only its own cards and those
shown at a showdown. The hands must be whole sessions, --jobs splits by session, and each
table's line adds the session reading, base - other (X - S): its SE takes the session as the
unit (learning ties a stream's hands together), the deck-unit SE beside it, and below 30
sessions x/SE also as the z with the same tail probability under t with (sessions - 1)
degrees of freedom. --save-books DIR keeps each stream's end book (never in the repository).
With two variants that don't learn, the session mode gives the duplicate method's hands, hand
for hand (app/tests/test_l3.py).

    python tools/compare.py search6:lab_n.bps 3600 --base 'search6:lab_n.bps?adapt=on&env=simulator' \
        --sessions 300 --tables stations --jobs 6
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
import random
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import hidden  # noqa: E402
import luck  # noqa: E402
import simulate as sim  # noqa: E402

METHODS = ("duplicate", "classic", "keyed")


def new_stats(variant=None, shadow=None) -> dict:
    return {"hands": [], "by_pos": defaultdict(list), "by_street": defaultdict(list), "all_in": [],
            "preflop_first": defaultdict(int), "advice": defaultdict(int), "problems": defaultdict(int),
            "examples": [], "variant": variant, "shadow": shadow, "agent": defaultdict(int), "agent_examples": []}


def deal(k: int, method: str, players: int = 6) -> tuple:
    """Hand k's deck number and rotation (duplicate: one hand per seat of each deck)."""
    return divmod(k, players) if method == "duplicate" else (k, 0)


def table_seed(seed: int, table: str, shared_cards: bool = False) -> int:
    """The seed of a table's hands (their cards, seats and bots) in a run on `seed`: its own for
    each table. shared_cards: the run's seed itself, the same for every table, as every run before
    23 Dec 2026 was dealt."""
    if shared_cards:
        return seed
    return int.from_bytes(hashlib.sha256(f"{seed}/{table}".encode()).digest()[:8], "big")


def paired(base: dict, other: dict, n: int, table: str, seed: int, depth_bb: float = 100.0, stacks: str = "even",
           profiles: bool = False, method: str = "classic", adjust: bool = True, adjust_all: bool = False,
           start: int = 0, resample: int = 1, use_hidden: bool = False, lean: bool = False,
           redeal: bool = False, exact_luck: bool = False, players: int = 6, sessions: int = 0,
           numbers: str = "hand", save_books: str | None = None, shared_cards: bool = False):
    """With profiles, the app learns the bots' styles from the hands as in watch mode. They are
    learned from the base variant's hands; a replayed hand starts from the same profiles.
    players: 6 (six-max) or 2 (heads-up, tools/simulate.py); with duplicate, each deck is
    played once per seat.

    Returns (base stats, other stats, per-hand differences, hands replayed, extra). extra has
    "decks" (each hand's deck, the unit for standard errors), and if adjust "adjusted" (the
    luck-adjusted differences, tools/luck.py), "checked_down" (the same with the checked-down
    value only), "x" (each hand's all-in features, other minus base) and "weights"
    (luck.WEIGHTS, fixed). With adjust_all, "base_adjusted" and "other_adjusted": each hand's
    luck-adjusted result for each variant. start: play hands start .. start + n - 1 (a shard
    of a longer run; see run_paired).

    resample K > 1 (duplicate or keyed, no profiles): each hand where the variants part ways
    is also played K - 1 more times from the first decision where they differ, with fresh
    bot random numbers and fresh board cards still to come (the same for both variants in
    each replay), and extra["resampled"] is the average luck-adjusted difference over the K
    plays (extra["resampled_raw"] the same without the luck adjustment). Which hands get
    replayed depends only on what happened before they part, so the average has the same
    expected value as one play.

    use_hidden (keyed or duplicate, no profiles): for hands where the variants part heads-up
    after the flop, extra["hidden"] also takes the opponent's hidden cards and random choices
    out (tools/hidden.py), averaged over the same plays; other hands that differ use the
    resampled luck-adjusted difference. extra["eligible"] marks the hands that used it.

    lean (with use_hidden): compute only what extra["hidden"] needs, so its time can be
    measured; the luck-adjusted columns are then NaN for the hands that use hidden cards.

    redeal (with resample): each replay also deals the bots still in at the split a fresh draw
    from the hands they could hold given what they did before it (tools/hidden.live_classes),
    so the replays average over the opponents' cards too. Given the split each replay is a
    fresh draw of the rest of the hand, so the average keeps the expected value.

    exact_luck: the luck adjustment only corrects board cards after which nobody can bet
    again, where the checked-down value is exact (tools/luck.no_more_betting).

    extra["hand_over"]: every play (the first ones, and the replays from the split) in which a
    Rust strategy in the app's seat, or as the base's shadow, met a hand already over in the
    engine by rounding (simulate.HandOver), as {"deck", "rotation", "replay" (0 for the first
    play), "played" (the variant that played the hand)}. Counted only: no hand changes.

    sessions M > 0 (duplicate, no profiles; L3, docs/research/runs/l3/DESIGN.md section 9):
    the session mode. The same hands, reordered: a session is M decks; stream r plays
    rotation r of the session's decks in order, and the six streams (two heads-up) follow one
    another. A hand's number is its deck's place in the run, d + 1 (the same for its
    rotations), so a bot that reads the number (the switcher) changes style every 30 hands of
    a stream. With L3's X as the base (simulate.is_x) each stream starts with new_stream (an
    empty book, or the name's book=), X is told the hand's ids before it (simulate.sim_ids),
    and learns the hand once, after all its plays (the first play, the other variant's replay
    and the resample plays), from the first play's finished hand. start and n are whole
    sessions. extra["hand_index"] gives each hand's k (its place in the duplicate order),
    extra["sessions"] its session, extra["x_streams"] X's report at the end of each stream
    ({"session", "rotation", "report", "unobserved"}: hands the engine couldn't follow,
    learned nothing from; "m1": FC-M's M1-6 scores, each opponent id's minus log-likelihood
    of its decisions in the stream's last M1_SCORED hands under the model, σ* and the B0-like
    counts, each taken before the hand was learned, see m1_summary; "commits": each measured
    commit of X's rounds as [street, D, p_size], what tools/l3_kappa.py calibrates κ on), and
    save_books a folder for each stream's end book.
    numbers "deck" (a test hook): the duplicate order with the session mode's numbers.

    shared_cards: deal every table the same cards, to play a finished run again (table_seed)."""
    assert method in METHODS, method
    assert players in sim.PLAYERS, players
    assert resample <= 1 or (method != "classic" and not profiles), "resample needs keyed bots and no profiles"
    assert not use_hidden or (method != "classic" and not profiles), "hidden needs keyed bots and no profiles"
    sa, sb = new_stats(base, other), new_stats(other)
    diffs, replayed = [], 0
    zero = [0.0] * (1 + luck.N_FEATURES)
    extra = {"decks": [], "adjusted": [], "checked_down": [], "x": [], "weights": [],
             "base_adjusted": [], "other_adjusted": [], "resampled": [], "resampled_raw": [], "hidden": [],
             "eligible": [], "hidden_seconds": 0.0, "hand_over": []}
    base_y, base_x = [], []
    prof = sim.new_profiles() if profiles else None
    sa["profiles"] = prof
    x_name = sim.agent_name(base)
    x = sim.strategy(x_name) if sim.is_x(x_name) else None
    if x is not None:
        x.set_scoring(True)
    assert x is None or sessions, "L3's X plays in the session mode (sessions > 0)"
    assert not sim.is_x(sim.agent_name(other)), "L3's X is the base variant"
    assert numbers in ("hand", "deck"), numbers
    extra.update({"hand_index": [], "sessions": [], "x_streams": []})
    if sessions:
        assert method == "duplicate" and not profiles, "the session mode is duplicate play without profiles"
        per = players * sessions
        assert start % per == 0 and n % per == 0, "the session mode plays whole sessions"
        order = [players * (q * sessions + dd) + r for q in range(start // per, (start + n) // per)
                 for r in range(players) for dd in range(sessions)]
    else:
        order = range(start, start + n)
    unobserved, m1, commits = 0, {}, []
    seed = table_seed(seed, table, shared_cards)
    for k in order:
        sim.clear_advice_cache()
        d, r = deal(k, method, players)
        number = d + 1 if (sessions or numbers == "deck") else k + 1
        styles, names = sim.seating(table, seed, d, players)
        hand_seed = seed * 100003 + d
        keyed = method in ("duplicate", "keyed")
        before = copy.deepcopy(prof) if prof is not None else None
        over = {"base": sa["agent"].get("hand_over", 0), "other": sb["agent"].get("hand_over", 0)}
        if x is not None:
            if d % sessions == 0:
                x.new_stream()
                unobserved, m1, commits = 0, {}, []
            ids = sim.sim_ids(names, styles.index("app"))
            x.set_ids(ids)
        net_a = sim.play_hand(styles, d % players, hand_seed, 0, depth_bb, sa, stacks, names, prof, number,
                              rotate=r, keyed=keyed, final_state=x is not None)[0] / sim.BB
        rec_a = sa["last"]
        final = rec_a.pop("final_state", None)
        fa = luck.features(rec_a) if adjust_all else None
        fd = zero
        # board cards dealt before the split are the same for both variants: their luck
        # cancels in the difference, so only the later ones are worked out
        after = rec_a["spots"][rec_a["diverge_at"]]["board_len"] if sa["diverged"] else -1
        b_seat = hidden.opponent(rec_a, rec_a["diverge_at"]) if (use_hidden and sa["diverged"]) else None
        need_luck = adjust and not (lean and b_seat is not None)
        if sa["diverged"]:
            replayed += 1
            net_b = sim.play_hand(styles, d % players, hand_seed, 0, depth_bb, sb, stacks, names, before, number,
                                  rotate=r, keyed=keyed)[0] / sim.BB
            if need_luck:
                fd = [b - a for a, b in zip(luck.features(rec_a, after=after, exact_only=exact_luck),
                                            luck.features(sb["last"], after=after, exact_only=exact_luck))]
        else:
            net_b = net_a
            sb["hands"].append(net_b)
        for played, st in (("base", sa), ("other", sb)):
            if st["agent"].get("hand_over", 0) > over[played]:
                extra["hand_over"].append({"deck": d, "rotation": r, "replay": 0, "played": played})
        if resample > 1 or use_hidden:
            raw_s, adj_s = [net_b - net_a], [luck.adjust(net_b - net_a, fd)] if need_luck else None
            hid_s, eligible = None, False
            if sa["diverged"]:
                j = rec_a["diverge_at"]
                pairs = [(rec_a, sb["last"])]
                classes = hidden.live_classes(rec_a, j) if (redeal and resample > 1) else None
                draws = hidden.redeal(classes, resample - 1, (hand_seed, r, "redeal")) if classes else None
                for salt in range(1, resample):
                    recs = []
                    for v in (base, other):
                        st = new_stats(v)
                        sim.play_hand(styles, d % players, hand_seed, 0, depth_bb, st, stacks, names, None, number,
                                      rotate=r, keyed=keyed, split_at=j, resample=salt,
                                      hole_override=draws[salt - 1] if draws else None)
                        recs.append(st["last"])
                        if st["agent"].get("hand_over", 0):
                            extra["hand_over"].append({"deck": d, "rotation": r, "replay": salt,
                                                       "played": "base" if v is base else "other"})
                    pairs.append(tuple(recs))
                    raw_s.append(recs[1]["net"] - recs[0]["net"])
                    if need_luck:
                        f0 = luck.features(recs[0], after=after, exact_only=exact_luck)
                        f1 = luck.features(recs[1], after=after, exact_only=exact_luck)
                        adj_s.append(luck.adjust(raw_s[-1], [b - a for a, b in zip(f0, f1)]))
                if b_seat is not None:
                    t_h = time.process_time()
                    sp = hidden.Split(rec_a, j, b_seat, cls=classes[b_seat] if classes else None)
                    hid_s = [hidden.estimate(pb, sp) - hidden.estimate(pa, sp) for pa, pb in pairs]
                    eligible = True
                    extra["hidden_seconds"] += time.process_time() - t_h
            extra["resampled_raw"].append(sum(raw_s) / len(raw_s))
            extra["resampled"].append(sum(adj_s) / len(adj_s) if adj_s else float("nan"))
            if use_hidden:
                extra["hidden"].append(sum(hid_s) / len(hid_s) if hid_s else extra["resampled"][-1])
                extra["eligible"].append(eligible)
        diffs.append(net_b - net_a)
        extra["decks"].append(d)
        extra["hand_index"].append(k)
        extra["sessions"].append(d // sessions if sessions else None)
        if x is not None:
            # once a hand, after every play of it (DESIGN 9): the resample plays above dealt
            # fresh cards from the split and never met a book that had seen this showdown
            if final is None:
                unobserved += 1
            else:
                rep = x.observe_hand(final, ids)
                for rd in rep["rounds"]:
                    for d_bb, p_size, measured in zip(rd["d_bb"], rd["p_size"], rd["measured"]):
                        if measured:
                            commits.append([rd["street"], d_bb, p_size])
                scores = x.take_scores()  # this hand's, taken before it was learned
                if d % sessions >= sessions - M1_SCORED:
                    for sc in scores:
                        acc = m1.setdefault(sc["id"], dict.fromkeys(M1_FIELDS, 0.0))
                        for f in M1_FIELDS:
                            acc[f] += sc[f]
            if d % sessions == sessions - 1:
                q = d // sessions
                extra["x_streams"].append({"session": q, "rotation": r, "report": x.report(),
                                           "unobserved": unobserved, "m1": m1, "commits": commits})
                if save_books:
                    os.makedirs(save_books, exist_ok=True)
                    x.save_book(os.path.join(save_books, f"{table}-s{q}-r{r}.psbook"))
        if adjust:
            nan = not need_luck
            extra["checked_down"].append(float("nan") if nan else net_b - net_a - fd[0])
            extra["x"].append(fd[1:])
        if adjust_all:
            base_y.append(net_a - fa[0])
            base_x.append(fa[1:])
    if adjust:
        extra["weights"] = list(luck.WEIGHTS)
        extra["adjusted"] = [luck.adjust(y, [0.0] + x) for y, x in zip(extra["checked_down"], extra["x"])]
    if adjust_all:
        extra["base_adjusted"] = [luck.adjust(y, [0.0] + x) for y, x in zip(base_y, base_x)]
        extra["other_adjusted"] = [a + (dd if adjust else raw) for a, dd, raw in
                                   zip(extra["base_adjusted"], extra["adjusted"] or diffs, diffs)]
    return sa, sb, diffs, replayed, extra


def _init_worker(short_raise: bool) -> None:
    """Module switches set from the command line, for worker processes that start fresh
    (spawned, as on macOS) rather than as a copy of this one."""
    sim.SHORT_RAISE = short_raise


# The Rust strategies that search with a thread pool of their own (`_worker_context`).
SEARCHERS = ("search6:", "pfsearch:")


def _worker_context(agents):
    """How run_paired's workers start, and whether the strategies are loaded here first: the
    start method's context (None for the default) and True to load them.

    A strategy file is big, so it is loaded here, once, and where processes fork (Linux) the
    workers share it. Mark 4's searcher (`search6:`) and the table preflop search
    (`pfsearch:`) can't be shared so: their solves run on a Rust thread pool, which a fork
    doesn't copy, and a forked worker waits forever at its first search. Their workers start
    fresh (spawn, as on macOS) and load the strategies themselves; with `map=1` the files are
    mapped and the workers share their pages."""
    import multiprocessing

    if any(a.startswith(SEARCHERS) for a in agents):
        return multiprocessing.get_context("spawn"), False
    if agents and "fork" in multiprocessing.get_all_start_methods():
        return multiprocessing.get_context("fork"), True
    return None, bool(agents)


def _paired_star(args):
    *rest, start, resample, use_hidden, lean, redeal, exact_luck, players, sessions, save_books, shared_cards = args
    return paired(*rest, start=start, resample=resample, use_hidden=use_hidden, lean=lean, redeal=redeal,
                  exact_luck=exact_luck, players=players, sessions=sessions, save_books=save_books,
                  shared_cards=shared_cards)


def run_paired(base: dict, other: dict, n: int, table: str, seed: int, depth_bb: float = 100.0,
               stacks: str = "even", profiles: bool = False, method: str = "classic", adjust: bool = True,
               adjust_all: bool = False, jobs: int = 1, resample: int = 1, use_hidden: bool = False,
               lean: bool = False, redeal: bool = False, exact_luck: bool = False, players: int = 6,
               first: int = 0, sessions: int = 0, save_books: str | None = None, shared_cards: bool = False):
    """paired() split over `jobs` processes by whole decks and merged; the result is the same
    hand for hand. With profiles the hands depend on the ones before, so it runs in one.
    first: play hands first .. first + n - 1 of the seed's run (a shard, --first-hand; whole
    decks), each the hand the whole run plays. sessions (paired's session mode): split by
    whole sessions, each worker's in order. shared_cards: only to play a finished run again
    (table_seed)."""
    assert not (profiles and first), "with profiles the hands depend on the ones before: no shards"
    unit = players * sessions if sessions else players
    if jobs <= 1 or profiles or n < 2 * unit:
        return paired(base, other, n, table, seed, depth_bb, stacks, profiles, method, adjust, adjust_all,
                      start=first, resample=resample, use_hidden=use_hidden, lean=lean, redeal=redeal,
                      exact_luck=exact_luck, players=players, sessions=sessions, save_books=save_books,
                      shared_cards=shared_cards)
    from concurrent.futures import ProcessPoolExecutor

    chunk = -(-n // jobs)
    chunk += (-chunk) % unit  # whole decks (whole sessions in the session mode)
    starts = list(range(first, first + n, chunk))
    args = [(base, other, min(chunk, first + n - st), table, seed, depth_bb, stacks, profiles, method, adjust,
             adjust_all, st, resample, use_hidden, lean, redeal, exact_luck, players, sessions, save_books,
             shared_cards)
            for st in starts]
    agents = [sim.agent_name(v) for v in (base, other) if sim.agent_name(v) is not None]
    context, preload = _worker_context(agents)
    if preload:
        for name in agents:  # a strategy file is big: load it here, once, for the workers to share
            sim.strategy(name)
    with ProcessPoolExecutor(max_workers=jobs, initializer=_init_worker, initargs=(sim.SHORT_RAISE,),
                             mp_context=context) as ex:
        parts = list(ex.map(_paired_star, args))
    sa, sb, diffs, replayed, extra = parts[0]
    for pa, pb, d, rep_, ex_ in parts[1:]:
        for mine, theirs in ((sa, pa), (sb, pb)):
            for key, val in theirs.items():
                if key == "off_tree":   # {name: {street: [decisions, off]}}: added cell by cell
                    mine[key] = merge_off_tree(mine.get(key), val)
                elif key == "agent_by_name":   # {name: {count: n}}: added count by count
                    mine[key] = merge_agent_counts(mine.get(key), val)
                elif isinstance(val, list) and isinstance(mine.get(key), list):
                    mine[key] += val
                elif isinstance(val, dict) and isinstance(mine.get(key), dict) and key not in ("variant", "shadow",
                                                                                               "last"):
                    for kk, vv in val.items():
                        mine[key][kk] = mine[key][kk] + vv if kk in mine[key] else vv
        diffs += d
        replayed += rep_
        for key, val in ex_.items():
            if key == "weights":
                continue
            extra[key] += val  # lists are joined, seconds added
    sa["examples"] = sa["examples"][:25]
    for st in (sa, sb):
        st["agent_examples"] = st["agent_examples"][:10]
    return sa, sb, diffs, replayed, extra


def merge_agent_counts(*parts):
    """{name: {"decisions", "unreplayable", "hand_over"}} of several plays added up
    (simulate.count_agent)."""
    out = {}
    for part in parts:
        for name, counts in (part or {}).items():
            cell = out.setdefault(name, {"decisions": 0, "unreplayable": 0, "hand_over": 0})
            for k, v in counts.items():
                cell[k] = cell.get(k, 0) + v
    return out


def merge_off_tree(*parts):
    """{name: {street: [decisions, off tree]}} of several plays added up (simulate.count_agent)."""
    out = {}
    for part in parts:
        for name, streets in (part or {}).items():
            for street, (n, off) in streets.items():
                cell = out.setdefault(name, {}).setdefault(street, [0, 0])
                cell[0] += n
                cell[1] += off
    return out


def summary(values, units=None):
    """Mean and standard error in bb/100. With units (one label per value, e.g. the deck),
    values that share a unit count as one draw (a cluster-robust standard error)."""
    n = len(values)
    mean = sum(values) / n
    if units is None:
        sd = math.sqrt(sum((x - mean) ** 2 for x in values) / max(1, n - 1))
        return 100 * mean, 100 * sd / math.sqrt(n)
    sums, sizes = defaultdict(float), defaultdict(int)
    for x, u in zip(values, units):
        sums[u] += x
        sizes[u] += 1
    g = len(sums)
    ss = sum((sums[u] - sizes[u] * mean) ** 2 for u in sums)
    return 100 * mean, 100 * math.sqrt(ss * g / max(1, g - 1)) / n


def _betacf(a: float, b: float, x: float) -> float:
    """The continued fraction of the regularized incomplete beta function (modified Lentz)."""
    tiny, qab, qap, qam = 1e-300, a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 1000):
        m2 = 2 * m
        for aa in (m * (b - m) * x / ((qam + m2) * (a + m2)), -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))):
            d = 1.0 + aa * d
            d = 1.0 / (d if abs(d) > tiny else tiny)
            c = 1.0 + aa / c
            c = c if abs(c) > tiny else tiny
            h *= d * c
        if abs(d * c - 1.0) < 1e-15:
            break
    return h


def incomplete_beta(a: float, b: float, x: float) -> float:
    """I_x(a, b), the regularized incomplete beta function."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_two_sided(t: float, df: int) -> float:
    """P(|T| >= |t|) for Student's t with df degrees of freedom."""
    return incomplete_beta(df / 2.0, 0.5, df / (df + t * t))


def t_as_z(t: float, df: int) -> float:
    """The normal z with the same two-sided tail probability as t at df degrees of freedom,
    signed as t: a reading on fewer than 30 sessions compares it with the written z
    (docs/research/runs/l3/DESIGN.md, section 9, "Standard errors")."""
    from statistics import NormalDist

    p = t_two_sided(t, df)
    if p <= 0.0:
        return math.copysign(math.inf, t)
    return math.copysign(-NormalDist().inv_cdf(p / 2.0), t)


# FC-M's M1-6 (docs/research/runs/l3/DESIGN.md, 11; PREREG_FC.md): the last M1_SCORED hands of
# each stream are scored, as M1 scored the last 100 of each session.
M1_SCORED = 100
M1_FIELDS = ("model", "sigma", "count", "count_sizes", "decisions")
M1_BASELINES = (("sigma", "σ*"), ("count", "the B0-like counts"), ("count_sizes", "the counts with sizes"))


def m1_summary(streams) -> dict:
    """M1-6 from the streams' "m1" scores (minus log-likelihoods in nats), by opponent id and
    pooled: each sum, the gain 1 - model / baseline against σ*, the B0-like counts and the counts
    with sizes, and the z of the paired per-stream differences 0.95 baseline - model (the 5%
    margin in, as F2's M1), streams as the unit. Reported in the free check, never judged
    there."""
    groups: dict = defaultdict(list)
    for st in streams:
        pooled = dict.fromkeys(M1_FIELDS, 0.0)
        for pid, acc in st.get("m1", {}).items():
            groups[pid].append(acc)
            for f in M1_FIELDS:
                pooled[f] += acc[f]
        if pooled["decisions"]:
            groups["pooled"].append(pooled)
    out = {}
    for pid, rows in groups.items():
        tot = {f: sum(r[f] for r in rows) for f in M1_FIELDS}
        row = {"streams": len(rows), **tot}
        for key, _ in M1_BASELINES:
            row[f"gain_vs_{key}"] = 1.0 - tot["model"] / tot[key] if tot[key] > 0 else float("nan")
            d = [0.95 * r[key] - r["model"] for r in rows]
            m, se = summary(d) if len(d) > 1 else (0.0, 0.0)
            row[f"z_vs_{key}"] = m / se if se > 0 else float("nan")
        out[pid] = row
    return out


def session_line(values, sessions, decks) -> str:
    """The session mode's reading of other - base per-hand values as base - other (X - S with
    X the base): the session-unit SE (the judged one), the deck-unit SE beside it and their
    ratio, x/SE, and below 30 sessions that ratio as the z with the same tail probability
    under t with (sessions - 1) degrees of freedom."""
    flipped = [-v for v in values]
    m, se = summary(flipped, sessions)
    _, se_deck = summary(flipped, decks)
    g = len(set(sessions))
    line = (f"{m:+6.1f} ± {se:4.1f} (session unit, {g} sessions; deck unit ± {se_deck:4.1f}, "
            f"ratio {se / se_deck if se_deck else float('nan'):.2f})")
    if se > 0:
        t = m / se
        line += f"  x/SE {t:+.2f}"
        if g < 30:
            line += f", as z under t({g - 1}) {t_as_z(t, g - 1):+.2f}"
    return line


def adjust_ok(a) -> bool:
    return not a.no_luck


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("other", help="JSON overrides of advice.TUNING to compare against the base, or a Rust "
                                  "strategy in the app's seat (blueprint:<file>, search6:<file>, lbr-call, ...)")
    ap.add_argument("hands", nargs="?", type=int, default=1000)
    ap.add_argument("--base", default="{}", help="JSON overrides for the base variant (or a Rust strategy)")
    ap.add_argument("--tables", default="mixed,stations,maniacs,fish247")
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--stacks", default="even", choices=["even"] + sorted(sim.STACKS))
    ap.add_argument("--profiles", action="store_true", help="the app learns the bots' styles as it plays")
    ap.add_argument("--method", default="duplicate", choices=METHODS,
                    help="duplicate: a seat rotation per player for each deck, a seed per bot decision; classic: "
                         "as before Phase 1")
    ap.add_argument("--no-luck", action="store_true", help="skip the luck-adjusted difference")
    ap.add_argument("--adjust-all", action="store_true",
                    help="also luck-adjust every hand, for luck-adjusted win rates of each variant")
    ap.add_argument("--save", help="write every hand's differences to this JSON file (for later analysis)")
    ap.add_argument("--resample", type=int, default=None,
                    help="play each hand where the variants differ this many times from where they part "
                         "(default 6; 1 with --method classic or --profiles)")
    ap.add_argument("--first-hand", type=int, default=0,
                    help="play hands H .. H + hands - 1 of the seed's run at each table (a shard of a longer run, "
                         "whole decks: a multiple of the players with duplicate); --save keeps the decks' numbers")
    ap.add_argument("--jobs", type=int, default=1,
                    help="processes to split the hands over (same results; not with --profiles)")
    ap.add_argument("--redeal", action="store_true", help=argparse.SUPPRESS)  # the default now
    ap.add_argument("--exact-luck", action="store_true", help=argparse.SUPPRESS)  # the default now
    ap.add_argument("--lean", action="store_true",
                    help="compute only the headline estimate (raw and hidden cards), to time it")
    ap.add_argument("--hidden", action="store_true",
                    help="also report the hidden-cards estimate (tools/hidden.py; keyed methods without profiles)")
    ap.add_argument("--no-hidden", action="store_true", help=argparse.SUPPRESS)  # the default now
    ap.add_argument("--no-redeal", action="store_true",
                    help="replays keep the opponents' cards (run 3); by default they deal them fresh hands")
    ap.add_argument("--full-luck", action="store_true",
                    help="luck-adjust every board card after the split; by default only those after which nobody "
                         "can bet again")
    ap.add_argument("--short-raise", action="store_true", help="short bots raise small instead of moving all in")
    ap.add_argument("--players", type=int, default=6, choices=sim.PLAYERS,
                    help="6: six-max; 2: heads-up against one of the table's bots at a time (each deal played twice "
                         "with the seats swapped)")
    ap.add_argument("--sessions", type=int, default=0, metavar="M",
                    help="the session mode (L3): sessions of M decks, each rotation of a session's decks one stream in "
                         "deck order; L3's X (a search6: name with adapt=on) must be the base and learns within each "
                         "stream; hands are whole sessions; standard errors by session")
    ap.add_argument("--save-books", metavar="DIR",
                    help="with --sessions and L3's X: save each stream's end book in DIR (never in the repository)")
    ap.add_argument("--shared-cards", action="store_true",
                    help="deal every table the same cards, as before 23 Dec 2026: only to play a finished run again "
                         "to the same numbers (the pooled SE is then too small; the deck-unit one is printed below it)")
    a = ap.parse_args()
    sim.SHORT_RAISE = a.short_raise
    if a.resample is None:
        a.resample = 1 if (a.method == "classic" or a.profiles) else 6
    keyed = a.method != "classic" and not a.profiles
    use_hidden = a.hidden and keyed and adjust_ok(a)
    a.redeal = keyed and a.resample > 1 and not a.no_redeal
    a.exact_luck = not a.full_luck
    if a.method == "duplicate" and a.hands % a.players:
        a.hands += a.players - a.hands % a.players  # whole decks
        print(f"(rounded up to {a.hands} hands: {'six' if a.players == 6 else 'two'} per deck)")
    if a.first_hand < 0 or (a.method == "duplicate" and a.first_hand % a.players):
        ap.error(f"--first-hand: whole decks, a multiple of {a.players}")
    if a.first_hand and a.profiles:
        ap.error("--first-hand: not with --profiles (the hands depend on the ones before)")
    base, other = sim.parse_variant(a.base), sim.parse_variant(a.other)
    if sim.is_x(sim.agent_name(other)):
        ap.error("L3's X (adapt=on) must be the base variant (--base), with --sessions")
    if sim.is_x(sim.agent_name(base)) and not a.sessions:
        ap.error("L3's X (adapt=on) plays in the session mode: give --sessions M")
    if a.save_books and not (a.sessions and sim.is_x(sim.agent_name(base))):
        ap.error("--save-books: with --sessions and L3's X as the base")
    if a.sessions:
        if a.sessions < 0 or a.method != "duplicate" or a.profiles:
            ap.error("--sessions: M > 0 decks, with --method duplicate and without --profiles")
        per = a.players * a.sessions
        if a.hands % per or a.first_hand % per:
            ap.error(f"--sessions {a.sessions}: hands and --first-hand in whole sessions, multiples of {per}")
    adjust = not a.no_luck
    total, total_adj, total_units, total_res, total_hid = [], [], [], [], []
    total_sessions, total_judged = [], []
    saved = {"args": vars(a), "tables": {}}
    t0 = time.time()
    for table in a.tables.split(","):
        t_table, c_table = time.time(), time.process_time()
        sa, sb, diffs, replayed, extra = run_paired(base, other, a.hands, table, a.seed, 500.0 if a.deep else 100.0,
                                                    a.stacks, a.profiles, a.method, adjust, a.adjust_all, a.jobs,
                                                    a.resample, use_hidden, a.lean and use_hidden, a.redeal,
                                                    a.exact_luck, a.players, a.first_hand, a.sessions,
                                                    a.save_books, a.shared_cards)
        units = extra["decks"] if a.method == "duplicate" else None
        wa, ea = summary(sa["hands"], units)
        wb, eb = summary(sb["hands"], units)
        d, de = summary(diffs, units)
        total += diffs
        total_units += [(table, u) for u in extra["decks"]]
        line = (f"{table:9s} base {wa:+7.1f} (±{ea:5.1f})  other {wb:+7.1f} (±{eb:5.1f})  "
                f"difference {d:+6.1f} ± {de:4.1f}")
        lean = a.lean and use_hidden
        if adjust and not lean:
            ad, ade = summary(extra["adjusted"], units)
            cd, cde = summary(extra["checked_down"], units)
            total_adj += extra["adjusted"]
            line += f"  luck-adjusted {ad:+6.1f} ± {ade:4.1f} (checked down only {cd:+6.1f} ± {cde:4.1f})"
        probs = dict(sa["problems"]) or "none"
        print(f"{line} bb/100  [{replayed}/{a.hands} hands differ, problems {probs}]", flush=True)
        asked = sa["agent"]["decisions"] + sb["agent"]["decisions"]
        if asked:
            missed = sa["agent"]["unreplayable"] + sb["agent"]["unreplayable"]
            over = sa["agent"]["hand_over"] + sb["agent"]["hand_over"]
            print(f"          the Rust strategy: asked {asked} times, {missed} the engine could not replay"
                  + (f" ({(sa['agent_examples'] + sb['agent_examples'])[0]})" if missed else "")
                  + (f", {over} with the hand over in the engine (all in there, a sliver behind here: "
                     f"checked or called)" if over else "") +
                  f"; problems in its hands {dict(sb['problems']) or 'none'}", flush=True)
        if extra["hand_over"]:
            where = [f"deck {x['deck']} rotation {x['rotation']} "
                     f"({'replay ' + str(x['replay']) if x['replay'] else 'first play'}, {x['played']})"
                     for x in extra["hand_over"][:10]]
            print("          the hand over in the engine (checked to the showdown) in: " + ", ".join(where),
                  flush=True)
        if a.resample > 1 and not lean:
            rs, rse = summary(extra["resampled"], units)
            rr, rre = summary(extra["resampled_raw"], units)
            total_res += extra["resampled"]
            print(f"          replayed {a.resample} times from where they part: luck-adjusted {rs:+6.1f} ± {rse:4.1f} "
                  f"(raw {rr:+6.1f} ± {rre:4.1f})", flush=True)
        if use_hidden:
            hs, hse = summary(extra["hidden"], units)
            total_hid += extra["hidden"]
            print(f"          with the opponent's hidden cards: {hs:+6.1f} ± {hse:4.1f} "
                  f"({sum(extra['eligible'])} hands heads-up after the flop, {extra['hidden_seconds']:.0f}s)", flush=True)
        if a.adjust_all:
            xa, xea = summary(extra["base_adjusted"], units)
            xb, xeb = summary(extra["other_adjusted"], units)
            print(f"          luck-adjusted win rates: base {xa:+7.1f} (±{xea:5.1f})  other {xb:+7.1f} (±{xeb:5.1f})",
                  flush=True)
        if sa.get("profiles") is not None:
            print("          styles learned: " + sim.profile_report(sa["profiles"], table), flush=True)
        if a.sessions:
            judged = extra["resampled"] if a.resample > 1 and not lean else extra["adjusted"] or diffs
            print(f"          session mode, base - other ({a.sessions} decks a session): "
                  + session_line(judged, extra["sessions"], extra["decks"]), flush=True)
            total_sessions += [(table, q) for q in extra["sessions"]]
            total_judged += judged
            if extra["x_streams"]:
                counts = defaultdict(int)
                for st in extra["x_streams"]:
                    for key, val in st["report"]["l3"].items():
                        if isinstance(val, (int, float)):
                            counts[key] += val
                missed = sum(st["unobserved"] for st in extra["x_streams"])
                print(f"          L3's X: {len(extra['x_streams'])} streams, {counts['x_decisions']} decisions "
                      f"in its rounds ({counts['mixed']} mixed), {counts['as_s']} as S; {missed} hands not learned "
                      f"(the engine couldn't follow them)", flush=True)
                m1s = m1_summary(extra["x_streams"])
                if "pooled" in m1s:
                    p = m1s["pooled"]
                    print(f"          M1-6 (the last {M1_SCORED} hands of each stream, {p['decisions']:.0f} decisions): "
                          + "; ".join(f"vs {label} {100 * p['gain_vs_' + key]:+.1f}%, z {p['z_vs_' + key]:.1f}"
                                      for key, label in M1_BASELINES), flush=True)
        saved["tables"][table] = {"diffs": diffs, "adjusted": extra["adjusted"], "decks": extra["decks"],
                                  "checked_down": extra["checked_down"], "x": extra["x"], "weights": extra["weights"],
                                  "resampled": extra["resampled"], "resampled_raw": extra["resampled_raw"],
                                  "base": sa["hands"], "other": sb["hands"], "replayed": replayed,
                                  "base_adjusted": extra["base_adjusted"], "other_adjusted": extra["other_adjusted"],
                                  "hidden": extra["hidden"], "eligible": extra["eligible"],
                                  "hidden_seconds": extra["hidden_seconds"], "hand_over": extra["hand_over"],
                                  "hand_index": extra["hand_index"], "sessions": extra["sessions"],
                                  "x_streams": extra["x_streams"],
                                  "m1": m1_summary(extra["x_streams"]) if extra["x_streams"] else None,
                                  # the lines' counts, for tools/shards.py to add up
                                  "problems": dict(sa["problems"]), "other_problems": dict(sb["problems"]),
                                  "agent": {k: sa["agent"].get(k, 0) + sb["agent"].get(k, 0)
                                            for k in ("decisions", "unreplayable", "hand_over")},
                                  # the same counts by strategy, and the first decisions the
                                  # engine could not replay (each names its strategy)
                                  "agent_by_name": merge_agent_counts(sa.get("agent_by_name"),
                                                                      sb.get("agent_by_name")),
                                  "agent_examples": sa.get("agent_examples", []) + sb.get("agent_examples", []),
                                  # a table blueprint's decisions off its tree, by agent and street
                                  "off_tree": merge_off_tree(sa.get("off_tree"), sb.get("off_tree")),
                                  "seconds": time.time() - t_table,
                                  "cpu_seconds": time.process_time() - c_table if a.jobs <= 1 else None}
    if a.save:
        with open(a.save, "w") as f:
            json.dump(saved, f)
    units = total_units if a.method == "duplicate" else None
    d, de = summary(total, units)
    line = f"ALL       difference {d:+6.1f} ± {de:4.1f}"
    if adjust and total_adj:
        ad, ade = summary(total_adj, units)
        line += f"  luck-adjusted {ad:+6.1f} ± {ade:4.1f}"
    if total_res:
        rs, rse = summary(total_res, units)
        line += f"  replayed {a.resample} times {rs:+6.1f} ± {rse:4.1f}"
    if total_hid:
        hs, hse = summary(total_hid, units)
        line += f"  hidden cards {hs:+6.1f} ± {hse:4.1f}"
    print(f"{line} bb/100 over {len(total)} hands, {a.method} ({time.time() - t0:.0f}s)")
    if a.shared_cards and len(saved["tables"]) > 1:
        by_deck = [u for _, u in total_units]
        name, values = (f"replayed {a.resample} times", total_res) if total_res else ("difference", total)
        print(f"          the tables share their cards, so the SEs above are too small: with each deck one unit "
              f"across the tables, {name} ± {summary(values, by_deck)[1]:.1f}")
    if a.sessions:
        print(f"ALL       session mode, base - other: "
              f"{session_line(total_judged, total_sessions, total_units)} bb/100")


if __name__ == "__main__":
    main()
