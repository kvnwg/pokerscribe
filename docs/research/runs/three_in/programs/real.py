"""The real files for ../README.md, part 3, checked by the exams' own kit (sha256s and card tables from ../../exam/braver/settings.json).

    python3 real.py            checks five, second and small, makes the card tables that are missing, and prints FILE=, SECOND=, SMALL= for real.sh
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXAM = os.path.join(HERE, "..", "..", "exam")
spec = importlib.util.spec_from_file_location("three_in_kit", os.path.join(EXAM, "thinker", "kit", "kit.py"))
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)
K.say = lambda text: print(text, file=sys.stderr)
with open(os.path.join(EXAM, "braver", "settings.json"), encoding="utf-8") as f:
    cfg = json.load(f)
bins = os.environ.get("BIN") or os.path.join(K.ROOT, "engine", "target", "release")
os.makedirs(K.work(), exist_ok=True)
for word, name in (("FILE", "five"), ("SECOND", "second"), ("SMALL", "small")):
    try:
        K.ready(cfg, name, bins)
    except K.Waits as e:
        sys.exit(f"NOT STARTED: {e}")
    print("{}='{}?tables={}&read={}&map=1'".format(word, *K.place_of(cfg, name), cfg["read" if name == "five" else "strangers read"]))
