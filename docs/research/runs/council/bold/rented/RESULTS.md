# The braver council on the real file: what came out

**29 December 2026. Played on the rented machine until 21:59 UTC: 276 pieces, all whole, 1 hour 18 minutes, $1.98** (planned: 152 minutes, $3.83). Launched from `f1bb1e3f5`. Nothing here adopts anything or changes a gate. Which form, and how safe is safe enough, isn't said here.

**Like you're five.** We let the real robot dare more against weak players. It wins clearly more from them: today's council wins 17 more than the robot without a council, and the braver ones win 26 to 32. Then we let a cheat who knows everything play against it. The cheat found a better trick than the ones we knew, so daring costs more than we had thought. With five of our robots at the table the braver ones give the cheat about as much as today's, or less. With one robot alone at a table of weak players, the braver ones give the cheat one and a half to two times as much as today's.

## The table for the decision

What each council wins from weak players, beside what somebody who knows everything can take. bb/100; in brackets the upper 95% bound; under it big blinds in a session of 300 hands.

| | Today's | `bold-agreed` (the candidate) | V2 | `bold-fitted` |
| --- | ---: | ---: | ---: | ---: |
| **It wins more than the plain file at** `formula` | +14.7 ± 0.9 | +28.8 ± 1.9 | +28.0 ± 1.9 | +30.9 ± 2.1 |
| `amateur` | +13.6 ± 1.1 | +14.9 ± 1.5 | +11.8 ± 1.4 | +15.7 ± 1.6 |
| `learned` | +10.1 ± 0.7 | +18.3 ± 1.1 | +16.8 ± 1.1 | +22.3 ± 1.2 |
| `gut` | +27.8 ± 1.7 | +49.2 ± 2.7 | +48.1 ± 2.7 | +64.1 ± 3.0 |
| Folk | +17.4 ± 1.1 | +23.9 ± 1.7 | +24.2 ± 1.7 | +24.6 ± 1.8 |
| All five kinds | +16.7 ± 0.5 | +27.0 ± 0.8 | +25.8 ± 0.8 | +31.5 ± 0.9 |
| **Passes the screen** | | yes, by a hair | not shown at `amateur` | yes |
| **The best plan against five of ours, on paper** | +13.6 (+22.3) | +14.1 (+21.8) | +10.2 (+14.9) | **not measured** |
| ... blinds a session, from all five together | 41 (67) | 42 (65) | 31 (45) | |
| **The best plan against one of ours alone among weak players, on paper** | +9.3 (+16.5) | +20.0 (+30.4) | +18.1 (+27.6) | **not measured** |
| ... blinds a session | 28 (50) | 60 (91) | 54 (83) | |
| **As safe as today's?** With five | | **no, by a hair** (the middle is 0.5 higher, the bound 0.5 lower) | **yes** | nobody knows |
| Alone | | **no** (1.5 to 2 times as much) | **no** (1.5 to 2 times as much) | nobody knows |

- **`bold-fitted` wins the most and has no price.** Its models are pulled towards the player (`pull=1:1:0.03`), so it plays other moves than the candidate, and no strike was dealt against it. It needs its own before anybody may field it.
- **The old bar, an upper bound of +5 with five councils, is missed by all, today's too.** On the lab files today's council stood at +5.7 (+11.3) (`../../planner/EQUAL_SAFETY.md`).

## 1. Which form wins as it is really fielded? (question 2 of the plan)

400 sessions of 300 hands at each kind, all four kinds of model seated, `five` in its small form. bb/100, priced, ± one standard error by session. First row: more than the plain file. The others: less today's council, on the same cards.

| | `formula` | `amateur` | `learned` | `gut` | Folk | The exam's three | All five | The rule |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Today's, over the file | +14.7 ± 0.9 | +13.6 ± 1.1 | +10.1 ± 0.7 | +27.8 ± 1.7 | +17.4 ± 1.1 | +12.8 ± 0.5 | +16.7 ± 0.5 | |
| **`bold-fitted`** | +16.3 ± 2.0 | +2.1 ± 1.8 | +12.1 ± 1.2 | +36.4 ± 2.9 | +7.3 ± 1.7 | +10.2 ± 1.0 | **+14.8 ± 0.9** | **passes** |
| **`bold-agreed`** (the candidate) | +14.1 ± 1.8 | +1.3 ± 1.6 | +8.2 ± 1.1 | +21.5 ± 2.7 | +6.5 ± 1.6 | +7.9 ± 0.9 | **+10.3 ± 0.8** | **passes** (by little) |
| `bold-average` | +14.3 ± 1.7 | +0.6 ± 1.5 | +5.7 ± 0.9 | +20.6 ± 2.7 | +7.2 ± 1.5 | +6.9 ± 0.8 | +9.7 ± 0.8 | not shown at `amateur` |
| V2 | +13.3 ± 1.9 | -1.8 ± 1.6 | +6.7 ± 1.1 | +20.3 ± 2.8 | +6.8 ± 1.6 | +6.1 ± 0.9 | +9.1 ± 0.8 | not shown at `amateur` |
| `average-0.24` | +13.4 ± 1.8 | -0.2 ± 1.6 | +6.2 ± 1.2 | +20.3 ± 2.7 | +4.5 ± 1.7 | +6.5 ± 0.9 | +8.8 ± 0.8 | not shown at `amateur` |

**The rule** (`../fielded/PLAN.md`): over the exam's three kinds ahead by 2.5 errors (all five forms are, by 6 or more), and at none of the three does the difference less two errors reach -2 or below. `bold-agreed` passes by a hair: +1.3 less two errors is -1.85 at `amateur`. Six forms and one reading: a screen, no test.

- **All five braver forms win clearly more than today's council over the five kinds.** They differ by little, but for `bold-fitted`: 4.5 ± 0.7 ahead of `bold-agreed`, most of it at `gut` (looked at afterwards, no rule asked for it).
- **V2 is 1.3 ± 0.6 behind `bold-agreed`,** and at `amateur` 3.2 ± 0.9 (also looked at afterwards).
- "Not shown at `amateur`" isn't "worse": none of the three is two errors behind there.

 The programs' own output: `reading-forms.txt`, and in chips `reading-forms-chips.txt`.

## 2. What does somebody win who knows everything? (question 1 of the plan)

### The prices: 0.19 doesn't hold

The worst strikes on fresh deals, 16 sessions of 300 deals from all six seats (`average` and `plain` 8 of 200), big blinds a hand. In every session that was struck all five councils were open. The rule: the worst strike's worth and two errors, divided by five, rounded up.

| Way of playing | The worst strike | Worth a hand | Price by the rule | Price in use |
| --- | --- | ---: | ---: | ---: |
| Today's | `trap-all` after `gives:6` | +0.364 ± 0.085 | **0.11** | 0.06 |
| `agreed` (the candidate against full accounts, V2 always) | `trap-all` after `gives:6` | +1.031 ± 0.120 | **0.26** | 0.19 |
| `average` | `trap-all` after `small:1` | +1.632 ± 0.218 | **0.42** | 0.24 |
| `plain` | `trap-all` after `small:1` | +1.611 ± 0.238 | **0.42** | none |

- **The new strike is `trap-all`:** it lies in wait before the flop too. The search picked it, and on fresh deals it is ahead of `trap6` at `agreed` by 0.31 ± 0.11 a hand (2.9 errors). Against `trap6` alone 0.19 would just hold (+0.722 ± 0.092).
- **wide-T wins less from open councils than from plain files** (-0.68 ± 0.32), as on the lab file.

### The plans on paper

600 sessions of payers with five of ours, 100 a kind with one alone (`reading-paper.txt`, by `paper.sh`).

| bb/100, upper bound in brackets | Five of ours | One alone |
| --- | ---: | ---: |
| Today's, at 0.06 | +13.6 (+22.3) | +9.3 (+16.5) |
| ... if it asked its price by the rule, 0.11 | +5.6 (+9.8) | |
| The candidate, at 0.19 | +14.1 (+21.8) | +20.0 (+30.4) |
| ... at the price that holds, 0.26 | +11.6 (+18.7) | +17.6 (+27.3) |
| ... at 0.26, and 0.11 for its usual hands | +6.2 (+10.5) | |
| V2, at 0.19 | +10.2 (+14.9) | +18.1 (+27.6) |
| ... at the price that holds, 0.26 | +5.7 (+9.1) | +14.2 (+21.8) |
| ... at 0.35 | +3.9 (+5.6) | +10.9 (+16.8) |

- **With five of ours** V2 is as safe as today's from 0.17 on, the candidate from 0.21 on.
- **Alone, a higher price helps V2 only from about 0.5 on, and the candidate not even at 1.00** (+10.6). There a hand is paid once, not five times, and the attacker is booked enough in passing to keep nearly every hand open.
- **What a higher price would cost at the weak tables wasn't played.** The wins in the first table are those at 0.19. The second job plays them (`../prices/`).
- **Alone, by kind, with no bookings lent:** at `learned` today's +8.6 (+15.2), V2 at 0.35 +9.8 (+15.2); at `formula` +8.2 (+14.6) and +7.2 (+11.0). So V2 at 0.35 is about as safe as today's there, and with the bookings lent a little less safe. The second job has four times the sessions for this.
- **Two more forms, with five:** `bold-average` +16.0 (+25.6), `average-0.24` +14.6 (+21.2).
- **Somebody who comes back under a new name** brings a fresh credit each time. With five of ours, leaving after 20 hands: today's +35 (+51), the candidate +44 (+61), V2 +30 (+37). After 5 hands: +36, +64 and +102. That is far too kind to them, because the paper opens the councils at once, and in truth they first have to be convinced.

### One of ours alone, struck

8 sessions of 300 deals at each of the exam's three kinds, a hand more than from our file in the same chair: `trap-all` +0.096 ± 0.038 from today's and +0.227 ± 0.059 from `agreed`; `trap6` +0.013 ± 0.026 and +0.083 ± 0.037; `fcpa6` nothing from either. Beside it: at these tables `trap-all` wins 3.0 blinds a hand (300 bb/100) even with our plain file in the chair.

### Live

40 sessions of 300 hands each, `trap6` as a planner, bb/100 more than `trap6` from our plain file:

| | Today's | The candidate | V2 |
| --- | ---: | ---: | ---: |
| Five of ours, a booked blind worth 0.5 | +5.6 ± 6.6 | +5.2 ± 6.0 | +1.0 ± 6.3 |
| Five of ours, worth 1 | +10.4 ± 8.5 | +9.8 ± 7.6 | +9.0 ± 8.2 |
| One alone, mean of three kinds, worth 0.5 | +1.7 ± 3.7 | +2.9 ± 3.8 | +0.9 ± 3.6 |

Nothing here speaks against the paper, and the three can't be told apart. `trap-all` didn't play live.

## 3. What does a larger credit buy? (question 3)

80 sessions a kind. Won: over all five kinds, less the same form with its smallest credit. Lost: the best plan on paper, at 0.19.

| | Won from weak players | The rule (2.5 errors) | Five of ours can lose | One alone can lose |
| --- | ---: | --- | ---: | ---: |
| The candidate, 7.5 | | | +14.5 (+22.1) | +20.0 (+30.4) |
| 15 | +3.2 ± 1.3 | yes, just (2.53) | +17.4 (+25.4) | +21.2 (+32.1) |
| 30 | +11.1 ± 1.6 | yes | +23.1 (+32.2) | +22.1 (+33.5) |
| 60 | +19.0 ± 1.9 | yes | +34.4 (+45.7) | +22.6 (+34.1) |
| V2, 5 | | | +10.7 (+15.1) | +18.1 (+27.6) |
| 15 | +4.5 ± 1.4 | yes | +14.7 (+19.9) | +20.8 (+31.4) |
| 30 | +11.6 ± 1.6 | yes | +20.5 (+27.1) | +22.0 (+33.2) |

- **More trust wins much from weak players,** most at `formula`, `gut` and `learned` (the candidate with 60: +36.9, +23.6 and +19.6; the folk +10.0 ± 3.4, `amateur` +4.7 ± 4.0).
- **With five of ours it costs about as much as it wins. Alone it costs little more,** because there the smallest credit already keeps nearly every hand open.
- **V2 with 15** wins about as much over today's as the candidate with 15 (+13.4 and +13.8, both ± 2). Against five its middle is 1.1 above today's and its bound 2.4 below.
- These sums reckon with larger accounts than those above, so the same form may differ by up to 0.5.

## What may hide something

| | |
| --- | --- |
| **The best strike came from a search among nine** | It was priced on fresh deals, so its figure is fair. But a still better one may exist: this search found one that the lab's search had passed over |
| **Only the best new strike was priced,** after two ways to look weak | In the search the three others weren't worse for us than `gives:6`, with large errors (`reading-strikes.txt`) |
| **Alone, nobody measured what a strike is booked** | The bookings from five councils are lent, which is on the safe side. Without them: today's +8.3 (+14.8), the candidate +13.4 (+20.6), V2 +12.3 (+18.7). The order stays, and the gap is smaller |
| **The attacker on paper is stronger than anybody at a table** | They know our file, our accounts and every opening. The payers are always `trap6` |
| **No thinking after the flop, no mend for very big raises** | Today's best bot has both. The exam has to say the last word |
| **The strikes read tiny bets without `tiny-first`** | As the safety worker's own do |
| **The weak players are relatives of our models** at three kinds | Meant so: it is what the exam seats |
| **80 sessions a kind for the credits** | The errors are twice those of question 2 |

## The rows

`rows.tar.xz` (4 MB) holds all that the readers need. Left out: the notes that the strikes were dealt against, and the single moves of questions 2 and 3 (`*.moves`, for `../fielded/why.py`), which lie in the job's own archive, not on main.

```bash
mkdir -p ~/bold-real && tar xf docs/research/runs/council/bold/rented/rows.tar.xz -C ~/bold-real; export ROWS=~/bold-real/rented; B=docs/research/runs/council/bold
python3 $B/fielded/read.py $ROWS/forms; python3 $B/safety/read.py strikes $ROWS/safety/strikes/1320363-300; python3 $B/safety/read.py lone $ROWS/safety/lone; python3 $B/safety/read.py live $ROWS/safety/live
bash $B/rented/paper.sh; python3 -c "import sys; sys.path.insert(0, '$B/rented'); import play; play.beside('$ROWS')"; python3 $B/fielded/read.py $ROWS/together $ROWS/less-agreed-7.5.txt
```

**For the next job on this machine:** it needed half the time that was reckoned. A rented core wasn't slower than ours.
