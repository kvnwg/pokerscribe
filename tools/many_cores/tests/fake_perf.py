#!/usr/bin/env python3
"""Stand-in for ``perf``: ``record`` writes its file, ``report`` prints a table with comments."""
import sys

a = sys.argv[1:]
if a[0] == "record":
    open(a[a.index("-o") + 1], "w").write("samples")
else:
    assert open(a[a.index("-i") + 1]).read() == "samples"
    print("# Overhead  Shared Object  Symbol\n#\n\n    61.20%  blueprint  [.] cfr::hands::Locks::hold\n     0.40%  [kernel]  [k] clear_page   ")
