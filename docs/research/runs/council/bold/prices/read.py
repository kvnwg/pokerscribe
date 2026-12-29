"""../safety/read.py with one way more, `fitted`, and with the notes after 100 hands. The same commands: choose, strikes, ahead, lone."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "safety"))
sys.dont_write_bytecode = True
me = sys.modules.pop("read", None)
import read as R    # noqa: E402  the safety worker's

if me is not None:
    sys.modules["read"] = me
R.WAYS = ["today", "agreed", "fitted", *(x for x in R.WAYS if x not in ("today", "agreed"))]
R.COUNTS = (*R.COUNTS, 100)

if __name__ == "__main__":
    getattr(R, sys.argv[1])(*sys.argv[2:])
