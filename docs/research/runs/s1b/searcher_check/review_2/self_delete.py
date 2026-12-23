"""What run 1's machine does with its disk when the run ends badly (REVIEW_2.md, finding 1).

    python3 docs/research/runs/s1b/searcher_check/review_2/self_delete.py

The real supervisor (tools/cloud/supervisor.py), a folder standing in for the machine's disk and
one for the bucket, and a small trainer that ends as the leaf build does. Settings as in
cloud-s1b-sc-leaf.env.example where they matter: ARTIFACT_PATTERNS, DELETE_WHEN_FINISHED. The
machine's delete command removes the disk folder, as deleting the machine removes its disk.
Two cases, each with DELETE_WHEN_FINISHED true (the plan's) and false:

1. the cap is reached while the leaf tables are building (their parts are on the disk only);
2. the build is done and every upload of the kept table fails (the bucket can't be written for a
   while: three tries after the trainer ends, then the supervisor gives up).

Standard library only, $0, a few seconds."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 6)))
from tools.cloud import local_test, supervisor as sup  # noqa: E402

TRAINER = """
import json, os, sys, time, signal
ck = sys.argv[sys.argv.index("--checkpoint-dir") + 1]
cfg = json.load(open(sys.argv[sys.argv.index("--config") + 1]))
signal.signal(signal.SIGTERM, lambda *_: sys.exit(75))
parts = os.path.join(ck, "r0s-files", "leaf-parts")
os.makedirs(parts, exist_ok=True)
open(os.path.join(parts, "part-000"), "wb").write(b"p" * 8192)
if cfg["case"] == 1:
    time.sleep(60)
table = os.path.join(ck, "r0s-files", "x.bps.leaf")
open(table, "wb").write(b"t" * 8192)
json.dump({"state": "done"}, open(os.path.join(ck, "s1b-r0s-leaf.json"), "w"))
os.link(table, os.path.join(ck, "r0s-kept-x.bps.leaf"))
"""


def one(case: int, delete: bool) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        cfg = os.path.join(tmp, "cfg.json")
        with open(cfg, "w") as f:
            json.dump({"case": case}, f)
        trainer = os.path.join(tmp, "trainer.py")
        with open(trainer, "w") as f:
            f.write(TRAINER)
        store, disk = os.path.join(tmp, "bucket"), os.path.join(tmp, "m1", "checkpoints")
        run = local_test.run_config(
            tmp, "m1", store, cfg, trainer=[sys.executable, trainer],
            artifact_patterns=["s1b-r0s-*", "r0s-kept-*"], delete_when_finished=delete,
            self_delete=[sys.executable, "-c", "import shutil, sys; shutil.rmtree(sys.argv[1])",
                         disk],
            # case 1: the cap (less its margin) comes about 3 seconds in
            machine_per_hour=3600.0 if case == 1 else 2.0, ip_per_hour=0.0, disk_per_hour=0.0,
            budget_usd=3.0 if case == 1 else 100.0, budget_margin_seconds=0)
        s = sup.Supervisor(sup.load_run_config(run))
        put = s.store.inner.put_file

        def put_file(name, path):
            if case == 2 and "r0s-kept" in name:
                raise sup.StoreError("the network went away")
            return put(name, path)

        s.store.inner.put_file = put_file
        s.run(install_signals=False)
        state = sup.read_json(sup.LocalStore(store), sup.STATE)
        up = [n for n, _ in sup.LocalStore(store).list(sup.ARTIFACTS) if "r0s-kept" in n]
        left = sorted(f for _d, _s, fs in os.walk(disk) for f in fs) if os.path.isdir(disk) else []
        return (f"  state: {state['state']} ({state['detail']})\n"
                f"  the table in the bucket: {'yes' if up else 'no'}\n"
                f"  the disk: {'kept, with ' + ', '.join(left) if left else 'DELETED'}")


if __name__ == "__main__":
    sup.SMALL_ARTIFACT_BYTES = 4096          # so that the stand-in table goes in the big lane
    sys.stderr = open(os.devnull, "w")       # the supervisor's own log
    for case, what in ((1, "the cap comes during the build"), (2, "the table's upload fails")):
        for delete in (True, False):
            print(f"{case}. {what}, DELETE_WHEN_FINISHED={str(delete).lower()}")
            print(one(case, delete), flush=True)
