"""Stage 2 of docs/research/CAMERA.md: the camera path judged against the existing reader, paired.

    python tools/camera_eval.py run --seeds 1308101-1308112 --hands 13 --processes 4 --out DIR
    python tools/camera_eval.py report DIR [--prereg docs/research/runs/camera/stage2/prereg.json]
    python tools/camera_eval.py latency --pictures 150 --out DIR

`run` plays the self-test's games (tools/selftest.py: our demo table, the simulator's bots) and
reads every picture several times: once from the screen picture, as the self-test does, and once
through each camera profile (app/tests/camera_sim.py), each path with its own reader, tracker and
hand memory, as separate copies of the app would. The game follows the screen path's
instructions, so every camera read is paired with the screen read of the same picture: the same
deal, the same truth.

For each picture and each path, every field is scored right, UNKNOWN (below the confidence
threshold, or not read) or wrong (confident and wrong): hero cards, board cards, stacks, bets,
pot, button, whose turn and, on your turns, the amount to call (plus seats, in hand and
positions, reported). A frame the quality gate rejects is read by nothing: all its fields count
as UNKNOWN. On your turns, a rejected frame is followed by the next frames of the same table
(the watch loop reads again), up to three in all; the instruction from the first usable one is
compared with the screen path's. Every mismatch is saved with its two pictures.

`report` adds the jobs up and checks Stage 2's criteria against the pre-registered thresholds.
`latency` times each step in one quiet process (this container is a proxy; the M3 figure comes
from the Mac brief, docs/research/runs/camera/MAC_BRIEF.md).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import sys
import tempfile
import time
from collections import Counter, defaultdict
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from app.poker.calculator import pot_for_odds  # noqa: E402
from app.tests.camera_sim import CameraPath, load_profiles, profiles_sha256  # noqa: E402
from app.tests.demo_table import for_players, layouts, render  # noqa: E402
from tools.selftest import Run, Scribe, check_frame, close, match_seats, view_of  # noqa: E402

FIELDS = ["hero cards", "board cards", "stacks", "bets", "pot", "button", "whose turn", "to call"]
EXTRA_FIELDS = ["seats", "in hand", "positions"]
PROFILES = ["uvc-clean", "uvc-mjpeg", "phone-nominal", "phone-hard", "bad"]
HERO_TRIES = 3  # frames read on your turn before giving up on a rejected one


# ------------------------------------------------------------------ scoring
def _cards(fields, truth: List[str]) -> Tuple[int, int, int]:
    got = [f.value for f in fields if f.known]
    right = len({g for g in got if g in truth})
    wrong = sum(1 for g in got if g not in truth)
    return right, max(0, len(truth) - right - wrong), wrong


def score(res, h, view, meta, hero_turn: bool, unit: float) -> Dict[str, List[int]]:
    """Field -> [right, unknown, wrong] for one read of one picture. `res` None: the frame was
    rejected, so every field the picture has is UNKNOWN."""
    out: Dict[str, List[int]] = defaultdict(lambda: [0, 0, 0])

    def add(field: str, outcome: int, n: int = 1) -> None:
        out[field][outcome] += n

    play = view.phase_play
    n = len(h.seats)
    hero_in = play and not h.seats[0].folded and bool(view.hero_cards)
    if res is None:
        add("stacks", 1, n)
        add("seats", 1)
        if play:
            add("bets", 1, n)
            add("pot", 1)
            add("button", 1)
            add("whose turn", 1)
            add("in hand", 1, n - 1)
            add("positions", 1, n)
        if hero_in:
            add("hero cards", 1, len(view.hero_cards))
            add("board cards", 1, len(view.board))
        if hero_turn:
            add("to call", 1)
        return dict(out)
    st = res.state
    plates = meta["plates"]
    seat_of = match_seats(st, plates)
    found = set(seat_of.values())
    extra = len(st.players) > n or len(seat_of) < len([p for p in st.players if p.is_hero or p.anchor])
    add("seats", 2 if extra else (0 if len(found) == n else 1))
    by_seat = {i: st.players[k] for k, i in seat_of.items()}
    for i, s in enumerate(h.seats):
        p = by_seat.get(i)
        if p is None or not p.stack.known:
            add("stacks", 1)
        else:
            add("stacks", 0 if close(float(p.stack.value) / unit, s.stack) else 2)
        if not play:
            continue
        if p is None or not p.bet.known:
            add("bets", 1)
        else:
            add("bets", 0 if close(float(p.bet.value) / unit, s.bet) else 2)
        if p is None or not p.position.known:
            add("positions", 1)
        else:
            add("positions", 0 if p.position.value == h.position(i) else 2)
        if i != 0:
            if p is None or not p.in_hand.known:
                add("in hand", 1)
            else:
                add("in hand", 0 if bool(p.in_hand.value) != s.folded else 2)
    if play:
        btn = [i for i, p in by_seat.items() if p.position.known and p.position.value == "BTN"]
        add("button", 1 if not btn else (0 if btn == [h.button] else 2))
        pot = pot_for_odds(st)
        add("pot", 1 if pot is None else (0 if close(pot / unit, h.pot) else 2))
        lay = res.layout
        if lay.acting_seat is None:
            add("whose turn", 0 if view.acting is None else 1)
        else:
            cx, cy = lay.seats[lay.acting_seat].center
            seat = min(range(len(plates)), key=lambda k: (plates[k][0] - cx) ** 2 + (plates[k][1] - cy) ** 2)
            add("whose turn", 0 if seat == view.acting else 2)
    if hero_in:
        for field, fields, truth in (("hero cards", st.hero_cards, view.hero_cards),
                                     ("board cards", st.board, view.board)):
            r, u, w = _cards(fields, truth)
            add(field, 0, r)
            add(field, 1, u)
            add(field, 2, w)
    if hero_turn:
        true_call = min(max(0.0, h.current - h.seats[0].bet), h.seats[0].stack)
        if not st.to_call.known:
            add("to call", 1)
        else:
            add("to call", 0 if close(float(st.to_call.value) / unit, true_call) else 2)
    return dict(out)


def same_instruction(a, b) -> bool:
    if a is None or b is None:
        return False
    return a.action == b.action and (a.amount is None or b.amount is None or close(a.amount, b.amount))


def _merge(into: Dict[str, List[int]], add: Dict[str, List[int]]) -> None:
    for k, v in add.items():
        cur = into.setdefault(k, [0, 0, 0])
        for j in range(3):
            cur[j] += v[j]


# ------------------------------------------------------------------ the paired run
def read_confirmed(scribe: Scribe, img, view, h, hero_turn: bool, phase: str):
    """What tools/selftest.Run.frame does with a picture: read it; confirm unclear cards as the
    user would (on your turn, then read again); count the confirmations."""
    res, info, adv = scribe.read(img)
    n = 0
    if hero_turn and adv.action == "unknown" and adv.headline.startswith("CONFIRM"):
        n = scribe.confirm(res, view.hero_cards, view.board)
        res, info, adv = scribe.read(img)
    elif not hero_turn and any(not f.known and f.guess for f in res.state.hero_cards + res.state.board) \
            and phase == "play" and not h.seats[0].folded:
        n = scribe.confirm(res, view.hero_cards, view.board)
    return res, info, adv, n


class PairedRun(Run):
    def __init__(self, lay, seed: int, out: Optional[str], profiles: List[str], camera_seed: int):
        super().__init__(lay, seed, None, 0.0)
        self.seed = seed
        self.out = out
        self.profiles = profiles
        self.camera_seed = camera_seed
        self.cams: Dict[str, CameraPath] = {}
        self.scribes = {p: Scribe(tempfile.mkdtemp(prefix=f"camera-eval-{p}-")) for p in profiles}
        self.fields = {p: {} for p in ["screen"] + profiles}  # every picture, rejected = UNKNOWN
        self.fields_usable = {p: {} for p in profiles}  # the camera's usable frames only
        self.screen_on_usable = {p: {} for p in profiles}  # the screen path on those same pictures
        self.counts = {p: Counter() for p in ["screen"] + profiles}
        self.quality: Dict[str, List[list]] = {p: [] for p in profiles}
        self.latency: Dict[str, Dict[str, List[float]]] = {p: defaultdict(list) for p in ["screen"] + profiles}
        self.mismatches: List[dict] = []

    def _cam(self, p: str, img) -> CameraPath:
        if p not in self.cams:
            h, w = img.shape[:2]
            self.cams[p] = CameraPath(load_profiles()[p], self.camera_seed, (w, h))
        return self.cams[p]

    def _camera_read(self, p: str, img, hero_turn: bool):
        """(the flat table picture or None, the NormalizedFrame, frames tried)."""
        cam = self._cam(p, img)
        tries = HERO_TRIES if hero_turn else 1
        nf = None
        for k in range(tries):
            got, nf, _shot = cam.read(img)
            self.latency[p]["normalize"].append(sum(v for key, v in nf.timings.items() if key != "capture"))
            q = nf.quality
            self.quality[p].append([round(q.blur, 3), round(q.glare, 4), round(q.exposure, 4), round(q.residual, 3),
                                    int(nf.usable), int(k > 0)])
            if got is not None:
                return got, nf, k + 1
            for r in nf.reasons:
                self.counts[p][f"rejected: {r}"] += 1
        return None, nf, tries

    def frame(self, h, acting, phase: str = "play", shown: bool = False, must: bool = False):
        view = view_of(h, acting, self.table.hand_no, self.lay, phase, shown)
        view.phase_play = phase == "play"
        img, meta = render(view, self.lay)
        hero_turn = acting == 0
        u = self.lay.unit
        t0 = time.perf_counter()
        res, info, adv, n = read_confirmed(self.scribe, img, view, h, hero_turn, phase)
        self.latency["screen"]["read"].append(time.perf_counter() - t0)
        self.rep.c["cards confirmed"] += n
        check_frame(self.rep, img, meta, h, view, res, info, adv, hero_turn)
        sc = score(res, h, view, meta, hero_turn, u)
        _merge(self.fields["screen"], sc)
        self.counts["screen"]["pictures"] += 1
        self.counts["screen"]["confirmed"] += n
        for p in self.profiles:
            c = self.counts[p]
            c["pictures"] += 1
            got, nf, tries = self._camera_read(p, img, hero_turn)
            first_ok = got is not None and tries == 1
            if not first_ok:
                c["rejected"] += 1
            if got is None:
                _merge(self.fields[p], score(None, h, view, meta, hero_turn, u))
                cres = cadv = None
            else:
                t0 = time.perf_counter()
                cres, cinfo, cadv, cn = read_confirmed(self.scribes[p], got, view, h, hero_turn, phase)
                self.latency[p]["read"].append(time.perf_counter() - t0)
                c["confirmed"] += cn
                csc = score(cres, h, view, meta, hero_turn, u)
                if first_ok:
                    _merge(self.fields[p], csc)
                    _merge(self.fields_usable[p], csc)
                    _merge(self.screen_on_usable[p], sc)
                else:  # your turn, read from a later frame: the first frame's fields were not read
                    _merge(self.fields[p], score(None, h, view, meta, hero_turn, u))
            if hero_turn:
                c["decisions"] += 1
                if got is None:
                    c["hero frames rejected"] += 1
                if same_instruction(cadv, adv):
                    c["same as screen"] += 1
                else:
                    self._mismatch(p, img, got, adv, cadv, view)
        return img, adv

    def _mismatch(self, p, img, got, adv, cadv, view) -> None:
        item = {"profile": p, "layout": self.lay.name, "seed": self.seed, "hand": view.hand_no,
                "screen": adv.headline if adv else None, "camera": cadv.headline if cadv else "frame rejected",
                "camera_reason": cadv.reason if cadv else None}
        if self.out:
            d = os.path.join(self.out, "mismatches", p)
            os.makedirs(d, exist_ok=True)
            k = len(os.listdir(d)) // 2
            base = os.path.join(d, f"{self.lay.name}_{self.seed}_{k:03d}")
            cv2.imwrite(base + "_screen.png", img)
            if got is not None:
                cv2.imwrite(base + "_camera.png", got)
            else:
                cv2.imwrite(base + "_camera.png", np.zeros((8, 8, 3), np.uint8))
            item["pictures"] = [os.path.basename(base) + "_screen.png", os.path.basename(base) + "_camera.png"]
        self.mismatches.append(item)


def run_job(job: dict) -> dict:
    lay = for_players(layouts()[job["layout"]], job.get("players", 6))
    out = job.get("out")
    t0 = time.time()
    r = PairedRun(lay, job["seed"], out, job["profiles"], job["camera_seed"])
    r.go(job["hands"])
    res = {"layout": job["layout"], "seed": job["seed"], "camera_seed": job["camera_seed"], "hands": job["hands"],
           "players": job.get("players", 6), "seconds": round(time.time() - t0, 1),
           "fields": r.fields, "fields_usable": r.fields_usable, "screen_on_usable": r.screen_on_usable,
           "counts": {p: dict(c) for p, c in r.counts.items()},
           "selftest": dict(r.rep.c), "quality": r.quality,
           "latency": {p: {k: [round(x, 5) for x in v] for k, v in d.items()} for p, d in r.latency.items()},
           "mismatches": r.mismatches}
    if out:
        os.makedirs(os.path.join(out, "jobs"), exist_ok=True)
        with open(os.path.join(out, "jobs", f"{job['layout']}_{job['seed']}.json"), "w") as fh:
            json.dump(res, fh)
    return res


def _seeds(text: str) -> List[int]:
    out = []
    for part in text.split(","):
        if "-" in part:
            a, b = part.split("-")
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def cmd_run(args) -> None:
    lays = args.layouts.split(",") if args.layouts else list(layouts())
    seeds = _seeds(args.seeds)
    if len(seeds) < len(lays):
        raise SystemExit("one seed per layout at least")
    profiles = args.profiles.split(",")
    for p in profiles:
        load_profiles()[p]
    jobs = []
    k = 0
    for rep in range(len(seeds) // len(lays)):
        for name in lays:
            s = seeds[k]
            k += 1
            jobs.append({"layout": name, "seed": s, "camera_seed": s, "hands": args.hands, "profiles": profiles,
                         "out": args.out, "players": 6})
    os.makedirs(args.out, exist_ok=True)
    done = {f for f in os.listdir(os.path.join(args.out, "jobs"))} if os.path.isdir(os.path.join(args.out, "jobs")) \
        else set()
    todo = [j for j in jobs if f"{j['layout']}_{j['seed']}.json" not in done]
    with open(os.path.join(args.out, "run.json"), "w") as fh:
        json.dump({"jobs": jobs, "profiles_sha256": profiles_sha256(), "argv": sys.argv[1:]}, fh, indent=1)
    print(f"{len(jobs)} jobs, {len(todo)} to run, {args.processes} processes", flush=True)
    if args.processes <= 1:
        for j in todo:
            r = run_job(j)
            print(f"{j['layout']} seed {j['seed']}: {r['counts']['screen'].get('pictures', 0)} pictures, "
                  f"{r['seconds']} s", flush=True)
        return
    import multiprocessing as mp

    with mp.get_context("spawn").Pool(args.processes, maxtasksperchild=1) as pool:
        for r in pool.imap_unordered(run_job, todo):
            print(f"{r['layout']} seed {r['seed']}: {r['counts']['screen'].get('pictures', 0)} pictures, "
                  f"{r['seconds']} s", flush=True)


# ------------------------------------------------------------------ the report
def _load_jobs(folder: str) -> List[dict]:
    d = os.path.join(folder, "jobs")
    return [json.load(open(os.path.join(d, f))) for f in sorted(os.listdir(d)) if f.endswith(".json")]


def _rate(v: List[int], k: int) -> float:
    n = sum(v)
    return v[k] / n if n else 0.0


def _pct(x: float) -> str:
    return f"{100 * x:.2f}%"


def _p(xs, q) -> float:
    return float(np.percentile(xs, q)) if len(xs) else float("nan")


def aggregate(jobs: List[dict]) -> dict:
    agg = {"fields": {}, "fields_usable": {}, "screen_on_usable": {}, "counts": {}, "quality": defaultdict(list),
           "latency": defaultdict(lambda: defaultdict(list)), "mismatches": [], "by_layout": defaultdict(dict),
           "selftest": Counter()}
    for j in jobs:
        for key in ("fields", "fields_usable", "screen_on_usable"):
            for p, f in j[key].items():
                _merge(agg[key].setdefault(p, {}), f)
        for p, c in j["counts"].items():
            agg["counts"].setdefault(p, Counter()).update(c)
        for p, q in j["quality"].items():
            agg["quality"][p].extend(q)
        for p, d in j["latency"].items():
            for k, v in d.items():
                agg["latency"][p][k].extend(v)
        agg["mismatches"].extend(j["mismatches"])
        agg["selftest"].update(j["selftest"])
        for p, f in j["fields"].items():
            _merge(agg["by_layout"][j["layout"]].setdefault(p, {}), f)
    return agg


def check(agg: dict, prereg: dict) -> List[dict]:
    """Each criterion: name, profile, field, value, threshold, passed (None: reported only)."""
    th = prereg["thresholds"]
    out = []
    screen = agg["fields"]["screen"]
    pictures = agg["counts"]["screen"]["pictures"]
    for p in th["gated_profiles"]:
        cam = agg["fields"].get(p)
        if cam is None:
            continue
        out.append({"criterion": "pictures", "profile": p, "field": "", "value": pictures,
                    "threshold": f">= {th['min_pictures']}", "passed": pictures >= th["min_pictures"]})
        for field in FIELDS:
            if field not in screen:
                continue
            dw = _rate(cam[field], 2) - _rate(screen[field], 2)
            out.append({"criterion": "1 wrong rate, camera - screen", "profile": p, "field": field,
                        "value": f"{100 * dw:+.3f} pp", "threshold": f"<= +{th['max_extra_wrong_pp']} pp",
                        "passed": dw <= th["max_extra_wrong_pp"] / 100 + 1e-12})
            dr = _rate(screen[field], 0) - _rate(cam[field], 0)
            lim = th["max_right_drop_pp"][p]
            out.append({"criterion": "2 right rate, screen - camera", "profile": p, "field": field,
                        "value": f"{100 * dr:+.3f} pp", "threshold": f"<= {lim} pp",
                        "passed": dr <= lim / 100 + 1e-12})
        c = agg["counts"][p]
        share = c["same as screen"] / c["decisions"] if c["decisions"] else 0.0
        lim = th["min_same_instruction"][p]
        out.append({"criterion": "3 same instruction as the screen path", "profile": p, "field": "",
                    "value": f"{c['same as screen']}/{c['decisions']} ({_pct(share)})", "threshold": f">= {_pct(lim)}",
                    "passed": share >= lim})
    for p in th.get("reported_profiles", []):
        cam = agg["fields"].get(p)
        if cam is None:
            continue
        for field in FIELDS:
            if field in screen:
                out.append({"criterion": "1 wrong rate, camera - screen (reported)", "profile": p, "field": field,
                            "value": f"{100 * (_rate(cam[field], 2) - _rate(screen[field], 2)):+.3f} pp",
                            "threshold": "", "passed": None})
                out.append({"criterion": "2 right rate, screen - camera (reported)", "profile": p, "field": field,
                            "value": f"{100 * (_rate(screen[field], 0) - _rate(cam[field], 0)):+.3f} pp",
                            "threshold": "", "passed": None})
        c = agg["counts"][p]
        if c.get("decisions"):
            out.append({"criterion": "3 same instruction (reported)", "profile": p, "field": "",
                        "value": f"{c['same as screen']}/{c['decisions']}", "threshold": "", "passed": None})
    g = th["gate"]
    for p, lim, kind in ((g["nominal_profile"], g["max_rejected_nominal"], "<="),
                         (g["bad_profile"], g["min_rejected_bad"], ">=")):
        c = agg["counts"].get(p)
        if not c:
            continue
        share = c["rejected"] / c["pictures"] if c["pictures"] else 0.0
        ok = share <= lim if kind == "<=" else share >= lim
        out.append({"criterion": "4 quality gate rejections", "profile": p, "field": "",
                    "value": f"{c['rejected']}/{c['pictures']} ({_pct(share)})", "threshold": f"{kind} {_pct(lim)}",
                    "passed": ok})
    for p in (g["nominal_profile"], g["bad_profile"]):
        cam = agg["fields_usable"].get(p)
        if not cam:
            continue
        scr = agg["screen_on_usable"][p]
        for field in FIELDS:
            if field in scr and sum(scr[field]):
                dw = _rate(cam[field], 2) - _rate(scr[field], 2)
                gated = p == g["nominal_profile"]
                out.append({"criterion": "4 on the frames passed, criterion 1", "profile": p, "field": field,
                            "value": f"{100 * dw:+.3f} pp ({cam[field][2]} wrong of {sum(cam[field])})",
                            "threshold": f"<= +{th['max_extra_wrong_pp']} pp",
                            "passed": (dw <= th["max_extra_wrong_pp"] / 100 + 1e-12) if gated else None})
    return out


def cmd_report(args) -> None:
    jobs = _load_jobs(args.folder)
    agg = aggregate(jobs)
    prereg = json.load(open(args.prereg)) if args.prereg else None
    lines = [f"# Camera path against the screen path: {len(jobs)} jobs", ""]
    pictures = agg["counts"]["screen"]["pictures"]
    lines.append(f"{pictures} table pictures, {agg['counts']['screen'].get('decisions', 0) or agg['selftest']['decisions']} "
                 f"of your decisions. Layouts: {', '.join(sorted(agg['by_layout']))}.")
    lines.append("")
    paths = ["screen"] + [p for p in PROFILES if p in agg["fields"]]
    lines.append("## Per field: right / UNKNOWN / wrong (every picture; a rejected frame counts as UNKNOWN)")
    lines.append("")
    lines.append("| Field | " + " | ".join(paths) + " |")
    lines.append("| --- |" + " --- |" * len(paths))
    for field in FIELDS + EXTRA_FIELDS:
        row = [field]
        for p in paths:
            v = agg["fields"][p].get(field)
            row.append("" if not v else f"{_pct(_rate(v, 0))} / {_pct(_rate(v, 1))} / {_pct(_rate(v, 2))} ({v[2]})")
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    lines.append("## Instructions, confirmations and the quality gate")
    lines.append("")
    lines.append("| Path | Your decisions | Same as the screen path | Hero frames rejected (3 tries) | "
                 "Frames rejected | Reasons | Cards confirmed |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- |")
    st = agg["selftest"]
    lines.append(f"| screen | {st['decisions']} | (same as the true table: {st['same instruction']}) | | | | "
                 f"{agg['counts']['screen'].get('confirmed', 0)} |")
    for p in paths[1:]:
        c = agg["counts"][p]
        reasons = ", ".join(f"{k[len('rejected: '):]} {v}" for k, v in sorted(c.items()) if k.startswith("rejected: "))
        lines.append(f"| {p} | {c.get('decisions', 0)} | {c.get('same as screen', 0)} | {c.get('hero frames rejected', 0)} "
                     f"| {c.get('rejected', 0)}/{c['pictures']} | {reasons} | {c.get('confirmed', 0)} |")
    lines.append("")
    lines.append("## Image quality (every frame shot)")
    lines.append("")
    lines.append("| Profile | Frames | Blur p50 / p95 / max (px) | Glare share p95 / max | Exposure p5 / p50 | "
                 "Corner residual (px) |")
    lines.append("| --- | --- | --- | --- | --- | --- |")
    for p in paths[1:]:
        q = np.array(agg["quality"][p], dtype=float)
        if not len(q):
            continue
        lines.append(f"| {p} | {len(q)} | {_p(q[:, 0], 50):.2f} / {_p(q[:, 0], 95):.2f} / {q[:, 0].max():.2f} | "
                     f"{_p(q[:, 1], 95):.3f} / {q[:, 1].max():.3f} | {_p(q[:, 2], 5):.3f} / {_p(q[:, 2], 50):.3f} | "
                     f"{_p(q[:, 3], 50):.3f} |")
    lines.append("")
    if prereg:
        lines.append("## Criteria (pre-registered thresholds)")
        lines.append("")
        lines.append("| Criterion | Profile | Field | Value | Threshold | Result |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        res = check(agg, prereg)
        for r in res:
            verdict = "reported" if r["passed"] is None else ("pass" if r["passed"] else "**FAIL**")
            lines.append(f"| {r['criterion']} | {r['profile']} | {r['field']} | {r['value']} | {r['threshold']} | "
                         f"{verdict} |")
        failed = [r for r in res if r["passed"] is False]
        lines.append("")
        lines.append(f"**{len(failed)} gated checks failed** of {sum(1 for r in res if r['passed'] is not None)}.")
        lines.append("")
    if agg["mismatches"]:
        lines.append("## Instruction mismatches (each saved with its two pictures)")
        lines.append("")
        for m in agg["mismatches"][:60]:
            pics = ", ".join(m.get("pictures", []))
            lines.append(f"- {m['profile']}, {m['layout']} hand {m['hand']}: screen {m['screen']}, camera {m['camera']}"
                         + (f" ({m['camera_reason']})" if m.get("camera_reason") else "") + (f" [{pics}]" if pics else ""))
        lines.append("")
    lines.append("## By layout: wrong per field (screen / each profile)")
    lines.append("")
    lines.append("| Layout | Field | " + " | ".join(paths) + " |")
    lines.append("| --- | --- |" + " --- |" * len(paths))
    for name in sorted(agg["by_layout"]):
        d = agg["by_layout"][name]
        for field in FIELDS + EXTRA_FIELDS:
            vals = [d.get(p, {}).get(field) for p in paths]
            if not any(v and v[2] for v in vals):
                continue
            lines.append(f"| {name} | {field} | " + " | ".join("" if not v else f"{v[2]}/{sum(v)}" for v in vals) + " |")
    text = "\n".join(lines) + "\n"
    if args.write:
        with open(args.write, "w") as fh:
            fh.write(text)
    print(text)


# ------------------------------------------------------------------ latency
def cmd_latency(args) -> None:
    """Each step timed in one process: the screen path (read: recognizer, tracker, hand memory,
    advice) and the camera path (capture from the in-memory backend, normalisation: warp, tone
    table and quality; then the same read). mss is timed on this machine's display if there is
    one (Xvfb here), as the screen path's capture."""
    from app.capture import ScreenGrabber, list_screens
    from app.capture.camera import ArrayBackend, CameraSource
    from app.capture.normalize import FrameNormalizer
    from app.tests.camera_sim import CameraRig

    lay = layouts()[args.layout]
    run = Run(lay, args.seed, None, 0.0)
    pictures = []
    orig = run.frame

    def grab(h, acting, phase="play", shown=False, must=False):
        view = view_of(h, acting, run.table.hand_no, lay, phase, shown)
        view.phase_play = phase == "play"
        pictures.append((render(view, lay)[0], view, h, acting == 0, phase))
        return orig(h, acting, phase, shown, must)

    run.frame = grab
    while len(pictures) < args.pictures:
        run.play_hand()
    pictures = pictures[:args.pictures]
    out = {"layout": args.layout, "pictures": len(pictures), "machine": os.uname().machine,
           "cpus": os.cpu_count(), "steps": {}}
    timings: Dict[str, List[float]] = defaultdict(list)
    scribe = Scribe(tempfile.mkdtemp(prefix="camera-latency-screen-"))
    for img, view, h, hero, phase in pictures:
        t0 = time.perf_counter()
        scribe.read(img)
        timings["screen: read (recognizer, tracker, advice)"].append(time.perf_counter() - t0)
    screens = list_screens()
    if screens:
        g = ScreenGrabber()
        s = screens[0]
        from app.capture.grabber import Region

        reg = Region(s.left, s.top, min(s.width, lay.width), min(s.height, lay.height))
        for _ in range(len(pictures)):
            t0 = time.perf_counter()
            g.grab(reg)
            timings["screen: capture (mss, this display)"].append(time.perf_counter() - t0)
    for p in args.profiles.split(","):
        h0, w0 = pictures[0][0].shape[:2]
        rig = CameraRig(load_profiles()[p], args.seed, (w0, h0))
        cal = rig.calibrate()
        backend = ArrayBackend()
        src = CameraSource(backend, FrameNormalizer(cal))
        cs = Scribe(tempfile.mkdtemp(prefix=f"camera-latency-{p}-"))
        shots = [rig.shoot(img, k).frame for k, (img, *_rest) in enumerate(pictures)]
        out.setdefault("frame_sizes", {})[p] = list(shots[0].shape[1::-1])
        for (img, view, h, hero, phase), frame in zip(pictures, shots):
            backend.push(frame)
            t0 = time.perf_counter()
            nf = src.grab()
            t1 = time.perf_counter()
            timings[f"{p}: capture + normalise"].append(t1 - t0)
            timings[f"{p}: normalise: warp"].append(nf.timings["warp"])
            timings[f"{p}: normalise: tone table"].append(nf.timings["tone"])
            timings[f"{p}: normalise: quality"].append(nf.timings["quality"])
            x, y, w, hh = rig.table_rect
            flat = nf.image[y:y + hh, x:x + w]
            t2 = time.perf_counter()
            cs.read(flat)
            t3 = time.perf_counter()
            timings[f"{p}: read (recognizer, tracker, advice)"].append(t3 - t2)
            timings[f"{p}: frame to instruction"].append(t3 - t0)
    for k, v in timings.items():
        out["steps"][k] = {"n": len(v), "p50_ms": round(1000 * _p(v, 50), 1), "p95_ms": round(1000 * _p(v, 95), 1)}
    if args.out:
        os.makedirs(args.out, exist_ok=True)
        with open(os.path.join(args.out, f"latency_{args.layout}.json"), "w") as fh:
            json.dump(out, fh, indent=1)
    print(f"{out['pictures']} pictures of {args.layout}, {out['machine']}, {out['cpus']} CPUs")
    for k, v in out["steps"].items():
        print(f"  {k:52s} p50 {v['p50_ms']:8.1f} ms   p95 {v['p95_ms']:8.1f} ms   (n {v['n']})")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--layouts", default="")
    r.add_argument("--seeds", required=True, help="e.g. 1308101-1308124: one job per (layout, seed), in order")
    r.add_argument("--hands", type=int, default=13)
    r.add_argument("--profiles", default=",".join(PROFILES))
    r.add_argument("--processes", type=int, default=4)
    r.add_argument("--out", required=True)
    rp = sub.add_parser("report")
    rp.add_argument("folder")
    rp.add_argument("--prereg", default=None)
    rp.add_argument("--write", default=None)
    la = sub.add_parser("latency")
    la.add_argument("--layout", default="wireframe")
    la.add_argument("--seed", type=int, default=1)
    la.add_argument("--pictures", type=int, default=150)
    la.add_argument("--profiles", default="uvc-clean,uvc-mjpeg,phone-nominal,phone-hard")
    la.add_argument("--out", default=None)
    args = ap.parse_args()
    {"run": cmd_run, "report": cmd_report, "latency": cmd_latency}[args.cmd](args)


if __name__ == "__main__":
    main()
