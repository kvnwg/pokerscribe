"""What two attackers win from five open councils, with the plain average and with the picked say (safe.sh, step 4 of PLAN.md).

    python3 safe.py DIR ...        a folder of safe.sh for each way of acting weak

Big blinds a hand more than five plain files lose to the better of the two attackers on the same deals. The arithmetic is that of ../room_safety/read.py.
"""

import importlib.util
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("room_safety_read", HERE.parent / "room_safety" / "read.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

COUNCILS = 5


def more(x, y):
    """What the second council loses more a hand than the first, with the same notes on the same deals: slot by slot."""
    return R.P.gain([{k: (y[k][0] - x[k][0], x[k][1], math.hypot(x[k][2], y[k][2])) for k in x}])


def read(folder, price=0.15):
    told, (base, behind) = R.P.councils(f"{folder}/odds_small1.txt"), R.plain(folder)
    print(f"{Path(folder).name}: an open hand costs {price * COUNCILS:.2f} big blinds against five councils")
    out = {}
    for attacker in R.ATTACKERS:
        rows = {}
        for who in ("average", "say"):
            loss, error, rows[who] = R.loses(folder, who, attacker, told, base, behind)
            out[who, attacker] = loss, error
            print(f"  {who:8} {attacker}: {loss:+.3f} ± {error:.3f} a hand, {len(rows[who])} sessions, safe from a price of {R.safe_price(loss, error):.2f}")
        assert rows["average"].keys() == rows["say"].keys(), "strikes are missing"
        out["more", attacker] = more(rows["average"], rows["say"])
        print(f"  the say loses {out['more', attacker][0]:+.3f} ± {out['more', attacker][1]:.3f} more to {attacker}")
    return out


if __name__ == "__main__":
    for folder in sys.argv[1:]:
        read(folder)
