"""The committed aivat.rs against the approved diff applied to main's file as it is
(`../aivat_lazy_groups.diff` on aivat.rs at 768a612, sha256 aad5ab6d...): the same tokens apart
from comments, whitespace, rustfmt's trailing commas and the test module's name
(`lazy_boards_prototype` became `shared_boards`).

    python3 docs/research/runs/speed/applied/same_code.py
"""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", ".."))
FILE = "engine/crates/arena/src/aivat.rs"


def strip(text):
    assert not re.search(r'"[^"\n]*//', text)  # no // inside a string literal
    text = re.sub(r"//[^\n]*", "", text)
    text = re.sub(r"\s+", "", text)
    return re.sub(r",([}\])])", r"\1", text)


with tempfile.TemporaryDirectory() as tmp:
    old = subprocess.run(["git", "-C", REPO, "show", f"768a612:{FILE}"], check=True, capture_output=True).stdout
    path = os.path.join(tmp, FILE)
    os.makedirs(os.path.dirname(path))
    open(path, "wb").write(old)
    subprocess.run(["patch", "-s", "-p1", "-d", tmp, "-i", os.path.join(HERE, "..", "aivat_lazy_groups.diff")], check=True)
    applied = open(path).read()
a = strip(applied)
b = strip(open(os.path.join(REPO, FILE)).read()).replace("modshared_boards", "modlazy_boards_prototype")
print("same code apart from comments, whitespace, trailing commas and the test module name:", a == b)
sys.exit(a != b)
