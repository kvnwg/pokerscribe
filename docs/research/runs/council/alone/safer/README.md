# A safer way for the new trust rule: no extra calls, no extra bluffs ($0, on free machines)

**Status, 30 December 2026, 02:35 UTC: answered, but not as planned. Leaving out the extra calls costs more than half of the win, so `safer` is out. The form that holds is `trim`: no extra bluffs, another bet size only where all four models agree, and the calls stay.** With the gate that climbs it wins 21.8 ± 1.2 bb/100 more than today's council, and a perfect cheat takes far less from it than from today's with five of ours at the table, about as much with two or one ("Candidate B is `trim`", below). It sits in an exam since 02:30 UTC. An idea test: it adopts nothing and changes no gate, and how safe is safe enough is the owner's to say.

**Like you're five.** Our robot plays small tricks on weak players. A very clever cheat could act weak and turn the tricks around. A helper looked at every kind of trick (`../../worth_price/README.md`): two kinds win us almost nothing, but the cheat gets nearly half of all they take from exactly these two. So we leave these two out and look at what is left.

## Why

With the new rule (`../README.md`) one of ours that surely sits alone has a full account nearly all evening. Then the price no longer decides how often it may act. It gets the whole gain of a move, and a perfect cheat gets the whole strike. On the lab file, in bb/100 (`agreed`, no price):

| Moves | Win from weak players | Give the worst cheat |
| --- | ---: | ---: |
| All | +49.4 ± 1.8 | +80.6 ± 11.7 |
| A call where the file folds | +3.3 ± 0.5 | +22.3 ± 5.0 |
| An extra bluff | +2.0 ± 0.2 | +15.1 ± 3.5 |
| **Without these two** | **about +44** | **about +43** |

The words exist already: `calls=off` and `bluffs=off`. Besides, a helper found that somebody who comes back again and again under new names lives on the credit alone (`../BREAK_IT.md`). `lent=1` shares the credit among the councils that may be there, as the price already is.

## Two things are counted on the real file

**1. What it wins (`line.sh`, one machine a kind of weak player).** Three forms on the cards of `../line.sh`, rounds of 8 sessions from round 49 downwards: `alone-fitted` with `lent=1`; the same without extra calls and bluffs (**safer**); the same without extra bluffs only.

**2. What a cheat takes (`strikes.sh`, eight shares).** Open councils with the safer way, and then with the `fitted` way on the same deals: five of ours after `small:1` and after `gives:6`, early and late; two of ours; one alone at three kinds. Attackers `trap6`, `trap-all`, `fcpa6`. 16 sessions of 300 deals, 32 sessions a kind for one alone. Seeds, notes and steps are those of the second rented job (`../../bold/prices/README.md`), so the plain file's rows are there.

## The reading, written before the first hand

1. Wins: over the file and less today's, by kind and all five together, priced; and the three differences in pairs on the same sessions: safer less fitted, sharing the credit, leaving out the bluffs.
2. Strikes: the worst attacker of each way over all rows is the one with the highest middle. The price of a way is that worth and two errors, divided by the number of ours. Both ways are compared in pairs on the same deals.
3. On paper (`../../bold/safety/paper.py`) the best plan of a cheat against five, two and one of ours, with the shared credit.
4. **The safer way takes the place of `alone-fitted` as the candidate** if its worst strike is lower by a third or more, and it keeps at least 85 of 100 parts of `alone-fitted`'s lead over today's at the five kinds together. If it does neither, `alone-fitted` with `lent=1` stays the candidate.
5. Whatever is chosen after this needs fresh cards: the sealed people and the exam.

## A third step: another size only where all four agree (`safest`)

**Written at 00:33 UTC on 30 December, before any hand of it on the real file was looked at.** On the lab file nearly all of what is left for a cheat comes from one more kind of move, another bet size than the file's (`../../worth_price/ALONE.md`). Allowed only where all four models want it, the form keeps 72% of the win of `agreed` and leaves a cheat 18% of his part, as little as today's careful way. Words: `sizes=agree` (`safest`); with extra calls where all agree too (`safest-calls`); and `safest` at a price of 0.10 instead of 0.19 (`safest-cheap`), because a cheat takes less from these moves.

1. All of them with the rising gate, `rise=0.02` (`../README.md`), and `safer` with it beside them on the same cards.
2. Wins: over the file, less today's and less `safer-rise-0.02`, in the mean of the five kinds, priced.
3. Strikes: `strikes.sh ... safest`, on the deals that `safer` had, before the `fitted` way gets its turn.
4. **What goes to the exam:** `safer` and one `safest` side by side on the same cards, if the kit can hold two, each read by the same rules on its own. The owner chooses between those that pass, with a cheat's figures beside them. If it can hold only one: `safest`, if it keeps at least 70 of 100 parts of `safer`'s lead over today's council and a cheat takes no more from it on paper than from today's; otherwise `safer`.
5. Which `safest`: the plain one, unless `safest-calls` or `safest-cheap` wins more by two errors in pairs. `safest-cheap` only if the strikes on the real file give a price of 0.10 or less.

## `safer` is out, and what is played instead

**Read at 00:41 UTC on 30 December, 672 sessions in pairs.** On the real file the extra calls are worth a lot, much more than the paper above said. Priced, bb/100, in the mean of the five kinds:

| | Less today's council | Less `lent` | In chips, less `lent` |
| --- | ---: | ---: | ---: |
| `lent` (all moves, bluffs where all agree) | +29.3 ± 2.0 | | |
| `no-bluffs` | +28.1 ± 2.0 | -1.2 ± 1.2 | -3.9 ± 1.9 |
| `safer` (no extra calls either) | +16.7 ± 1.7 | **-12.7 ± 1.5** | -14.4 ± 2.2 |

`safer` keeps 57 of 100 parts of the lead, 85 were asked for (rule 4 above), and it is behind today's council at the `amateur` table (-2.2 ± 2.9). So it is no candidate, and neither is `safest`, which leaves out more. Sharing the credit costs nothing (`lent` less `alone-fitted`: -0.7 ± 1.1). The calls are worth 11.5 ± 1.5 here, and the paper had said 3.3 ± 0.5. **The paper was wrong** (`../../worth_price/ALONE.md`, "What was wrong the first time"): where a form folds instead of calling, the rest of the hand is gone too, and the paper went on counting it. Counted anew it says 9.2 ± 1.0 for the calls. **The lab file isn't a fair stand-in either:** at the three kinds that both have, leaving out calls and bluffs costs 5.3 ± 2.1 there when really played, and more than twice that on the real file (the table above). So the last column below is only a first guess as well.

**What is played now, written before any hand of these forms on the real file was looked at.** All with `lent=1` and `rise=0.02`:

| Form | Extra calls | Extra bluffs | Another size | On the lab file: keeps of the win / of a cheat's part |
| --- | --- | --- | --- | ---: |
| `lent` | average | all agree | average | 100% / 100% |
| `callers` | all agree | never | average | 95% / 69% |
| `careful` | all agree | all agree | all agree | 81% / 47% |
| `safest-calls` | all agree | never | all agree | 77% / 28% |

1. **Candidate A** is `lent` with the rising gate, if the strong tables let it pass (`../README.md`).
2. **Candidate B** is the one of the other three that gives a cheat least and still keeps at least 80 of 100 parts of A's lead over today's in the mean of the five kinds, and isn't behind today's at `amateur`. If none does, A goes alone.
3. Strikes on the real file: `fitted` (A's way) first, then `safestcalls`, on the same deals (`strikes.sh`, `ways.txt`).

## Candidate B is `trim`: keep the calls

**Written at 01:00 UTC on 30 December, before any hand of it on the real file was played.** The helper counted his 729 forms anew (`../../worth_price/ALONE.md`): whoever gives up a call gives up the later streets with it, so every form that takes calls away is beaten by another one. The three in the table above all do. The best trade on the lab file is **`trim`: calls as they are, no extra bluffs, another size only where all four models agree** (`bluffs=off&sizes=agree`): 79% of the win over the file, 39% of the cheat's part. So `callers`, `careful` and `safest-calls` stop, and their rows decide nothing.

1. **Candidate A** as before: `lent` with the rise that `../README.md` picks.
2. **Candidate B** is `trim` with A's rise. It goes into the exam beside A if
   - it leads today's council by at least 10 bb/100 in the mean of `formula`, `amateur` and `learned`, and by at least 2 at `amateur` (the exam can hardly pass a form with less there), priced, on the same cards;
   - and with the real file's strikes a perfect cheat takes on paper no more from it than from today's council, in the middle, whether five of ours sit there, two, or one alone.
   Then the owner has a real choice: A wins most, B gives nobody more than today's bot does. If B fails one of the two, A goes alone.
3. Strikes on the real file: `fitted` (A's way), then `trim`.

**Read at 02:30 UTC. `trim-rise-0.02` holds both and sits in the exam beside `lent-rise-0.02`.** But the second condition needed a mended sum; both stand here.

- **It wins:** +21.8 ± 1.2 bb/100 more than today's council in the mean of the three kinds (`formula` +32.2 ± 2.5, `amateur` +11.7 ± 2.1, `learned` +21.6 ± 1.6; 1,072 evenings, priced), 69 ± 3 of 100 parts of A's lead. Among the strong strangers +0.06 ± 0.29 (144 and 136 sessions only).
- **What a perfect cheat takes from each of ours,** bb/100 on paper, the middle and in brackets the upper end:

| | five of ours | two | one alone |
| --- | ---: | ---: | ---: |
| today's council | 13.5 (22.3) | 7.8 (16.2) | **3.4 (6.2)** |
| **B, `trim-rise-0.02`** | **0.9 (1.8)** | **3.2 (6.1)** | **1.7 (6.5)** |
| A, `lent-rise-0.02` | 1.9 (3.1) | 6.6 (10.0) | 17.3 (22.8) |

  **Whole since 04:48 UTC** (all rows in `rows/`; only A's strikes after the late disguise with fitted models are still to come). **Today's figure alone is corrected: it said 9.3 (16.6) from 8 sessions a kind, and with 32 it is 3.4 (6.2).** Strikes of `trap-all` alone, in pairs on the same cards, blinds a hand: A less today's +0.11 ± 0.04, +0.17 ± 0.05 and +0.13 ± 0.04 at the three kinds; B less today's -0.03 ± 0.04, -0.03 ± 0.05 and -0.01 ± 0.04. So alone at the table A gives a perfect cheat about 14 bb/100 more than today's bot, and B nothing more. With five of ours both give far less than today's.

- **The mend, and why it is allowed to count.** Before it, the column "one alone" said 10.4 for B and 9.3 for today's, so B would have failed by 1.1. A checker from outside, who had written none of this, found the fault at 02:24 UTC, before B's last strikes were in ([`CHECK.md`](CHECK.md)). At a table with four weak players `trap6` gets 0.108 ± 0.018 blinds a hand more from B than from our plain file, but he wins 1.4 a hand there in all, and `trap-all` wins 3.0. No perfect cheat gives up 1.6 for 0.1. With five and two of ours a plan was docked for that all along; alone it had been forgotten. `trap-all` gets 0.018 ± 0.025 more from B, and 0.096 ± 0.038 more from today's council. A count by hand from the raw rows says the same.
- A second, smaller mend: the cheat's plan is now picked by what his whole evening is worth, not by the strike alone. That moves only today's figure with two of ours, from 6.3 to 7.8.
- At 02:30 UTC today's figure alone came from 8 sessions a kind, B's from 32. Today's other 24 came at 04:44 UTC, on the same deals.
- **What may be said, by the checker's word** ([`CHECK.md`](CHECK.md), whole since 05:06 UTC, 30 December): with five of ours B gives a cheat far less than today's bot, under every plan he could think of. **With two "about as much": the rows can't rule out 8 to 10 more or less.** One of ours alone beside weak players: +1.7 from B, +3.3 from today's bot, +17.3 from A (five times today's, not twice as he had thought at 02:44).
- **B's weak spot, in his words:** somebody who had `trap-all`'s gain from the weak players and `trap6`'s from B at once would take up to +10.8 from B alone. The two differ before the flop only, so he can hardly have both in one hand. **The honest range for B alone is +2 to +11,** with +2 the figure of the best attacker we have; for today's bot it is +3 to +4.
- **Plans that this sum leaves out,** each at its best, the middle, from his table:

| | today, five | A, five | B, five | today, two | A, two | B, two | today, alone | A, alone | B, alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| buys trust before the flop | 24.8 | 2.0 | 0.9 | 10.5 | 6.6 | 3.2 | 3.4 | 17.4 | 1.7 |
| comes back under new names | 24.7 | 18.0 | 8.5 | 9.8 | 24.7 | 12.8 | 3.2 | 16.7 | 1.7 |
| picks his cards, on paper | 22.8 | 6.7 | 2.7 | 9.0 | 17.9 | 8.4 | 3.1 | 15.3 | 1.5 |
| picks his cards, played (lab file, claude/fresh-eyes-1) | 3.7 | | 0.0 | 3.6 | | 2.0 | | | |
| a friend pays | 32.5 | 31.8 | 0.9 | 12.0 | 22.2 | 7.4 | 3.6 | 17.6 | 1.7 |

  **Picking his cards doesn't work** once it is played: one weak move opens the gate in 3 to 24 of 100 tries, he can't shut it again, and he pays for bad cards as often as for good ones.
- All strikes are in since 05:13 UTC (A after the late disguise came last), and no figure changed.
- Never struck yet: one of ours alone among strong strangers (claude/bold-rented-1 plays it), and a disguise made for B's own way of asking, the average of the models and not all four (claude/fresh-eyes-1).


**Seeds:** none new. The first job's cards 1,320,422 to 1,320,426 (sessions 70,000 to 70,399) and the second job's 1,320,361, 1,320,363, 1,320,368, 1,320,369. The folk's sealed people are played by nobody.
