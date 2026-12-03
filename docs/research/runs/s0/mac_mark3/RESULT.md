# Mark 3 on Kevin's Mac: the results (run 3 Dec 2026)

Written by a worker session for Manager Fred from the records in `results/` (committed as they
came from Kevin's zip; the per-hand files, about 150 MB, and the bank's candidate list, 27 MB,
left out; the home folder is written `~`). The brief is `../MAC_MARK3.md`; each item below is
read as it and the plans it cites declared (ROADMAP S0-min item 7, `split.py`, `../spot_bank.md`
"On Mark 3", `../lbr6.md`), not judged again. $0: Kevin's 8 GB M3 MacBook Air (`machine.json`:
Apple M3, 8 cores, 8 GiB, macOS 27.0.1, Python 3.14.10), the 1,024M file
(`strategy-1024000000.bps`, 5,881,958,696 bytes) memory-mapped, the k200 tables checked as the
file's own by `check`. Seeds as registered: `mark3-g4-split` 1,300,801, `mark3-bank-harvest`
1,300,811 to 1,300,815, `mark3-lbr6` 1,300,821 (fcpa6) and 1,300,822 (wide-T).

**In short.**

| Item | Status | Result |
| --- | --- | --- |
| G4's loss split, training tables (the decision) | Done | The strategy's share of the loss is **0.44 (95% 0.34 to 0.54)**. Not over half, so roadmap item 7's line does not send L3 to Kevin on this reading |
| G4's loss split, held-out tables | Done (reported only) | Reading share 0.52 (0.41 to 0.63); G4's 6M stand-in gave about 0.25 |
| LBR6 fcpa6 | Done | **+42.0 ± 2.9 bb/100** on all-in equity, A6 +42.4 ± 2.5 |
| Spot bank: harvest, build | Done | 44 spots, the run-3 quotas, 1.1 hours |
| Spot bank: check | Done | 44 of 44 over tolerance on its own bank (expected by construction) and on the lab bank (expected from the mechanism; it does not separate Mark 3 from the lab file) |
| LBR6-wide-T | **Not done** | Stopped by Kevin after about 9.5 hours without a result (brief: 1 to 1.5 hours) |
| `data/spot_bank/` replaced by Mark 3's bank | Not done | `spot_bank.md` step 2 says Mark 3's bank replaces it; left for the manager (it changes CI's test data) |

## 1. G4's loss split (S0-min item 7)

`split/split.txt` (from `split.py`), `split/analyze.txt` (from G4's `analyze.py`). Blueprint
minus B0, "replayed 6 times", bb/100, 6,000 hands a table on one seed (so the tables share their
decks, and a deck is one unit in every SE and in the bootstrap). As built is main's agent; the
counterfactual is main's read rule `never-all-in` (no raise read as all in, the rule G4's patch
tried). Gained is paired (same hands and draws); the reading's share is gained over the loss
as built, and the strategy's share is the rest. By `split.py`'s definition the strategy's share
also holds limps read as opens and every other reading the counterfactual leaves alone.

| Table | Set | As built | No all-in reads | Gained | Reading share (95%) | Off the tree, as built and not |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| fish247 | training | -19.9 ± 5.2 | -19.3 ± 5.2 | +0.6 ± 1.0 | 0.03 (-0.06 to 0.15) | 1.4%, 0.3% |
| lags | training | -41.0 ± 8.2 | -4.5 ± 5.4 | +36.5 ± 6.1 | 0.89 (0.69 to 1.20) | 20.4%, 2.9% |
| maniacs | training | -116.1 ± 13.2 | -34.9 ± 9.1 | +81.2 ± 11.2 | 0.70 (0.57 to 0.83) | 39.7%, 5.2% |
| mixed | training | -30.9 ± 7.5 | -6.3 ± 6.5 | +24.6 ± 4.9 | 0.80 (0.51 to 1.32) | 13.3%, 1.4% |
| nits | training | +1.9 ± 3.6 | +9.2 ± 3.1 | +7.3 ± 1.9 | no loss to split | 7.4%, 1.9% |
| stations | training | -83.0 ± 11.7 | -83.5 ± 11.9 | -0.6 ± 1.7 | -0.01 (-0.05 to 0.03) | 2.8%, 0.6% |
| tags | training | -18.9 ± 5.3 | +3.2 ± 3.9 | +22.0 ± 3.5 | 1.17 (0.83 to 2.09) | 13.2%, 1.7% |
| **training, pooled** | 42,000 hands | **-44.0 ± 4.4** | **-19.4 ± 3.3** | **+24.5 ± 2.8** | **0.56 (0.46 to 0.66)** | |
| heldout | held-out | -30.3 ± 7.5 | -12.6 ± 5.5 | +17.7 ± 5.1 | 0.58 (0.35 to 0.89) | 10.9%, 1.3% |
| regulars | held-out | -49.0 ± 7.4 | -17.3 ± 5.6 | +31.7 ± 5.6 | 0.65 (0.48 to 0.84) | 11.8%, 1.4% |
| switchers | held-out | -72.5 ± 10.8 | -43.8 ± 8.8 | +28.7 ± 6.9 | 0.40 (0.25 to 0.56) | 18.3%, 2.1% |
| wildcards | held-out | -45.0 ± 7.2 | -20.7 ± 6.0 | +24.3 ± 4.8 | 0.54 (0.37 to 0.73) | 12.9%, 1.6% |
| **held-out, pooled** | 24,000 hands | **-49.2 ± 5.6** | **-23.6 ± 4.0** | **+25.6 ± 4.0** | **0.52 (0.41 to 0.63)** | |

**The decision (training tables only).** `split.py`'s line: "the strategy's share of the loss
is 0.44 (95% 0.34 to 0.54), not clear of half". Roadmap item 7 (the line is marked "proposed" in the
roadmap): if over half of the 1,024M file's loss is strategy against
exploitable bots rather than reading, opponent adaptation (L3) goes to Kevin as a candidate
before S1b.0 ranks. The point estimate, 0.44, is under half, and so is the interval's lower
end, 0.34; neither reading of "over half" is met, so **this measurement does not send L3 to
Kevin**. The interval does reach 0.54, so the data don't rule out a share just over half: the
reading and the strategy cost about the same. Reported beside it, not part of the line: with no
raise read as all in, the file still loses 19.4 ± 3.3 bb/100 to B0 on the training tables
pooled, and 23.6 ± 4.0 on the held-out ones.

The tables differ widely. Where the bots raise odd sizes (lags, maniacs, mixed, tags) most of
the loss is reading: tags turns positive (share 1.17) and lags nearly even. Where they rarely do
(fish247, stations) the counterfactual changes almost nothing (39 and 56 hands changed of 6,000)
and the loss is strategy: -19 and -83 bb/100. Pooling weighs maniacs most (-116 as built).

**The held-out tables (reported, never a choice)**, beside G4's 6M figure (the diagnosis of
1 Dec, `experiments.md` "G4: the diagnosis": the 6M stand-in, 3,000 hands a table, seed 8501,
with G4's patch, which is this rule):

| Table | 6M as built | 6M gained | 6M share | Mark 3 as built | Mark 3 gained | Mark 3 share |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| heldout | -56.1 | +13.0 ± 6.7 | 0.23 | -30.3 | +17.7 ± 5.1 | 0.58 |
| regulars | -42.0 | +19.3 ± 5.9 | 0.46 | -49.0 | +31.7 ± 5.6 | 0.65 |
| switchers | -141.8 | +27.4 ± 13.2 | 0.19 | -72.5 | +28.7 ± 6.9 | 0.40 |
| wildcards | -61.5 | +16.3 ± 6.6 | 0.27 | -45.0 | +24.3 ± 4.8 | 0.54 |
| **pooled** | **-75.4** | **+19.0 ± 4.3** | **0.25** | **-49.2** | **+25.6 ± 4.0** | **0.52** |
| stations (training) | -206.5 | -11.8 ± 5.4 | | -83.0 | -0.6 ± 1.7 | |
| mixed (training) | -67.8 | +16.5 ± 7.0 | 0.24 | -30.9 | +24.6 ± 4.9 | 0.80 |

(The 6M shares are gained over the loss from that table, computed here.) The rule gains about
as much on Mark 3 as on the 6M file, and Mark 3 loses less to start with, so the reading is
about half of Mark 3's loss where it was a quarter of the 6M file's: as G4's write-up warned,
the stand-in's shares said where the loss comes from, not how much of the 1,024M file's. The
rule no longer costs at `stations` (6M: -11.8 ± 5.4).

**Beside G4's own gate figures** for the same file (seed 8501, 20,004 hands, as built):
heldout -25.5 ± 4.0, regulars -24.5 ± 4.2, switchers -72.9 ± 6.2, wildcards -28.8 ± 4.0, pooled
-37.9 ± 2.35; stations -59.6 ± 6.2, mixed -36.4 ± 4.3. Here, on another seed and 6,000 hands:
pooled held-out -49.2 ± 5.6 (difference -11.3 ± 6.1). One table is further apart than the rest:
`regulars` -49.0 ± 7.4 against -24.5 ± 4.2 (difference -24.5 ± 8.5, z -2.9, one of six tables
compared; wildcards z -2.0, the others under 1.8). The agent as built should be G4's (S1a's read
rules are off by default); not investigated here, and the held-out figures decide nothing.

Checks: every run exited 0; `analyze.txt` reports 0 errors at every table.

## 2. LBR6 fcpa6

`lbr6/fcpa6.json`: LBR6 at one seat among five copies of the file, 20,000 deals (120,000 hands),
seed 1,300,821, 4 threads.

| Figure | bb/100 |
| --- | ---: |
| All-in equity | **+42.0 ± 2.9** |
| A6 | **+42.4 ± 2.5** (A6 minus all-in equity +0.4 ± 2.0, SE ratio 0.85) |
| Actual chips (not judged) | +44.2 ± 3.2 |

Illegal actions 0 (LBR6 and the file); unexplained actions 0. Where it wins: flops of two
players +31.7 ± 2.7 (64.9 bb/100 in those hands), three +10.1 ± 1.2, four +0.2 ± 0.3; hands
that end before the flop (46% of them, LBR6 plays the file there) -0.05 ± 0.2.

Beside the repository's other fcpa6 readings (`../lbr6.md`):

| File | fcpa6, all-in equity | fcpa6, A6 | BR6 |
| --- | ---: | ---: | ---: |
| Lab 1M, seeds 2 to 4 (8,000 deals each) | +47.1, +49.9, +49.0 | 47.2 ± 3.0 pooled | 262.0 ± 4.6 (512M) |
| Lab 16M, seeds 2 to 4 | +55.3, +64.3, +61.5 | 58.5 ± 2.0 pooled | 59.2 ± 2.4 (512M) |
| **Mark 3, 1,024M** (20,000 deals) | **+42.0 ± 2.9** | **+42.4 ± 2.5** | 6.1 (G3) |

What `lbr6.md` declared for this reading: the speed (projected 800 hands a second a thread, 250
to 1,100: measured **774**), the sd (projected 430 to 575 a deal on all-in equity, 315 to 455
with A6: measured about **410** and **350**, inside and near the low end), and, for S0.2's
ranking check, that fcpa6's winnings by street and players be reported beside any ranking and
that BR6 be read as the measure on the menu, LBR6-wide as the measure off it. So: fcpa6 reads
Mark 3 as a little less exploitable than both lab files (by about 5 against 1M and 16 against
16M on A6), while BR6 puts it 10 to 43 times lower (6.1 against 59 and 262; G3's BR6 for Mark 3, the lab's at
512M iterations). As on the lab pair,
fcpa6's one-step pot-and-all-in play reaches little of what BR6 measures, and it finds about the
same 42 to 60 bb/100 on every file; its winnings are mostly heads-up flops, as on the 16M file
(+46.3 of its total there). No ranking check is read here: the 16M side of S0.2's pair on the
same settings and seeds isn't run, and the pass rule is the manager's and Kevin's.

## 3. The spot bank on Mark 3's play

`bank/` (the build's 44 spots and `index.json`; the checks' tables), `logs/bank-*`.

**Harvest** (the five lineups of `spot_bank.md`, 200,000 hands each, seeds 1,300,811 to
1,300,815): 264 s of play, 2.50 GB harvested (1.83 GB the largest lineup, the all-`mixed` one),
trimmed lineup by lineup to 27.3 MB of candidates; `cand.jsonl` from `mix.py` as declared.

**Build** (run 3's quotas, `--tries 40`, 4 threads): 3,962 s, 56 solves, 0 failed, 44 kept, every
stratum filled:

| Stratum | Candidates | Solved | Over tolerance (marginal) | Kept |
| --- | ---: | ---: | ---: | ---: |
| `all-in-read`, river, 2 | 80 | 8 | 8 (0) | 8 |
| `off-tree`, river, 2 | 80 | 11 | 8 (0) | 8 |
| `limp-read`, river, 2 | 64 | 7 | 6 (2) | 4 |
| `all-in-read`, turn, 2 | 80 | 6 | 6 (0) | 6 |
| `off-tree`, turn, 2 | 80 | 9 | 6 (0) | 6 |
| `all-in-read`, river, 3 | 49 | 6 | 6 (0) | 6 |
| `off-tree`, river, 3 | 66 | 9 | 7 (1) | 6 |

The longest solve was 693 s (an `off-tree` turn spot that came out under tolerance); the lab's
build of the same quotas took 6,081 s for 55 solves in the container. The recorded play loses
0.57% to 47.5% of the pot (median 8.6%), pots of 2.5 to 275 big blinds; tolerance 0.5% of the
pot at every spot.

**Check** (`bank check --agent blueprint:<the file>`, exit 1 both times, as the brief said to
expect):

| Bank | Over tolerance | Loss, % of the pot: range (median) |
| --- | ---: | --- |
| Mark 3's own (above) | **44 of 44** | 0.57 to 47.5 (8.6) |
| The lab bank (`data/spot_bank/`, found with the 16M lab file) | **44 of 44** (1 marginal) | 0.53 to 50.4 (12.1) |

**Expected, not a finding.** On its own bank 44 of 44 is true by construction: `bank build`
keeps a spot only when the file's recorded play there loses more than the tolerance plus twice
the drift, and `bank check` replays the same file at the same spots (`spot_bank.md`, "On Mark
3", step 3: "every spot over its tolerance (they were found with it)"). It confirms that the
check reproduces the harvest's play: every loss matches the index's recorded loss to 0.0005% of
the pot. On the lab bank 44 of 44 was not guaranteed but is what the bank's design predicts:
the three classes are mistakes of the table blueprint's reading of off-menu bets (a raise read
as all in, a call off the tree, a limp read as an open), the same mapping in both files, which
more training doesn't change (`spot_bank.md`, Coverage; the crate README). Mark 3 loses about
as much there as the lab file did (median 12.1% against 10.4%; lower on 22 of the 44). Neither
check measures Mark 3's strength: the bank exists to show which of these mistakes a repaired
agent (S1a's R0) fixes, on the same spots.

**Declared next step, not done here.** `spot_bank.md` step 2: Mark 3's bank "replaces
`data/spot_bank/` (its README apart) and `cargo test --release -p bank` runs on it". The 44
spots and the index are in `results/bank/spots/` ready for that; it changes CI's test data (the
bank's tests run on that folder), so it is left for the manager.

## 4. LBR6-wide-T: not run to completion

The last step, `lbr6 --settings wide-t --deals 20000 --seed 1300822 --threads 4 --load map`,
started at 23:26:53 (`all.log`). It prints nothing until its end (`logs/lbr6-wide-t.*` are
empty), and it had not ended after about 9.5 hours, when Kevin stopped it at the manager's
suggestion. Kevin's observation while it ran (relayed by the manager, not in the records): about
394% CPU and about 70 MB resident. The brief's estimate was 1 to 1.5 hours.

**Against the container's estimate.** The dry run ran wide-T on A4's stand-in for 200 deals in
40.1 s on 4 cores (8.4 hands a second a thread), under a cgroup cap of 8 GiB, and scaled that to
about an hour for 20,000 deals; `lbr6.md` projected about 10 a thread on Mark 3 and judged that
"a reading fits Kevin's 8 GB Mac". Two things that estimate did not capture:

- **The Mac's free memory.** All evening macOS reported 4.6 to 7.7 GiB of swap in use and 19% to
  40% of memory free (`steps.jsonl`), so well under the 5.9 GB file's size was free for its
  pages. The dry run charged none of the stand-in file's pages to its wide-T step (cgroup peak
  0.47 GiB, mapped-file pages 0.0), so it measured nothing about how much of the file wide-T
  needs in memory; and `lbr6.md` notes that macOS doesn't keep a mapped file's pages the way
  Linux does.
- **The work per deal.** The stand-in's made-up probabilities don't play like Mark 3, and 200
  deals is a short sample of wide-T's local decisions (219 ms each with five opponents on the
  lab file).

70 MB resident for a process reading a 5.9 GB map says the file's pages were not staying in
memory, which supports paging. The near 400% CPU says the four threads were mostly running
rather than waiting on the disk, so paging alone may not be the whole story. With no output
before the end, how far it got and its speed on the Mac are not known. What is known: the
brief's 1 to 1.5 hours is wrong for this Mac in the state it was in, and the step should not be
run again as written (the brief is corrected, below).

**The cheapest ways to get the figure** (none launched; all $0 except where a download is
needed, and moving the file anywhere is Kevin's call):

1. **Measure the speed on the Mac first**: the same command with `--deals 200` (each deal's
   seed is derived from the seed and the deal's number, so 200 deals are the first 200 of the
   full run). A few minutes if the Mac is near the container's speed; if it is not done in 30
   minutes, stop it and the Mac is not the place for wide-T. The result sizes any longer run.
2. **Fewer deals**: 2,000 deals (12,000 hands) would give an SE of about 13 bb/100 on A6 and 20
   on all-in equity at the lab's sd (`lbr6.md`; twice that at twice the sd). A descriptive
   reading, not a gate-sized one (a gate needs 133,000 hands a side or more, `lbr6.md` Sizes).
3. **More free memory**: restart the Mac and run nothing else, so less swap competes with the
   file's pages. Untested whether it is enough.
4. **Fewer threads** (`--threads 2` or `1`): fewer deals in flight touch fewer of the file's
   pages at once. Untested; if the run is CPU-bound it takes proportionally longer.
5. **A cloud session's container** (this one has 15 GiB of memory and 4 cores, so the file stays
   in the page cache, and the dry run's hour applies): needs the 5.9 GB file in the container
   (from the bucket, a few dollars of egress at most by ROADMAP item 7's line, or another route)
   and the k200 tables built here (under half an hour). Kevin's call.
6. **A progress line in `lbr6`** (a code change, $0): a stopped run would then say how far it got.
   Proposed, not made.

`--load read` is not an option on the Mac: it reads the 5.9 GB file into 8 GB of memory.

## 5. Time and memory per step

Measured by `mark3.py` (`steps.jsonl`): wall time, and macOS's peak memory footprint of the
command's largest process. The brief's column is its "On the Mac, expected".

| Step | Brief, expected | Measured on the Mac | Peak footprint, GiB |
| --- | --- | --- | ---: |
| check | seconds | 7.7 s (200 hands played) | 0.36 |
| bindings | 5 to 15 minutes | 34.9 s | 0.04 (pip; 0.49 resident at most) |
| split, 22 table runs | 2 to 3 hours | 121 to 440 s a run, **1.68 hours** in all | 0.36 to 0.44 |
| split-report | seconds | 9.3 s | 0.07 |
| lbr6 (fcpa6) | 2 minutes | 46.9 s (774 hands a second a thread) | 0.44 |
| bank-harvest | 15 to 20 minutes, at most about 2.5 GB of disk at a time | 4.8 minutes (play 264 s, trims 23 s); at most 1.83 GB at a time | 0.38 to 0.43 |
| bank-build | 2 to 4 hours, under 1.5 GiB | **1.10 hours** (56 solves) | **1.64** (1.42 resident) |
| bank-check | seconds | 7.4 s each | 0.41, 0.44 |
| lbr6-wide (wide-T) | 1 to 1.5 hours | **stopped after about 9.5 hours, no result** | about 70 MB resident (Kevin) |
| pack | seconds | run by hand after the stop (not in `steps.jsonl`) | |

Everything up to wide-T took 2.9 hours of wall time (20:33 to 23:27, after `check` and
`bindings` at 19:45), against the brief's 5 to 8 for the same steps: the M3's cores are faster
than the container's, and the bank's build met quicker solves than the lab's. The build's peak
footprint, 1.64 GiB, was over the brief's "under 1.5 GiB" (its resident peak, 1.42, under it);
it ran without trouble. Page-ins in `steps.jsonl` are the whole Mac's, not the command's, so
they aren't read as the steps' own.

## Files

- `results/all.log`, `results/check.log`: what the steps printed. `results/steps.jsonl`: time,
  memory, swap and free memory of every command. `results/machine.json`: the Mac.
- `results/split/`: `split.txt` and `split.json` (`split.py`), `paired.jsonl`, `analyze.txt`.
- `results/lbr6/fcpa6.json`: the fcpa6 reading (wide-T has none).
- `results/bank/`: `check-own.txt`, `check-lab.txt`, `spots/` (the 44 spots and `index.json`).
- `results/logs/`: each command's own output.
