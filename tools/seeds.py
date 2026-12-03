"""The seed registry (docs/research/seeds.json; the roadmap of 2 Dec 2026, section 2.4).

    python tools/seeds.py                                   # the blocks and what is allocated
    python tools/seeds.py check 1300001 1300064 --use battery-b0-arena
    python tools/seeds.py scan                              # seeds of the block used in the repo

Every seed of the roadmap is in one block (1,300,001 to 1,399,999); each milestone has its own
part; each use is an allocation in the registry, written before the run (with its name, the
seeds, what they are for and where they are used). A pre-registration lists its seeds and runs
`check`: they must be one allocation's, inside its milestone's part, and no other
allocation's. `scan` looks through the repository's files for a number of the block written as
a seed (after "seed", as in "--seed 1300001" or "seed: 1,300,001") and lists those outside
every allocation; a test keeps that list empty.

Only the standard library.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from typing import Dict, List, Optional, Tuple

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REGISTRY = os.path.join(ROOT, "docs", "research", "seeds.json")


def load(path: str = REGISTRY) -> dict:
    with open(path) as f:
        return json.load(f)


def _span(pair) -> Tuple[int, int]:
    first, last = int(pair[0]), int(pair[1])
    return first, last


def problems(reg: dict) -> List[str]:
    """What is wrong with a registry: parts outside the block or overlapping, allocations
    outside their milestone's part, overlapping, or missing a field. Empty when it is sound."""
    out = []
    lo, hi = _span(reg["block"])
    if not lo <= hi:
        out.append(f"the block {lo} to {hi} is empty")
    parts = [(name, *_span(p)) for name, p in reg["milestones"].items()]
    parts += [("unassigned", *_span(p)) for p in reg.get("unassigned", [])]
    for name, a, b in parts:
        if not lo <= a <= b <= hi and name != "unassigned":
            out.append(f"{name}: {a} to {b} is not inside the block {lo} to {hi}")
    ordered = sorted(parts, key=lambda p: p[1])
    for (n1, a1, b1), (n2, a2, b2) in zip(ordered, ordered[1:]):
        if a2 <= b1:
            out.append(f"{n1} ({a1} to {b1}) and {n2} ({a2} to {b2}) overlap")
    names = set()
    spans = []
    for k, al in enumerate(reg.get("allocations", [])):
        name = al.get("name") or f"allocation {k}"
        for field in ("name", "milestone", "seeds", "use", "registered_in", "date"):
            if not al.get(field):
                out.append(f"{name}: no {field}")
        if name in names:
            out.append(f"{name}: named twice")
        names.add(name)
        if not al.get("seeds") or al.get("milestone") not in reg["milestones"]:
            if al.get("milestone") not in reg["milestones"]:
                out.append(f"{name}: no milestone {al.get('milestone')!r}")
            continue
        a, b = _span(al["seeds"])
        m1, m2 = _span(reg["milestones"][al["milestone"]])
        if not m1 <= a <= b <= m2:
            out.append(f"{name}: {a} to {b} is not inside {al['milestone']}'s {m1} to {m2}")
        spans.append((name, a, b))
    spans.sort(key=lambda s: s[1])
    for (n1, a1, b1), (n2, a2, b2) in zip(spans, spans[1:]):
        if a2 <= b1:
            out.append(f"the allocations {n1} and {n2} overlap")
    return out


def allocation(name: str, reg: Optional[dict] = None) -> Tuple[int, int]:
    """The first and last seed of the allocation `name`."""
    reg = reg or load()
    for al in reg["allocations"]:
        if al["name"] == name:
            return _span(al["seeds"])
    raise KeyError(f"no allocation {name!r} in {REGISTRY}")


def owner(seed: int, reg: Optional[dict] = None) -> Optional[str]:
    """The allocation a seed of the block belongs to, or None."""
    reg = reg or load()
    for al in reg["allocations"]:
        a, b = _span(al["seeds"])
        if a <= seed <= b:
            return al["name"]
    return None


def in_block(seed: int, reg: Optional[dict] = None) -> bool:
    lo, hi = _span((reg or load())["block"])
    return lo <= seed <= hi


def check(first: int, last: int, use: str, reg: Optional[dict] = None) -> List[str]:
    """Problems with using seeds `first` to `last` for the allocation `use`: empty when they
    are all inside it."""
    reg = reg or load()
    try:
        a, b = allocation(use, reg)
    except KeyError as e:
        return [str(e.args[0])]
    if not a <= first <= last <= b:
        return [f"{first} to {last} is not inside {use}'s {a} to {b}"]
    return []


# A seed of the block written as one: "seed" (any case, as in --seed, "seed": or seeds from), a
# few characters that are not digits, then the number, with or without thousands commas.
SEED_USE = re.compile(r"seeds?\b[^0-9\n]{0,24}?(1,?3[0-9]{2},?[0-9]{3})(?![0-9,]*[0-9])", re.IGNORECASE)


def _files(root: str) -> List[str]:
    """The repository's files, as git lists them (or every file when git can't)."""
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True).stdout
        return [p for p in out.decode().split("\0") if p]
    except (OSError, subprocess.CalledProcessError):
        found = []
        for d, dirs, files in os.walk(root):
            dirs[:] = [x for x in dirs if not x.startswith(".") and x != "target"]
            found += [os.path.relpath(os.path.join(d, f), root) for f in files]
        return found


def scan(root: str = ROOT, reg: Optional[dict] = None) -> List[Tuple[str, int, int, Optional[str]]]:
    """Every number of the block written as a seed in the repository's text files: (file, line,
    seed, the allocation it belongs to or None). The registry itself is left out."""
    reg = reg or load()
    out = []
    for rel in _files(root):
        path = os.path.join(root, rel)
        if os.path.abspath(path) == os.path.abspath(REGISTRY) or not os.path.isfile(path):
            continue
        if os.path.getsize(path) > 20_000_000:
            continue
        try:
            with open(path, encoding="utf-8") as f:
                text = f.read()
        except (UnicodeDecodeError, OSError):
            continue
        for k, line in enumerate(text.splitlines(), 1):
            for m in SEED_USE.finditer(line):
                seed = int(m.group(1).replace(",", ""))
                if in_block(seed, reg):
                    out.append((rel, k, seed, owner(seed, reg)))
    return out


def describe(reg: dict) -> str:
    lines = [f"block {reg['block'][0]:,} to {reg['block'][1]:,}; training seed {reg['training_seed']}"]
    for name, (a, b) in reg["milestones"].items():
        lines.append(f"  {name:<7} {a:,} to {b:,}")
        for al in reg["allocations"]:
            if al["milestone"] == name:
                x, y = al["seeds"]
                lines.append(f"    {al['name']:<26} {x:,} to {y:,}  {al['registered_in']}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check", help="are these seeds inside the allocation named?")
    c.add_argument("first", type=int)
    c.add_argument("last", type=int, nargs="?")
    c.add_argument("--use", required=True, help="the allocation's name")
    sub.add_parser("scan", help="seeds of the block written in the repository, outside every allocation")
    a = ap.parse_args(argv)
    reg = load()
    bad = problems(reg)
    if bad:
        print("the registry is not sound:\n  " + "\n  ".join(bad))
        return 1
    if a.cmd == "check":
        bad = check(a.first, a.last if a.last is not None else a.first, a.use, reg)
        print("\n".join(bad) if bad else f"ok: {a.first} to {a.last or a.first} are {a.use}'s")
        return 1 if bad else 0
    if a.cmd == "scan":
        found = scan(ROOT, reg)
        stray = [f for f in found if f[3] is None]
        for rel, k, seed, name in found:
            print(f"{rel}:{k}: {seed:,} {'(' + name + ')' if name else 'NOT ALLOCATED'}")
        print(f"{len(found)} uses of the block's seeds, {len(stray)} outside every allocation")
        return 1 if stray else 0
    print(describe(reg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
