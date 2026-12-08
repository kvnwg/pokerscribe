# (b) on R0: the pilot's dry run (8 Dec 2026, $0)

The job (`tools/s1b_r0s/job.py`) is new, so it was dry-run before the pilot's launch (CLAUDE.md,
small paid runs). Everything ran at $0 in a cloud session's container (4 threads, 15.7 GB, no
GPU). Nothing here is a result: the figures check the pipeline, never S's strength.

## 1. The job's tests: 30 passed (43 with the review's fixes and the reader, section 5)

`python3 -m pytest tools/s1b_r0s` on stand-in commands (`tools/s1b_r0s/tests/fake_tools.py`):
- the pilot config is the plan: the agents' strings, Mark 3's size and sha256 as
  `r0_minus_p.json`'s, the seeds in `seeds.json`'s `s1b0-r0-search`, and the sources' digests
  equal to this checkout's;
- malformed configs are refused (among them RL equal to R);
- end to end, the pool's order, a shard failing once (run again) and twice (recorded, exit 2),
  SIGTERM and a restart, the leaf build going on from its parts, a new machine rebuilding the
  leaf, wrong sources, too little disk, another config on the same run, the memory gate, and
  the private-memory reading.

## 2. End to end on the real engine

The pilot's job with a stand-in for Mark 3: a 2M-iteration six-lean file at k10 (320.8 MB, built
here) and the k10 tables, 12 hands a table, the leaf and pfleaf at 2,000 deals, 2 speed deals, 4
slots. Every other setting as `pilot.json`: the same agents (only the file and tables differ),
the same seeds, 16 lanes.

| Step | Result |
| --- | --- |
| Sources, bindings | checked and built; the comparisons import the job's bindings |
| Leaf tables (45,999 turn starts, 16 lanes) | 55.1 s, 188 CPU-s, 294.8 MB, private peak 0.86 GB |
| pfleaf (1,701 flop starts) | 31.1 s, 62 CPU-s, 1.36 GB, private peak 1.23 GB |
| Speed run (S, 8 decisions, one thread) | 0 fallbacks, 0 deadline violations, median 26.7 ms, worst 5.2 s |
| Shards | 36 of 36 done, none failed, `complete: true` |
| R+ against B0 (7 x 12 hands) | 43 CPU-s, about 0.5 core-s a hand |
| S against R+ (7 x 12 hands) | 478 CPU-s, about 5.7 core-s a hand |
| S_pf against R+ (7 x 12 hands) | 496 CPU-s, about 5.9 core-s a hand |
| Largest private peak of a shard | 1.29 GB (S at fish247); least available 11.7 GB |

The hands' CPU varies by table as the lab's did: stations and nits cost about ten times tags and
lags. These are the stand-in's rates (k10 buckets, a 2M-iteration file), not Mark 3's: the pilot
measures those.

Two bugs found and fixed before the run above, both in the job:
- the engine path was relative and every command runs in the files folder: `engine_binary` now
  returns the absolute path;
- `search table-latency` maps the strategy itself and takes `--tables`: it refused R's name
  with `tables=` and `map=1` in it. The job now has an agent RL (`blueprint:<Mark 3>?read=...`,
  R without those two) for the latency harness's record and fallback, checked by the config
  test as exactly R's file and read.

One change after it, from reading its memory figures: the kernel counts the page cache as
available, so a gate of 48 GB available would let the shards' private memory push the leaf
tables (117.8 GB) out of the cache, and the pilot would time disk reads instead of search. The
pilot's reserve is now 174 GB (the mapped files plus 48 GB; `PLAN.md`, "The pilot"). The gate's
code is unchanged and tested; only the config's number moved. The independent review then found
that a gate on available memory alone admits every shard before any has grown (`../REVIEW.md`,
B1): section 5 has the fix.

## 3. `keep` on the real engine (for the judged run)

Added after the above, for the judged run (`PLAN.md`, "The judged run"); the pilot doesn't use
it. The same stand-in with `leaf.keep` on, 6 hands a table (22 shards), in a new folder:
- First start: the leaf built (one attempt), its sha256 recorded, and `s1b-r0s-<file>.leaf` in
  the job's folder the same file as the files folder's (one inode, 294,751,219 bytes); 22 of 22
  shards, exit 0.
- A new machine (the files folder and the done files deleted, the job's folder's copy left, as
  tools/cloud would put it back): the copy's sha256 checked and linked, no leaf build (still one
  attempt), the pfleaf built again (not kept in this config), 22 of 22 shards on the linked
  tables, exit 0.

The job's tests (34) cover the rest: a bad copy removed and built again, a reused record of
another build refused, and the judged draft against the plan.

## 4. The launcher's dry run

`python3 -m tools.cloud --settings <copy of cloud-s1b-r0s.env.example with placeholder names>
launch --dry-run`, with stand-in k200 files at their real sizes:
- "bundle ... (build mode, 148 MB): config/pilot.json, engine-src.tar.gz,
  python-requirements.txt, run.json, supervisor.py, 211 trainer file(s) under files/";
- a machine `c4a-highmem-64`, `SPOT`, `boot-disk-size=320GB`, `hyperdisk-balanced`,
  `provisioned-iops=4000`, `provisioned-throughput=1000`;
- "price $2.3423/h (machine $2.2508, IP $0.0025, disk $0.0890); cap $4.80 buys about 2.0 h";
- "GCE stops it after 2h2m57s of running (the budget)".

Nothing was created: a dry run only prints.

## 5. After the independent review (`../REVIEW.md`)

The job's changes for the review, then the same stand-in run as section 2 in a new folder (12
hands a table, 4 slots), with `memory.shard_gb` scaled to the container (0.5 GB for b, 1.5 for t,
p and the speed run) and a 2 GB reserve:
- **The gate** (B1): a shard starts only if the memory available, less the growth still due from
  the running shards and the new shard's expected peak, leaves the reserve. On the container it
  never bound (the shards' private peaks, 0.48 GB for b and 1.19 for S and S_pf, stayed under
  their reservations); the test `test_the_gate_reserves_each_shards_expected_peak` covers the
  binding case (at most two shards at once, the expectation rising with a larger peak seen and
  never falling).
- **Major faults**: in every done file and the summary. 3 in all, in one R+ against B0 shard, 0 in
  every S and S_pf shard.
- **The warm step**: Mark 3, the leaf tables and the pfleaf read once before the pool (1,975,864,755
  bytes, 0.4 s, already in the cache), between `speed-record` and `pool`.
- **The order** (S4): every t shard before any p shard.
- **The rest**: leaf 56.1 s, pfleaf 30.1 s; 36 of 36 shards, none failed, exit 0; the pool 296 s.
  The figures are section 2's to the last digit (the same seeds; the play doesn't depend on the
  order or the gate).

**The reader** (`tools/s1b_r0s/read.py`, S3) on this folder: G 16.19 ± 38.59, R+ minus B0
-128.07 ± 103.82 and P 43.30 ± 46.44, each equal to `tools/shards.py tables`'s "replayed" ALL line
on the same files; H -111.9 ± 112.6, every deck paired (none left out). S_pf minus S is
27.12 ± 27.12: S and S_pf played the same on 13 of the 14 decks, and with one deck differing the
mean and the SE are equal. Its `--pilot` projection ran end to end, but its numbers mean nothing
here (k10 and a 2M-iteration file, and the container's 15.7 GB under a reserve sized for 512 GB,
so it allowed one slot).

The tests: 43 (the job's and the reader's), among them a failed shard that no longer blocks a
restart (M6), a build that isn't 40 hex digits refused (M8), the kept tables named outside the
results' prefix (B2), the reader's figures equal to compare.py's summary, its prefix rule with a
missing and a failed index, and a shard of another run refused.
