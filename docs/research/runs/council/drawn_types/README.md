# Sixteen different players in kind T, in place of six

**The plan was written on 31 December 2026, 12:13 UTC, before any card was dealt that counts.** $0, offline, our own programs only. It adopts nothing: what passes may go along in a next whole bot, and that bot's own exam decides.

**Both ways are out, and T stays as it is (31 December 2026, 13:35 UTC). No chips are played for either.**

- **The 16 drawn players** (read once, 13:07 UTC): with them the four kinds foretell weak players 0.0089 ± 0.0016 bits worse. With 2.5 errors that is 0.0130, and 0.010 were allowed. `types=drawn` stays off.
- **The middle way,** six of today's types and ten drawn players (read once, 13:35 UTC): over all five kinds it is +0.0021 ± 0.0009 bits worse, which its first rule allows. At `learned` it is 0.0085 ± 0.0020 worse, and its second rule doesn't allow that. No word is built for it.

**Like you're five.** Our bot has a small club of make-believe players in its head. When it meets somebody, it asks: who in my club plays like you? One corner of the club, called T, has sixteen chairs. We looked closely, and most of the sixteen are the same player in the same coat. So for that corner it is as if only six chairs were taken. We now put sixteen really different make-believe players there, and look whether the bot wins more.

## What is wrong with T today (step 1, done)

T holds 8 types learned from hands at small stakes and 8 from bigger ones (`types-small.bin`, `types-big.bin`). `examples/apart.rs` asks all of them about the same 48,308 decisions, so that a spot counts as often as it comes up (`results/step1.txt`). Of 100 moves, two of them would make so many otherwise:

| | Mean of all pairs | The most alike pair | To the nearest other one, mean | Different players of 16 |
| --- | --- | --- | --- | --- |
| **T today** | 6.4 | **0.05** | 1.6 | **7** |
| T drawn (the new one) | 13.5 | 2.7 | 4.4 | 16 |
| D today, 16 recorded people | 15.0 | 2.6 | 5.5 | 16 |
| D as `doubles=small` | 13.2 | 3.0 | 4.9 | 16 |

- "Different" means at least one move of 100 away from everybody counted before.
- **In each file the numbers 0, 1, 2, 4, 5 and 7 are one player** (0.05 to 1.2 moves of 100 apart). Number 3 (a careful raiser, 4 away) and number 6 (a caller, 7 away) are others. That makes three players a file, and the seventh of the table is the bigger stakes' number 7, a hair over the line.
- Over all spots and hands alike, seldom ones too, the six differ in 0.0 to 0.2 moves of 100, and the other two in 1.1 to 2.7. That is what the manager had found.
- The audit's two other files of types (the "odd" ones) have fallen together in the same way, so it is the fit and not a slip in one file.

**Two things to keep in mind.** T's types are averages of many people and stand in the middle. D's people are the most unusual ones of a crowd. With the new T there are 32 unusual ones and nobody in the middle. And the new T thinks with D's network, so T and D are no longer two different ways to learn from hands. Both could cost something, and the tables below would show it.

## What is built

The word **`types=drawn`**, off unless a name asks for it (`Trial::drawn_types`, `tests/drawn_types.rs`): kind T holds 16 people drawn from the smooth distribution that `doubles=small` draws from ([`../smooth_d/README.md`](../smooth_d/README.md)). They are the 16 most different of 283, drawn once with seed 1,322,101, fixed here before anybody looked at them. **It isn't drawn again if it turns out badly.** Nobody of them sits in D, with or without `doubles=small`. The exam's kit refuses the word until this page says that it passed.

## Step 2: bits a decision (about an hour)

How well do the four kinds together foretell what a player does, with the old T and with the new one, on the same moves (`bits.sh`, `bits.py`, 120 sessions for each of five kinds of weak player, read once)?

- **Passes if the average of the four kinds loses less than 0.010 bits more than today, with 2.5 errors on top.** It is the smooth D's bar, about 2 bb/100 by a rough rate. It only keeps out what does clear harm.
- Told beside it, deciding nothing: the same with `doubles=small`, T alone, and the three other kinds with no T at all.
- A practice evening of 24 sessions a kind comes first, on its own cards. It shows whether the reading works, and chooses nothing.
- The models are asked as they are. The council also corrects them towards what a player did (`pull=`), which makes models more alike. Only step 3 has that in it.

**The practice evening (24 sessions a kind, read 12:28 UTC, `results/step2_practice.txt`): a warning.** More bits lost than today, below 0 is better:

| | Formula | Amateur | Learned | Folk | `gut` | All alike |
| --- | --- | --- | --- | --- | --- | --- |
| **The four kinds, with the drawn types** | -0.001 ± 0.004 | +0.003 ± 0.004 | **+0.034 ± 0.007** | -0.008 ± 0.004 | +0.014 ± 0.008 | **+0.0084 ± 0.0025** |
| The four kinds, with `doubles=small` too | -0.002 ± 0.004 | +0.004 ± 0.004 | +0.035 ± 0.007 | -0.008 ± 0.004 | +0.015 ± 0.008 | +0.0090 ± 0.0025 |
| G, D and R, no T at all | -0.014 ± 0.004 | -0.004 ± 0.003 | +0.060 ± 0.006 | +0.025 ± 0.004 | +0.032 ± 0.008 | +0.0198 ± 0.0024 |

- **Today's T earns its place, although it is only six players.** At `learned` it foretells better alone (0.127 bits lost) than all four kinds together (0.160), and without it the others foretell worse at three kinds of five.
- The drawn types help a little at the folk and do harm at `learned`, where nobody is left who plays like the middle of the crowd. That is the first of the two things to keep in mind above.
- **If the counted evenings say the same, step 2 isn't passed.** The figure lies just under the bar of 0.010, and with its errors over it.

**The counted evenings: not passed** (120 sessions a kind, read once, 13:07 UTC, `results/step2_counted.txt`). They say what the practice evening said:

| More bits lost than today | Formula | Amateur | Learned | Folk | `gut` | All alike |
| --- | --- | --- | --- | --- | --- | --- |
| **The four kinds, with the drawn types** | -0.008 ± 0.002 | +0.007 ± 0.003 | **+0.036 ± 0.006** | -0.007 ± 0.002 | +0.017 ± 0.004 | **+0.0089 ± 0.0016** |
| The four kinds, with `doubles=small` too | -0.009 ± 0.002 | +0.007 ± 0.003 | +0.037 ± 0.006 | -0.007 ± 0.002 | +0.018 ± 0.004 | +0.0094 ± 0.0016 |
| G, D and R, no T at all | -0.019 ± 0.002 | -0.006 ± 0.002 | +0.067 ± 0.006 | +0.025 ± 0.002 | +0.034 ± 0.004 | +0.0203 ± 0.0015 |
| T alone, drawn | -0.073 ± 0.008 | +0.003 ± 0.014 | +0.025 ± 0.013 | -0.082 ± 0.007 | -0.007 ± 0.011 | -0.0267 ± 0.0050 |

- **Taken alone the drawn players are the better T. Beside the other three kinds they are the worse one.** They tell the council much that D tells it already, and what today's T alone could tell is gone.
- They do help a little at `formula` and at the folk. The harm at `learned` is four times as large, and there is some at `gut` and `amateur` too.
- **What it doesn't say:** no chips were played, and bits are only a rough rate for them.

**The middle way** (the manager's question: keep today's different types and add drawn ones?). On the same practice evening I asked a T of the six types of today that differ (0, 3 and 6 of each file) and the ten first drawn ones (`results/step2_practice_mixed.txt`, letter b):

| More bits lost than today | Formula | Amateur | Learned | Folk | `gut` | All alike |
| --- | --- | --- | --- | --- | --- | --- |
| The four kinds, T drawn | -0.001 ± 0.004 | +0.003 ± 0.004 | +0.034 ± 0.007 | -0.008 ± 0.004 | +0.014 ± 0.008 | +0.0084 ± 0.0025 |
| **The four kinds, T mixed** | +0.000 ± 0.003 | +0.003 ± 0.002 | +0.014 ± 0.005 | -0.010 ± 0.004 | +0.004 ± 0.006 | **+0.0022 ± 0.0018** |
| T alone, mixed | -0.046 ± 0.016 | -0.020 ± 0.015 | +0.006 ± 0.011 | -0.083 ± 0.016 | -0.037 ± 0.019 | -0.0359 ± 0.0070 |

- **So yes, it is the better one of the two** (0.0062 ± 0.0012 bits better than the drawn T). By itself it foretells better than today's T.
- **But the four kinds together get nothing out of it:** level with today at best. The more T knows of what D knows, the less it adds to D.
- It is a look at practice cards and no result. The counted evenings are below.

**Step 2 for the middle way, written down on 31 December 2026, 12:46 UTC, before a card was dealt for it** (the manager's word of 12:41 UTC). The same question on fresh cards: `bits.sh ... mixed`, 120 sessions a kind, seed 1,322,112, weak players from session 302,000 on, read once with `bits.py --mixed`. **It passes only if both hold:**

1. The average of the four kinds loses less than 0.010 bits more than today over the five kinds of players, with 2.5 errors on top. It is the bar of the drawn types.
2. At `learned` the four kinds foretell no worse than today: they aren't behind there by more than 2.5 errors.

If it passes, the word gets built and step 3's kit waits for idle machines. If not, T stays as it is. The six and the ten are those of the practice evening, and no other mixture is tried on these cards.

**The middle way's counted evenings: not passed** (120 sessions a kind, read once, 13:35 UTC, `results/step2_mixed.txt`). The first rule holds (+0.0021, with 2.5 errors +0.0043, 0.010 allowed). The second doesn't (+0.0085 at `learned`, less 2.5 errors still +0.0035):

| More bits lost than today | Formula | Amateur | Learned | Folk | `gut` | All alike |
| --- | --- | --- | --- | --- | --- | --- |
| **The four kinds, T mixed** | -0.005 ± 0.002 | +0.003 ± 0.001 | **+0.009 ± 0.002** | -0.006 ± 0.002 | +0.010 ± 0.003 | **+0.0021 ± 0.0009** |
| The four kinds, with `doubles=small` too | -0.005 ± 0.002 | +0.004 ± 0.001 | +0.009 ± 0.002 | -0.005 ± 0.002 | +0.011 ± 0.003 | +0.0026 ± 0.0009 |
| G, D and R, no T at all | -0.012 ± 0.002 | -0.001 ± 0.003 | +0.066 ± 0.006 | +0.025 ± 0.002 | +0.033 ± 0.004 | +0.0221 ± 0.0017 |
| T alone, mixed | -0.064 ± 0.008 | -0.018 ± 0.006 | -0.012 ± 0.005 | -0.078 ± 0.006 | -0.036 ± 0.009 | -0.0415 ± 0.0032 |

- **By itself the mixed T foretells every one of the five kinds better than today's T. Beside G, D and R it still wins nothing.** It is better at `formula` and at the folk, and worse at `learned`, `gut` and `amateur`.
- **What both tries say together:** T has only about six different players, and that is true. But filling its chairs with people like D's, all sixteen or ten of them, doesn't help the four kinds together.
- **Why, isn't measured.** My reading: a kind is worth what it knows that the others don't. T's few players from the middle of the crowd are what D lacks, and more people like D's take weight from them.
- **What it doesn't say:** no chips were played, and bits are only a rough rate for them. The loss is small (0.0021 bits, about 0.4 bb/100 by the rough rate above). It is out because it promised no win and broke a rule written down before, not because it is known to cost much.

## Step 3: chips (the long one), never played

**Nothing passed step 2, so nobody starts this.** The plan and the kit stay here as they were written. The kit works, and another swap of a kind could use it with its own plan and seeds.

Our best bot's council with the new T against the same with the old one: the same cards, the same players, 300 hands a session (`free.sh`, `play.sh`, `read.py`). It is `next`'s council word for word, with its file and mend, but **without its planning** (`ahead=`, `trust=`), which takes five times as long. The thinking isn't in it either.

| | What is played | Passes if |
| --- | --- | --- |
| Weak tables | `formula`, `amateur`, `learned`, the folk's open people, `gut`: 1,008 sessions each | **1. The average of the five wins: more than 2.5 errors above 0.** 2. No kind is behind by more than 2.5 errors |
| Strong strangers | Five copies of `small` or of `second`, 1,008 sessions each | 3. The difference less 2.5 errors stays above -0.5 bb/100. 4. The council is open there in at most 1.1 times as many hands as with the old T |

- **`learned` and the folk are shown apart**, whatever the average says. They decide nothing by themselves: one kind has an error of about 1.
- **All four rules, or the word stays off.** Level is not enough here: today's T does no known harm, and a change that wins nothing isn't worth a new part.
- **What it can see:** the smooth D's swap had an error of 0.49 over the five weak kinds. If this one is alike, a true win of 1 bb/100 is found with a chance of about 0.3, one of 1.5 with 0.7 and one of 2 with 0.94.
- **Read once,** when all 63 rounds are there, and only if every weak kind has at least 900 sessions. `read.py` prints no figure before that. One practice round comes first, on its own cards, for the time and the spread.
- **Time:** the kit cuts everything into 63 rounds of 7 blocks of 16 sessions. A block takes about 4 minutes, so **about 30 hours on one machine, or two and a half hours on twelve**.

### For the free machines

**Don't start it: there is nothing left to ask.** This was the line, from any clone of this repository. K is the machine's number, and BRANCH its own branch:

```
C=38ea4ae8b66379a955772634f895c6f586dc28ac; git fetch -q origin $C && { [ -d ~/drawn-types-tree ] || git worktree add -q --detach ~/drawn-types-tree $C; } && cd ~/drawn-types-tree && COMMIT=$C MACHINE=K/12 BRANCH=claude/my-own UNTIL=2026-12-31T14:30Z bash docs/research/runs/council/drawn_types/free.sh
```

- **It comes back at once and goes on by itself,** in a folder of its own. It builds for about two minutes and then plays. `bash docs/research/runs/council/drawn_types/free.sh look` (from `~/drawn-types-tree`) says how many blocks there are, never who wins.
- **Keep one background wait open in the session,** or the container is put to sleep and everything in it stops.
- **At UNTIL it begins no new block.** The one that plays ends (6 minutes at most), the rows are pushed, and the last headline says "ITS TIME IS OVER" or "ALL ITS ROWS ARE THERE". The same line with a later UNTIL goes on, also in a new container.
- **Every block is whole by itself,** and no machine waits for another. Machine K plays the rounds K, K+12, K+24 and so on. Whatever is missing at the end is played here.
- The rows go to the machine's own branch every 15 minutes, unread, into `docs/research/runs/council/drawn_types/rows/`. **Nobody opens them.** A machine without `small` leaves out its tables and says so.
- `free.sh pause` ends it early after the block that plays.
- **Tried on 31 December 2026, 12:26 to 12:39 UTC,** in a clean clone, on practice cards and against a copy of the repository: it built, played two blocks, paused and pushed. Then its folder was deleted, as in a new container, and the same line found its two blocks again on the branch.
- **A block took about 4 minutes with other work beside it.** A machine has 37 blocks of the 441 with twelve machines, so an hour and a half brings about 20 to 25 of them, and the whole question wants about twice that.

## What this may cost, and what isn't seen here

| Choice | Possible cost | Who would notice |
| --- | --- | --- |
| Nobody in the middle of the crowd any more | Not known | Step 2, step 3 |
| T and D share one network and its mistakes | Not known. A player whom the network gets wrong has two kinds against him, not one | Step 3 at `formula`, `amateur` and `gut`, who don't come from it |
| Asking T takes longer: a network in place of a table | The try: 40 milliseconds a move against 31 | Step 3 prints it |
| Played without the planning and the thinking | A win could be larger or smaller with them | The next whole bot's exam |
| Somebody who knows the crowd and pretends to be one of it | Not measured here | The attackers' part of that exam |

## Seeds, 1,322,101 to 1,322,120

| Seeds | What for |
| --- | --- |
| 1,322,101 | The crowd |
| 102 | Step 1's hands |
| 103, 104 | Bits, practice and counted |
| 105 | Chips, practice |
| 106 to 110 | Chips, counted, the five weak kinds in the order formula, amateur, learned, folk, `gut` (never played) |
| 111 | Chips, counted, strong strangers (never played) |
| 112 | Bits, counted, the middle way |
| 113 to 117 | Held |
| 118 to 120 | Trying programs out, never counted |

Weak players come from the open ranges only, on evenings that nobody has played: the exam's tuning seed 1,316,671 (`gut` too) and the folk's open people of 1,317,859, all from session 300,000 on. The folk's sealed people and the held-out tables play nowhere.
