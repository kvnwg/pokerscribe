"""Static OCR fixtures: synthetic tables saved as PNG with their annotated truth (truth.json).

    python vision/bench/make_fixtures.py

Writes vision/tests/fixtures/<name>/{table.png,truth.json}. Each table is drawn by our own
demo table (app/tests/demo_table.py) from a fixed state: invented names, no site branding,
nothing captured from a poker client. The tests read the saved PNGs, so a font change on the
machine that runs them doesn't change the picture. Regenerate only on purpose, and say why in
the commit.

cad_decimal_flop: round player pictures with card backs, amounts in Canadian dollars with
cents ("C$9.70"), "Total Pot" over the board plus the pot by the chips, a three-card board, the
dealer disc, your seat without cards (between hands or folded).
cad_decimal_preflop: the same look before the flop: your two cards, the blinds and a raise in
cents in front of the players, the seat acting.
"""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "vision")]

import cv2  # noqa: E402

from app.tests.demo_table import Layout, SeatView, TableView, layouts, render  # noqa: E402
from vision.bench.corpus import truth_of  # noqa: E402

OUT = ROOT / "vision" / "tests" / "fixtures"
NAMES = ["You", "Harbor77", "Lindqvist", "Mapleleaf9", "Orrin_K", "Tamsin"]


def cad_layout() -> Layout:
    return replace(layouts()["avatars"], name="cad_decimal", currency="C$", amount_fmt="prefix", unit=1,
                   pot_mode="total", hand_strength=False, top_bar=False, question_slots=False, level="none",
                   pre_actions=False, background=(28, 28, 30), felt=(40, 120, 60))


def fixtures():
    lay = cad_layout()
    stacks = [9.80, 9.38, 7.31, 9.70, 8.74, 10.00]
    flop = TableView([SeatView(n, s, 0.0, has_cards=i not in (0, 5)) for i, (n, s) in enumerate(zip(NAMES, stacks))],
                     [], ["Jd", "8h", "Jc"], 0.81, 3, None, [], hand_no=0)
    bets = [0.0, 0.05, 0.10, 0.30, 0.0, 0.0]
    pre = TableView([SeatView(n, round(s - b, 2), b, has_cards=i != 5)
                     for i, (n, s, b) in enumerate(zip(NAMES, stacks, bets))],
                    ["Qs", "Td"], [], 0.0, 0, 4, [], hand_no=0)
    yield "cad_decimal_flop", flop, lay
    yield "cad_decimal_preflop", pre, lay


def main() -> int:
    for name, view, lay in fixtures():
        img, meta = render(view, lay)
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        cv2.imwrite(str(d / "table.png"), img)
        truth = truth_of(view, lay, meta)
        truth["source"] = {"kind": "synthetic", "generator": "vision/bench/make_fixtures.py", "fixture": name}
        (d / "truth.json").write_text(json.dumps(truth, indent=1) + "\n")
        print(d)
    return 0


if __name__ == "__main__":
    sys.exit(main())
