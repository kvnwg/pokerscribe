"""Phase 9's Stage 1 as a ``tools/cloud`` job (``docs/research/runs/phase9/README.md``, section
6, ``p9-data``): ``stage1.py`` under the trainer contract, on the cloud machine.

    python3 -m tools.valuenet.job --config PLAN --checkpoint-dir D [--resume] [--threads N]
        [--engine SEARCH]

PLAN is ``phase9.json`` (``TRAINER_CONFIG``). SEARCH is the engine's ``search`` program:
``--engine``, else ``PSCLOUD_ENGINE_BIN`` (where ``tools/cloud`` puts the binary it built,
``TRAINER_CARGO_BIN=search``), else ``engine/target/release/search``.

**One folder.** D is Stage 1's WORK and OUT at once, so every file the data job finishes (its
harvest chunks, states, shards of solves, the tables' values for O1, ``manifest.json``) and every
result (the networks and their training reports, ``t.json``, ``f-train.json``, ``t-test.json``,
``noise.json``, ``o1.jsonl``, ``o1.json``, ``stage1.json``, ``stage1.md``) is a top-level file
the supervisor uploads as it is written (``ARTIFACT_PATTERNS``) and puts back on a new machine's
empty disk. Three things stay on the machine and are made again after a move: the leaf tables
(built from the parts ``REUSE_ARTIFACTS`` puts in D), the arrays (``D/arrays``: T's in minutes,
F's labels with ``search netvalues``) and O1's scratch folder (``D/o1``).

**Resuming** needs no flag: each step is skipped when its files are in D, and the data job goes
on from its own checkpoint (``valuedata.ckpt``, the run's ``CHECKPOINT_PATTERN``). ``--resume``
is taken and changes nothing.

**SIGTERM** (a preemption, ``stop``, the cap): the engine command running gets it (the data job
saves its unit and ends within a second), or the Python step running (training) is given up;
the job exits 75 within seconds. The step is done again at the next start.

**Progress** on standard output, for the supervisor's status: ``{"iterations": steps done,
"target_iterations": 10, "step": the step running}``, with Stage 1's log lines (the engine's
progress among them).

Exit codes: 0 done (``stage1.json`` and ``stage1.md`` in D), 75 stopped (start again to go on),
2 refused (no engine, or D holds another plan's data job), 1 failed.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import traceback
from pathlib import Path

from . import stage1

EXIT_STOPPED = 75
EXIT_REFUSED = 2
ENGINE_ENV = "PSCLOUD_ENGINE_BIN"
#: The Stage 1 run, for the SIGTERM handler (kept once it has ended: a stop then changes
#: nothing, ``stage1.Run.stop``).
CURRENT: stage1.Run | None = None


def say(**line):
    print(json.dumps(line), flush=True)


def engine_path(given: str | None) -> Path:
    if given:
        return Path(given)
    if os.environ.get(ENGINE_ENV):
        return Path(os.environ[ENGINE_ENV])
    return stage1.REPO / "engine" / "target" / "release" / "search"


def progress(done: int, step: str | None):
    say(iterations=done, target_iterations=len(stage1.STEPS), step=step)


def run(plan: Path, folder: Path, engine: Path, threads: int | None, log=stage1.print_now) -> int:
    """Stage 1 in ``folder`` (WORK and OUT); the exit code. ``main`` installs the SIGTERM
    handler (``on_sigterm``)."""
    global CURRENT
    if not engine.is_file() or not os.access(engine, os.X_OK):
        say(refused=f"the engine {engine} is not an executable file")
        return EXIT_REFUSED
    CURRENT = r = stage1.Run(plan, folder, folder, engine, threads, log=log, on_step=progress)
    try:
        result = r.run()
    except stage1.Stopped:
        say(stopped="on SIGTERM: the step running is given up and done again at the next start")
        return EXIT_STOPPED
    except stage1.Refused as e:
        say(refused=str(e))
        return EXIT_REFUSED
    except Exception as e:  # noqa: BLE001  (the supervisor restarts the job after a failure)
        if r.stop_asked:
            say(stopped=f"on SIGTERM, with {type(e).__name__}: {e}")
            return EXIT_STOPPED
        say(failed=f"{type(e).__name__}: {e}", traceback=traceback.format_exc()[-4000:])
        return 1
    progress(len(stage1.STEPS), None)
    say(done=str(folder / "stage1.json"), next=result.get("next"))
    return 0


def on_sigterm(_signum, _frame):
    """Passes the stop to the run (``stage1.Run.stop``); before there is one, stops here."""
    if CURRENT is None:
        raise stage1.Stopped()
    CURRENT.stop()


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.valuenet.job", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", required=True, help="the plan, phase9.json")
    p.add_argument("--checkpoint-dir", required=True, help="Stage 1's folder (WORK and OUT)")
    p.add_argument("--resume", action="store_true", help="taken; resuming needs no flag")
    p.add_argument("--threads", type=int)
    p.add_argument("--engine", help=f"the search program (default ${ENGINE_ENV})")
    a = p.parse_args(argv)
    signal.signal(signal.SIGTERM, on_sigterm)
    try:
        code = run(Path(a.config), Path(a.checkpoint_dir), engine_path(a.engine), a.threads)
    except stage1.Stopped:
        say(stopped="on SIGTERM")
        code = EXIT_STOPPED
    # A later SIGTERM (the supervisor's, after the system's) changes nothing now. Ignored, not
    # left to the handler: Python puts the default action back as it exits, and a SIGTERM
    # then would end the process with -15 in place of this exit code.
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    return code


if __name__ == "__main__":
    sys.exit(main())
