# Our bot against a strong bot somebody else made ($0, offline)

**Status: done**, all on 23 December 2026, $0. The owner approved it the same day (step 2.6 of the audit's
plan, moved to the front after the outside review).

Nobody had ever measured our six-player bot against a strong bot that somebody else made. This folder makes
that possible, and holds the first readings.

**The answer.** Our best plain file is behind the outside bot's plain file by **1.41 ± 0.15** bb/100 (24 December, $1.09,
`full_size/RESULTS.md`). A small file of ours, trained for one hour on 4 cores, was behind by 2 to 3.4. Both sides played without search.

## Where it stands

| Step | State |
| --- | --- |
| 1. Can it run here? | **Yes**, on a free container |
| 2. The bot runs as its own program, untouched, offline | Done |
| 3. The adapter, with tests that need no download | Done (`engine/crates/outside`) |
| 4. The proof | **Passed**, all four parts |
| 5. First strength reading at lab scale | **Done**, repeated on fresh deals |
| 6. The full-size match | **Done** on 24 December: both our files are behind, `full_size/RESULTS.md` |

## The bot

[Poker Sharingan](https://github.com/markokraemer/poker-sharingan), Apache-2.0: a six-player No-Limit Hold'em bot at 100 big
blinds, made by the Pluribus recipe, as ours is. Its author publishes several files. We use the smallest.

| | |
| --- | --- |
| Code | commit `6a11d9b4e44e4819ed5eacb53552118ed1374f1b` (7 Nov 2026), built with its own locked versions, cargo 1.97.0 |
| Weights | "B", `B-local-2e10.plcp`, version `7cc90baa6c4350692668dd70e29601d5590a0d71`, sha256 `cac8885131607607292f82794d870df4cb008a64a36863e0c2f105881151a264` |
| Size of B | 2.38 billion situations, 20 billion training rounds, 200 card groups |
| How B ranks | By the author's own test, 0.16 ± 0.07 bb/100 behind the file it calls SHARINGAN-1 (124.7 GB) |
| **What we don't play** | SHARINGAN-1 itself, or its newer SHARINGAN-2 (169.9 GB). Neither fits on this disk |

## What it needs

| | Needed | This container |
| --- | --- | --- |
| Disk | 28.3 GB for the weights, 0.3 GB for the card groups, about 1 GB to build | 60 GB free |
| Memory | It reads the file from disk as it goes. More memory only makes it faster | 15 GB |
| Speed, search off | | 0.7 to 3 ms a decision |

GitHub and Hugging Face were both reachable. No account was needed.

## Steps

```bash
git clone https://github.com/markokraemer/poker-sharingan ~/outside/code          # then check out the commit above
CARGO_TARGET_DIR=~/outside/build RUSTFLAGS="-C target-cpu=native" cargo build --release --locked \
  --manifest-path ~/outside/code/Cargo.toml -p sharingan-serve -p bench --config 'profile.release.panic="unwind"'
docs/research/runs/outside_bot/download.sh ~/outside                              # 28.6 GB, checks every checksum
docs/research/runs/outside_bot/serve.sh ~/outside 8391 --no-search                # leave it running
(cd engine && cargo build --release -p outside)
docs/research/runs/outside_bot/offline.sh ~/outside engine/target/release/outside-match \
  --strategies OURS.bps,outside:127.0.0.1:8391 --deals 10000 --seed 1
```

**Treated as untrusted.** Its server code was read before it was built: it calls out only if one option is set
(`--arena-auth-url`), and we don't set it. It runs as a user without rights, in a network that holds nothing but
the machine's own loopback. None of its code is in our repository.

## The rules, one by one

Read in its documentation and its code, against ours. Besides, **the adapter compares its list of legal moves with
ours at every decision**, to the chip. Over all 36 million decisions of the proof and the matches they never differed.

| | Outside bot | Our arena | Same? |
| --- | --- | --- | --- |
| Stacks | Trained at 100 big blinds; any stack is accepted | 100 big blinds, every hand | Yes |
| Blinds | 50 and 100 | 50 and 100 | Yes |
| Antes, straddles | Not supported | None in these matches | Yes |
| Seats | Small blind is the first seat after the button | The same; the button is seat 0 | Yes |
| Amounts | The street's total bet | The same | Yes |
| Smallest raise | The last full raise; the big blind at the start of a street | The same | Yes |
| All in below a full raise | Allowed. Players who already acted can only call or fold | The same | Yes |
| Several short all-ins that add up to a full raise | Don't reopen the betting | Do reopen it | **No**, but it needs unequal stacks |
| Raising when nobody left can put in more | Listed as legal if somebody still has chips | Not legal | **No**, but it needs unequal stacks |
| Folding when checking is free | Read as a check | Not legal | Never happens |
| Most it puts in | 150 big blinds a hand | | Can't matter at 100 |
| Rake | None | None | Yes |

So these matches must stay at equal stacks. The adapter would count a difference as an error, not hide it.

## The proof

One figure is bb/100 with one standard error. Search is off. The result files are in `results/`.

| Asked for | Result |
| --- | --- |
| 10,000 hands without an illegal move | **Pass.** 10,200 hands, the bot in two seats among four test bots that bet odd sizes: 24,611 decisions, 0 illegal moves, 0 refused questions |
| The same deal and seed give the same move twice | **Pass.** The same match played twice gives the same result to the last digit |
| Its result against itself is 0 | **Pass.** One among five copies of itself, 180,000 hands: -0.74 ± 1.50 (AIVAT -0.96 ± 1.15). 1.7 million decisions, 0 illegal moves |
| One number of its author | **Pass**, with a catch, below |

**The author's number.** One of the bot against five calling stations, bb/100:

| Who measured | Plain | Luck-corrected (AIVAT) |
| --- | --- | --- |
| Our arena, 120,000 hands | +852.7 ± 16.1 | +859.6 ± 14.6 |
| The author's own test program, same code and weights, run here, 180,000 hands | +849.7 ± 18.3 | +862.5 ± 11.6 |
| The author's log of 12 October (`docs/DEVLOG.md`) | | +375, no error given |

Our number and the author's program agree. The figure in the log doesn't, for either of them. It is older than
several changes to the code that plays the file, which is probably why. That cause was not tested.

**Seen on the way.** Against calling stations the bot has no stored answer for 34% of its decisions: pots with that
many callers hardly came up in its training. A simple rule on hand strength answers there. Against a tight bot
it's about 1%.

## The first strength reading: the plan, written before it ran

**Our file.** Today's tree (`six-lean`) with 200 card groups in every round after the flop, trained for one hour on
4 threads with the audit's fast trainer (`vec_lab.rs`, which stays out of this branch), seed 1,316,901. Copies are kept after
15 and 60 minutes. It plays with our usual reading of bets it doesn't know (`never-all-in+near-all-in`).

**The matches.** Search off on both sides, duplicate deals.

| Match | Deals | Seed | Again on fresh deals |
| --- | --- | --- | --- |
| One of ours among five of theirs | 200,000 | 1,316,905 | 1,316,907 |
| One of theirs among five of ours | 200,000 | 1,316,906 | 1,316,908 |

The 15-minute copy plays the first two matches too, on the same deals, to see whether more training still helps.

**How it is read.** The plain score with all-in luck removed is the figure. The luck-corrected one (AIVAT) stands beside it: it
was never validated for this bot. Both seatings are shown, and neither is dropped. It is a reading, not a gate: nothing is
adopted or rejected on it.

## The first strength reading: the result

bb/100 with one standard error. A plus means the lone seat wins. Its five opponents share the opposite.

| Match | First deals | Fresh deals | Both together | Luck-corrected, both together |
| --- | --- | --- | --- | --- |
| **One of ours** among five of theirs | -3.26 ± 0.69 | -3.50 ± 0.70 | **-3.38 ± 0.49** | -3.57 ± 0.36 |
| **One of theirs** among five of ours | +2.24 ± 0.70 | +1.74 ± 0.70 | **+1.99 ± 0.49** | +2.17 ± 0.36 |

More training still helps a lot. On the first deals, the same file after 15 minutes and after 60:

| Match | 15 minutes | 60 minutes |
| --- | --- | --- |
| One of ours among five of theirs | -5.80 ± 0.71 | -3.26 ± 0.69 |
| One of theirs among five of ours | +4.62 ± 0.72 | +2.24 ± 0.70 |

7.2 million hands in all, 34 million decisions of the outside bot, no illegal move and no refused question on either side.

**What it shows**

- The outside bot's plain file is stronger than our one-hour file. Both seatings say so, and both repeat on fresh deals.
- The gap is small for the difference in work: about 4 core-hours for ours against roughly 600 for theirs (its author's 9.5
  hours on a 64-core server).
- Four times the training closed about 2.5 bb/100 of it.

**What it can't show**

- **Whether our real bot is stronger or weaker than theirs.** Our full-size files were trained far longer. (Measured since:
  `full_size/RESULTS.md`.)
- Anything about search. It was off on both sides. By its author's own test, their search adds 8.7 ± 1.4
  bb/100 at a table of five SHARINGAN-1 files without search (the author gives 95% ranges; here they are one standard error).
- Which part of the gap comes from training, from the bet sizes or from the card groups. The two bots differ in all three.
- How we do against their best plain file, SHARINGAN-2. Adding up the author's two comparisons, it is about 0.7 stronger than
  the one played here.
- How a different training seed would do. Lab files of one recipe differ by some 0.3 to 0.5 bb/100. This is one file.

## Seeds

1,316,901 to 1,316,950 (`docs/research/seeds.json`, "outside-bot"). Used: 1,316,901 to 1,316,908, for debugging and the ARM check 1,316,912, and in the full-size match 1,316,913 to 1,316,917. The author's program ran on its own default seed 1.
On the stand-in only, never on the bot: 1,316,931 and 1,316,932 (`AS_BASE.md`), 1,316,934 and 1,316,935 (`COUNCIL_ON_B.md`).
**From other ranges, for the council on B:** cards 1,317,111 (the toy), 1,317,130 (gaps and speed) and 1,317,191 (the trial) from "council-build"; weak tables 1,316,638 (gaps and speed) and
1,316,636 (the trial) from "exam-tuning".

## Files

`download.sh`, `serve.sh`, `matches.sh` (the strength reading), `offline.sh` and `lo_up.py` (the isolated network), `show.py` (prints a result file),
`results/` (every match, the training's line in `train.txt`, its settings in `spec.txt`), `PLAN_FULL_SIZE.md`,
`AS_BASE.md` (should its file be our base? not measured yet) and `as_base/` (the scripts for that),
`cut-before-the-flop.patch` (a file with only the play before the flop, for fcpa6, as one commit for main),
`COUNCIL_ON_B.md` (can our council play on top of it?) and `council_on_b/` (its code as a patch, and the raw output).
