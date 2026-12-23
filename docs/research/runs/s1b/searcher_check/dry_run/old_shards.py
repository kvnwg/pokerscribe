"""A small stand-in for the judged run, played by the judged run's own code (dry_run/README.md): 2
shards of 6 hands at each tuning table of S and of B0 against R+'s stand-in, packed as
judged_results/results.tar.xz is, so that way (B)'s replays and its reader meet shards that another
build of the engine wrote.

    python3 old_shards.py TREE LIB RPLUS LEAF TABLES OUT

TREE is a `git archive` of the judged run's commit (d0a6d568), LIB the folder with its bindings, RPLUS
and LEAF the stand-in and its leaf tables, TABLES its bucket tables. Writes OUT/judged.json for lab.sh.
Standard library only."""
import json
import os
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                *[".."] * 6)))
from tools.s1b_sc import job as J  # noqa: E402
from tools.s1b_sc import make_config as M  # noqa: E402

HANDS, SHARD = M.SIZES["dry-run"]["e"]
tree, lib, rplus, leaf, tables, out = (os.path.abspath(x) for x in sys.argv[1:])
name = os.path.basename(rplus)
res = os.path.join(out, "results")
os.makedirs(res)
for src, dst in ((rplus, name), (leaf, name + ".leaf")):
    os.symlink(src, os.path.join(out, dst))
agents = J.agents("R", name, tables, judged=True)
seeds = {tb: M.SEEDS["dry-run"]["tables"] + i for i, tb in enumerate(M.TABLES)}
sides = {"t": (agents["S"], agents["R"]), "b": (agents["R"], "{}")}


def shard(comp, tb, k):
    other, base = sides[comp]
    to = os.path.join(res, f"s1b-r0s-{comp}-{tb}-{k:02d}.json")
    subprocess.run([sys.executable, os.path.join(tree, "tools", "compare.py"), other, str(SHARD),
                    "--base", base, "--tables", tb, "--seed", str(seeds[tb]), "--jobs", "1",
                    "--first-hand", str(k * SHARD), "--save", to], check=True, cwd=out,
                   env=dict(os.environ, PYTHONPATH=f"{lib}:{tree}", RAYON_NUM_THREADS="1"),
                   stdout=subprocess.DEVNULL)
    with open(to.replace(".json", ".done.json"), "w") as f:
        f.write("{}")


with ThreadPoolExecutor(4) as pool:
    list(pool.map(lambda x: shard(*x), [(c, tb, k) for c in sides for tb in M.TABLES
                                        for k in range(HANDS // SHARD)]))
archive = os.path.join(out, "results.tar.xz")
with tarfile.open(archive, "w:xz") as tar:
    tar.add(res, arcname="judged/results")
cfg = os.path.join(out, "config.json")
with open(cfg, "w") as f:
    json.dump({"agents": agents, "tables_run": {"names": M.TABLES, "hands": HANDS, "seeds": seeds},
               "comparisons": [dict(name=c, other=o, base=b, shard_hands=SHARD)
                               for c, o, b in (("b", "R", "B0"), ("t", "S", "R"))]}, f, indent=1)
with open(os.path.join(out, "judged.json"), "w") as f:
    json.dump({"archive": archive, "sha256": J.sha256_of(archive), "config": cfg}, f, indent=1)
print(f"{len(os.listdir(res)) // 2} shards from {tree}")
