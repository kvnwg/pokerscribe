"""How well and how fast Claude reads our demo tables, per model and setting.

The self-test plays a few hands on each layout and keeps every picture of your turn (the
moments the app asks Claude), with what is truly on it. Each picture is then sent to Claude
once per setting, and every value Claude sends back is compared with the truth: right, wrong,
missed (null where something is printed) or made up (a value where nothing is printed). Then
the same, after the checks against the local read (app/recognition/relations.py): how many
wrong values are left for the advice, and how many became UNKNOWN instead.

Only our own demo pictures are sent (app/tests/demo_table.py), never a screenshot.

    ANTHROPIC_API_KEY=... python tools/claude_reader_bench.py
    python tools/claude_reader_bench.py --settings claude-opus-5-5:low,claude-haiku-5-5:low --hands 3
    python tools/claude_reader_bench.py --settings claude-opus-5-5:low:fast,claude-opus-5-5:low:1280

A setting is model[:effort][:fast][:longest side in px]. --dry-run makes the pictures and
checks the comparison with the true stand-in, without sending anything.
"""
from __future__ import annotations

import argparse
import os
import statistics
import sys
import time
from collections import Counter
from typing import Dict, List

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.ai.base import AIError  # noqa: E402
from app.ai.table_reader import MAX_SIDE, ClaudeTableReader, to_read  # noqa: E402
from app.recognition.relations import settle  # noqa: E402
from app.recognition.table_model import from_local  # noqa: E402
from app.tests.demo_table import for_players, layouts  # noqa: E402
from tools.claude_standin import Recorder, mistakes  # noqa: E402
from tools.selftest import Run  # noqa: E402

# $ per million tokens, input and output (the API's list prices, 3 Nov 2026)
PRICES = {"claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0), "claude-haiku-5-5": (0.10, 0.50)}
DEFAULT_LAYOUTS = "green,tags,wide,avatars,lvtext"


def pictures(names: List[str], hands: int, seed: int, players: int):
    """(layout name, picture, true answer) for every one of your turns."""
    out = []
    lays = layouts()
    for name in names:
        lay = for_players(lays[name], players)
        if lay is None:
            continue
        rec = Recorder(lay)
        Run(lay, seed, None, 0.0, players, claude=rec).go(hands)
        out.extend((name, img, truth) for img, truth in rec.pictures)
    return out


def parse_setting(text: str):
    parts = text.split(":")
    model, effort, fast, side = parts[0], "low", False, MAX_SIDE
    for p in parts[1:]:
        if p == "fast":
            fast = True
        elif p.isdigit():
            side = int(p)
        elif p:
            effort = p
    return model, effort, fast, side


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--settings", default="claude-opus-5-5:low,claude-sonnet-5-5:low,claude-haiku-5-5:low")
    ap.add_argument("--layouts", default=DEFAULT_LAYOUTS)
    ap.add_argument("--hands", type=int, default=4, help="hands played per layout to collect pictures")
    ap.add_argument("--seed", type=int, default=3)
    ap.add_argument("--players", type=int, default=6)
    ap.add_argument("--dry-run", action="store_true", help="send nothing: compare the true stand-in with itself")
    args = ap.parse_args()
    key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not key and not args.dry_run:
        sys.exit("Set ANTHROPIC_API_KEY (or use --dry-run).")

    import tempfile

    from app.recognition.recognizer import TableRecognizer
    from app.vision.card_recognizer import CardRecognizer
    from app.vision.ocr import FallbackOcr

    t0 = time.time()
    pics = pictures(args.layouts.split(","), args.hands, args.seed, args.players)
    local_reader = TableRecognizer(CardRecognizer(tempfile.mkdtemp(prefix="bench-cards-"), 0.70), FallbackOcr("auto"), 0.70)
    local_reads = [from_local(local_reader.recognize(img)) for _, img, _ in pics]
    print(f"{len(pics)} pictures of your turn from {args.layouts} ({time.time() - t0:.0f} s)\n")

    for setting in args.settings.split(","):
        model, effort, fast, side = parse_setting(setting)
        reader = ClaudeTableReader(key or "dry-run", model, effort, fast, max_side=side, timeout=60.0)
        tally: Dict[str, List[int]] = {}
        after = Counter()
        secs, tok_in, tok_out, failed = [], [], [], 0
        for (name, img, truth), local in zip(pics, local_reads):
            h, w = img.shape[:2]
            true_read = to_read(truth, (w, h))
            if args.dry_run:
                got = true_read
            else:
                try:
                    r = reader.read(img)
                except AIError as exc:
                    failed += 1
                    print(f"   {name}: {exc}")
                    continue
                got = r.read
                secs.append(r.seconds)
                tok_in.append(r.input_tokens or 0)
                tok_out.append(r.output_tokens or 0)
            for kind, row in mistakes(got, true_read).items():
                t = tally.setdefault(kind, [0, 0, 0, 0])
                for k in range(4):
                    t[k] += row[k]
            # after the checks against the local read: what reaches the advice
            settled = settle(got, local).read
            for kind, row in mistakes(_known_only(settled), true_read).items():
                after[f"{kind} wrong"] += row[1]
                after["unknown"] += row[2]
        print(f"== {setting}: {len(pics) - failed} read, {failed} failed")
        if secs:
            q = sorted(secs)
            p_in, p_out = PRICES.get(model, (0.0, 0.0))
            cost = (statistics.mean(tok_in) * p_in + statistics.mean(tok_out) * p_out) / 1e6 * (2 if fast else 1)
            print(f"   seconds per read: p50 {q[len(q) // 2]:.2f}, p90 {q[int(0.9 * (len(q) - 1))]:.2f}, "
                  f"max {q[-1]:.2f}; tokens in {statistics.mean(tok_in):.0f}, out {statistics.mean(tok_out):.0f}; "
                  f"about ${cost:.4f} a read")
        total = [sum(r[k] for r in tally.values()) for k in range(4)]
        print(f"   Claude alone: {total[0]} right, {total[1]} wrong, {total[2]} missed, {total[3]} made up")
        for kind in sorted(tally):
            right, wrong, missed, made = tally[kind]
            if wrong or missed or made:
                print(f"      {kind}: {right} right, {wrong} wrong, {missed} missed, {made} made up")
        wrong_after = sum(v for k, v in after.items() if k.endswith(" wrong"))
        print(f"   after the checks: {wrong_after} wrong values reach the advice, {after['unknown']} UNKNOWN")
        for k in sorted(k for k in after if k.endswith(" wrong") and after[k]):
            print(f"      {k}: {after[k]}")
        print()


def _known_only(read):
    """What the advice would see: values below the threshold count as not read."""
    import copy

    from app.recognition.table_model import Val

    out = copy.deepcopy(read)
    for path in out.paths():
        v = out.get(path)
        if v.known and v.conf < 0.70:
            out.put(path, Val(None, v.conf))
    if out.buttons_conf < 0.70:
        out.buttons = []
    return out


if __name__ == "__main__":
    main()
