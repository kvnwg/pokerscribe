# Weak seats with a free opponent: the engine part ($0)

**THE PILOT'S ANSWER, 25 December 2026, 18:10 UTC: no.** With six players and 12 minutes of training, `+one` at p = 0.05, 0.1 and 0.2 loses 1.8, 2.0 and 4.3 bb/100 more among strangers than the file without weak seats (0.4 was allowed), and the attackers win about as much more as without a free opponent. So this code stays on this branch as a record (`PILOT2.md` on `claude/weak-seats-1`; a long training was never measured).

**READY FOR THE PILOT, 25 December 2026, 15:26 UTC. Read the first section before you train: it changes one sentence of your plan.**

**Corrected at 15:54 UTC** with figures from the finished code. One sentence was wrong: `+one` isn't "never worse at the weak players". Station pays it a little less than it pays `+all`. The rest holds.

25 December 2026, on the manager's word. For the session that plays the second pilot (`PILOT2.md` on `claude/weak-seats-1`). Nothing is launched or adopted by this, and nothing here says that a file got stronger.

**Like you're five.** Our bot practises with some bad players at the table and learns to take their money. Now somebody else sits there too, whose only job is to punish our bot when it gets greedy.

## Read this first: there are two forms, and I recommend the one that wasn't ordered

The order was: in a round in which ours learns, every other seat is weak with chance p, **or else a free opponent**. That is built, as `+all`.

With two players it is exactly right. With three it isn't, and the order's own test showed it: with nobody weak at all, what a perfect attacker wins stopped falling: 0.035 and 0.053 chips after 2.4 million rounds, 0.037 and 0.045 after 4.8 million. Today's trainer goes to 0.012, and then 0.011. The likely reason, which the second form bears out: ours only ever practised against a table full of free opponents. It never met one alone among copies of itself, and the exam's attacker is exactly that.

So there is a second form, `+one`: **one free opponent at the table, in a seat drawn at random, and copies of ours in the other seats** (each seat is still weak with chance p first). With two players both forms are the same run, bit for bit. In three-player Leduc `+one` gives the attacker less in every case. From Honest it wins more than `+all`, from Station a little less (1.722 against 1.758, and 2.069 against 2.083):

| Three players, chips a hand | One set of numbers | `+all` (as ordered) | `+one` |
| --- | --- | --- | --- |
| Nobody weak: a perfect attacker wins | 0.012 | 0.044 | **0.013** |
| Honest, p 0.1: ours wins from weak players only / the attacker wins | 0.057 / 0.102 | 0.049 / 0.048 | **0.070 / 0.020** |
| Honest, p 0.3 | 0.177 / 0.485 | 0.160 / 0.088 | **0.176 / 0.067** |
| Station, p 0.1 | 1.818 / 0.222 | 1.758 / 0.106 | **1.722 / 0.075** |
| Station, p 0.3 | 2.085 / 0.558 | 2.083 / 0.259 | **2.069 / 0.196** |

Measured: the mean of two runs of 2.4 million rounds each, by the finished every-hand trainer on one thread (`three_player_table` in `cfr/tests/free_opponents.rs`). Two runs of a trial copy gave `+one` 0.064 / 0.019, 0.169 / 0.065, 1.762 / 0.083 and 2.086 / 0.193. The two runs lie up to 0.02 apart for the attacker, and up to 0.04 for what Station pays. "Honest" bets only good hands, "Station" never folds (`REVIEW.md`). **For six players neither form has been measured, and nobody has a theorem.**

**So please train f10 and f20 with `+one`.** That is a change of your plan's sentence "every other seat is weak with chance p, or plays the free opponent's numbers". It is yours to make, on your page, before your first figure. If you have 12 minutes to spare, `0.1+all` beside it shows which form six players like.

## What to type

`CHANCE` now takes the form behind it. Your `lab.sh` needs no change, because it hands the word on:

```
lab.sh train f10 1318302 GTDR 0.1+one
lab.sh train f20 1318303 GTDR 0.2+one
practise speed SPEC.json SEED GTDR 0+one,0.1 25 3      # its speed; only the first chance says +one
```

`0.1` alone is the first pilot's form, `0` is today's trainer, `0.1+one1:2` gives one round to ours and two to the free opponent.

**Merge `origin/claude/trainer-average-1` into your branch and build again** (`lab.sh build` builds `practise` from the branch). It holds your 194f0a92e. Then run these two, about two minutes together:

```
cd engine
cargo test --release -p cfr --test free_opponents --test visitors
cargo test --release -p council --test practice_table
```

## Your seven checks

| Your check | Answer | Where |
| --- | --- | --- |
| 1. Off, bit for bit today's | Yes. Eight fingerprints taken from the code before the change (two and three players, floats and whole numbers, with weak seats and without) | `without_them_a_run_is_the_one_it_was` |
| 1. p = 0 and the second set on: today's kind of answer | Yes with two players, and with three for `+one`. **No for `+all` with three** (above) | `with_nobody_weak_it_is_the_plain_game` |
| 2. Nobody weak sits in a round of the free opponent, and only the learner plays its numbers there | Yes. No random number is drawn for the weak seats in such a round | `hands.rs`: `iteration_with_visitors`, `round` |
| 3. The free opponent's numbers never reach the file | Yes. Ours' numbers alone, moved into a trainer that has no second set, give the same file byte for byte, places without an average included, written from memory or in blocks | `a_stopped_run_goes_on_as_if_it_had_not` |
| 4. Ours is averaged by its own chance to get there | Yes: only in rounds of the free opponent, where every other seat plays ours. As in today's trainer, the moves of the other copies of ours do count. The weak seats' and the free opponent's don't | `each_round_teaches_one_side` |
| 5. Leduc, two players, p = 0.1: near the exact 0.006 and 0.010 | Near, and still on the way: 0.024 and 0.027 after 400,000 rounds. The table below has it all | `two_players_learn_the_restricted_nash_response` |
| 6. Same discounts, and "a round" means one thing | Yes. A round is one number of the counter, whoever learns. The clock, the discounts and the page count both kinds | `mccfr.rs`: `discount`, `turn` |
| 7. A stopped run can't go on without one of the two | Yes. The checkpoint holds the form, the turns and a number made from the kinds, the chance and the seed. A resumed run refuses to train until the same weak seats sit again, and a spec with other settings is refused | `a_resumed_run_does_not_go_on_without_them`, `..._with_others` |

Your sentence in the trade-offs stays true: ours learns in half of the rounds.

## What is proven

**Two players, against the exact answer.** The best possible play against "weak with chance p, else free to punish us" was solved over the whole tree by another program. The trainer comes this close to it (chips a hand, 400,000 rounds):

| | The exact answer: wins from the weak player / a perfect attacker wins | One thread | Four threads with copies, whole numbers | Short of the best, 1 / 2 / 4 threads | One set of numbers (200,000 rounds): short of the best |
| --- | --- | --- | --- | --- | --- |
| Honest, p 0.1 | 0.177 / 0.006 | 0.188 / 0.024 | 0.188 / 0.028 | 0.015 / 0.028 / 0.019 | 0.081 |
| Honest, p 0.3 | 0.428 / 0.058 | 0.411 / 0.072 | 0.427 / 0.084 | 0.014 / 0.020 / 0.018 | 0.268 |
| Station, p 0.1 | 1.080 / 0.010 | 1.069 / 0.027 | 1.089 / 0.035 | 0.016 / 0.027 / 0.021 | 0.156 |
| Station, p 0.3 | 1.270 / 0.055 | 1.276 / 0.078 | 1.274 / 0.079 | 0.014 / 0.021 / 0.016 | 0.357 |

It is never better than the best, as it must be. What is missing falls with the rounds: at p = 0.1 against Honest it was 0.083 after 20,000 rounds, 0.045 after 60,000 and 0.024 after 200,000.

**Half and half is the right split.** Short of the best after 200,000 rounds, the mean of eight runs, errors 0.0003 to 0.0018:

| Rounds of ours to theirs | 3:1 | 2:1 | **1:1** | 1:2 | 1:3 | 1:5 |
| --- | --- | --- | --- | --- | --- | --- |
| Honest, p 0.1 | 0.032 | 0.027 | **0.024** | 0.024 | 0.026 | 0.029 |
| Honest, p 0.3 | 0.023 | 0.021 | **0.019** | 0.020 | 0.021 | 0.025 |
| Station, p 0.1 | 0.033 | 0.029 | **0.027** | 0.026 | 0.026 | 0.030 |
| Station, p 0.3 | 0.025 | 0.024 | **0.021** | 0.021 | 0.022 | 0.023 |

Two of three rounds for ours is worse everywhere. With three players (tried with `+all`) no split was clearly better than half and half. Ours is averaged only in the other rounds, and a free opponent that learns too little punishes too little.

**No update is lost** on up to 6 threads, with and without copies, over stops and resumes: every whole number added is in the table. **A run stopped and resumed is the unbroken one bit for bit,** wherever in the turns it stops, also with the council's players on real cards. **The settings stand in the file's header** (`training.weak_seats` and `training.free_opponents`), and a spec without them reads and writes as before.

## The price (measured, 4 cores, your lab's tree, 20 groups, 4 threads)

| Who sits there | Rounds a second | Against today's trainer |
| --- | --- | --- |
| Nobody weak, today's trainer | 13,266 | |
| Weak seats, p 0.1, one set of numbers | 11,566 | 13% fewer |
| **`0.1+one`** | **11,502** | **13% fewer** |
| `0.1+all` | 11,133 | 16% fewer |

Measured with the finished code, the mean of six stretches of 25 seconds each, single ones up to 11% off. So the second set itself costs almost no rounds. Half of the rounds have no weak seat, and rounds of ours add nothing to the average. **What it costs is that ours learns in only half of them.** For your discounts: 9,000,000 times 11,502 / 13,266 is about 7.8 million rounds in 12 minutes, but use your own speed test.

- **Switched off it costs nothing.** My first version was about 8% slower with everything off. The trainer is now compiled once with and once without free opponents, and off is as fast as the old program, as far as ten pairs side by side can tell (5% ± 5 faster). In the measurement above it made 13,548 and 11,484 rounds a second, and the old program 13,266 and 11,566.
- **Memory:** 4.84 GB after 726,612 rounds, 4.50 with one set, 4.10 without weak seats. If every place were used it would be 3.7 GB more than with one set (919,740,575 numbers of 4 bytes). Your machine has room.
- **Fewer situations have an average.** After the same 726,612 rounds: 8.6 million without weak seats, 8.9 with one set, **5.8 with `+one`**, 6.5 with `+all`. The file plays the last strategy where there is no average. This may cost among strangers at 12 minutes, and less in a long training. Copies of ours could add to the average in rounds of ours too. In Leduc that changed nothing, and it breaks your check 4, so it isn't built.
- **Your old judges read the new files.** An `lbr6` built from the older commit played 200 deals against one.

## At full size, one honest line

Estimated, from the full-size plan (`../../big_tree/DETAILS.md`): 8.25 billion places at 12 bytes are 99 GB, and the second set adds 33, so **132 GB. That doesn't fit the planned machine** (134.8 GB for everything). The next one is c4a-standard-64 with 256 GB, about $1.71 an hour on Spot and $1.86 with a larger disk, instead of $1.56. The same 1.4 billion rounds would take about 2 hours of training instead of 1.7, and the whole run about **$8 instead of $6**. If ours is to learn in as many rounds as planned, it is twice the rounds, about 4 hours of training and about **$11**. That is over $10, so it would need an independent review. The speed on 64 cores with weak seats has never been measured, and the cloud trainer can't seat them yet.

## What isn't proven

- **Anything about six players.** Leduc has three at most. Which form is better there, and whether the attackers' price goes away, is your pilot's question.
- **How much accuracy the second set costs in a big tree at the same time.** In Leduc with nobody weak: 1.5 times as far from perfect with two players at the same rounds, and with three players and `+one` 1.4 times after 600,000 rounds and 1.1 times after 2.4 million.
- **Training by the real program.** `blueprint train` and the cloud trainer refuse a spec with weak seats, because they have nobody to seat. Only `practise` can. That would be an engineering job before any paid run.
- **A third way to seat them** (each other seat free with chance one half) won a little more from the weak players in Leduc (Honest, p 0.1: 0.076) and gave the attacker a little more (0.022). Not built.
