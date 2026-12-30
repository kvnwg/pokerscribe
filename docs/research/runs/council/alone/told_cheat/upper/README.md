# The upper line: a told council that shuts to whoever is too unlike us

**Status, 30 December 2026, 16:21 UTC: `fits=FREE:RATE` is ready (engine of commit bf8ccc99b; nothing in it has changed since), the line 10 + 0.3: by the rule for our side it is the one that sits, if the attackers leave it standing.** $0. Nothing is adopted here; the owner decides.

`upper=` stays in the engine, but no line of it is played any more: the other session (`claude/bold-safety-1`) found that a quiet striker stays under every one. Its 240 mixed sessions were stopped at 16:12 UTC, 7 of 20 tables played, and **nobody has read them**.

The told form of our council plays harder at mixed tables, because it is told that no other of ours sits there. A cheat who knows it takes too much from it ([`../README.md`](../README.md)), and no purse stops him ([`../clean/`](../clean/README.md)): a purse can't tell him from a weak player.
**The notes can.** Real weak players play a little unlike our file; somebody who strikes plays wildly unlike it. After 100 hands the notes grow surer of `trap-all` by 0.8 to 1.1 a hand, and of real weak players by 0.1 to 0.5 (the middle half; the wildest twentieth up to 0.9). That was found on 84 of the 240 mixed sessions, after the fact.

## The word `upper=FREE:RATE`

Only with `shared=off`, `door=X` and `counts=now`; off by default.

- **The told door is shut to a player of whom the notes are surer than FREE + RATE x hands,** by the notes as they stood when the hand started and the hands they hold. (Sure: the logarithm of the odds that the player isn't like our file; the gate's lower line is at 2.94 + 0.04 a hand.) Everybody still in has to be under it. A player who sinks under the line again is let in again.
- **B's door stays B's to the letter,** its account too: open wherever our best bot would be, for a whole evening, and no upper line there.
- **The purse: the split one of `clean=`, and the told door's never runs dry.** With the one shared purse of the old told form, hands that the told door opens use up the account that B's door lives on, and late in an evening the form would be shut where B is open. With two purses B's account is what it would be without the told door, to the last bit. The told door needs none of its own: a purse only counts hands, and the line guards it better.
- **Whoever comes later than the first hand of our session finds the told door shut** (as with `clean=`; he can only open it a little, by gifts to our plain file). Otherwise a cheat would take a new name every 20 hands and start under the line again. The exam's tables never change within 300 hands, so there it costs nothing. At a real table, where players come and go, it does: the form is then B against everybody new. Not measured.

`cargo test --release -p council --test upper`: the word; the lines themselves; for 300 hands behind the same chair, the form is open exactly where B is, or where the told form is and nobody still in is over the line; B's account is the same to the last bit.

## The word `fits=FREE:RATE`

The same door, the same purses, the same late names; another question. Not "how unlike us is he?" but **"does one of our weak kinds explain him?"** The told door is shut to a player when a hand starts if his moves and the hands that he showed cost the weak kind that fits him best more than FREE + RATE x hands bits above what that kind itself expected ([`far`](../../../../../../../engine/crates/council/src/surprise.rs)). Both words may stand together; then each of them shuts.

- **No savings** (the manager's point, 15:53 UTC). Somebody who always makes the likeliest move of a weak kind loses fewer bits than the kind expects. So the bits are added up hand by hand and each kind's sum never falls below 0; the least over the kinds is taken of those sums.
- It counts by itself, without `log=on`. Without the word nothing is counted and nothing changes: the engine of before and this one played the plain file and 4 forms on the same practice cards (4 sessions of 200 hands), and every row, every changed move and every line of the books is the same.
- Every test of the council passes on this code (17:34 UTC: 165 in 39 programs, none failed; the 2 slow ones that only the nightly check plays weren't played).
- **Time a move** (17:16 UTC; 4 sessions at the folk's table with three weak ones, lab files, this container, which is uneven): our best bot untold 20 and 26 ms, the told form 22, 35 and 29, with `fits=` 40 and 32, with `fits=` and the fifth plan 26. So the word costs a few milliseconds at most, less than the machine's own ups and downs.
- `Council::bits_now` says how many bits a player would stand at if the hand ended here: for whoever builds the cheat who adapts.
- `cargo test --release -p council --test upper`: the name is refused where it has no meaning; the kind that fits best decides; for 300 hands behind the same chair the form is open exactly where our best bot is, or where the told form is and everybody still in is under the line; the account of our best bot is the same to the last bit; the sum by kind never falls below 0; a player who moves by the dice is shut out; a late name finds the door shut.

### Who is over which line, with the floor at 0

The same evenings as in the first table further down, with the floor ([`far.py`](far.py)). Bits a hand from the best weak kind after 300 hands (80 people a kind, five of a kind at a table; `trap-all` 20 evenings among strangers), and the shares of hands in which the told door is shut: for weak ones of the hands in which the notes call them unlike us, for strong ones of all hands.

| | Bits a hand: lowest twentieth, middle, highest twentieth | 10 + 0.1 | 10 + 0.2 | 10 + 0.3 | 10 + 0.4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `trap-all`, strikes whenever he can | 1.03, **1.24**, 1.62 | 99% | 99% | 99% | 98% |
| `formula` | 0.00, **0.01**, 0.09 | 0% | 0% | 0% | 0% |
| `amateur` | 0.00, **0.03**, 0.20 | 11% | 3% | 1% | 0% |
| `learned` | 0.00, **0.04**, 0.18 | 10% | 2% | 0% | 0% |
| `folk` | 0.00, **0.07**, 0.37 | 27% | 15% | 6% | 4% |
| `gut` | 0.00, **0.21**, 1.04 | 50% | 41% | 34% | 28% |
| our own file | 0.00, **0.05**, 0.16 | 9% | 1% | 0% | 0% |
| a strong stranger (lab file 3) | 0.00, **0.05**, 0.13 | 4% | 0% | 0% | 0% |
| another (lab file 4) | 0.01, **0.04**, 0.14 | 4% | 0% | 0% | 0% |

- **The floor changes little** (10 + 0.3 before: `folk` 6%, `gut` 32%, the others 1% and less). So 10 + 0.3 stays the line that this table alone would choose.
- **A strong player is explained as well as an amateur: 0.05 bits a hand.** So whoever plays well between his strikes pays nothing for his looks; only the strikes cost him bits. By 1.24 bits for each hand of full strikes, an evening of 300 hands leaves him about 24% of such hands under 10 + 0.3, 15% under 10 + 0.2, 11% under 10 + 0.15 and 7% under 10 + 0.1. That is a sum on paper and no measured cheat, and whoever strikes more quietly gets more. It is why the rate should be as low as our side can afford.

## What each line of `fits=` keeps for us: the rule, 16:19 UTC, before any of it was read

The manager's, of 16:14 UTC. One run gives all lines, because our side doesn't adapt: the told form with its door and a line that shuts nobody out, with its moves and books, beside B untold on the same cards (the mixed tables of [`../purse/`](../purse/README.md), 12 sessions of 300 hands a table, two or three weak players of a kind; [`lines.sh`](lines.sh)).

- **Read off:** a move of the told door counts only if everybody still in was under the line when the hand started. Else B's move takes its place: the council's own where B's door was open too, our file's where it wasn't.
- **Lines, no others: 10 + 0.1, 10 + 0.15, 10 + 0.2, 10 + 0.3**, and 6 + 0.1 to look at.
- Checked once against one line that was really played on the same cards: it has to agree to a few hundredths of a blind.
- Read at 17:05 UTC with the tables that are whole then; every kind the same weight, by session, one error.
- **The tightest line that keeps at least 85% of the told door's gain over B in the mean of the exam's three kinds (`formula`, `amateur`, `learned`) and at least 70% at the folk is the one that sits.** If none does: the loosest of them that the attackers leave standing.
- The reader is [`lines.py`](lines.py), written before any figure was read. "Open hands kept": of the hands in which only the told door was open to everybody in at one of our decisions, those that the line leaves open.
- Without the line the told form is the same as the endless purse of `../clean/`: 12 sessions, no difference at all.
- B untold was played before at six of these tables (`../clean/`), and it is the same to the last bit; those rows are used again. The told form is played without the fifth plan (`plans=file`), so that they fit beside it.

**The check, 16:26 UTC, before any figure of a line was read: the reading is right move by move, but it doesn't agree to a few hundredths over a whole evening, and it can't.** 10 + 0.1 was really played at two tables (24 sessions).

- `formula`, 12 sessions: the same to the last bit (nobody is over the line there).
- `folk`, 12 sessions: up to the first hand before which the notes differ, every move and every price is the same (none of the 12 sessions differs; 362 moves at the two tables together). After it the two evenings take different paths: a hand that we play another way is answered another way, so the notes on that player are others, and so are later moves. Over the whole evening the reading is 3.2 ± 5.0 bb/100 above the played line, with single evenings up to 36 apart: a few big hands on different paths.
- So the reading compares the lines with each other on one path, which is the sharper way to do that. What it says about one line against B carries that noise of the paths besides its own error. The rule stays as it is written. Whatever line it names is then really played at the same tables, and both figures are shown.

### The answer, 16:46 UTC: no line meets both bars, so by the rule it is 10 + 0.3, if the attackers leave it standing

All 16 tables were whole at 16:45 UTC: 192 sessions, 48 a kind. bb/100 over B untold on the same cards, read off as above.

| The told door is shut above | the exam's three | `folk` | all four | Kept: the exam's three, `folk` | Open hands kept: `formula`, `amateur`, `learned`, `folk` |
| --- | ---: | ---: | ---: | ---: | ---: |
| nothing | +14.2 ± 2.0 | +14.8 ± 4.7 | +14.4 ± 1.9 | | |
| **10 + 0.3** | +14.2 ± 2.0 | +9.8 ± 3.7 | +13.1 ± 1.8 | 100%, **66%** | 100%, 100%, 100%, 83% |
| 10 + 0.2 | +14.1 ± 2.0 | +8.5 ± 3.7 | +12.7 ± 1.8 | 99%, 57% | 99%, 98%, 99%, 72% |
| 10 + 0.15 | +14.1 ± 1.9 | +7.5 ± 3.8 | +12.4 ± 1.7 | 99%, 51% | 98%, 95%, 96%, 65% |
| 10 + 0.1 | +14.1 ± 1.9 | +4.8 ± 3.4 | +11.8 ± 1.6 | 99%, 32% | 96%, 86%, 88%, 56% |
| 6 + 0.1, to look at | +13.1 ± 1.8 | +4.2 ± 3.4 | +10.8 ± 1.6 | 92%, 28% | 93%, 78%, 82%, 49% |

- **At the exam's three kinds even the tightest line costs nothing that can be seen:** 10 + 0.1 costs 0.1 ± 0.6 there, 10 + 0.3 nothing at all.
- **All of the price is paid at `folk`, the tables made of single real people:** 10.0 ± 3.9 at 10 + 0.1, 7.3 ± 3.5 at 0.15, 6.3 ± 3.4 at 0.2, 5.0 ± 2.9 at 0.3. 10 + 0.3 shuts 17% of the open hands and loses a third of the gain, so the people whom our kinds explain worst may be the ones who give most; the error is too wide to say so.
- **By the rule** every line passes the first bar (85%), none the second (70% at `folk`). So it is the loosest that the attackers leave standing, 10 + 0.3 first. It misses the second bar by 4 points, far less than the error of these shares, so the rule's fallback decides here and not a clear difference.
- Every line keeps the form well over B in all four kinds together.
- The rows are in `rows.tar.xz` (`lines`, `old`, `one` for the check, `one3` for 10 + 0.3 played); `python3 lines.py lines,old one3` prints [`lines.txt`](lines.txt). The table by kinds further up is [`far.txt`](far.txt).
- Not covered: `gut` wasn't played here (by the table further up 10 + 0.3 shuts it out in a third of its hands); the fifth plan (`plans=file`) was off; and the paths' noise of the check above comes on top of these errors when a line is held against B.
- **10 + 0.3 really played, `folk` (48 sessions, 16:52 UTC): +10.5 ± 3.6 over B untold, 71% of the gain without a line; the reading had said +9.8 ± 3.7.** The two are 0.7 ± 1.3 apart. So it stands right on the second bar, and by either figure it is the line that sits: the next tighter one is read at 57%.
- **Really played at all 16 tables (192 sessions, 17:08 UTC): +13.3 ± 1.7 over B untold, all four kinds.** `formula`, `amateur` and `learned` come out exactly as read off (+15.5 ± 4.0, +13.4 ± 3.3, +13.7 ± 3.0): in none of those 144 sessions did the line take away a move of the told door. Read off and played are 0.2 ± 0.3 apart over all.

## The rule, before any hand of it was counted

Lines: 6 + 0.3, 6 + 0.4, 6 + 0.5 a hand, and no others. The rule is the manager's of 14:44 UTC. **A line sits if**

- **(a) his side**, built by another session (`claude/bold-safety-1`): the best adapting cheat with one chair takes at most 5 bb/100 an evening more than from B, by the middle figure, and at most 7.5 by the upper one;
- **(b) our side**, here: at the 240 mixed sessions it is at least 5 bb/100 ahead of B untold, and at least 2.5 of its errors;
- **(c) five weak ones**: `FIVE_CLEAN.md` of the manager's branch, on free machines.

Of several that hold: the one that keeps the most.

**Our side is played, not read off:** B untold and the three lines at the 240 mixed sessions of [`../purse/`](../purse/README.md) (two or three real weak players of five kinds, the rest strong strangers, 300 hands, cards 1,320,592). Priced: each of the council's own moves by what it is worth against the hand that the other really has, played on 60 times. By session, every kind of table the same, one standard error; also by each third of the 300 hands, because people stay longer than that. Read once, when all 240 are in.
The lines were found on 84 of these sessions, so the figure of the other 156 stands beside it. Eight tables of B untold were played before; the new rows have to be the same.

**Who is over the lines:** for each of the five kinds, at the mixed tables and at tables of five weak ones (16 sessions a kind, cards 1,320,596, B untold): the share of their hands in which they are over each line when the hand starts, and of the people the share who are over it at the end. If one kind is shut out more than twice as often as the other four on average, the answer says so.

**A second line, only looked at (the manager's idea):** a striker isn't just far from our file, no weak kind explains him either. The engine measures that already (`log=on`): how many bits a player's moves and shown hands cost the best of our weak models, above what that model itself expected. 0 on average if one of the kinds is right.
How it is read, written before the first figure: bits a hand after 300 hands, of `trap-all` (20 evenings among the lab's strangers) and of the five kinds (16 tables of five each). It is a better line than sureness if the striker's lowest twentieth lies above the weak players' highest twentieth, which isn't so for sureness (0.8 against up to 0.9). Then it gets a rule and a word of its own; otherwise it ends here.

**Read at 15:44 UTC: it is far better, so it gets its word, `fits=FREE:RATE`.** Bits a hand after 300 hands, lowest twentieth, middle, highest twentieth, and sureness beside it ([`far.py`](far.py); lab files):

| | Bits from the best weak model | Sureness |
| --- | ---: | ---: |
| `trap-all` among strangers (20 evenings) | 1.03, **1.24**, 1.62 | 0.84, 0.96, 1.05 |
| `folk` (single real people, 80) | -0.18, **0.05**, 0.37 | 0.09, 0.27, 0.88 |
| `amateur` (80) | -0.20, **-0.02**, 0.18 | 0.12, 0.24, 0.49 |
| `formula` (80) | -0.27, **-0.09**, 0.06 | 0.14, 0.29, 0.60 |
| `learned` (80) | -0.14, **-0.01**, 0.17 | 0.07, 0.13, 0.19 |
| `gut` (80; written by hand, blind, unlike our models on purpose) | -0.21, **0.21**, 1.04 | 0.13, 0.33, 0.72 |
| all five kinds (400) | -0.22, **-0.01**, 0.61 | 0.09, 0.22, 0.69 |

By the rule above the striker's lowest twentieth is over the highest twentieth of all weak players together (1.03 against 0.61). By single kinds it is over four of five; `gut` ends level with it. In sureness the two lie apart too if all are thrown together, but not for the real people, and by a much smaller step.

What that means for a line, in shares of the hands in which the notes call a player unlike us (five weak ones), and of `trap-all`'s:

| The told door is shut above | `folk` | `amateur` | `formula` | `learned` | `gut` | `trap-all`, and from which hand on |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sureness 6 + 0.3 a hand | 37% | 29% | 31% | 0% | 43% | 97%, 20th |
| sureness 6 + 0.5 | 20% | 4% | 6% | 0% | 20% | 94%, 25th |
| bits 10 + 0.1 | 24% | 9% | 0% | 8% | 46% | 99%, 9th |
| bits 10 + 0.2 | 13% | 3% | 0% | 1% | 39% | 99%, 9th |
| bits 10 + 0.3 | 6% | 1% | 0% | 0% | 32% | 99%, 9th |

**Not known: the cheat who adapts to this line.** Against sureness he only has to look a little more like us. Here he has to look like one of our weak kinds, and still strike. How dear that is hasn't been measured, and nothing here says that the line holds.

## For whoever builds his side

The planner has the cheat already, and it sees the upper line (`Council::stands` says that there is nothing left for somebody over it, and he plays our file until he is under it again):

```text
planner --file OURS --council '...&rise=0.04&shared=off&door=0.02&upper=6:0.4' --who picks:trap-all:limps:1 --best 1 --lure 0 --tidy LAMBDA
        --beside strangers --strangers 'FILE;FILE;FILE;FILE' --councils 1 --seed N --sessions N --hands 300 --to FOLDER
```

`--tidy LAMBDA`: he gives so many blinds for a move that makes the notes surer of him by one less. In the rows, `want` 1: he strikes; `paid` 0: no door is open to him, by the accounts and the upper line; `sure`: the notes before the hand.
Tried on practice cards only (1,320,638, one evening of 100 hands, never counted, not a result): with LAMBDA 0 he was shut out in 36 of 100 hands, with 0.05 in 17.
`lone --council '...&upper=...'` strikes at notes that stand still, so there the line doesn't move: it says what a strike is worth, not how many he gets.
