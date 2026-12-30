"""The reading of README.md here, once all machines have said ALL ITS ROWS ARE THERE.

    python3 read.py FOLDER [LAB_ROWS]      FOLDER: the machines' packs (machine-*.tar.xz), or their rows unpacked; LAB_ROWS: ../rows.tar.xz unpacked, for the evenings

Big blinds a hand, or bb/100 where it says so; one standard error by session, both strangers counting the same."""
import csv
import glob
import importlib.util
import os
import re
import sys
import tarfile
import tempfile
from collections import defaultdict
from statistics import mean

spec = importlib.util.spec_from_file_location("lab", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "read.py"))
lab = importlib.util.module_from_spec(spec)
spec.loader.exec_module(lab)
NAMES = {"a": "small", "b": "second"}


def whole(at):
    """The blocks that are whole, from all machines, in one folder."""
    out = tempfile.mkdtemp()
    for pack in sorted(glob.glob(os.path.join(at, "machine-*.tar.xz"))):
        with tarfile.open(pack) as t:
            t.extractall(os.path.join(out, os.path.basename(pack)), filter="data")
    one = tempfile.mkdtemp()
    for done in glob.glob(os.path.join(out if os.listdir(out) else at, "**", "*.done"), recursive=True):
        for f in glob.glob(done[:-5] + "-*"):
            to = os.path.join(one, os.path.basename(f))
            assert not os.path.exists(to), f"twice: {f}"
            os.symlink(os.path.abspath(f), to)
    return one


def plain(at):
    """By attacker and stranger: what he wins from the plain file in each session, over the deals of the strikes and the further ones."""
    deals = defaultdict(lambda: defaultdict(list))
    for f in glob.glob(os.path.join(at, "strikes-*-more.csv")) + glob.glob(os.path.join(at, "strikes-*-today.csv")):
        s = re.match("strikes-(.)-", os.path.basename(f))[1]
        for r in csv.DictReader(open(f)):
            deals[r["attacker"], s][int(r["session"])].append(float(r["with_file"]) / 6)
    return {(w, s): {k: mean(v) for k, v in x.items()} for (w, s), x in deals.items()}


def main(at, evenings=None):
    at = whole(at)
    x, won = lab.Strikes(at), plain(at)
    some = sorted({s for _, s in won})
    print("sessions:", {NAMES[s]: len(won["trap6", s]) for s in some})
    best = max(lab.ATTACKERS, key=lambda w: lab.both({s: list(won[w, s].values()) for s in some})[0])
    less = lambda w, among: lab.both({s: [v - won[w, s][k] for k, v in won[best, s].items()] for s in among})
    gaps = {w: (0.0, 0.0) if w == best else less(w, some) for w in lab.ATTACKERS}
    for w in lab.ATTACKERS:
        print(f"from the plain file: {w:9} {lab.show(lab.both({s: list(won[w, s].values()) for s in some}))}; behind {best}: {lab.show(gaps[w])}" + "".join(f", beside {NAMES[s]} {lab.show(less(w, [s]))}" for s in some if w != best))
    for form, way in lab.FORMS.items():
        print(f"{form}: struck after {mean(x.hands[way]):.0f} hands, open to {mean(x.open[way]):.1f} of 5")
        for w in lab.ATTACKERS:
            own = x.less((way, w), ("file", w))
            by = "".join(f", beside {NAMES[s]} {lab.show(lab.both({s: [v - x.won['file', w][s][k] for k, v in x.won[way, w][s].items()]}))}" for s in some)
            print(f"   {w:9} more than itself {lab.show(own)}{by}; worth {own[0] - gaps[w][0]:+.3f}; booked {lab.show(x.booked(way, w))} more")
    for a, b in (("fitted", "today"), ("trim", "today"), ("trim", "fitted")):
        print(f"{a} less {b}: " + ", ".join(f"{w} {lab.show(x.less((a, w), (b, w)))}" for w in lab.ATTACKERS))
    if evenings:
        lab.evenings(evenings, (x, gaps))


if __name__ == "__main__":
    main(*sys.argv[1:])
