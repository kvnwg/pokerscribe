# Tables where only some players are weak: win the council's part back, safely ($0)

**Status, 29 December 2026, 22:40 UTC: too little to win by the rule, so this work stops after step 1.** With two weak of five, a council that asks nothing of the strong players still in wins +3.23 ± 0.80 bb/100 more than today's; the rule asked for 2 with two errors taken off, and that leaves 1.63. The tables with one weak player and the four measuring arms were stopped before their first block, because a more urgent question came (`../alone/STRONG_TABLES.md`, which also has one weak of five). No lock, no strikes and no test were made. Nothing here adopts anything. Seeds 1,320,561 to 1,320,640 (`mixed-pots` in `../../../seeds.json`); lab files, $0.

**Asked again for the forms in the exam:** [`ROOF.md`](ROOF.md), 30 December.

**Like you're five.** Our robot has a helper that takes extra chips from weak players. The helper only speaks when *everybody* in the hand is weak and has already lost some chips to pay for a mistake of ours. At a real table a strong player often sits in the same hand, and then the helper says nothing. We want it to speak then too: the weak one pays, and the strong one is treated as a strong one.

## The words used here

- **Host:** somebody still in who is surely unlike our file (95%, by the notes) and whose account covers the hand. **Guest:** anybody else still in.
- **Today** the council is open only if everybody still in is a host. A guest shuts it.
- **The new word** `guests=PAYS:FROM[:WAY]` (`Trial::guests` in `engine/crates/council/src/agent.rs`), off unless asked for: the council may also be open with guests in the hand, as long as one host is in it. Every hand dealt then costs the fullest host's account PAYS more, counted as `pays=` is, and that much plus FROM must be there beyond today's price. WAY is how such a hand is weighed (`agreed` ... as in `bold=`), or as the council's other words say.
- **A guest is our own file** to the council: he holds what our file would hold after his moves, and plays on by it. Until today the engine had no such seat: the four kinds of weak model spoke about everybody still in, so a strong one would have been played as a weak one.

## Step 1: how much is there?

**Files** (`files.sh`, lab, 4 cores, $0). Ours: the tree of today's best file (`five` in `../../shared_tree/trees.txt`), 60 card groups, one hour of the fast trainer, seed 1,320,561. The stranger: the bet sizes of the tree before it (`mwi-s`), 60 other card groups (seed 1,317,628), 35 minutes, seed 1,320,562. (Changed at 21:25 UTC, before any hand: `mwi` itself needs 17 GB in one piece and this container has 15, so the stranger has the form of the same bet sizes in which lines that reach the flop alike share one copy.) No weak seats in either training.

**Tables of `room`** with `--weak N --strong STRANGER`: 300 hands a session, N weak ones and 5 - N copies of the stranger, the weak ones move on by a chair every session. Every changed move is priced by 60 play-outs against the very players at the table, the chips stand beside it. Weak ones: the folk's open people (1,317,859 from session 100,000 on), and formula, amateur, learned and gut (1,316,671 from session 120,000 on). The kind of model that comes from the same workshop as the players is left out, as on the bold council's page. Cards: 1,320,565 to 569, by kind.

**The arms,** the same cards for all of them:

| | Words beside `salt=1&home=seat` |
| --- | --- |
| Today's | `pays=0.06&credit=7.5` |
| The braver one | `pays=0.06&credit=7.5&bold=0.19:1:agreed` |
| V2 | `pays=0.19&credit=5&agree=off&bluffs=agree` |
| **Neither asked**, for each of the three: the council may act whenever one host is still in, and guests are our file. Nothing extra is charged | `&guests=0:0`, for the braver one `&guests=0:1.13:agreed`: a host with a full account gets the braver way there too |

These six play at every kind of table. Four more on today's words only show where it lies (folk and formula, fewer sessions). **None of the arms with a price of 0 may ever be fielded:**

| | Words |
| --- | --- |
| Only the account isn't asked, of players who aren't surely unlike us. The gate is, so a hand can open only by what he does in it | `guests=0:0&company=unpaid` |
| Only the gate isn't asked of them. The account is, and a stranger's starting credit covers him for a while | `guests=0:0&company=unsure` |
| Neither, but a guest is played as a weak model, as the engine did until today | `guests=0:0&company=models` |
| Somebody who knows everybody at the table, the strong ones too: the ceiling | `see=truth&hedge=0` |

**Sizes:** two weak of five, 40 sessions a kind; one weak of five, 40 a kind; the four others 20 a kind and table. If the container is slower than I think, one weak of five gets fewer, and the page says so.

**The stop rule, fixed now.** Read once, when all 200 sessions with two weak ones are there. Each of the five kinds counts the same. For the better one (by this very figure) of today's words and the braver words: "neither asked" less the same council without it, priced, bb/100. **If that isn't 2 or more with two errors taken off, there is too little to win. I say so and end.**

**What is told beside it:** the same at one weak of five, in chips too; where it lies (before the flop with strong ones still to act, before the flop with a strong one who came in, after the flop with a strong one in; by number of players still in); and how the three councils stand against each other at these tables.

## What came out: two weak of five

Read once, 29 December 2026, 22:39 UTC, 40 sessions of 300 hands for each of the five kinds. bb/100 over our plain file at the same seat, priced by play-outs against the very players at the table, ± one standard error:

| | folk | formula | amateur | learned | gut | **all five** | all five, in chips |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Today's | +3.51 ± 1.52 | +2.97 ± 1.10 | +2.64 ± 1.64 | +1.13 ± 1.00 | +10.56 ± 3.32 | **+4.16 ± 0.85** | +4.05 ± 1.48 |
| The braver one | +4.59 ± 1.87 | +3.82 ± 1.47 | +4.75 ± 1.77 | +0.97 ± 1.06 | +20.04 ± 4.98 | **+6.83 ± 1.18** | +5.23 ± 1.83 |
| V2 | +4.98 ± 2.25 | +1.70 ± 1.65 | +2.36 ± 1.83 | +1.27 ± 0.88 | +20.81 ± 5.34 | **+6.23 ± 1.27** | +5.50 ± 1.60 |
| Today's, neither asked | +7.31 ± 2.27 | +8.21 ± 2.29 | +3.81 ± 2.24 | +2.53 ± 1.36 | +15.10 ± 4.41 | **+7.39 ± 1.21** | +6.84 ± 2.00 |
| The braver one, neither asked | +8.64 ± 3.50 | +7.78 ± 2.03 | +4.61 ± 2.03 | +1.35 ± 1.31 | +19.70 ± 4.52 | **+8.42 ± 1.30** | +7.19 ± 2.40 |
| V2, neither asked | +7.37 ± 4.48 | +5.58 ± 2.38 | +2.20 ± 2.39 | +2.47 ± 1.22 | +24.92 ± 5.22 | **+8.51 ± 1.55** | +8.79 ± 2.81 |

**What asking neither adds** to the same council, the same cards:

| | folk | formula | amateur | learned | gut | **all five** | all five, in chips |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Today's (the rule reads this one)** | +3.79 ± 1.92 | +5.24 ± 1.94 | +1.16 ± 1.35 | +1.40 ± 1.05 | +4.53 ± 2.38 | **+3.23 ± 0.80** | +2.79 ± 1.48 |
| The braver one | +4.05 ± 3.08 | +3.96 ± 1.76 | -0.14 ± 1.32 | +0.38 ± 0.71 | -0.34 ± 3.96 | **+1.58 ± 1.10** | +1.96 ± 2.09 |
| V2 | +2.39 ± 3.64 | +3.88 ± 2.37 | -0.16 ± 1.96 | +1.20 ± 0.82 | +4.11 ± 4.19 | **+2.28 ± 1.28** | +3.29 ± 2.46 |

**The rule: +3.23 less two errors is +1.63, under 2. STOP.** The manager's sentence can also be read as "the braver one with neither asked, against today's council": +4.25 ± 1.26, less two errors +1.74. That stops too.

**What this does and doesn't say.**

- It does not say there is nothing. The best guess is 3 bb/100, above the bar; it isn't measured well enough to be sure of 2. More sessions of the same kind could settle that, but the rule was one look, so I didn't play any.
- It is the most a lock could leave, not what it would leave. These arms ask no price of anybody and no fielded council may play them. Any price shuts some of these hands again.
- The better of two was picked after seeing both, which flatters it a little.
- **The braver words get much of the same gain without opening a hand beside a strong player:** +2.67 ± 1.21 over today's (chips +1.18 ± 1.72). Asking neither on today's words is only +0.56 ± 1.31 ahead of the braver council as it is. That comparison wasn't in the plan.

**Where it lies** (all five kinds, bb/100 of the priced moves):

| | only weak ones in | before the flop, a strong one still to act | before the flop, a strong one came in | after the flop, a strong one in |
| --- | --- | --- | --- | --- |
| Today's | +4.16 ± 0.85 | 0 | 0 | +0.01 ± 0.05 |
| Today's, neither asked | +4.53 ± 0.96 | +0.66 ± 0.22 | +0.34 ± 0.18 | **+1.86 ± 0.52** |
| The braver one, neither asked | +6.39 ± 1.03 | +0.30 ± 0.36 | +0.45 ± 0.30 | **+1.28 ± 0.51** |
| V2, neither asked | +5.79 ± 1.12 | +0.69 ± 0.42 | +0.41 ± 0.35 | **+1.62 ± 0.57** |

| Others still in | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- |
| Today's | +3.28 ± 0.66 | +0.88 ± 0.56 | 0 | 0 | 0 |
| Today's, neither asked | +3.01 ± 0.69 | +3.01 ± 0.82 | +0.47 ± 0.29 | +0.70 ± 0.25 | +0.21 ± 0.09 |

So the new part is mostly pots of three after the flop: us, a weak one and a strong one. Before the flop, with strong ones still to act, there is little. Today's council is open in 7% of the hands dealt. With neither asked it is open in 57% (in 53% of all hands with somebody in it whom the notes don't call surely weak, or who hasn't paid), and still finds only this much.

## Step 2: who is the strong one?

**Until today the engine took him for a weak player.** Every player still in was dealt cards by the four kinds of weak model and played on by them; only the hedge against copies of our file used our file. That did little harm, because the gate hardly ever opened with him in the hand. It is built now: with `guests=`, a player who isn't surely unlike us holds what our file would hold after his moves and plays on by it (`Others::with_guests` in `engine/crates/council/src/fixed.rs`, tests in `engine/crates/council/tests/guests.rs`). The word is off unless asked for, and `NOT_IN_AN_EXAM` holds it.
