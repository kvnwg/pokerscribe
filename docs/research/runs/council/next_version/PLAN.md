# The next version of the council: how it is put together, tested and judged

Written on 25 December 2026, 09:20 UTC, $0. **It was fixed before three of its parts were read:** the best trick against the safe forms and their second round (`../room_safety/`), the fifth kind with the usual caution (`../people/`), and the new maker of players (`../kinds/`). It adopts nothing.

**Changed on 25 December 2026, 10:25 UTC, before any of its versions had been put together or played.** Four things are known now that weren't at 09:20:

1. **Our best bot is `big-tree` with today's council** (the owner's word, 10:00 UTC), and he lets paid runs start until 20:20 UTC, $40 for all of them together. So **steps 1 to 4 play on the real file, on a rented machine,** and no longer on a lab file. No second reading of the price is needed then.
2. **P is out,** by the rule on its own page: with the usual caution, the average of five is 2.6 ± 3.2 ahead of the average of our four kinds at the folk's tuning people (0.8 errors, 2.5 were asked; `../people/PLAN.md`). So V2 plays only if the sixth kind, players with a wrong goal, passes its own rule before the job starts. If it does, V1 gets as many played-out hands in all as V2: more hands alone
   may already help, and V2 mustn't win through that.
3. **The first best trick on paper had too small a sample to say anything** (`../room_safety/README.md`). It is measured again there with 4,000 sessions. The bar stays.
4. **The exam's three weak kinds may not show what this version is for.** At the lab file the form "no extra bluffs" was 9.2 ± 2.0 ahead over four kinds, but only 1.2 ± 1.8 over the three that sit in the exam (corrected on 25 December, 15:45 UTC: they stood here three times too large). So a rule for buying it, fixed now: **the exam is bought only if step 2 gives it a chance of one half or more to see a clear win** at its three weak kinds, by the exam's own errors.
   The chance is counted from tables played as the exam plays them, with all four kinds of model in both councils (`EXAM_KINDS.md`, 10:36 UTC). If it is smaller, the sealed people are still read, and the owner gets the figures with one question: whether real people should sit in the exam as a fourth kind. No rule of the exam changes without his word.

**The form is fixed on 25 December 2026, 11:09 UTC: V1 is "no extra bluffs", `agree=off&bluffs=off`.** It is the safe version that won the most over the four weak kinds (`../room_safety/README.md`), and it passed the best trick on paper with the bigger sample (upper bound +1.4, 5 allowed). The second round there tries three versions that leave out more. Its strikes aren't read yet, and after them it would still
need weak tables of its own. So it is left out by the rule below for parts that aren't ready, and it waits for the version after. The sixth kind (players with a wrong goal) is out too if its own rule hasn't passed it when the job starts.

**A second new form plays beside it, V1b (12:20 UTC, before any figure of the job): `agree=off&bluffs=agree`.** It is V1, but it adds a bluff where every kind of model sees the gain. It takes V2's place in the tables below, gets its own price, and is chosen only by the rule on the job's page (`council_1/README.md`, "How it is read", point 4).

**One more rule, because the exam now compares with a bot and not with a plain file:** a new council has to beat **today's council on the same file, in the same seat and on the same cards.** To beat the plain file isn't enough: today's council does that by 12.8 already.

**In one sentence:** take the one form, and the kinds of model, that their own pages choose by their own rules; put them together once; measure the price that keeps this very version safe; and let real people whom nobody has met judge it once.

## Why a page of its own

Four sessions build parts of it at the same time. Each part is chosen on its own cards by its own rule. Three things can go wrong when they come together:

1. **A price belongs to one version.** A fifth kind makes the council leave its file more often. Then an open hand may bring an attacker more, and the old price is too low.
2. **Every part was the best of several.** So each of their figures is a little too good.
3. **Trying all mixtures on the same cards** would find a winner by luck.

## The parts, and who chooses them

| Part | Chosen by | What I expect today |
| --- | --- | --- |
| The form: who decides, what it leaves out | The rule in `../room_safety/README.md`: the safe version that wins the most over the four kinds of weak players | The average that never adds a bluff, at 0.15, or something from the second round |
| P, a fifth kind of model made of single people | Rules 1 to 3 in `../people/PLAN.md`: it helps at the folk, and doesn't hurt elsewhere. They also say whether its voice counts full or half | In |
| A sixth kind: players with a wrong goal | The rule in `../kinds/README.md` | Open. A sixth kind that is a stranger too would bring only about 1 |

A part that isn't through its own rule when the others are ready is left out. It waits for the version after.

## The three that play

| | What | Price |
| --- | --- | --- |
| **V0** | Today's safer council (`../FROZEN_PAYS.md`) | 0.06 |
| **V1** | The new form with today's four kinds | Its own, below |
| **V2** | The new form with P, and with the sixth kind if that is in | Its own, below |

No other mixture is played.

## Step 1: the price

As in `../room_safety/`: five open councils, both attackers (`fcpa6` and `trap6`), the same deals for V1 and V2. The price is what the councils lose a hand to the worse attacker, plus two errors, divided by five, rounded up to the next 0.01.

- **16 sessions, not 8,** on fresh cards. Half of the price of 0.15 is the error, so more sessions make it cheaper if the loss is the same.
- V1 gets a new price from these sessions too. The old one came from sessions that helped to choose it.

**Then the best trick on paper** for each at its price, and who calls everything. A version is out if the upper 95% bound of its best trick isn't below +5 bb/100 over a session.

## Step 2: which one, and is it better than today's?

Fresh cards, all three on the same ones, priced and in chips:

| Place | Size | Kinds of model |
| --- | --- | --- |
| Formula, amateur and learned players, and the blind kind `gut` | 160 sessions of 300 hands each | Without the one that is related to the players (P is related to the learned ones). At `gut` all of them |
| The folk's open people | 600 tables of 300 hands | All of them. P's own people come from other sites |

**The figure that chooses:** half of it is the plain mean of the four kinds, the other half is the folk. Real people count for half because they are what we want to win from.

- **V2 is chosen if its figure is ahead of V1's by one error or more.** Otherwise V1, because it has fewer parts.
- **The chosen one goes on only if its figure is ahead of V0's by 2.5 errors, and if it isn't behind V0 by 2.5 errors at any of the five places.** Otherwise today's council stays, and the sealed people stay shut.

## Step 3: among strong players

Five strong strangers, 200 sessions. The council minus its plain file, less two errors, has to be above -1 bb/100, in chips and priced.

## Step 4: the sealed people, once

The people behind seeds 1,317,861 to 1,317,880 are other real people than all the ones above, and nobody has ever played them. Seed 1,317,861, sessions 0 to 999, 300 hands each.

- **In the seat, on the same cards:** the chosen version, V0, the plain file. B0, the old rule engine, plays the same tables and stands beside them.
- **It passes if it wins more than V0 by 2.5 errors.** Read once, after all 1,000 tables, by a program that was written before the first one: `tools/council/sealed.py`. It prints the ten commands, and it reads nothing until all ten blocks are there.
- **Whatever comes out, these people are used up.** If it fails, today's council stays, and the next try needs new people.
- What they have in common with P: the kind of network and the way of learning. So a win of V2 says a little less than a win of V1. If V2 is the chosen one, V1 plays too, and that figure is reported.

## Step 5: the exam

A version that passed step 4 may sit the exam on top of the file that is our best bot by then, beside the same file with V0. That costs money (about $3.5), so the owner is asked first. **Only the exam and the owner's yes put it into the bot.**

## On which file

On `big-tree` itself, from the first strike to the exam (changed at 10:25 UTC, above). Before the change it was to be a lab file of the same tree.

The price depends on the file: today's council stands at +0.298 ± 0.066 a hand on the lab file and at +0.301 ± 0.020 on the outside bot's, where 0.30 is paid.

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| A price instead of no caution | About 13 of the average's 20 bb/100 at the folk, at 0.24 | Measured in step 2. It is the reason for the forms that leave something out |
| The chosen form never adds a bluff | The truth wins 68 of its 259 by such bluffs | Step 2 measures what is left |
| Attackers who plan ahead don't play | Unknown, so over the line of 2 | Nothing yet. It is said on every page, and the owner hears it before an exam |
| Names that change | A faker who leaves and comes back wins about 6 from one council | Reported only. At a real table a name costs something |

## Seeds

`council-next-version` in `../../../seeds.json`: 1,318,256 to 1,318,275. Acting weak 1,318,256, its attackers' deals 1,318,257, who calls everything 1,318,258, strong strangers 1,318,259 to 1,318,261, the weak kinds' cards 1,318,262 to 1,318,265 with the players 1,316,698 of the exam's tuning range, practice 1,318,270, the rest held. The folk's open tables: 1,317,850. The sealed ones: 1,317,861.
