#!/bin/bash
# Option C of ../PLAN.md, at $0: does today's program go on from a checkpoint that Route L's program wrote?
# option_c.sh WORK_DIR BLUEPRINT_PROGRAM REPO (tables in /root/abstraction/k10; 16 GB of memory, 15 GB of disk)
S=$1; NEW=$2; REPO=$3; mkdir -p $S/c; cd $S/c
[ -d $S/wL ] || git -C $REPO worktree add -q --detach $S/wL 66f9e0b82abd0e18094e0123b6163ff7f241ed0c
[ -s old ] || { (cd $S/wL/engine && CARGO_TARGET_DIR=$S/c/target cargo build --release --locked -p blueprint --bin blueprint > $S/c/build.log 2>&1) && cp target/release/blueprint old && rm -rf target; }
conf() { # name, until, threads, groups, first stage
python3 -I - "$@" <<'P'
import json, sys
n, until, th, k, at = sys.argv[1:]
json.dump({"spec": {"players": 6, "stack_bb": 100, "menu": "six-lean", "limp": "merged", "abstraction": f"/root/abstraction/k{k}",
  "training": {"seed": 1317223, "threads": int(th), "compact_scale": 100.0, "regret_floor": -3100000.0, "linear": [2500, 100000], "dense": {}}},
  "every_minutes": 100000.0, "until": int(until), "strategies": {"first": int(at), "factor": 2}, "stage_prefix": "c"}, open(n + ".json", "w"), indent=1)
P
}
conf half 400000 1 10 400000; conf whole 800000 1 10 400000
mkdir -p straight split
./old --config whole.json --checkpoint-dir straight > straight.out 2>&1; echo "old straight rc $?"
./old --config half.json --checkpoint-dir split > split.out 2>&1; echo "old half rc $?"; ls -la split
$NEW --config whole.json --checkpoint-dir split --resume > resumed.out 2>&1; echo "new resumed rc $?"
grep -h '"stage"' straight/stages.jsonl split/stages.jsonl | python3 -I -c '
import json, sys
for l in sys.stdin:
    x = json.loads(l); print(x["iterations"], x.get("fingerprint"), x.get("visited"))'
sha256sum straight/checkpoint.ckpt split/checkpoint.ckpt; rm -rf straight split
