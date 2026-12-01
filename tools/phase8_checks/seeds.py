"""Checks that the seeds of Phase 8's checks are unused (``docs/research/runs/phase8/CHECKS.md``,
"Seeds"): every seed a config uses (BR6's value seeds with each seat's offset) is looked for,
as a whole number, in every file of the given git refs (main and the open pull requests),
leaving out the checks' own files::

    python -m tools.phase8_checks.seeds docs/research/runs/phase8/checks-iterations.json \\
        docs/research/runs/phase8/checks-a5.json --refs origin/main pr/82 pr/84

A seed is found where it stands alone: not inside a longer number (141010), not after a
decimal point (3.14101) and not before one (14101.5). Prints each seed with where it was
found; exits 1 if any was found or a seed is used twice by the configs.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Tuple

# The checks' own files: where their seeds are meant to be.
OWN = ("tools/phase8_checks/", "docs/research/runs/phase8/checks-",
       "docs/research/runs/phase8/CHECKS.md", "docs/research/runs/phase8/LAUNCH_CHECKS.md",
       "docs/research/runs/phase8/cloud-checks-", "docs/research/runs/phase8/results/checks")


def config_seeds(cfg: dict) -> List[Tuple[int, str]]:
    """(seed, its role) for every seed a checks config uses."""
    kind = cfg["kind"]
    out = [(cfg["arena"]["seed"], f"{kind}: arena"),
           (cfg["arena"]["repeat_seed"], f"{kind}: arena repeat"),
           (cfg["tables"]["seed"], f"{kind}: tables"),
           (cfg["tables"]["repeat_seed"], f"{kind}: tables repeat")]
    if "selection" in cfg:
        out.append((cfg["selection"]["seed"], f"{kind}: selection"))
    b = cfg["br6"]
    out += [(b["train_seed"], f"{kind}: BR6 training"),
            (b["repeat_train_seed"], f"{kind}: BR6 training repeat")]
    out += [(b["value_seed"] + k, f"{kind}: BR6 value seat {k}") for k in b["seats"]]
    out += [(b["repeat_value_seed"] + k, f"{kind}: BR6 value repeat seat {k}")
            for k in b["seats"]]
    return out


def find(repo: str, refs: Sequence[str], seeds: Sequence[Tuple[int, str]],
         exclude: Sequence[str] = OWN) -> Dict[int, List[str]]:
    """Where each seed stands alone in the refs' files (``ref:path:line``), the checks' own
    files left out; seeds found nowhere are not in the result."""
    wanted = {int(s) for s, _role in seeds}
    pattern = "|".join(str(s) for s in sorted(wanted))
    word = re.compile(rf"(?<![0-9.])({pattern})(?![0-9])(?!\.[0-9])")
    out: Dict[int, List[str]] = {}
    for ref in refs:
        p = subprocess.run(["git", "grep", "-n", "-I", "-E", pattern, ref], cwd=repo,
                           capture_output=True, text=True)
        if p.returncode not in (0, 1):
            raise SystemExit(f"git grep in {ref}: {p.stderr.strip()}")
        for line in p.stdout.splitlines():
            _ref, path, number, text = line.split(":", 3)
            if any(path.startswith(x) for x in exclude):
                continue
            for m in word.finditer(text):
                out.setdefault(int(m.group(1)), []).append(f"{ref}:{path}:{number}")
    return out


def main(argv: Sequence[str] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.phase8_checks.seeds",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("configs", nargs="+")
    p.add_argument("--refs", nargs="+", default=["HEAD"])
    p.add_argument("--repo", default=".")
    a = p.parse_args(argv)
    seeds: List[Tuple[int, str]] = []
    for path in a.configs:
        with open(path, encoding="utf-8") as f:
            seeds += config_seeds(json.load(f))
    bad = 0
    numbers = [s for s, _role in seeds]
    twice = sorted({s for s in numbers if numbers.count(s) > 1})
    if twice:
        print(f"used twice by the configs: {twice}")
        bad = 1
    found = find(a.repo, a.refs, seeds)
    print(f"{len(seeds)} seeds, looked for in {', '.join(a.refs)} (the checks' own files left "
          f"out):")
    for s, role in seeds:
        where = found.get(s)
        print(f"  {s}  {role}: " + ("unused" if not where else "FOUND in " + ", ".join(where)))
    return 1 if found or bad else 0


if __name__ == "__main__":
    sys.exit(main())
