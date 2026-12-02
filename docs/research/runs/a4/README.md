# A4: memory-mapped strategy files and leaf tables (1 Dec 2026)

`docs/research/IDEAS.md` A4, approved by Kevin on 1 Dec 2026 on one condition: any sacrifice
(play that changes, speed, accuracy) is reported to Manager Fred before it is applied, so that
Kevin can decide. The goal: Mark 2 (heads-up search on the 512M blueprint with its leaf tables)
and Mark 3 (the six-max 1,024M blueprint) on Kevin's 8 GB M3 MacBook Air.

The code is PR #92. Mapping is opt-in (`--map on`, `?map=1`): every default, the cloud runs and
both file formats are unchanged, so nothing has been applied. What mapping costs is under "What
it costs", for the decision.

**In short**, under a memory cap standing in for the 8 GB Mac: mapped, the Mark 3 stand-in
plays in 0.43 GiB of private memory (5.9 GiB read, which a 4 GiB cap kills), and the Mark 2
stand-in in 0.8 to 1.0 GiB (read, its 22.2 GB of tables can't even be allocated here;
Phase 7 measured the bench at 24.2 GB). Every answer is the same, bit for bit, read or
mapped, on main's binaries and on this branch's. Decision times are unchanged within this
container's noise, warm and cold. Opening a mapped file still reads it once for its checksum.

## How it was measured

- **Where**: this Linux container, 4 Intel Xeon cores at 2.1 GHz, 15.7 GiB of memory, no swap.
- **Builds**: the release profile before A1's (#101, fat LTO, merged after these runs). Each
  comparison here is between two builds of the same profile; A1 changes no play and makes
  solves 1.2 to 1.5 times faster, so Mark 2's decision times on main now are likely lower.
- **Units**: memory and caps in GiB and MiB (2^30 and 2^20 bytes, as the caps are set); file
  sizes in GB (10^9 bytes).
- **The 8 GB Mac is stood in for by a memory cap**, a cgroup v1 memory limit (`capped.py`) on
  the process and every page it brings in, its own memory and the file pages it touches alike.
  It is a stand-in only: macOS also compresses memory and swaps, its page cache works
  differently, and the system and other apps take part of the Mac's 8 GB, so 4 GiB and 2 GiB
  caps were run too. The cap counts the page cache the process brings in, so a mapped run can
  reach it (the system then drops file pages) without being stopped; only private memory over
  the cap kills. `MAC.md` is the brief that confirms it on the Mac.
- **Cold**: the page cache emptied (`drop_caches`) before the run, so every page comes from the
  disk. On Linux the checksum read when a file opens leaves the file in the cache (macOS reads
  it around the cache, `F_NOCACHE`), so the Mark 3 cold runs also drop the file's pages once it
  has opened (`play_bench --evict on`). **Warm**: straight after the cold run.
- **Memory**: from `/proc/PID/status`, `RssAnon` (private memory: what the system can't drop)
  and `RssFile` (mapped file pages resident: the system drops them under pressure and reads them
  again when needed), sampled every 0.1 s by `capped.py` and at points by the programs.
- **Same play**: fixed seeds; every answer compared to the last bit, or a fingerprint of every
  answer, or reports equal in every field but time and memory.
- `run.sh` holds every command, step by step; `results/` every output. The heads-up blueprint
  checks, the 7-lane serve runs and the Python checks ran as `run.sh` gives them, by hand.

## The stand-ins

None of the real files is in this container: they are in the bucket, downloading them costs
egress, and this work is $0. Each stand-in is the real game at the real size, so memory and
speed are what the real files give; only the numbers in them differ, so nothing here says
anything about strength.

- **Mark 3**: `examples/standin_strategy` on Phase 8's spec (`runs/phase8/trainer.json`: six
  players, 100bb, `six-lean`, k200): the 1,024M file's game, header and layout (2,940,978,705
  slots, 5,881,958,724 bytes against the real file's 5,881,958,696: the header's text differs),
  with made-up probabilities (one action usually dominant, one information set in eight left
  unreached). Written in 100 s with 447 MiB of memory.
- **Mark 2**: the Phase 6 game (200bb, `rich`, k200: `hu_spec.json`, Phase 6's spec with 4
  threads) trained here for 16M iterations (35 minutes; 503,374,485 bytes, the 512M file's
  503,374,487 but for the header's text). Its 7-lane leaf tables were built from 100,000
  deals, seed 7 (Phase 7: 16M deals and 16 lanes; 9.71 GB, 24 minutes). From those, `examples/widen_leaf` made a 16-lane file: the 7
  lanes copied, the 9 where both players are biased made up as `v(s, 0) + v(0, b) - v(0, 0)`
  (22,192,699,466 bytes, the size and layout of Phase 7's).

## The same play

| Check | Before | After | Result |
| --- | --- | --- | --- |
| Mark 3 stand-in, 4,000 six-max hands (29,706 decisions), `play_bench` | read: uncapped, and cold and warm under 8 GiB | mapped: uncapped, and cold and warm under 8, 4 and 2 GiB | fingerprint `9b4b889ec36ca477` in all 10 runs |
| Mark 3 stand-in, `table-match`, 400 deals, seed 3 | main's binary, read | this branch, mapped | the arena reports equal but for their time |
| Mark 3 stand-in, Python `Strategy`, 300 hands (2,206 decisions) | `blueprint:<file>` | `blueprint:<file>?map=1` | 0 answers differ (`float.hex`) |
| Heads-up stand-in, 4,000 hands (15,658 decisions), `play_bench` | read | mapped | fingerprint `1c274ddb79b1ce93` both |
| Heads-up stand-in, LBR `fcpa14`, 300 hands, seed 11 | main's binary, read | this branch, mapped | the same to the last digit: +286.22 ± 277.56 bb/100, 716 decisions |
| Heads-up stand-in, Python `Strategy`, 500 hands (1,915 decisions) | `blueprint:<file>` | `blueprint:<file>?map=1` | 0 answers differ |
| Mark 2 stand-in at 7 lanes, Modicum's choice, `search serve`, 12 hands (55 decisions), `serve_driver.py` | main's binary, read | this branch, read and mapped | every answer the same (probabilities, and each solve's iterations, exploitability, combos and solver nodes) |
| Mark 2 stand-in at 16 lanes in f16, both choosing, `search bench`, 8 hands, seed 7581 | main's binary, read (11.1 GB of tables) | this branch, mapped | the reports equal in every field but time and memory |
| Mark 2 stand-in at 16 lanes, both choosing (Mark 2's agent), `search serve`, 8 hands (28 decisions) | mapped, cold, 8 GiB cap | mapped, warm, 8 GiB cap | the two transcripts the same byte for byte |
| Mark 2 stand-in at 16 lanes, `search bench`, 20 hands | mapped, cold and warm under 8 GiB | mapped, cold under 4 GiB | the play fields equal (every street's mean iterations and exploitability) |

After #92 was rebased onto Phase 10 F0 (#82, the rake and antes through the crates), its
binaries were checked again against the results here (`results/rebased.log`): both
`play_bench` fingerprints, read and mapped; the 12 serve hands at 7 lanes, mapped, against
main's read (all 55 answers); LBR, mapped, against main's read. All the same.

The serve transcripts of the 7-lane runs were compared without each solve's `ms` (the solve's
time, inside `solves`); `serve_driver.py` now leaves it out of the transcript itself. At 16
lanes in f32, reading the tables into memory needs 24 GB (Phase 7), so it can't be compared
here; the Rust tests compare 16-lane f32 tables read and mapped on a small game bit for bit
(`engine/crates/search/tests/mapped.rs`), and the f16 run above compares them at full size.

## Mark 3: the six-max file

`play_bench`, 4,000 hands from seed 1, 29,706 decisions:

| Cap | Load | Start | Open (s) | First 500 decisions, ms: p50 / p95 / max | The rest, ms: p50 / p95 / max | Private memory (peak) | File pages at the end |
| --- | --- | --- | ---: | --- | --- | ---: | ---: |
| 8 GiB | read | cold | 15.7 | 0.0010 / 0.0029 / 2.58 | 0.0009 / 0.0021 / 4.04 | 5.91 GiB | 3 MiB |
| 8 GiB | read | warm | 10.1 | 0.0010 / 0.0031 / 3.46 | 0.0009 / 0.0022 / 4.03 | 5.91 GiB | 3 MiB |
| 8 GiB | mapped | cold | 6.6 | 0.0012 / 0.0355 / 2.20 | 0.0011 / 0.0328 / 4.04 | 0.43 GiB | 10 MiB |
| 8 GiB | mapped | warm | 7.2 | 0.0010 / 0.0071 / 0.06 | 0.0009 / 0.0021 / 0.04 | 0.43 GiB | 63 MiB |
| 4 GiB | read | cold, warm | killed by the cap after 4.2 and 4.4 s | | | 3.95 GiB | |
| 4 GiB | mapped | cold | 6.4 | 0.0013 / 0.0573 / 2.53 | 0.0015 / 0.0498 / 5.53 | 0.43 GiB | 10 MiB |
| 4 GiB | mapped | warm | 7.1 | 0.0010 / 0.0054 / 0.06 | 0.0009 / 0.0022 / 0.03 | 0.43 GiB | 26 MiB |
| 2 GiB | read | cold, warm | killed by the cap after 2.1 and 2.4 s | | | 1.99 GiB | |
| 2 GiB | mapped | cold | 7.1 | 0.0011 / 0.0512 / 4.95 | 0.0011 / 0.0480 / 5.60 | 0.43 GiB | 10 MiB |
| 2 GiB | mapped | warm | 7.6 | 0.0010 / 0.0055 / 0.10 | 0.0009 / 0.0022 / 0.06 | 0.43 GiB | 22 MiB |

- The 0.43 GiB is the game (its betting tree and layout, 6.93M decision points) and the bucket
  tables; read, the file's 5.5 GiB comes on top. On the Mac the system and the apps share the
  8 GB, so read would be close to the edge; mapped it is not.
- A decision reads one block of the file: cold, the ones that reach the disk take about 0.05
  ms more at the 95th percentile (0.002 ms warm); the slowest are a few ms whether read or
  mapped. The file pages a match keeps are tens of MiB.
- Opening: mapped is the checksum read alone (6.4 to 7.6 s here, the hash's speed on this
  machine, the same cold or warm); read also decodes the file into memory (10 to 16 s).

## Mark 2: heads-up search

`search bench` with Phase 7's gate agent (`--leaf-choice both --play average`, 400 / 300 /
1,000 iterations, prune 0.001), 20 hands from seed 7581, 4 threads, the 16-lane tables
mapped, 46 decisions. Open is the run's wall time less the bench's own (start and open).

| Cap | Start | Open (s) | Flop: n, p50 / p95 / max (ms) | Turn: n, p50 / p95 / max | River: n, p50 / p95 / max | Private memory (peak) | Table pages (peak) | Bench (s) |
| --- | --- | ---: | --- | --- | --- | ---: | ---: | ---: |
| 8 GiB | cold | 1.5 | 11, 1,098 / 2,773 / 2,773 | 8, 10,673 / 27,555 / 27,555 | 6, 168 / 1,032 / 1,032 | 0.82 GiB | 0.23 GiB | 117.0 |
| 8 GiB | warm | 1.4 | 11, 1,074 / 2,878 / 2,878 | 8, 10,338 / 27,880 / 27,880 | 6, 199 / 1,086 / 1,086 | 1.01 GiB | 0.23 GiB | 121.5 |
| 4 GiB | cold | 1.4 | 11, 1,008 / 2,666 / 2,666 | 8, 9,884 / 27,988 / 27,988 | 6, 216 / 1,097 / 1,097 | 0.94 GiB | 0.23 GiB | 115.2 |

- Read, as main does, the same command under the 8 GiB cap stops at once: the 22.2 GB
  allocation for the tables fails (on this 15.7 GiB machine without swap even uncapped). Phase 7
  measured the bench's peak at 24.2 GB and a match's at 40.3 GB.
- The private memory is the blueprint's game and buckets, the solver's trees and the turn
  solves. The mapped pages are what the 10 flop solves read from the tables, and the few
  pages of the strategy file that play reads: at most about 24 MiB a solve. Cold, a flop
  decision reads those from the disk, which doesn't show next to a solve of about a second.
- `search serve`, 8 hands (28 decisions) under the 8 GiB cap, cold and warm: flop p50 279 and
  204 ms, max 2,500 and 2,606 ms (5 decisions); turn p50 1,044 and 1,178 ms (3). The whole
  cgroup (driver, server and the pages they brought in) peaked at 0.99 GiB cold.
- **Reading the tables lane by lane** (the file's layout, which mapping reads where it lies,
  against the side-by-side layout of tables read into memory): on the paired 7-lane serve runs
  (the same 55 decisions, read and mapped, on the same idle machine) the flop took 3.8% longer
  mapped (11.65 s against 11.23 s over 11 decisions), but the river, which reads no table, took
  3.5% longer too and the turn 2.2% less: no cost shows above this noise. PR #60 measured the
  read of a flop's tables at 8.0 ms lane by lane against 6.7 ms side by side, about 0.1% of a
  flop decision. The f16 run gave the same picture (flop p50 1,291 against 1,240 ms, turn,
  which reads no table, 10,364 against 9,902).

## What it costs

None of this is applied: mapping is opt-in, and every default stays as it was. For Manager
Fred and Kevin:

1. **Opening still reads the whole file once** (the checksum, kept so a damaged file is
   refused exactly as before): 6 to 8 s for the six-max file here, about 2 s on a Mac SSD at 3
   GB/s if the hash keeps up. Mark 2's open was 1.5 s (the 0.5 GB strategy file read twice:
   the checksum, then the hash that ties the leaf tables to it). Not applied, an option:
   check lazily or not at all when mapped, so that opening is instant; a damaged file would
   then play wrong numbers instead of being refused. A change of checks, so Kevin's call.
2. **Cold decisions wait for the disk**: about 0.05 ms at the 95th percentile for Mark 3, and
   some ms per flop solve for Mark 2 (up to about 24 MiB of tables a solve), not measurable
   next to the solves. On the Mac, under memory pressure, pages dropped are read again.
3. **The lane-by-lane read** of mapped leaf tables: under the noise here (above); about 0.1%
   of a flop decision by PR #60's measure. A file format with the side-by-side layout would
   remove it, but the format stays as it is (not proposed).

No play changes: every check above is bit for bit.

## Files

- `capped.py`: runs a command under a cgroup v1 memory cap, with its peaks.
- `serve_driver.py`: fixed-seed decisions through `search serve`, every answer written.
- `strategy_check.py`: the Python bindings, read and `?map=1`, every answer compared.
- `run.sh`: the steps as run; `hu_spec.json`: the heads-up stand-in's spec.
- `MAC.md`: the brief for Kevin's Mac.
- `results/`: every output (`*.stats` are `capped.py`'s; `mark2.log` and `mark3.log` the
  steps' output, with the read run's failed allocation). In the stats, `cold` is `capped.py`'s
  own option, unused: `run.sh` empties the cache before each cold run. The per-process peaks
  are of the command `capped.py` starts: for the serve runs, the driver; the cgroup's figures
  cover the server too, and a warm run's leave out the pages already cached.
