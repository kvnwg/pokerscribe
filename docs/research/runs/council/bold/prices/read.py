"""../safety/read.py with more ways (ways.txt). The same commands: choose, strikes, ahead, lone.
And `late ODDS N`: as choose, but only after 100 hands."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "safety"))
sys.dont_write_bytecode = True
me = sys.modules.pop("read", None)
import read as R    # noqa: E402  the safety worker's

if me is not None:
    sys.modules["read"] = me
NEW = ["today", "agreed", "fitted", "averagefitted", "todayfitted", "agreedtwo", "fittedtwo"]
R.WAYS = [*NEW, *(x for x in R.WAYS if x not in NEW)]


def late(path, n):
    was, R.COUNTS = R.COUNTS, (100,)        # the odds are told after every hand, so the early counts must not be looked at
    R.choose(path, n)
    R.COUNTS = was


R.late = late

if __name__ == "__main__":
    getattr(R, sys.argv[1])(*sys.argv[2:])
