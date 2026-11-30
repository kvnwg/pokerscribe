"""The GTO Wizard Benchmark run on a tools/cloud machine (``docs/research/runs/phase7_gtowizard/``):
the agent the Phase 7 checks chose, as ``search serve`` behind ``SearchBot``, playing GTO Wizard
AI through ``tools.gtowizard.session`` as it is, under the tools/cloud trainer contract::

    python3 -m tools.gtowizard.job --config F --checkpoint-dir D [--resume] [--engine BIN] --accept-terms

The config's ``stage`` is ``gtowizard``, and this job plays nothing else (the checks and the
Slumbot match are ``tools/slumbot/job.py``'s, and that job refuses a folder holding
``benchmark-only.json``, which this one writes first).

What it plays: ``decision.json``'s ``slumbot_agent`` (the checks run's, through REUSE_ARTIFACTS),
and nothing else. The config can't name an agent or an option: a key this job doesn't know is
refused. The leaf table is put together from the parts on the disk, as for the Slumbot match
(never built here), and the slots the match plays are prepared the same way.

GTO Wizard's terms, as this job keeps them (``tools/gtowizard/README.md``, "THE TERMS"):

- **An exam, not data.** Every file this job writes carries ``"source": "gtowizard_benchmark"``
  and ``"use": "benchmark_only"``. The result (``gtowizard-result.json``) has ``"decides":
  null``: it chooses no version, setting or option, and these hands train, tune or calibrate
  nothing. The supervisor never lets another run reuse this run's files (``benchmark-only.json``).
- **No human help during hands.** The bot plays every decision; a hand it can't play is
  finished by rule (``session.py``) and the job pauses after it.
- ``--accept-terms`` is required, as for ``python -m tools.gtowizard play``.

The API key is read from ``$PSCLOUD_SECRETS_DIR/<key_file>`` (``TRAINER_SECRETS`` puts it there
from Google Secret Manager; ``key_file`` is ``gtowizard.key`` by default), or, with no
PSCLOUD_SECRETS_DIR, from ``GTOWIZARD_API_KEY`` (a run on this computer, against the mock). It is
never written to a file, a log or a progress line; the client cuts it out of anything the
server sends back.

The hands go to ``gtowizard-NNN.jsonl`` (``segment_hands`` each, so an upload stays small), each
a log ``run_session`` plays and resumes; hand ``k`` of segment ``s`` draws with seed ``seed + s``
(``SearchBot``). The hand count for the caps is ``gtowizard-ledger.jsonl``, with the server's own
count read at every session's start, so a new machine (the ledger comes back as an artifact)
and the hands played from the Mac count too.

The caps (10,000 hands a day, 25,000 a week, 50,000 a month, by UTC; ``caps`` lowers them) are a
pause, not a failure. When the next reset is within ``wait_for_reset_hours`` (8 by default, so
the day's cap) the job waits for it on the machine and goes on; a later one (the week's or the
month's) writes ``paused.json`` and exits 0, so the machine powers off. So do a 429 from the
server, a hand the bot couldn't play (``fallback``), lost hands in a row (``problems``), a
refused key, and an outage longer than ``pause_after_minutes`` (the waits between tries are
``waits_minutes``). Start again with ``launch --force``: it goes on from the hands done.

If the server turns out to have the small blind act first after the flop, the job ends
(``end.json``, ``refused``): that is a different game from the one the blueprint plays.

Only the standard library is used: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import argparse
import datetime as _dt
import glob
import json
import os
import re
import signal
import sys
from typing import Callable, List, Optional, Sequence

from ..slumbot import job as base
from ..slumbot.bots import SearchBot
from ..slumbot.engine import Engine, engine_binary
from ..slumbot.luck import _rate
from ..slumbot.protocol import SEAT_NAMES
from ..slumbot.session import HandLog, hands_in, read_log
from .client import API_URL, AuthError, GTOWizardClient, GTOWizardError, MissingKey, check_key, \
    load_api_key
from .limits import CapReached, Caps, HandBudget, Ledger, utcnow
from .session import NOTICE, SOURCE, USE, Z95, run_session, summary, tidy_results

KEY_FILE = "gtowizard.key"
LEDGER = "gtowizard-ledger.jsonl"
RESULT = "gtowizard-result.json"
AGENT_FILE = "gtowizard-agent.json"
PAUSED = "paused.json"
MARK = base.BENCHMARK_MARK
SETTINGS = {"url", "hands", "seed", "threads", "min_interval", "segment_hands", "caps",
            "wait_for_reset_hours", "outage", "key_file"}
TOP = {"stage", "strategy", "tables", "leaf", "gtowizard"}
READING = ("An exam result. It chooses no version, setting or option, and these hands train, "
           "tune or calibrate nothing (tools/gtowizard/README.md, THE TERMS).")
_PROGRESS = re.compile(r"^(\d+)/(\d+): ")


def marked(value: dict) -> dict:
    """``value`` with the benchmark's marks, as every file this job writes has them."""
    return {"source": SOURCE, "use": USE, **value}


def aivat(hands: List[dict]) -> dict:
    """The log's own AIVAT figures from each hand's ``aivat_score`` (GTO Wizard's, in chips):
    the plain mean over the hands, as GTO Wizard reports it, with its 95% interval, and the
    seat-balanced mean beside it (each seat's rate weighed the same, as ``tools/slumbot/luck.py``
    does), with each seat's."""
    scored = [h for h in hands if h.get("aivat_score") is not None]
    plain = _rate([float(h["aivat_score"]) for h in scored])
    seats = {SEAT_NAMES[s]: _rate([float(h["aivat_score"]) for h in scored if h.get("seat") == s])
             for s in SEAT_NAMES}
    out = {"hands": len(scored), "missing": len(hands) - len(scored),
           "bb_per_100": plain["bb_per_100"], "se": plain["se"], "ci95": None, "by_seat": seats,
           "seat_balanced": None}
    if plain["se"] is not None and plain["hands"] > 1:
        out["ci95"] = [plain["bb_per_100"] - Z95 * plain["se"],
                       plain["bb_per_100"] + Z95 * plain["se"]]
    bb, sb = seats["BB"], seats["SB"]
    if bb["hands"] > 1 and sb["hands"] > 1:
        out["seat_balanced"] = {"bb_per_100": (bb["bb_per_100"] + sb["bb_per_100"]) / 2,
                                "se": 0.5 * (bb["se"] ** 2 + sb["se"] ** 2) ** 0.5}
    return out


class BenchmarkJob(base.Job):
    STAGES = {"gtowizard": "benchmark"}
    BENCHMARK = True

    def __init__(self, config: dict, folder: str, *, resume: bool, engine: str,
                 accept_terms: bool = False, now: Callable = utcnow, **kw):
        super().__init__(config, folder, resume=resume, engine=engine, **kw)
        self.accept_terms = accept_terms
        self.now = now

    # --- before anything is played ---
    def validate(self) -> dict:
        """The settings, or Failed (the settings or the machine are wrong: fixable without a
        new config) and Refused (the run must not be played)."""
        extra = set(self.cfg) - TOP
        if extra:
            raise base.Refused(f"config keys {sorted(extra)}: the benchmark plays decision.json's "
                               f"agent and takes no other")
        gc = self.cfg.get("gtowizard") or {}
        extra = set(gc) - SETTINGS
        if extra:
            raise base.Refused(f"gtowizard settings {sorted(extra)}: not known here (the agent "
                               f"and its options come from decision.json alone)")
        if not self.accept_terms:
            raise base.Failed("GTO Wizard's terms are not accepted: pass --accept-terms "
                              "(TRAINER_ARGS) once they are read (tools/gtowizard/README.md, "
                              "THE TERMS)")
        if int(gc.get("hands", 0)) < 1 or int(gc.get("segment_hands", 200)) < 1:
            raise base.Refused("gtowizard.hands and segment_hands must be 1 or more")
        try:
            Caps(**(gc.get("caps") or {}))
        except (TypeError, ValueError) as e:
            raise base.Refused(f"gtowizard.caps: {e}")
        self.api_key()      # there, and usable; never kept beyond the client
        return gc

    def api_key(self) -> str:
        name = (self.cfg.get("gtowizard") or {}).get("key_file") or KEY_FILE
        folder = os.environ.get("PSCLOUD_SECRETS_DIR")
        try:
            if folder:
                try:
                    with open(os.path.join(folder, name), encoding="utf-8") as f:
                        return check_key(f.read())
                except OSError:
                    raise base.Failed(f"no API key: {name} is not in PSCLOUD_SECRETS_DIR "
                                      f"(TRAINER_SECRETS puts it there from Secret Manager)")
            return load_api_key()
        except MissingKey as e:
            raise base.Failed(str(e))

    def decision(self) -> dict:
        d = base.read_json(self.dir, "decision.json")
        if not d or d.get("stage") != "checks":
            raise base.Refused("no decision.json from the checks run on the disk "
                               "(REUSE_ARTIFACTS brings it)")
        if d.get("reproduced") is not True or not d.get("slumbot_agent"):
            raise base.Refused("the checks run did not reproduce Phase 7's chunk: no agent to "
                               "benchmark")
        return d

    # --- the hand logs ---
    def segment(self, k: int) -> str:
        return os.path.join(self.dir, f"gtowizard-{k + 1:03d}.jsonl")

    def segments(self) -> List[str]:
        return sorted(glob.glob(os.path.join(self.dir, "gtowizard-[0-9][0-9][0-9].jsonl")))

    def records(self) -> List[dict]:
        out = []
        for path in self.segments():
            HandLog(path).repair()
            out += read_log(path)
        return out

    def hands(self) -> List[dict]:
        return hands_in(self.records())

    def echo(self, before: int, target: int):
        """run_session's lines: to the log, and its progress (``k/n: ...``) as a progress line
        with the run's count, which ``watch`` shows."""
        def echo(text: str) -> None:
            self.log(text)
            m = _PROGRESS.match(text)
            if m:
                self.say(step="gtowizard", iterations=before + int(m.group(1)),
                         target_iterations=target)
        return echo

    def pause(self, reason: str, detail: str, **extra) -> int:
        n = len(self.hands())
        base.write_json(self.dir, PAUSED, marked({"reason": reason, "detail": detail,
                                                  "hands": n, "time": base._now(), **extra}))
        self.say(event="paused", reason=reason, hands=n)
        self.log(f"paused ({reason}) after {n} hands: {detail}")
        return 0

    def betting_order(self, path: str) -> None:
        if any(r.get("event") == "betting_order" for r in read_log(path)):
            raise base.Refused("the server has the small blind act first after the flop: a "
                               "different game from the one the blueprint plays (tell the "
                               "manager session)")

    # --- the run ---
    def benchmark(self) -> int:
        base.write_json(self.dir, MARK, marked({"notice": NOTICE, "reading": READING}))
        gc = self.validate()
        decision = self.decision()
        paused = os.path.join(self.dir, PAUSED)
        if os.path.exists(paused):
            os.unlink(paused)
            self.log("going on after a pause")
        self.leaf()
        for name, slot in sorted((decision.get("slumbot_slots") or {}).items()):
            self.slot_tables(name, slot, build=False)
            self.prepare(name, slot)
        agent = [str(a) for a in decision["slumbot_agent"]]
        argv = [self.engine_bin, "serve"] + self.common() + [
            "--threads", str(gc.get("threads", 8))] + agent
        self.checkpoint("serve")
        engine = Engine(argv, stderr=self.err)
        try:
            info = dict(engine.info)
            info.update(agent_args=agent, checks_fingerprint=decision.get("fingerprint"),
                        slots=sorted(decision.get("slumbot_slots") or {}),
                        seeds=f"{gc['seed']} + the segment's number (0 for the first)")
            base.write_json(self.dir, AGENT_FILE, marked(info))
            pace = {"sleep": self._sleep, "clock": self.clock} if self._sleep is not None else {}
            client = GTOWizardClient(self.api_key(), url=gc.get("url", API_URL),
                                     min_interval=float(gc.get("min_interval", 0.5)), **pace)
            budget = HandBudget(Ledger(os.path.join(self.dir, LEDGER)),
                                Caps(**(gc.get("caps") or {})), now=self.now)
            bot = SearchBot(engine, seed=int(gc["seed"]))
            self.checkpoint("hands")
            rc = self.play(gc, client, budget, bot)
            if rc is not None:
                return rc
            self.finish(gc, client, bot, agent)
        finally:
            engine.close()
        return 0

    def play(self, gc: dict, client: GTOWizardClient, budget: HandBudget,
             bot: SearchBot) -> Optional[int]:
        """Hands until the logs hold ``hands``: None, or the exit code of a pause."""
        seg, target = int(gc.get("segment_hands", 200)), int(gc["hands"])
        outage = gc.get("outage") or {}
        waits = [60.0 * m for m in outage.get("waits_minutes", [1, 2, 4, 8, 15])]
        pause_after = 60.0 * float(outage.get("pause_after_minutes", 120))
        wait_for_reset = 3600.0 * float(gc.get("wait_for_reset_hours", 8))
        outage_since, tries, idle = None, 0, 0
        while True:
            if self.stop.is_set():
                raise base.Stopped()
            n = len(self.hands())
            if n >= target:
                return None
            k = n // seg
            path = self.segment(k)
            in_log = len(hands_in(read_log(path)))
            bot.seed = int(gc["seed"]) + k
            result = run_session(client, bot, path, min(seg, target - k * seg),
                                 accept_terms=True, resume=True, budget=budget,
                                 echo=self.echo(n - in_log, target), progress_every=20,
                                 now=self.now)
            self.betting_order(path)
            after = len(self.hands())
            self.say(step="gtowizard", iterations=after, target_iterations=target,
                     hands=after, segment=k + 1)
            stopped = result.get("stopped")
            if after > n:
                outage_since, tries, idle = None, 0, 0
            if stopped is None:
                idle = idle + 1 if after == n else 0
                if idle >= 3:
                    raise base.Refused("three sessions in a row ended without a hand played")
                continue
            reason, detail = stopped["reason"], stopped["detail"]
            if reason == "cap":
                try:
                    budget.check()
                    continue                       # a reset came in the meantime
                except CapReached as e:
                    wait = (e.resets - self.now()).total_seconds() + 60.0
                    at = e.resets.isoformat(timespec="seconds")
                    if wait > wait_for_reset:
                        return self.pause("cap", str(e), window=e.window, resumes_at=at)
                    self.say(event="waiting for a cap", window=e.window, resumes_at=at,
                             iterations=after, target_iterations=target)
                    self.log(f"{e}: waiting {wait / 3600:.1f} h on this machine")
                    if self.wait(wait):
                        raise base.Stopped()
                    continue
            if reason in ("rate_limited", "fallback", "problems"):
                return self.pause(reason, detail)
            # An error (no answer, an odd reply): is the server there, and is the key good?
            try:
                client.in_progress()
            except AuthError as e:
                return self.pause("key_refused", client.scrub(e))
            except GTOWizardError:
                pass
            now = self.clock()
            outage_since = now if outage_since is None else outage_since
            if now - outage_since >= pause_after:
                return self.pause("outage", detail, minutes=(now - outage_since) / 60)
            wait = waits[min(tries, len(waits) - 1)]
            tries += 1
            self.log(f"the session stopped ({detail}); trying again in {wait / 60:g} min")
            if self.wait(wait):
                raise base.Stopped()

    def finish(self, gc: dict, client: GTOWizardClient, bot: SearchBot,
               agent: List[str]) -> None:
        records = self.records()
        s = summary(records)
        hands = hands_in(records)
        sessions = [r for r in records if r.get("type") == "session" and r.get("time")]
        server = {"this_run": None, "all_time": None}
        try:
            server["all_time"] = tidy_results(client.results())
            if sessions:
                start = min(_dt.datetime.fromisoformat(r["time"]) for r in sessions)
                window = tidy_results(client.results(start=start)) or {}
                server["this_run"] = {"start_date": start.isoformat(timespec="seconds"),
                                      "hands_in_logs": len(hands),
                                      "matches_logs": window.get("hands") == len(hands), **window}
        except GTOWizardError as e:
            server["error"] = client.scrub(e)
        result = marked({
            "notice": NOTICE, "reading": READING, "decides": None,
            "hands": len(hands), "target_hands": int(gc["hands"]),
            "aivat": aivat(hands),
            "raw": _rate([float(h["winnings"]) for h in hands]),
            "server": server, "agent_args": agent, "bot_fixes": dict(bot.fixes),
            "segments": len(self.segments()),
            **{k: s[k] for k in ("checks", "showdowns", "fallbacks", "resumed", "lost",
                                 "unanswered_new_hands", "mock")}})
        base.write_json(self.dir, RESULT, result)
        a = result["aivat"]
        self.end(marked({"end": "benchmark played", "hands": len(hands),
                         "aivat_bb_per_100": a["bb_per_100"], "se": a["se"], "decides": None}))


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.gtowizard.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--engine", default=None, help="the search binary (default: "
                                                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--accept-terms", action="store_true",
                   help="GTO Wizard's terms are read and accepted (README.md, THE TERMS)")
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = BenchmarkJob(json.loads(text), a.checkpoint_dir, resume=a.resume,
                       engine=engine_binary(a.engine), config_text=text,
                       accept_terms=a.accept_terms)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except base.Stopped:
        return base.EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
