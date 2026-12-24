# Our own stranger for the exam: one training (cap $4)

**Done on 24 December 2026, for $1.67: it is a stranger (`RESULTS.md`).** Everything below was written before the run and is unchanged. `LAUNCH.md`
has the commands.

**What it is for.** The exam adopts nobody before two full-size strangers sit in it: strong files that sort cards in another way than
ours. One is an outside bot. This is the other (`../README.md`).

**Know before saying yes: the second mark was changed on 24 December, after the free check was read and before the run, by the manager.** The new one
is easier. If the owner prefers the first, it goes back (below, "The second mark was changed").

**Why the plan changed.** It was first written for the fast trainer. That trainer failed its full-size run on 24 December: its file with 18
million rounds was 1.57 bb/100 behind R+, the one with 36 million 0.5 behind. So this file is made with today's trainer, as R+ was.

**What runs**, as one job on one rented machine (c4a-highcpu-64, 64 cores, 128 GB, Spot):

1. One training of 2,048 million iterations on today's tree, seed 1,317,262, on new card tables with 200 groups. It writes a file at 1,024 million too.
2. The last file against R+ (Mark 3's 1,024M file), both ways round: alone among five of R+, and R+ alone among five of it. 3 million deals
   each, seeds 1,317,263 and 1,317,264.
3. The exam's `thinker` (R+ with the quick thinking step) against R+ in the same seat among five of the last file. 5 x 9,000 sessions of 300
   hands, on the exam's tuning seeds 1,316,645 to 1,316,649, the only kind `exam play` takes.
4. The half-way file in the same two matches on the same deals. It shows what the second half brought.

No attackers, no BR6, no speed tests.

**The pass mark, fixed now** (`tools/fast_trainer/stranger.py`, `verdict`). It judges the last file only. It is a stranger if both are true:

| | Must be | Why |
| --- | --- | --- |
| Strong enough | In each of the two seatings, the lower end of the 95% range is above -2 bb/100 against R+ | A weak file would be beaten by anybody, and its table would say little |
| Really strange | `thinker`'s win is gone: the upper end of its 95% range is below +2 bb/100 against R+ | Among copies it wins about 25. The exam needs a table where such a win is worth nothing |

A file that is stronger than R+ passes too. The half-way file decides nothing, and nobody picks the better of the two afterwards. If a mark is
missed, nothing goes into the exam and the figures go to the owner.

**How sure it is.** One standard error is about 0.23 for a seating. A file 1 bb/100 behind R+ both ways passes 98 times in 100, one 1.5 behind 34
times, one 2 behind almost never. For the thinker it is about 0.24:

| If the thinker's true figure is | 0 | +1 | +1.5 | +2 |
| --- | --- | --- | --- | --- |
| The file passes this mark, times in 100 | 100 | 98 | 53 | 2 |

**The strict reading is printed too and decides nothing:** whether the thinker loses by 2.5 standard errors or more.

## Decided, and why

- **Today's tree (`six-lean`), without limps from every seat.** The lab's tree test read +0.68 against strangers that know limps and -0.51 against
  those that don't, so the exam needs one of each. The outside bot can call at every decision, so it is the first kind.
- **Every setting of the training is R+'s own** (`docs/research/runs/phase8/trainer.json`, which the config is written from): 64 threads,
  regrets in steps of 0.01 big blinds with the floor at -3.1 million, 40 discounts of 7 million iterations that end at 280 million, and pruning from
  140 million on. **Three things differ:** the seed, the card tables and the memory layout. The dense layout gives the same numbers bit for bit on
  one thread, faster (`docs/research/experiments.md`, "S1a: the dense layout with the full average"). A test holds the config to this.
- **2,048 million iterations, twice R+'s.** With R+'s own cards, 2,048M was +0.79 ± 0.33 better than 1,024M (22 December 2026, the repeat at the
  tuning tables). That pays for card tables that may be a little worse than R+'s.

## The cards

R+ sorts the hands of a street into 200 groups by how strong they are against eight groups of opponents' hands. The new tables sort them by strength
against a random hand alone, on another seed: `--buckets 200 --seed 1317261 --river-feature equity --turn-histogram equity`. Same number of groups, same
program, another idea of what makes two hands alike.

**How different are they?** Take two hands that R+ puts in one group. How often are they together in the new tables too (and the other way round)?

| | New tables | R+'s own recipe on another seed | Pure chance |
| --- | --- | --- | --- |
| Flop | 22% (25%) | not built | 0.5% |
| Turn | 21% (26%) | not built | 0.5% |
| River | 12% (18%) | 51% (53%) | 0.5% |

So this is a real difference, not only the luck of a seed (`free_check/sorting.py`).

| File | Bytes | sha256 |
| --- | --- | --- |
| `flop.abs` | 1,449,681 | `b3538008788a1b661cec5438af5bff525c88e0490824d61a6fbc5418893cbea3` |
| `turn.abs` | 14,163,754 | `488db7f84bf9bbe866ee4dd636582d4c447b1382033425cdf043aa9c7c222064` |
| `river.abs` | 123,160,725 | `c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8` |

Their checksums are 56e559a65279ddfb, 5848928b509baad7 and f3a72b15b7a91f83. `abstraction-build check` passes (20 checks). The same program rebuilt R+'s
own tables here with exactly R+'s sha256s. Too large for the repo, so `LAUNCH.md` step 2 builds them on the Mac in minutes and compares the sha256s. **Not
tested:** this recipe on a Mac. R+'s recipe gave the same checksums there (`docs/research/runs/phase6/calibration/notes.md`), and the builder uses only
whole-number sums, plain float steps and square roots, so nothing depends on the machine's math library.

## The free check, before paying ($0)

On this container, on today's full-size tree with 200 groups: one small training on R+'s cards and one on the new cards, both with today's trainer and
R+'s settings, the discounts and the pruning's start cut to the length. 40 million iterations each (a file at 20 million too), a 51st of the real length.
About 23 minutes each on 4 threads. The fast trainer made the same pair as a second look (8 million rounds each, no matches). `free_check/run.sh` runs
it, `free_check/read.py` prints these figures.

**1. Are the new cards as good? Yes, as far as this shows.** 3 million deals a seating:

| Files of | New file alone among five old | Old file alone among five new | New minus old |
| --- | --- | --- | --- |
| 20M iterations | +0.27 ± 0.21 | -0.03 ± 0.21 | +0.15 ± 0.15 |
| 40M iterations | -0.33 ± 0.20 | -0.02 ± 0.20 | **-0.15 ± 0.14** |

**2. Does the thinking step lose among the new files? Not in any of three readings.** The thinking step on the old file, against the old file itself in
the same seat, 8,000 sessions:

| Files of | Among five copies of the old file | Among five of the new file |
| --- | --- | --- |
| 20M iterations | not run | +1.89 ± 0.58 |
| 40M iterations | +25.24 ± 0.60 | **+0.05 ± 0.58** |
| The fast trainer, 8M rounds | +25.17 ± 0.62 | **+1.23 ± 0.58** |

Among copies it wins 25, among the new files almost nothing. So the new cards do expose it. But it doesn't clearly
lose, which the second mark first asked for.

## The second mark was changed

**On 24 December, after the free check was read and before the run, by the manager. The owner is told so before saying yes.** Nothing full-size had
been trained.

| | The first mark | The mark now |
| --- | --- | --- |
| The thinking step must | lose clearly: at least 2.5 standard errors below R+ | not win: the upper end of its 95% range below +2 bb/100 |
| Sessions | 15,000 | 45,000, on the same seeds |
| For it | Written before the free check was read | It is what the approved plan asks: "Today's thinking step fails against them" (the audit's `APPENDIX.md`, row 2.3), where "fails" stood for "the thinking added nothing" (X31). It uses the same 2 bb/100 as the strength mark |
| Against it | May turn away a file that does the job: +25 among copies and 0 here would miss it | Chosen with the free check's figures on the table, and easier |

**If the owner prefers the first mark, it goes back** before the launch: one rule in `verdict` and its test. After the run nothing is changed.

**What an easier mark can let through.** A file where the thinking step still wins up to about 1.5. The exam has its own guard: a version wins there
only if it is also ahead by 2 standard errors over all strangers together. And its known bad version, the thinking step itself, must still be
refused by the strangers' limit. That is read against the exam's own small stranger, so this file can't weaken it.

## Will the second mark hold?

**Probably. My guess is four chances in five.** It is a guess, not a measurement. The first mark had about one in four.

- **For it:** the reading most like the real run (today's trainer, 40M iterations) is +0.05 ± 0.58. From 20M to 40M the figure fell by 1.8 ± 0.8, and
  the real files are trained 25 to 50 times longer, so R+ leaves the thinking step less to improve.
- **Against it:** the other two readings are +1.89 and +1.23, near the limit. Nobody has measured it on files as good as R+.
- **A clear loss is not expected.** Every one so far (-6.4 ± 2.9, -8.0 ± 1.4, -11.6 ± 1.2) was a file with 200 groups among files with only 10. Between
  files with equally many groups it never lost clearly: +4.0 ± 2.6 with 10 groups in the audit, and the three here with 200.

**If the file is strong but the thinking step may still win 2**, the outcome is `NOT A STRANGER`. There is no second reading of the same thing.
`file.json` isn't written, and the figures go to the owner, who decides what the file is used for.

## Trade-offs

| Choice | What it may cost, in bb/100 | Who would see it |
| --- | --- | --- |
| The second mark asks for no win, not for a clear loss | Up to about 1.5: so much an idea that only works against copies could still win at this one table | The thinker's figure is printed. In the exam, the other strangers |
| Cards described by equity alone, not by strength against 8 groups of hands | Measured small: -0.15 ± 0.14 at 40M iterations. At full length unknown | The strength mark |
| Pruning as R+ had it, not the later version that is fair to rarely played moves | Unknown. R+ has the same | The strength mark, for what R+'s play reaches |
| 2,048M and not 4,096M | About 0.9 less strong than it could be (+0.92 ± 0.46 with R+'s cards) | The half-way file's matches show the trend |
| No attackers and no BR6 | Unknown: how easy the file is to attack isn't measured. It costs a version nothing: the file is only an opponent, and is never adopted | Nobody here |
| No limps from other seats | 0 for this job. A version that limps is tested on that by the outside bot | The exam's other stranger |
| One training seed | Unknown, luck between trainings | The strength mark sees this file, not another seed's |
| The mark allows 2 bb/100 | Up to 2: a file that much weaker than R+ would still be a stranger | The exam compares versions at the same table, so a weaker opponent is no advantage to either |

Unknown costs count as over the line of 2 bb/100. The owner sees this table before saying yes.

## Coverage

- **Tested**: strength against R+ in both seatings, on the same tree. Whether a win that only works against copies is gone here.
- **Not tested**: weak players, bets off the tree, attackers, other stacks. The job doesn't need them. The exam meets this file with R+'s and
  newer trees, so bets off its tree will come up there: it plays them with R+'s reading rules.

## Time and money

| Part | Minutes (estimates) |
| --- | --- |
| Start, 5.9 GB of R+, builds | 10 |
| Training at 754,613 iterations a second (measured, the first minute, same machine type and tree) | 45 |
| Four checkpoints of 35 GB (41 to 45 seconds each, measured), reports, two files | 5 |
| Matches of the last file, 6 million deals | 2 |
| The thinking step, 5 tables of 9,000 sessions ($0.05 to $0.09) | 4 |
| Matches of the half-way file (about $0.05) | 2 |
| Last uploads | 3 |

**About 70 minutes and $1.80** at $1.52 an hour: the machine $1.445888 on Spot, the rest its disk and address (Google's public price
page, 24 December 2026).

- **The speed is the weak spot of this estimate.** One minute at the start isn't the whole run. R+'s own log took 112 minutes for 2,048M. Today's
  program is 1.71 times as fast on 4 cores without counting the layout, which makes 66 minutes. Then the whole is about 92 minutes and $2.35.
- **Cap $4**, 2 hours and 37 minutes: the machine stops itself before that, so everything stays under 3 hours. A Spot stop loses little: training goes on
  from its last checkpoint (every 15 minutes), the rest from the last finished shard or table.
- **Memory: 128 GB is enough.** The numbers take at most 37.5 GB in training and 54.5 while a file is written (the dense layout's bounds; its bench
  read 29 GB at 64M iterations). The last file is compared with the half-way one, 6 GB more. The matches map three files of 5.9 GB.
- **Disk: 200 GB.** Two checkpoints (71 GB), three files (18 GB), the builds.

At $5 or less and under 3 hours this is a small paid run: this plan, the free check and the cap are what it needs.

## The dry run

**It passed, and again on the final code after the second mark was changed** ($0, 24 December 2026, `dry_run/README.md`). The whole job from nothing, with today's trainer on a small game: stopped in the
training after the half-way file, stopped again between two tables of the thinking step, finished on a third machine. Nothing was trained or
played twice, and both files were written.

**The first try found a bug, now fixed:** after a Spot stop the next machine couldn't run the exam program that the bucket gave back. Every stop would
have ended the paid run there. A test holds the fix.

**On a bare machine it runs too** (Debian 12, Python 3.11, no `HOME`, Rust only where the cloud's start script puts it): once from nothing to the end, in 5
minutes.

Both ended with the second mark missed. That says nothing about the real file: 10 card groups, a toy game and a few hundred sessions.

**Not shown:** 64 threads, 35 GB checkpoints, the real speed, and Google itself.

## Seeds

| Seed | Use |
| --- | --- |
| 1,317,261 | The new card tables |
| 1,317,262 | The full-size training |
| 1,317,263, 1,317,264 | The matches against R+, the same deals for both files. 1,317,265 to 1,317,267 are free |
| 1,316,645 to 1,316,649 | The thinking step, the exam's tuning seeds |
| 1,317,268, 1,317,269 | The free check's trainings: R+'s cards and the new ones, with each trainer. Two earlier tries with the fast trainer were deleted unread |
| 1,317,271 to 1,317,274 | The free check's matches. 1,317,270 wasn't used |
| 1,316,645 on other cards (`--stream 1`) | The free check's thinking step |

The two dry runs use the plan's own seeds on a toy game.

No judging or sealed seed, no held-out table and no LBR6-wide-H.
