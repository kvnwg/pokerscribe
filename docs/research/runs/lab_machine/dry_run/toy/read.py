"""The toy's reading: how many rows there are, and their sum, by numpy."""
import sys
from pathlib import Path

import numpy as np

rows = [np.loadtxt(p, delimiter=",") for p in Path(sys.argv[1]).glob("[0-9]*.csv")]
print(f"{len(rows)} rows, the sum of their numbers is {np.sum([r[0] for r in rows]):.0f}")
