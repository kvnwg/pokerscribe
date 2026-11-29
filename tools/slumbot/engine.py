"""The Rust search agent as a process: ``search serve``, one JSON request a line on stdin and one
answer a line on stdout (``engine/crates/search/src/serve.rs`` has the protocol).

Actions go to the engine as codes: ``f``, ``k``, ``c`` and ``r<n>``, where ``n`` is the street
total in chips, as Slumbot's ``b<n>``. Seats are Slumbot's: 0 the big blind, 1 the small blind
(the button), so ``client_pos`` is the engine's seat as it is.

Only the standard library is used: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import json
import os
import queue
import subprocess
import threading
from typing import List, Optional, Sequence

from .protocol import ActionHistory

# How long one answer may take before the engine counts as stuck. A flop decision takes about
# 1.6 s at the median on 4 threads (docs/research/runs/phase7/results/bench.json).
ANSWER_SECONDS = 600.0
# How long loading may take (the 16-lane leaf tables are 22 GB).
READY_SECONDS = 1800.0


class EngineError(RuntimeError):
    """The engine refused a request, died, or did not answer in time."""


def codes(history: ActionHistory) -> List[str]:
    """The engine's action codes for a parsed Slumbot history."""
    out = []
    for a in history.actions:
        if a.kind == "fold":
            out.append("f")
        elif a.kind == "check":
            out.append("k")
        elif a.kind == "call":
            out.append("c")
        else:
            out.append(f"r{a.to}")
    return out


class Engine:
    """One ``search serve`` process. ``argv`` is the whole command (the binary, ``serve`` and its
    options). Its stderr goes to ours, so the supervisor's log has it."""

    def __init__(self, argv: Sequence[str], *, answer_seconds: float = ANSWER_SECONDS,
                 ready_seconds: float = READY_SECONDS, stderr=None):
        self.argv = list(argv)
        self.answer_seconds = answer_seconds
        self.proc = subprocess.Popen(self.argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                     stderr=stderr, text=True, bufsize=1)
        self._lines: "queue.Queue[Optional[str]]" = queue.Queue()
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()
        try:
            self.info = self.ask({"cmd": "info"}, timeout=ready_seconds)
        except BaseException:
            self.close(kill=True)
            raise

    def _read(self) -> None:
        for line in self.proc.stdout:
            self._lines.put(line)
        self._lines.put(None)

    def ask(self, request: dict, timeout: Optional[float] = None) -> dict:
        """One request and its answer. Raises EngineError on an ``error`` answer."""
        if self.proc.poll() is not None:
            raise EngineError(f"the engine exited with status {self.proc.returncode}")
        try:
            self.proc.stdin.write(json.dumps(request, separators=(",", ":")) + "\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, OSError) as e:
            raise EngineError(f"the engine's input is closed: {e}") from e
        try:
            line = self._lines.get(timeout=self.answer_seconds if timeout is None else timeout)
        except queue.Empty:
            self.close(kill=True)
            raise EngineError(f"no answer to {request.get('cmd')} in "
                              f"{self.answer_seconds if timeout is None else timeout:g} s")
        if line is None:
            self.proc.wait()
            raise EngineError(f"the engine exited with status {self.proc.returncode}")
        try:
            answer = json.loads(line)
        except ValueError as e:
            raise EngineError(f"not JSON from the engine: {line[:200]!r}") from e
        if "error" in answer:
            raise EngineError(f"{request.get('cmd')}: {answer['error']}")
        return answer

    def new_hand(self) -> None:
        self.ask({"cmd": "new_hand"})

    def act(self, seat: int, hole: Sequence[str], board: Sequence[str],
            actions: Sequence[str]) -> dict:
        return self.ask({"cmd": "act", "seat": seat, "hole": list(hole), "board": list(board),
                         "actions": list(actions)})

    def equity(self, holes: Sequence[Sequence[str]], board: Sequence[str],
               actions: Sequence[str], seed: int) -> Optional[List[float]]:
        """Each seat's expected net chips over the boards still to come, when the betting ended
        before the river with both hands in; None otherwise."""
        a = self.ask({"cmd": "equity", "holes": [list(h) for h in holes], "board": list(board),
                      "actions": list(actions), "seed": int(seed)})
        return a.get("equity")

    def close(self, kill: bool = False) -> None:
        if self.proc.poll() is None:
            try:
                if kill:
                    self.proc.kill()
                else:
                    self.proc.stdin.close()
                self.proc.wait(timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                self.proc.kill()
                self.proc.wait()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def engine_binary(explicit: Optional[str] = None) -> str:
    """The ``search`` binary: ``explicit``, else PSCLOUD_ENGINE_BIN (set on the cloud machine
    by tools/cloud), else the workspace's release build."""
    if explicit:
        return explicit
    env = os.environ.get("PSCLOUD_ENGINE_BIN")
    if env:
        return env
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "..", "..", "engine", "target", "release", "search")
