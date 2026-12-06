"""Write job-4.json: job.json (the second and third launches' config) with only what the fourth
launch changes: `run` (job.json's minus the shards done on s1b-b-lab-n-3 or in the container),
`env` (the fix), `memory` (the measured peak), `plan` and `container` (notes), and the record of
what was done elsewhere (`done_elsewhere`, which the job doesn't read).

    python3 make_job4.py REPO_CLOUD_DIR CLOUD_RESULTS_DIR CONTAINER_DIR PROCESS_GB
"""
import json
import os
import sys

cloud_dir, cloud_results, container, process_gb = sys.argv[1:5]
with open(os.path.join(cloud_dir, "job.json")) as f:
    text = f.read()
cfg = json.loads(text)
run = cfg["run"]
on3 = sorted(n[len("s1b-b-"):-len(".done.json")] for n in os.listdir(cloud_results)
             if n.endswith(".done.json"))
here = sorted(n[:-len(".done")] for n in os.listdir(container)
              if n.endswith(".done") and n[:-len(".done")] in run)
assert set(on3) <= set(run) and len(on3) == 60, len(on3)
assert not set(on3) & set(here), set(on3) & set(here)
cfg["plan"] = ("docs/research/runs/s1b/b_lab/cloud/CLOUD.md, \"The fourth launch\": job.json's "
               "shards that neither s1b-b-lab-n-3 nor the container had finished, with the fix "
               "(env); the conditions, sizes, seeds and shard layout: "
               "docs/research/runs/s1b/b_lab/PREREG_N.md")
cfg["run"] = [n for n in run if n not in set(on3) | set(here)]
cfg["env"] = {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"}
cfg["memory"] = {"process_gb": float(process_gb), "spare_gb": 8}
cfg["container"] = ("the container's driver keeps er-00, er-01 and es-000 to es-007, and plays "
                    "the shards of `run` too (run_rest.sh, four at a time) until the machine's "
                    "results come in: a shard done in both places is kept once, the one done "
                    "first, and the other compared with it")
cfg["done_elsewhere"] = {"s1b-b-lab-n-3": on3, "container": here}
order = ["format", "plan", "build", "read", "agents", "files", "tables", "sources", "bindings",
         "compare", "conditions", "run", "done_elsewhere", "env", "equivalence", "slots",
         "memory", "container"]
assert set(order) == set(cfg), set(cfg) ^ set(order)
out = {k: cfg[k] for k in order}
with open(os.path.join(cloud_dir, "job-4.json"), "w") as f:
    json.dump(out, f, indent=1)
    f.write("\n")
print(len(cfg["run"]), "shards;", len(on3), "done on -3;", len(here), "done here:", " ".join(here))
