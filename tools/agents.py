"""The one list of agent names (engine/crates/arena/agents.json), for the Python tools. The Rust programs read the
same file (engine/crates/arena/src/names.rs).

    python tools/agents.py            # prints the list
"""
from __future__ import annotations

import json
import os
from typing import List, Optional

PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "engine", "crates", "arena",
                    "agents.json")
with open(PATH) as _f:
    _LIST = json.load(_f)
AGENTS: List[dict] = _LIST["agents"]
LBR6_NAMES = {k: v for k, v in _LIST["lbr6_names"].items() if k != "about"}  # LBR6's short name: the list's


def entry(name: str) -> Optional[dict]:
    """The list's entry for an agent's name: the name itself, or its prefix. None for an unknown name."""
    return next((a for a in AGENTS if (name.startswith(a["name"]) if a["name"].endswith(":") else name == a["name"])),
                None)


def lbr6_name(name: str) -> str:
    """A whole name (not a file's) as LBR6's command line writes it."""
    short = {v: k for k, v in LBR6_NAMES.items()}
    return short.get(name) or (name if ":" in name else f"agent:{name}")


def main() -> None:
    for a in AGENTS:
        read = a["lbr6"] or f"not by the attackers: {a['lbr6_why']}"
        print(f"{a['form']}\n    {a['what']}. Seated by {a['match']}, read by {read}")


if __name__ == "__main__":
    main()
