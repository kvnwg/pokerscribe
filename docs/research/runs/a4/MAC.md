# A4 on the Mac: Mark 2 and Mark 3 memory-mapped (brief)

A brief for a local Claude Code session on Kevin's 8 GB M3 MacBook Air, in `~/pokerscribe`.
Kevin pastes everything below the line as one message. It confirms on the Mac what was
measured in a Linux container under a memory cap (`README.md` in this folder, and
`docs/research/experiments.md`, "A4"): with the strategy file and the leaf tables
memory-mapped, Mark 2 (heads-up search on the 512M blueprint with its 16-lane leaf tables) and
Mark 3 (the six-max 1,024M blueprint) run in 8 GB, and the play is the same.

It needs PR #92 (the code) and the PR that adds this folder merged into main first. It costs
no machine time. The downloads (about 28 GB from the bucket: 34 leaf table parts of
0.65 GB and the 5.9 GB six-max file) are internet egress from Cloud Storage, which can cost a
few dollars (about $3.40 at $0.12 a GB, less any free allowance): the brief asks Kevin first.
It needs about 56 GB of free disk at the peak (the parts and the table file they make, 44.4
GB together, then 22.2 GB once the parts are deleted, plus the 5.9 GB file) and about an hour
and a half after the downloads.

---

You are checking on this Mac that the poker engine plays from memory-mapped files in 8 GB
(IDEAS.md A4): Mark 2 (heads-up search, the 512M blueprint and its 22.2 GB leaf tables) and
Mark 3 (the six-max 1,024M blueprint, 5.9 GB). You measure memory and decision time, cold and
warm, check that the play doesn't change, and report. The background is
`docs/research/runs/a4/README.md`; read only what a step needs.

**Rules, for the whole session**
- Never write a project, bucket, service account or billing account name in a reply, a file
  you write or the repo. Tool output will show them; write `<project>`, `<bucket>`.
- Nothing is launched in the cloud: only `artifacts --download`. Never run `launch`,
  `resume`, `recover` or `cleanup`.
- Don't commit or push. Don't delete anything outside `~/a4`, apart from the parts folder
  that step 3 deletes itself.
- Close other apps before the measurements (a browser holds gigabytes), and keep the Mac on
  power. On anything unexpected, stop and ask Kevin.

**1. Pull and build.** About 15 minutes (main's release profile, A1, optimizes each program as
one unit, which builds slower).
```
cd ~/pokerscribe && git fetch origin && git checkout main && git pull --ff-only
git status --short                                   # must print nothing
grep -c 'map=1' engine/crates/py/src/agents.rs       # 1 or more: the A4 code is in
ls docs/research/runs/a4/serve_driver.py              # this folder is in
command -v cargo || echo 'NO RUST'
df -h ~ | tail -1                                    # at least 56 GB available
cargo build --release --manifest-path engine/Cargo.toml -p search -p blueprint --bins
cargo build --release --manifest-path engine/Cargo.toml -p blueprint --example play_bench
.venv/bin/python -m pip install ./engine/crates/py
mkdir -p ~/a4
```
`0`, a missing file, `NO RUST`, less than 56 GB, or a failed build: stop and ask Kevin.

**2. The files.** Check what is here, then ask Kevin before downloading (about 28 GB of
egress from the bucket, a few dollars at most).
```
ls -l ~/phase6/run1/strategy-512000000.bps           # about 503 MB
ls ~/abstraction/k200
ls -l ~/phase6/run1/strategy-512000000.bps.leaf ~/phase8/six-lean-1/strategy-1024000000.bps 2>&1
```
If the strategy file or the tables folder is missing, stop and ask Kevin. Then, with his yes,
download only what is missing (the commands skip files that are already there). Set `S` in
each command: shell variables don't carry over between your commands.
```
S=$HOME/.config/pokerscribe/cloud-phase7.env; python -m tools.cloud --settings "$S" artifacts --download ~/phase6/run1/strategy-512000000.bps.leaf-parts --only 'part-*.leafpart'
S=$HOME/.config/pokerscribe/cloud-phase8-calibration.env; python -m tools.cloud --settings "$S" artifacts --download ~/phase8/six-lean-1 --only 'strategy-1024000000.bps'
ls ~/phase6/run1/strategy-512000000.bps.leaf-parts | grep -c '^part-.*\.leafpart$'    # 34
ls -l ~/phase8/six-lean-1/strategy-1024000000.bps                                     # 5881958696 bytes
```
Not 34 parts or another size: stop and ask Kevin.

**3. The leaf table file from its parts.** The same build as the cloud's (Phase 7's
`phase7.json`: 16M deals, seed 7, 16 lanes, parts of 256): with every part already there, it
checks each part and puts them together into `strategy-512000000.bps.leaf` (22.2 GB) without
building anything, then deletes the parts folder. A few minutes.
```
cd ~/pokerscribe && engine/target/release/search leaf --strategy ~/phase6/run1/strategy-512000000.bps --tables ~/abstraction/k200 --deals 16000000 --seed 7 --lanes 16 --map on 2>&1 | tail -3
ls -l ~/phase6/run1/strategy-512000000.bps.leaf        # 22.2 GB
```
If its first line doesn't say `"parts_done":34`, or it starts building a part (a line with
`"part_seconds"` after a long wait), press Ctrl-C and ask Kevin: the parts are not this
build's.

**4. Measurements.** Each one is cold (after `sudo purge`, which empties the file cache:
ask Kevin to run it in his own Terminal, as it asks for his password, and wait for his "done")
or warm (straight after the one before, nothing in between). Before and after each one, note
the `Pageins` line of `vm_stat` (pages read from disk) and `memory_pressure | tail -1`.
`/usr/bin/time -l` prints `maximum resident set size` (memory in use, the mapped files' pages
included) and `peak memory footprint` (the process's own memory, what macOS can't simply
drop), both in bytes. Commands from `~/pokerscribe`.

Every command below is whole: run each as it stands (shell variables don't carry over
between your commands). The settings `M2` are Phase 7's gate agent; `${=M2}` makes zsh split
them into words.

Mark 3, the six-max file (each `fingerprint` must be the same: the same answers to the last
bit):
```
# a. cold, mapped (after sudo purge)
/usr/bin/time -l engine/target/release/examples/play_bench --strategy ~/phase8/six-lean-1/strategy-1024000000.bps --tables ~/abstraction/k200 --map on --hands 4000 --seed 1 > ~/a4/m3-map-cold.json 2> ~/a4/m3-map-cold.time
# b. warm, mapped
/usr/bin/time -l engine/target/release/examples/play_bench --strategy ~/phase8/six-lean-1/strategy-1024000000.bps --tables ~/abstraction/k200 --map on --hands 4000 --seed 1 > ~/a4/m3-map-warm.json 2> ~/a4/m3-map-warm.time
# c. cold, read into memory as main does (after sudo purge). It needs about 6.4 GB: the Mac may compress and swap a lot. Past 20 minutes, press Ctrl-C and say so
/usr/bin/time -l engine/target/release/examples/play_bench --strategy ~/phase8/six-lean-1/strategy-1024000000.bps --tables ~/abstraction/k200 --map off --hands 4000 --seed 1 > ~/a4/m3-read-cold.json 2> ~/a4/m3-read-cold.time
```

Mark 2, the heads-up search agent (it can't be read into memory on this Mac: 22.2 GB of
tables), the bench of Phase 7's gate agent, 20 hands:
```
# d. cold (after sudo purge)
M2="--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001"; /usr/bin/time -l engine/target/release/search bench --strategy ~/phase6/run1/strategy-512000000.bps --tables ~/abstraction/k200 --map on ${=M2} --hands 20 --seed 7581 --threads 4 --out ~/a4/m2-bench-cold.json > /dev/null 2> ~/a4/m2-bench-cold.time
# e. warm
M2="--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001"; /usr/bin/time -l engine/target/release/search bench --strategy ~/phase6/run1/strategy-512000000.bps --tables ~/abstraction/k200 --map on ${=M2} --hands 20 --seed 7581 --threads 4 --out ~/a4/m2-bench-warm.json > /dev/null 2> ~/a4/m2-bench-warm.time
```
Then the play check, cold and warm: every answer of 8 fixed-seed hands, twice; the two
transcripts must be the same byte for byte.
```
# f. cold (after sudo purge)
M2="--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001"; /usr/bin/time -l python3 docs/research/runs/a4/serve_driver.py --hands 8 --seed 1 --out ~/a4/m2-serve-cold.jsonl --times ~/a4/m2-serve-cold-ms.json -- engine/target/release/search serve --strategy ~/phase6/run1/strategy-512000000.bps --tables ~/abstraction/k200 --map on ${=M2} --threads 4 2> ~/a4/m2-serve-cold.time
# g. warm
M2="--leaf-choice both --play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune 0.001"; /usr/bin/time -l python3 docs/research/runs/a4/serve_driver.py --hands 8 --seed 1 --out ~/a4/m2-serve-warm.jsonl --times ~/a4/m2-serve-warm-ms.json -- engine/target/release/search serve --strategy ~/phase6/run1/strategy-512000000.bps --tables ~/abstraction/k200 --map on ${=M2} --threads 4 2> ~/a4/m2-serve-warm.time
cmp ~/a4/m2-serve-cold.jsonl ~/a4/m2-serve-warm.jsonl && echo same
```
(For f and g, `/usr/bin/time` measures the Python driver, and may or may not count the server
it starts: note the figures as they come; d and e measure the search itself.)

The Python bindings, read and mapped, the 512M file (small enough to hold both):
```
.venv/bin/python docs/research/runs/a4/strategy_check.py --strategy ~/phase6/run1/strategy-512000000.bps --tables ~/abstraction/k200 --hands 300 --seed 1
```
`"differ": 0` is the pass.

**5. Report** to Kevin, as one message he can pass to the manager session, and nothing else
(don't paste whole files):
- each run a to g: done or not, its seconds, `maximum resident set size`, `peak memory
  footprint`, the Pageins difference, the memory pressure after;
- Mark 3: `open_seconds`, `first` and `rest` (decision times, ms), the three fingerprints
  and whether they match (the JSON's memory fields are Linux-only, `null` on the Mac: memory
  comes from `/usr/bin/time`);
- Mark 2: from each bench file, per street `decision_ms_p50`, `decision_ms_p95` and
  `decision_ms_max`, and `seconds`; whether f and g are the same, and their decisions;
- the Python check's line;
- the Mac's macOS version, and anything that didn't go as written;
- next to each, the container's figure below, and anything far from it.
Keep `~/a4` and the downloaded files until Kevin says otherwise.

**What the container measured** (stand-ins of the same size, 4 Xeon cores at 2.1 GHz, a
cgroup cap standing in for 8 GB; `README.md` in this folder). The real files hold other
numbers, so the fingerprints and the play differ from the container's; only the Mac's own
runs must agree with one another. Memory in GiB (2^30 bytes). The container's programs were
built before main's release profile (A1, #101), which makes solves 1.2 to 1.5 times faster
with the same play, so the Mac's Mark 2 times may come in lower for that reason too.
- Mark 3, mapped: open 6.6 s cold, 7.2 s warm (the checksum read: on the Mac's SSD it may
  be faster); decisions p50 0.001 ms, p95 0.03 to 0.06 ms cold and 0.002 to 0.007 ms warm,
  max a few ms; private memory 0.43 GiB, file pages tens of MiB. Read: open 10 to 16 s,
  private memory 5.9 GiB.
- Mark 2, mapped: open about 1.5 s; flop p50 about 1.1 s and max about 2.8 s, turn p50
  about 10 s and max about 28 s, river p50 about 0.2 s and max about 1.1 s; the bench about
  120 s; private memory 0.8 to 1.0 GiB plus 0.23 GiB of mapped pages; cold and warm alike.
- serve (f and g): about 9.4 s each for the 8 hands (28 decisions here).
- Python: `"differ": 0` (500 hands gave 1,915 decisions here; 300 give fewer).
