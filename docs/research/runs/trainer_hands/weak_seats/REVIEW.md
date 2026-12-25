# A second pair of eyes on the weak seats ($0)

25 December 2026, 12:25 to 12:55 UTC. Read: `claude/weak-seats-1` at `52b4da36` (engine as in `57688c41`), by the session that made the trembling hand and hasn't written any of this. Every figure below is measured on this machine (4 cores) unless it says estimated.

**In one paragraph.** The code does what it says: I tried to break it with players whose moves give their hands away, and it finds the right answer to them. But it isn't the restricted Nash response that the page names, and that matters: the known promise of that method, a very small price against somebody who attacks the file, doesn't hold for what is built. In a small game that can be solved exactly, a perfect attacker wins about 17 and 27 times as much from the form as built as from the real one (two kinds of weak player), for about the same gain from weak players. So the pilot can go on, but its two attacker readings decide, not the theory. Before money: findings 1, 2 and 3.

## What came of it (added 13:36 UTC)

The pilot chose no form (its page, `claude/weak-seats-1` at `9d4f7d9a`). a10 gives fcpa6 **7.5 ± 1.4** more, where 4 was allowed: the price sits at the attackers, where finding 1 says it must. It also missed the rule against the trembling hand's curve, 9.4 where 9.6 was needed. So findings 2 to 4 wait until somebody takes this up again.

**What stays open:** whether a second set of numbers for the free opponents (finding 1, step 3) keeps the gain and cuts that price in the big game. In Leduc with three players it cut it to between a fifth and a half. In this lab it fits: 5.2 GB in use now, about 7 with it (estimated), and twice the training time for the same rounds. Nobody has built it.

## Findings, worst first

### 1. It is not the restricted Nash response, and it pays more to attackers

**Where:** `engine/crates/blueprint/src/weak_seats.rs:5-8`, `engine/crates/cfr/tests/visitors.rs:182`, `engine/crates/cfr/README.md:419` and the page's "The form". The cause is `engine/crates/cfr/src/hands.rs:781-785`: a seat that isn't weak plays our one and only strategy.

**What is different.** In the restricted Nash response there are two players inside the training: ours, who meets a mixture of a weak player and a free opponent, and that free opponent, who meets **only ours** and punishes every step that ours takes too far. Here the free opponent is our own strategy, and it is busy squeezing the weak players too. So nobody at the table has the job of punishing us.

**Why it costs (arithmetic, two players).** p is the chance that somebody is weak. What a perfect attacker can win is at most

- as built: p/(1-p) times (what ours wins from the weak player minus what **the attacker** would win from it). For a small p this shrinks like p.
- the real one: p/(1-p) times (what ours wins from the weak player minus what **a perfectly balanced player** wins from it). For a small p both factors shrink, so it goes like p squared.

**Measured, solved exactly** (two-player Leduc, full-width solver, chips a hand, the ante is 1). `Honest` bets only with a good hand and folds the rest. `Station` never folds and never raises.

| Weak player | p | Gain from it, as built | Perfect attacker wins | Gain from it, the real one | Perfect attacker wins |
| --- | --- | --- | --- | --- | --- |
| Honest | 0.05 | +0.036 | 0.091 | +0.059 | 0.002 |
| Honest | 0.1 | +0.094 | 0.154 | +0.110 | 0.006 |
| Honest | 0.3 | +0.434 | 0.551 | +0.361 | 0.058 |
| Station | 0.05 | +0.420 | 0.095 | +0.389 | 0.006 |
| Station | 0.1 | +0.473 | 0.168 | +0.434 | 0.010 |
| Station | 0.3 | +0.661 | 0.597 | +0.625 | 0.055 |

(Gain: against the balanced solution, which a perfect attacker can't beat at all.) A smaller p doesn't repair it: gain and price shrink together.

**With three players** no theorem holds any more, and I trained both forms (sampled, 12 million rounds, one run each, so the last digits are luck). The real form keeps an advantage, but a smaller one, and it isn't free:

| Weak player | p | Form | Wins at a table of weak players | Alone among those who never met any | Perfect attacker alone among it |
| --- | --- | --- | --- | --- | --- |
| none | 0 | today's | +0.011 / +0.854 (Honest / Station) | 0 | 0.019 |
| Honest | 0.1 | as built | +0.051 | -0.002 | 0.102 |
| Honest | 0.1 | two sets | +0.038 | -0.011 | 0.051 |
| Honest | 0.3 | as built | +0.177 | -0.035 | 0.486 |
| Honest | 0.3 | two sets | +0.159 | -0.025 | 0.097 |
| Station | 0.1 | as built | +1.823 | -0.032 | 0.222 |
| Station | 0.1 | two sets | +1.722 | -0.045 | 0.111 |
| Station | 0.3 | as built | +2.091 | -0.093 | 0.566 |
| Station | 0.3 | two sets | +2.044 | -0.118 | 0.259 |

**What it would do to our file:** more to win from it for anybody who studies it. How much with six players, in the big game, only the attacker readings say. Leduc's size doesn't carry over.

**What I would do**

1. Now, no code: call it "practice with weak seats" and drop the claim. Read a10's fcpa6 and off6 before any pair starts. The reading's rules 4 and 5 already hold both under +5, and I would keep them as they are.
2. Before money: a stronger attacker on the lab's file, LBR6-wide-T. fcpa6 and off6 are far from perfect attackers, and this is a form whose price sits exactly there. The learned attacker (BR6) belongs to the exam anyway.
3. Only if the form fails at the attackers and nowhere else: a second set of numbers for the free opponents. In one round ours learns, and every other seat is weak with chance p or plays the free opponents' numbers. In the next round a free opponent learns, and all the others play ours; ours adds to its average there. That is the real one with two players. **Its price (estimated):** the free opponents need their regrets only, 4 bytes a slot more: 132 GB in place of 99 at full size, which doesn't fit the planned machine's 134.8 GB with the rest. And our own numbers learn in half of the rounds, so about twice the money for the same training.

### 2. A run that is stopped and goes on would quietly go on without weak seats

**Where:** `engine/crates/cfr/src/mccfr.rs:881-890` ("A checkpoint doesn't record it"). And no program but the lab's `council/examples/practise.rs` and the tests ever sets them: the full-size trainer has no setting for it.

**What it would do:** a Spot machine that is taken away in the middle comes back, reads the checkpoint, and trains the rest with nobody weak. No error, no word in the file's header. The file would be something between the two forms, and nobody would know.

**Repair:** a field in the training settings (kinds, p, the players' seed) that is set in the same place as the threads' copies, is written into every checkpoint's and file's header, and makes a resume with other settings stop. One test: stop, resume, and the result is the same bit for bit as without the stop. Then a dry run, because it is a changed trainer.

### 3. At full size the exam would no longer be a blind judge of weak players

**Where:** `engine/crates/council/src/population.rs:23` with all four letters.

The page sees this and answers it well in the lab: the "unrelated gain". But a full-size file that practised with G, T, D and R meets three tables in the exam that come from the same ideas (`formula`, `amateur`, `learned`). They aren't the same players (other code, other numbers, other recorded hands), but near relatives. Its win there would say little.

**Repair, one of two:** leave two kinds out of the full-size training and let the exam's tables of those kinds count, or fix before the training that the folk and the players of `engine/crates/gut`, written blind, carry the second question for this file.

### 4. The discounts end too late when a round costs more

**Where:** `practise.rs:71-72` and `programs/lab.sh` (9,000,000 rounds expected for every file).

a10 made 7.56 million rounds, so its discounts ended after 32% of its training in place of 27%. Small, and it can only hurt the weak seats, so the pilot's figures stay honest. At full size the 230,000 rounds a second for the discounts were measured without weak seats. **Repair:** take 185,000 to 190,000 there (estimated from the 17 to 20% below), or measure it in the dry run.

### 5. Small things

- **`debug_assert_eq!(*at, id)`** (`weak_seats.rs:148`) isn't checked in a real run. If the line and the decision point ever fell apart, the run would go on with wrong hands. Make it `assert_eq!`: it costs nothing next to 400 ns.
- **p = 0 isn't "bit for bit today's" in `WeakSeats` itself:** `sit` (`weak_seats.rs:118`) draws numbers anyway. The lab program gets it right by not setting them at all. The full-size trainer must do the same.
- **A weak player sees its own bet as the menu has it,** not as it made it (a bet of 60% of the pot becomes the menu's 50% or 75%, and it plays on from there). In the exam it sees its real bet. I expect little of it and haven't measured it.

## What I tried to break and couldn't

**Which hand stands behind a move** (the hole in my own first correction). It isn't there. Only the learning seat holds many hands. Every other seat holds one, and the weak player's move is drawn for exactly that one (`hands.rs:878-883`). The move comes up as often as the player makes it, so it counts once: its chances don't enter the learner's weights, and they shouldn't.

**My test** (`review/review_weak_seats.rs`): weak players who bet only with the best card or a pair, or who never fold; p = 0, 0.1 and 0.6; two players and three; all hands a deal, and 2 hands with whole numbers on 4 threads with copies. What a perfect answer to the same mixture would still win more than ours, chips a hand and seat:

| | Nobody weak: today's trainer | p = 0.1 | p = 0.6 |
| --- | --- | --- | --- |
| Two players | 0.014 to 0.025 | 0.012 to 0.025 | 0.006 to 0.011 |
| Three players | 0.031 to 0.075 | 0.030 to 0.082 | 0.017 to 0.059 |

With weak seats it is as close to the right answer as without them, and closer the more often they come. A wrong weight or a wrong hand behind their moves would show the other way round. Their own test had two players only.

**The average.** A decision counts for the average only where our own strategy draws it (`other`, never `visitor`), so by its own chance to get there. That a third player's chances come in too is as in today's trainer, and weak seats don't add to it.

**The bridge.** A bet that isn't on the menu goes through the same function, with the same two rules, as in play (`read_action`, factored out without a change). Several limped lines share one decision point after the flop. They share it only if the same players are in and everybody has paid the same (`abstract_game/src/table.rs:545-560`), so who acts and what is legal are the same on each of them, and none of the `expect`s can fall there. All stacks are 100 big blinds, so there are no side pots, and the pot is paid by the tree, not by the bridge. Their bridge test passes here too: 0.94, 0.95, 0.80 and 0.86 times luck.

**Many threads.** Nothing is shared but tables that nobody writes to: no lock, no counter, one shared pointer a thread and not one a decision. Hardly any memory requests either: 12 to 1,497 in about 200,000 decisions, by kind. The clock (`review/review_speed.rs`, p = 0.1, three turns each):

| Threads | Rounds a second, nobody weak | With weak seats | The weak seats' own code |
| --- | --- | --- | --- |
| 1 | 5,350 to 5,840 | 4,310 to 4,730 | 11 to 12% of a round, 65 calls of 0.4 microseconds |
| 2 | 9,600 to 10,580 | 8,380 to 8,510 | 11% |
| 4 | 17,690 to 19,790 | 15,190 to 15,790 | 11% |

So about half of the price is the models and half is that the rounds go to more places, as the page guessed. It is the same share on 1, 2 and 4 threads. On 64 I expect the same (estimated): the rows that get busy, such as limped pots, get copies by themselves, because each thread counts what it passes (`copies.rs:21-26`). The dry run's "waits a round" shows it: 0.55 without weak seats.

**Memory at 1.4 billion rounds.** Not more than planned. The full-size run reserves all 99 GB and writes them before the first round, so 36% more situations met change nothing there. In the lab they do: 57 against 42 million situations.

**Time (estimated):** 17 to 20% fewer rounds a second means 1.4 billion rounds take about 1.25 times as long.

## How to run it again

From a checkout of `claude/weak-seats-1`, in `engine`: copy `review_weak_seats.rs` to `crates/cfr/tests/` and the other two to `crates/council/examples/`.

```
cargo test --release -p cfr --test review_weak_seats -- --nocapture                              # three minutes
ROUNDS=12000000 cargo test --release -p cfr --test review_weak_seats a_second_set -- --ignored --nocapture   # six minutes
cargo run --release -p council --example review_speed -- SPEC.json GTDR 0.1 10 3 4
cargo run --release -p council --example review_alloc -- SPEC.json
```

Its raw figures: `review/figures.txt`.
