"""The short look at a form's tree with the real trainer, a few minutes ($0): the trainer starts with the kit's own settings and 5 card groups, writes all of its
memory, trains, writes a file and saves. A second one starts in a new folder that has only what the bucket would hold, and goes on::

    python3 docs/research/runs/next_tree/one_tree/dry_run/start.py --root DIR --tables K5 --form five [--at 40000,60000,80000]

It checks the count of the places on every start and in the file, the tree and its sharing in the file, and that a saved state comes back from the bucket's files
alone. The job, the cloud supervisor and the matches aren't in it: that is ``rehearse.py``. DIR is a rehearsal's, with its ``engine-bin``."""
import fnmatch
import json
import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import rehearse as D  # noqa: E402  (it takes --form and --at out of the command line)

SETTINGS = os.path.join(D.HERE, "..", "cloud-one-tree-1.env.example")


def main() -> int:
    a = dict(zip(sys.argv[1::2], sys.argv[2::2]))
    root, tables = os.path.abspath(a["--root"]), os.path.abspath(a["--tables"])
    engine, work = os.path.join(root, "engine-bin"), os.path.join(root, f"start-{D.FORM}")
    first, _, last = D.rehearsal.AT
    shutil.rmtree(work, ignore_errors=True)
    t = D.one_tree.plan(D.Rehearsal.FORM)["training"]["trainer"]
    t["spec"].update(abstraction=tables)
    t["spec"]["training"].update(threads=3, linear=D.rehearsal.LINEAR, seed=D.Rehearsal.SEED)
    t.update(huge_pages=False, report_minutes=0.1, every_minutes=10.0)
    with open(SETTINGS) as f:
        up = next(x for x in f if x.startswith("ARTIFACT_PATTERNS=")).strip().split("=", 1)[1].split(",") + ["*.ckpt"]
    lines = []
    for n, until in enumerate((first, last)):
        here = os.path.join(work, str(n))
        os.makedirs(here)
        if n:       # a new disk: only what goes to the bucket comes back
            for x in os.listdir(before):
                if any(fnmatch.fnmatch(x, p) for p in up):
                    os.rename(os.path.join(before, x), os.path.join(here, x))
            shutil.rmtree(before)
        with open(os.path.join(work, "trainer.json"), "w") as f:
            json.dump({**t, "until": until, "strategies": {"at": [first]} if n else {"at": []}, "stage_prefix": D.one_tree.KIND}, f)
        got = subprocess.run([engine, "--config", os.path.join(work, "trainer.json"), "--checkpoint-dir", here] + ["--resume"] * n, capture_output=True, text=True)
        assert got.returncode == 0, got.stderr[-2000:]
        lines.append([json.loads(x) for x in got.stdout.splitlines() if x.startswith("{")])
        before = here
    begun = [next(x for x in y if x.get("event") in ("started", "resumed")) for y in lines]
    assert [x["event"] for x in begun] == ["started", "resumed"] and begun[1]["iterations"] == first, begun
    assert all(0.99 < x["written_first"]["bytes"] / (12 * D.Rehearsal.PLACES) <= 1 for x in begun), (begun, D.Rehearsal.PLACES)
    info = json.loads(subprocess.run([engine, "info", os.path.join(before, f"{D.one_tree.KIND}-{last}.bps")], check=True, capture_output=True).stdout)
    want = t["spec"]
    assert (info["iterations"], info["slots"], info["table"]["menu"], info["table"].get("share")) == (last, D.Rehearsal.PLACES, want["menu"], want.get("share")), info
    report = {"form": D.FORM, "places": info["slots"], "decision_points": info["game"]["decision_points"], "written_first_bytes": [x["written_first"]["bytes"] for x in begun],
              "resumed_at": begun[1]["iterations"], "file_bytes": os.path.getsize(os.path.join(before, f"{D.one_tree.KIND}-{last}.bps"))}
    shutil.rmtree(work)
    with open(os.path.join(root, f"start-{D.FORM}.json"), "w") as f:
        json.dump(report, f, indent=1)
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
