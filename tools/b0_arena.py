"""B0 against Rust agents in the Rust arena (engine/crates/arena), heads-up or six-max.

    python tools/b0_arena.py tag [--deals 1000] [--seed 1]      # B0 against the arena's tag bot
    python tools/b0_arena.py b0 --deals 200                     # B0 against itself
    python tools/b0_arena.py b0 --variant '{"bet_size": 0.5}'   # B0 against a TUNING variant of itself
    python tools/b0_arena.py call --log illegal.jsonl --out report.json
    python tools/b0_arena.py blueprint:strategy.bps --stack-bb 20  # B0 against a blueprint, at its stack depth
    python tools/b0_arena.py search:strategy.bps --stack-bb 20     # B0 against search on that blueprint
    python tools/b0_arena.py blueprint:six.bps --players 6         # a six-max blueprint among five B0
    python tools/b0_arena.py blueprint:six.bps --players 6 --b0-seats 1   # B0 among five blueprints
    python tools/b0_arena.py tag --players 6 --deals 4000 --processes 4 --seed 8201 --out m.json
    python tools/b0_arena.py blueprint:six.bps --players 6 --rake 5,3,nfnd   # under rake K1
    python tools/b0_arena.py blueprint:six.bps --players 6 --deals 500 --seed 9 --first-deal 1500  # a shard

The arena plays the match: each deal twice with the seats swapped (duplicate), hands that
end all in before the river scored by their equity, bb/100 with a standard error, all
exactly as in a match between Rust agents (`engine/crates/arena/README.md`). B0 plays its
seat from Python: the arena calls `B0Player.act(view)` whenever it is B0's turn, through
the pokerscribe_engine bindings (`engine/crates/py/README.md`, which also has the usage).

B0 sees each spot exactly as in tools/simulate.py: `table(view)` turns the arena's view
into the simulator's own `Hand` (stacks, bets and pot in the simulator's chips, blinds 1/2,
seats named "BTN/SB" and "BB", each player's last action this street), and B0 is asked
through the simulator's own functions (`app_state`, `decision`, `app_move`). Its
instruction becomes the nlhe action the simulator would play. An instruction that is not
legal as said (under the minimum bet, a check facing a bet, ...) is played the way the
simulator plays it, and counted and logged: see `engine_action`.

At a table (`--players` 3 to 6) B0 holds `--b0-seats` places, all but one by default, and
the opponent the others. Duplicate play rotates the lineup through every seat, so each deal
is played once a seat. One B0Player plays all of B0's places: what it advises depends only on
what it sees. The figure to read is the side with one place: with B0 at five, the opponent's
(Phase 8's judged lineup, docs/research/runs/phase8/README.md, "B0 six-max"); with B0 at one,
B0's (reported). Both sides' results add up to zero in chips (without a rake).

`--processes P` splits the deals over P processes (B0 plays on one core each), with seeds
`--seed` + 0, 1, ..., P - 1, and pools them deal by deal (`pool_reports`): one result a
side with its SE, the standard deviation a deal, and the deals a 2.5 SE result needs at an
edge of 10 bb/100 (`--edge`). The parts are kept next to `--out`.

`--first-deal F` plays deals F to F + deals - 1 of the match on `--seed` (one process): a
shard, each hand the one the whole match plays (the arena's MatchConfig::first_deal). Shards
of one seed with disjoint deals pool deal by deal (`pool_reports`) as the parts of
`--processes` do; S1b's launch job runs its B0 arena that way (tools/s1b_launch).

`--rake 5,3,nfnd` plays under rake K1 (Phase 10: 5% of each pot, at most 3 big blinds, no
flop no drop; ROADMAP section 2.7, every promotion candidate reported once under it). Every
result is then net of the rake, both sides add up to minus the house's take, and the report
gives what each side paid; pooled parts must share the rake. B0 plays as it always has: the
rake is taken from the pot when the hand ends.

Needs the Rust module: `python -m pip install ./engine/crates/py`.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from typing import Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import simulate as sim  # noqa: E402
from app.state.model import Action  # noqa: E402

EXAMPLES = 25  # illegal instructions kept in memory (all of them go to the log file)
Z, EDGE = 2.5, 10.0  # the gates' bar: 2.5 SE at an edge of 10 bb/100


# ------------------------------------------------------------------ the spot
def unit(view) -> float:
    """Arena chips per simulator chip: the simulator's big blind is 2."""
    return view.big_blind / sim.BB


def table(view) -> Tuple[sim.Hand, int]:
    """The simulator's Hand at this decision, and B0's seat in it: what simulate.app_state
    reads to build what B0 sees. Seats and the button are the arena's; amounts are in the
    simulator's chips (blinds 1/2)."""
    if view.ante:
        raise ValueError("B0 plays without antes, as in the simulator")
    if view.small_blind * sim.BB != view.big_blind * sim.SB:
        raise ValueError(f"B0 plays at blinds 1/2, as in the simulator, not {view.small_blind}/{view.big_blind}")
    u = unit(view)
    n, me = view.num_players, view.seat
    stacks, bets, committed = view.stacks, view.bets, view.committed
    seats = []
    for i in range(n):
        seats.append(sim.Seat("app" if i == me else "rust", stack=stacks[i] / u, bet=bets[i] / u,
                              put_in=committed[i] / u, folded=view.is_folded(i), all_in=view.is_all_in(i),
                              # the other seats by where they sit from B0, as GameState numbers them
                              name="You" if i == me else f"P{(i - me) % n}"))
    seats[me].cards = tuple(view.hole)
    # Each seat's last action this street, as simulate.act labels it. The simulator clears it
    # when a street starts, except for players who folded.
    street, last = view.street, {}
    for m in view.history():
        if m["street"] == street:
            last[m["seat"]] = m
    for i, s in enumerate(seats):
        m = last.get(i)
        if m is None:
            s.last = Action("fold") if s.folded else None
        elif m["action"] in ("fold", "check"):
            s.last = Action(m["action"])
        elif m["action"] == "call":
            s.last = Action("call", s.bet)
        else:
            s.last = Action("all-in" if stacks[i] == 0 else "raise", m["amount"] / u)
    h = sim.Hand(seats, view.button, board=list(view.board), pot_before=(view.pot - sum(bets)) / u,
                 current=view.max_bet / u, min_raise=view.full_raise / u)
    return h, me


def engine_action(view, h: sim.Hand, me: int, adv) -> Tuple[object, Optional[str]]:
    """B0's instruction `adv` as an nlhe action ("fold", "check", "call" or ("raise", chips)),
    and what was wrong with it, or None when it is legal as said.

    The action is always the one the simulator plays for the instruction (simulate.app_move,
    then simulate.act), so B0 plays as it does in the simulator. What is wrong is named as in
    simulate.check_advice:
      fold when checking is free      -> check
      check facing a bet              -> fold
      call with nothing to call       -> check
      bet or raise with no amount     -> the simulator's size (3 times the bet, or 2/3 of the pot)
      below the minimum bet or raise  -> the minimum
      more than the stack             -> all in
      raise when only a call is allowed (the other player is all in or covered) -> call
      WAIT or similar on your turn    -> check, or fold facing a bet
    """
    legal = view.legal_actions()
    what = adv.action
    if what == "fold":
        return ("fold", None) if legal.fold else ("check", "fold when checking is free")
    if what == "check":
        return ("check", None) if legal.check else ("fold", "check facing a bet")
    if what == "call" or (what == "all-in" and adv.headline.startswith("CALL")):
        return ("call", None) if legal.call is not None else ("check", "call with nothing to call")
    if what in ("bet", "raise", "all-in"):
        u = unit(view)
        _, to = sim.app_move(h, me, adv)  # the amount, at most the stack; the size in words when none is given
        problem = None
        if what != "all-in" and adv.amount is None:
            problem = "bet or raise with no amount"
        elif what != "all-in" and adv.amount * u > view.stacks[me] + view.bets[me] + 0.5:
            problem = "more than the stack"
        if not legal.can_raise:
            if legal.call is None:
                return "check", problem or "raise when only a check is allowed"
            if what == "all-in" and legal.call >= view.stacks[me]:
                return "call", problem  # calling puts B0 all in: what it said
            return "call", problem or "raise when only a call is allowed"
        chips = int(round(to * u))
        if chips < legal.min_raise_to:
            return ("raise", legal.min_raise_to), problem or "below the minimum bet or raise"
        return ("raise", min(chips, legal.max_raise_to)), problem
    # WAIT, UNKNOWN: no move at all
    return ("check" if legal.check else "fold"), f"{adv.headline} on your turn"


# ------------------------------------------------------------------ the player
class B0Player:
    """B0 in an arena seat. `variant`: overrides of advice.TUNING, as in tools/compare.py (None
    is B0 itself). `log`: a file name; every illegal instruction is written to it as a line of
    JSON. The counts and the time spent are kept on the player."""

    def __init__(self, name: str = "b0", variant: Optional[dict] = None, log: Optional[str] = None):
        self.name = name
        self.variant = variant or None
        self.log = log
        self.places = 1  # the places it plays at the table (run sets it); begin_hand comes once a place
        self.begun = 0  # begin_hand calls; with one thread, hand k is deal k // 2 heads-up
        self.instructions = 0
        self.illegal = Counter()
        self.examples = []
        self.checks = {"problems": defaultdict(int), "examples": []}  # simulate.check_advice's
        self.wrong_examples = []  # the spots of the first always-wrong instructions
        self.seconds = defaultdict(float)
        if log:
            open(log, "w").close()

    @property
    def hands(self) -> int:
        """Hands begun (at a table, a hand counts once however many places B0 plays)."""
        return self.begun // self.places

    def begin_hand(self, view) -> None:
        self.begun += 1

    def act(self, view):
        t0 = time.perf_counter()
        h, me = table(view)
        st = sim.app_state(h, me)
        t1 = time.perf_counter()
        adv = sim.decision(h, me, self.variant, st)
        t2 = time.perf_counter()
        before = dict(self.checks["problems"])
        sim.check_advice(h, me, adv, self.checks)
        action, problem = engine_action(view, h, me, adv)
        t3 = time.perf_counter()
        self.instructions += 1
        if problem is not None:
            self.record(view, h, me, adv, action, problem)
        wrong = [k for k, v in self.checks["problems"].items() if v > before.get(k, 0)]
        if wrong and len(self.wrong_examples) < EXAMPLES:
            self.wrong_examples.append({"always_wrong": wrong, **self.entry(view, h, me, adv, action, problem)})
        self.seconds["spot"] += t1 - t0
        self.seconds["advice"] += t2 - t1
        self.seconds["checks"] += t3 - t2
        return action

    def record(self, view, h, me, adv, action, problem) -> None:
        self.illegal[problem.split(":")[0]] += 1
        entry = self.entry(view, h, me, adv, action, problem)
        if len(self.examples) < EXAMPLES:
            self.examples.append(entry)
        if self.log:
            with open(self.log, "a") as f:
                f.write(json.dumps(entry) + "\n")

    def entry(self, view, h, me, adv, action, problem) -> dict:
        """The spot, the instruction and what was played, as JSON."""
        legal = view.legal_actions()
        return {"problem": problem, "hand": (self.begun - 1) // self.places, "seat": view.seat, "position": h.position(me),
                "cards": "".join(view.hole), "board": "".join(view.board), "street": view.street,
                "pot": view.pot, "to_call": view.to_call, "stacks": view.stacks, "bets": view.bets,
                "history": [(m["seat"], m["action"], m["amount"]) for m in view.history()],
                "instruction": {"action": adv.action, "amount": adv.amount, "headline": adv.headline},
                "legal": {"fold": legal.fold, "check": legal.check, "call": legal.call,
                          "min_raise_to": legal.min_raise_to, "max_raise_to": legal.max_raise_to},
                "played": action if isinstance(action, str) else list(action)}

    def stats(self) -> dict:
        return {"name": self.name, "variant": self.variant, "hands": self.hands, "instructions": self.instructions,
                "illegal": dict(self.illegal), "illegal_examples": self.examples,
                "always_wrong": dict(self.checks["problems"]), "always_wrong_examples": self.wrong_examples,
                "seconds": dict(self.seconds)}


# ------------------------------------------------------------------ the match
def opponent(name: str, variant: Optional[dict] = None, log: Optional[str] = None):
    """A Rust agent's name stays a name; "b0" is a second B0 (with `variant`, a TUNING variant)."""
    if name == "b0":
        return B0Player("b0-variant" if variant else "b0-copy", variant, log)
    return name


def lineup(players: int = 2, b0_seats: Optional[int] = None) -> list:
    """The agent at each place: B0 (0) at `b0_seats` places and the opponent (1) at the others,
    the side with fewer places first (B0 on a tie), as the arena writes `[b, a, a, a, a, a]`.
    Heads-up [0, 1]; at a table B0 holds all but one place unless told."""
    if not 2 <= players <= 6:
        raise ValueError(f"2 to 6 players, not {players}")
    k = players - 1 if b0_seats is None else b0_seats
    if not 1 <= k <= players - 1:
        raise ValueError(f"B0 at 1 to {players - 1} of {players} places, not {k}")
    return [1] * (players - k) + [0] * k if k > players - k else [0] * k + [1] * (players - k)


def run(against, deals: int, seed: int = 1, stack_bb: float = 100.0, log: Optional[str] = None,
        players: int = 2, b0_seats: Optional[int] = None, **match):
    """B0 (agent 0) against `against` (a Rust agent's name or a Python agent): the arena's
    MatchReport and B0's player. Heads-up, or at a table of `players` with B0 at `b0_seats`
    places (`lineup`). `match` goes to pokerscribe_engine's run_match (duplicate,
    all_in_equity, max_runouts, threads, ...)."""
    import pokerscribe_engine as pe

    places = lineup(players, b0_seats)
    b0 = B0Player(log=log)
    b0.places = places.count(0)
    if isinstance(against, B0Player):
        against.places = places.count(1)
    report = pe.run_match([b0, against], deals, seed, lineup=places, stack=int(round(stack_bb * 100)),
                          small_blind=50, big_blind=100, **match)
    return report, b0


# ------------------------------------------------------------------ several processes
def split(deals: int, processes: int) -> list:
    """Deals for each process, as even as they go; none is left without one."""
    processes = max(1, min(processes, deals))
    return [deals // processes + (1 if i < deals % processes else 0) for i in range(processes)]


def _pooled(parts: list, mean: str, se: str) -> dict:
    """Independent matches pooled deal by deal: the mean weighted by deals, the variance of the
    pooled mean the sum of (n_i se_i)^2 over N^2 (one sample a deal, as the arena counts)."""
    n = sum(p["deals"] for p in parts)
    m = sum(p["deals"] * p[mean] for p in parts) / n
    var = sum((p["deals"] * p[se]) ** 2 for p in parts) / n ** 2
    return {"bb_per_100": m, "se": math.sqrt(var)}


def deals_needed(sd_per_deal: float, edge: float = EDGE, z: float = Z) -> int:
    """Deals for an edge of `edge` bb/100 to be `z` standard errors, `sd_per_deal` being one
    deal's standard deviation in bb/100 (SE = sd / sqrt(deals))."""
    return int(math.ceil((z * sd_per_deal / abs(edge)) ** 2))


def gate_deals(needed: int) -> int:
    """The gate's match size from a sizing match (Phase 6's rule, kept for Phase 8): rounded
    up to a multiple of 1,000, at least 10,000."""
    return max(10_000, -(-needed // 1000) * 1000)


def pool_reports(reports: list, edge: float = EDGE) -> dict:
    """Reports of the same lineup on different seeds (MatchReport.to_dict(), with "b0" as main
    writes it) as one: each agent's result pooled deal by deal, AIVAT's too, with the sd a
    deal and the deals a `Z` SE result needs at `edge`; B0's counts added up. At a raked table
    (all parts at the same rake) the rake each agent paid and the house's take are pooled by
    hands."""
    first = reports[0]
    lineups = {tuple(r["config"]["lineup"]) for r in reports}
    if len(lineups) != 1 or len({r["players"] for r in reports}) != 1:
        raise ValueError(f"the parts are not one lineup: {sorted(lineups)}")
    rakes = {json.dumps(r["config"].get("rake"), sort_keys=True) for r in reports}
    if len(rakes) != 1:
        raise ValueError(f"the parts are not at one rake: {sorted(rakes)}")
    results = []
    for index in range(len(first["agents"])):
        per = [next(x for x in r["results"] if x["index"] == index) | {"deals": r["deals"]} for r in reports]
        deals = sum(p["deals"] for p in per)
        out = {"index": index, "agent": per[0]["agent"], "seats": per[0]["seats"], "deals": deals,
               "hands": sum(p["hands"] for p in per), "illegal_actions": sum(p["illegal_actions"] for p in per)}
        out.update(_pooled(per, "bb_per_100", "se"))
        out["plain_se"] = _pooled(per, "bb_per_100", "plain_se")["se"]
        out["z"] = out["bb_per_100"] / out["se"] if out["se"] else None
        out["sd_per_deal"] = out["se"] * math.sqrt(deals)
        out["deals_needed"] = deals_needed(out["sd_per_deal"], edge) if out["sd_per_deal"] else 0
        out["gate_deals"] = gate_deals(out["deals_needed"])
        if all(p.get("rake_paid_bb_per_100") is not None for p in per):
            out["rake_paid_bb_per_100"] = sum(p["hands"] * p["rake_paid_bb_per_100"]
                                              for p in per) / out["hands"]
        if all(p.get("aivat") for p in per):
            a = [p["aivat"] | {"deals": p["deals"]} for p in per]
            aivat = _pooled(a, "bb_per_100", "se")
            minus = _pooled(a, "minus_main", "minus_main_se")
            aivat.update(minus_main=minus["bb_per_100"], minus_main_se=minus["se"],
                         se_ratio=aivat["se"] / out["se"] if out["se"] else None)
            for k in ("corrected_decisions", "unknown_decisions", "unexplained_decisions"):
                aivat[k] = sum(x[k] for x in a)
            out["aivat"] = aivat
        out["by_seat"] = []
        for k, seat in enumerate(per[0]["by_seat"]):
            at = [p["by_seat"][k] | {"deals": p["deals"]} for p in per]
            out["by_seat"].append({"seat": seat["seat"], "position": seat["position"],
                                   "hands": sum(x["hands"] for x in at), **_pooled(at, "bb_per_100", "se")})
        results.append(out)
    seconds = max(r["timing"]["seconds"] for r in reports)
    b0 = defaultdict(list)
    for r in reports:
        for s in r.get("b0", []):
            b0[s["name"]].append(s)
    rake = {}
    if all(r.get("rake") for r in reports):
        hands = sum(r["hands"] for r in reports)
        rake = {"rake": {"structure": first["rake"]["structure"],
                         "bb_per_100_hands": sum(r["hands"] * r["rake"]["bb_per_100_hands"]
                                                 for r in reports) / hands,
                         "raked_hands": sum(r["rake"]["raked_hands"] for r in reports),
                         "flop_share": sum(r["hands"] * r["rake"]["flop_share"]
                                           for r in reports) / hands}}
    return {"format": "b0-arena-pooled/1", "agents": first["agents"], "players": first["players"],
            "lineup": first["config"]["lineup"], "config": {k: v for k, v in first["config"].items()
                                                            if k not in ("deals", "seed")},
            "parts": [{"seed": r["config"]["seed"], "deals": r["deals"]} for r in reports],
            "deals": sum(r["deals"] for r in reports), "hands": sum(r["hands"] for r in reports),
            "edge": edge, "z": Z, **rake, "results": results,
            "timing": {"seconds": seconds, "hands_per_second": sum(r["hands"] for r in reports) / seconds},
            "b0": [merge_stats(v) for v in b0.values()]}


def merge_stats(parts: list) -> dict:
    """B0Player.stats() of several processes as one."""
    out = {"name": parts[0]["name"], "variant": parts[0]["variant"], "hands": 0, "instructions": 0,
           "illegal": Counter(), "illegal_examples": [], "always_wrong": Counter(),
           "always_wrong_examples": [], "seconds": defaultdict(float)}
    for s in parts:
        out["hands"] += s["hands"]
        out["instructions"] += s["instructions"]
        out["illegal"].update(s["illegal"])
        out["always_wrong"].update(s["always_wrong"])
        for k in ("illegal_examples", "always_wrong_examples"):
            out[k] = (out[k] + s[k])[:EXAMPLES]
        for k, v in s["seconds"].items():
            out["seconds"][k] += v
    for k in ("illegal", "always_wrong", "seconds"):
        out[k] = dict(out[k])
    return out


def run_processes(argv: list, deals: int, seed: int, processes: int, parts_dir: str) -> list:
    """This command once a process, `argv` (its arguments without --deals, --seed, --out,
    --log and --processes) with the deals split and seeds seed + i; each part written to
    parts_dir and read back. A part already there (same deals and seed) is not played again."""
    os.makedirs(parts_dir, exist_ok=True)
    jobs = []
    for i, n in enumerate(split(deals, processes)):
        out = os.path.join(parts_dir, f"part.d{n}.s{seed + i}.json")
        if os.path.exists(out):
            jobs.append((out, None, None))
            continue
        log = open(out + ".log", "w")
        p = subprocess.Popen([sys.executable, os.path.abspath(__file__), *argv, "--deals", str(n),
                              "--seed", str(seed + i), "--out", out + ".part"],
                             stdout=log, stderr=subprocess.STDOUT)
        jobs.append((out, p, log))
    reports = []
    for out, p, log in jobs:
        if p is not None:
            code = p.wait()
            log.close()
            if code != 0:
                raise RuntimeError(f"a part failed ({code}): see {out}.log")
            os.replace(out + ".part", out)
        with open(out, encoding="utf-8") as f:
            reports.append(json.load(f))
    return reports


def format_pooled(d: dict) -> str:
    """The pooled match as the arena's summary shows one."""
    seeds = [p["seed"] for p in d["parts"]]
    lines = [f"{d['players']} players [{' '.join(d['agents'][i] for i in d['lineup'])}], {len(d['parts'])} "
             f"processes, seeds {seeds[0]} to {seeds[-1]}: {d['deals']} deals, {d['hands']} hands",
             f"{'agent':<14} {'seats':>5} {'bb/100':>10} {'SE':>8} {'z':>7} {'plain SE':>10} {'sd a deal':>10} "
             f"{'deals for ' + format(d['z'], 'g') + ' SE at ' + format(d['edge'], 'g'):>22} {'illegal':>8}"]
    if d.get("rake"):
        k = d["rake"]
        lines.insert(1, f"rake {k['structure']}: {k['bb_per_100_hands']:.2f} bb per 100 hands, "
                        f"{k['raked_hands']} hands raked, {100 * k['flop_share']:.1f}% of hands saw a flop; "
                        f"every result is net of it")
    for r in d["results"]:
        z = f"{r['z']:+.1f}" if r["z"] is not None else "-"
        lines.append(f"{r['agent']:<14} {r['seats']:>5} {r['bb_per_100']:>+10.2f} {r['se']:>8.2f} {z:>7} "
                     f"{r['plain_se']:>10.2f} {r['sd_per_deal']:>10.1f} {r['deals_needed']:>22,} "
                     f"{r['illegal_actions']:>8}")
        a = r.get("aivat")
        if a:
            lines.append(f"  {'AIVAT':<18} {a['bb_per_100']:>+10.2f} {a['se']:>8.2f}   minus the above "
                         f"{a['minus_main']:+.2f} +- {a['minus_main_se']:.2f}, decisions corrected "
                         f"{a['corrected_decisions']} of {a['corrected_decisions'] + a['unknown_decisions']}")
    one = [r for r in d["results"] if r["seats"] == 1]
    if d["players"] > 2 and len(one) == 1:
        r = one[0]
        lines.append(f"to read: {r['agent']}, the side with one place: {r['bb_per_100']:+.2f} +- {r['se']:.2f} "
                     f"bb/100; a gate match at this sd: {r['gate_deals']:,} deals")
    lines.append(f"{d['timing']['seconds']:.1f} s, {d['timing']['hands_per_second']:.1f} hands/s in all")
    return "\n".join(lines)


def format_stats(players, report: dict) -> str:
    """B0's counts and time: `players` are B0Players or their stats() (pooled ones too)."""
    lines = []
    seconds = report["timing"]["seconds"]
    python = 0.0
    per = [p if isinstance(p, dict) else p.stats() for p in players]
    for s in per:
        python += sum(s["seconds"].values())
        illegal = ", ".join(f"{k} x{v}" for k, v in sorted(s["illegal"].items())) or "none"
        wrong = ", ".join(f"{k} x{v}" for k, v in sorted(s["always_wrong"].items())) or "none"
        lines.append(f"{s['name']}: {s['instructions']} instructions in {s['hands']} hands; not legal as said: "
                     f"{illegal}; the simulator's always-wrong checks: {wrong}")
        for ex in s["illegal_examples"][:5]:
            lines.append(f"   {ex['problem']}: {ex['instruction']['headline']} with {ex['cards']} "
                         f"{ex['board'] or 'preflop'}, played {ex['played']}")
        for ex in s["always_wrong_examples"][:5]:
            lines.append(f"   always wrong, {'; '.join(ex['always_wrong'])}: {ex['instruction']['headline']} with "
                         f"{ex['cards']} {ex['board'] or 'preflop'}, played {ex['played']}")
    instructions = sum(s["instructions"] for s in per)
    spent = defaultdict(float)
    for s in per:
        for k, v in s["seconds"].items():
            spent[k] += v
    if instructions and "parts" not in report:  # one process: where the time went
        lines.append(f"time: {seconds:.1f} s, {report['hands'] / seconds:.1f} hands/s, "
                     f"{1000 * seconds / instructions:.1f} ms per B0 instruction. In B0: advice "
                     f"{spent['advice']:.1f} s, building the spot {spent['spot']:.1f} s, checks and mapping "
                     f"{spent['checks']:.1f} s; the rest (arena, Rust agent, crossing to Python) "
                     f"{seconds - python:.1f} s")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("opponent", help="a Rust agent (pokerscribe_engine.agents()) or b0")
    ap.add_argument("--deals", type=int, default=1000,
                    help="deals; each is played once a seat (heads-up twice, seats swapped)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--first-deal", type=int, default=0,
                    help="play deals FIRST to FIRST + deals - 1 of the match on --seed (a shard: shards of "
                         "one seed pool deal by deal, pool_reports); default 0, the match from its start")
    ap.add_argument("--variant", default=None, help="with b0: JSON overrides of advice.TUNING for the opponent")
    ap.add_argument("--stack-bb", type=float, default=100.0, help="stacks in big blinds (default 100)")
    ap.add_argument("--players", type=int, default=2, help="table size, 2 to 6 (default 2)")
    ap.add_argument("--b0-seats", type=int, default=None, help="at a table, B0's places (default all but one)")
    ap.add_argument("--plain", action="store_true", help="each deal once, seats alternating (no duplicate)")
    ap.add_argument("--no-equity", action="store_true", help="score real chips when all in before the river")
    ap.add_argument("--rake", default=None,
                    help="the house's rake, as the arena's --rake: 5,3,nfnd is K1 (5%%, at most 3 big blinds, "
                         "no flop no drop); default none. Every result is then net of it")
    ap.add_argument("--processes", type=int, default=1,
                    help="split the deals over this many processes, seeds --seed + 0, 1, ..., and pool them")
    ap.add_argument("--edge", type=float, default=EDGE,
                    help="with --processes: the edge, bb/100, for the deals a 2.5 SE result needs (default 10)")
    ap.add_argument("--log", help="write every instruction that is not legal as said to this file (JSON lines)")
    ap.add_argument("--out", help="save the report, with B0's counts, as JSON (with --processes the parts go "
                                  "to <out>.parts/)")
    a = ap.parse_args(argv)
    if a.variant and a.opponent != "b0":
        ap.error("--variant goes with the opponent b0")
    try:
        lineup(a.players, a.b0_seats)
    except ValueError as e:
        ap.error(str(e))
    if a.first_deal < 0:
        ap.error("--first-deal is 0 or more")
    if a.processes > 1:
        if a.log:
            ap.error("--log goes with one process")
        if a.first_deal:
            ap.error("--first-deal goes with one process (each shard is one process)")
        same = [a.opponent, "--stack-bb", str(a.stack_bb), "--players", str(a.players)]
        same += ["--b0-seats", str(a.b0_seats)] if a.b0_seats is not None else []
        same += ["--variant", a.variant] if a.variant else []
        same += ["--plain"] * a.plain + ["--no-equity"] * a.no_equity
        same += ["--rake", a.rake] if a.rake else []
        parts = a.out + ".parts" if a.out else tempfile.mkdtemp(prefix="b0_arena.")
        d = pool_reports(run_processes(same, a.deals, a.seed, a.processes, parts), a.edge)
        print(format_pooled(d))
        print(format_stats(d["b0"], d))
        if a.out:
            with open(a.out, "w") as f:
                json.dump(d, f, indent=1)
        return
    other = opponent(a.opponent, json.loads(a.variant) if a.variant else None)
    report, b0 = run(other, a.deals, a.seed, a.stack_bb, a.log, players=a.players, b0_seats=a.b0_seats,
                     duplicate=not a.plain, all_in_equity=not a.no_equity, rake=a.rake,
                     **({"first_deal": a.first_deal} if a.first_deal else {}))
    print(report.summary())
    d = report.to_dict()
    players = [b0] + ([other] if isinstance(other, B0Player) else [])
    print(format_stats(players, d))
    if a.out:
        d["b0"] = [p.stats() for p in players]
        with open(a.out, "w") as f:
            json.dump(d, f, indent=1)


if __name__ == "__main__":
    main()
