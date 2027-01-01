# All small dials behind one chair ($0; the rules stand here before the first counted hand)

**Status, 1 January 2027, 05:20 UTC: the lab's proof holds on all four lines, and the kit for the real file is closed.** The best three dials of the lab are less fear of the own file (`hedge=0`), more daring (`margin=0.35`) and the second door (`door=0.01`); all three loosen the safety. The lab's file is a small one: no figure of it says anything about our bot. Nothing here adopts anything.

**Like you're five:** before our robot dares a move of its own, it tries the moves out in its head on a pile of made-up deals. That takes nearly all its time. Then it looks at the pile and decides: how careful am I, whom do I believe more? So far we made a new pile for every small question. Now we make the pile **once** and ask all the questions of it.

It is A3 of the review of 31 December ([efficiency.md](../../../review_2026_12_31/readers/efficiency.md), parts 4 and 5).

## The tool

[dials.rs](dials.rs). The base bot leads through the evening: `next`'s council with `deals=2&margin=0.7`, the one that sits in the exam of this night. At every decision the play-outs are made once ([fixed/dials.rs](../../../../../../engine/crates/council/src/fixed/dials.rs)), and every form picks its move from them. Each different move is priced once, on deals of its own (200 in the lab, 100 in the kit) against the very players at the table, by the ruler that we have ([more_price.rs](../more_planning/more_price.rs); the folk in the mood of their evening, [MOODS.md](../more_planning/MOODS.md)). `gut` can sit at it now too: who can't say their chances are asked what they would do with each hand.

| Dial | What a form shares with the base bot |
| --- | --- |
| `margin`, `hedge`, the say of a kind | Everything. They only change what is made of the pile |
| `door`, `fits` (the lock), `rise` | The pile. Each keeps notes and accounts of its own, as its door is open in other hands |

No bot plays by this code: it is two files that nobody else calls.

Of every price the reader takes the evening as the unit.

**What isn't the same as if the form sat there alone:**

1. **The plan inside the pile.** When a move is played out, the council is asked again at our later decisions, and there it is as careful as the base bot, not as the form. The lab says below what that is worth.
2. The form is asked at the base bot's decisions, with its notes, and the council without its plan plays on. So what a braver form wins by its own later moves is missing: an estimated 2 of a win of 12 ([THE_EXAMS_RULER.md](../THE_EXAMS_RULER.md)).

## The lab's proof: it holds (read once, 1 January, 05:09 UTC)

| Line of the rule below | What came out | |
| --- | --- | --- |
| 1. The base bot under another name | Not one other move at 16,609 decisions: 0 | holds |
| 2. Without the plan, to the letter | `tests/dials.rs` and the test in `agent/dials.rs` pass, and so do all others of the council | holds |
| 3. `margin=0.7` over `next`, known as +6.4 ± 0.8 | **+8.5 ± 1.3** (by itself +7.3 ± 1.3) | 1.4 errors apart, holds |
| 4. Shared less by itself | `margin=0.7`: +1.2 ± 0.9. `margin=0.35` under the kit's base bot: +0.2 ± 0.7 at the weak kinds, -0.1 ± 0.5 at all five tables | holds |

So the one approximation, the plan inside the pile, can't be seen beside the noise. Everything that was read: [lab/reading.txt](lab/reading.txt), by [proof.py](proof.py); rows in `lab/rows.tar.xz`.

**The choice of the crosses** (lab, 12 evenings a table, bb/100 over the base bot, errors about 1 to 2.5): `hedge=0` +14.3, `margin=0.35` +7.1 and `door=0.01` +1.7 are the best values of the three best dials at the weak kinds; next comes `fits=10:0.3` with +1.3. The says of the kinds are all within noise or behind. That is a choice of what to ask, no result: the lab's file is small, and who wins among sixteen looks better than he is.

### The rule of the proof, as it stood before

The lab file is this machine's own (small, not `five`). Evenings of 300 hands, 200 deals a price. The same form also sits there **by itself**, with a pile of its own (`own:`), so the two can be held against each other at the very same decisions.

1. **The base bot under another name comes out at exactly 0,** at every decision of all evenings (`own:` without a word).
2. **Without the plan each form does to the letter what it does by itself:** not one decision otherwise, for `margin`, `hedge` and the doors. For the say of a kind a test in the engine holds it.
3. **The figure we know:** `next` leads as in [MORE_DICE.md](../MORE_DICE.md), and `margin=0.7` has to come out within 2 errors of the **+6.4 ± 0.8** that the lab has for it, the errors of both pages together, in the mean of the three weak kinds. 12 evenings a kind (players 1,316,671, tables 300 to 311, cards 1,323,261 to 263).
4. **And the shared figure less the form's own** at the same decisions has to be within 2 errors of 0: there, and for the form farthest away, `margin=0.35`, where the base bot of this page leads (12 evenings at each of the five tables, numbers 400 to 411).

If one of the four fails: stop, and say why. On the real file the kit's reader asks line 3 again: `margin=1` has to come out within 2 errors of **-4.8 ± 0.5**, what [MORE_DICE_REAL.md](../MORE_DICE_REAL.md) has for it with twice the deals.

## On the real file: what is asked

Written before the first counted hand. The base bot leads (`five` in its small form, its mend, `next`'s council with `deals=2&margin=0.7`), and behind its chair sit twenty forms:

| Forms | What they change | Looser than the base bot? |
| --- | --- | --- |
| `margin=1`, `0.5`, `0.35` | How many errors are taken off what a move seems to win (base: 0.7) | 0.5 and 0.35 |
| `hedge=0`, `0.15` | How much a move that loses against copies of our file is held back (base: 0.3) | Both |
| `door=0.01` | The line of the second door, that of a bot that isn't told, per hand of notes (base: 0.02) | Yes |
| `fits=10:0.3` | The lock: how unlike every weak kind somebody may play (base: 10 + 0.2 a hand) | Yes |
| `rise=0.01` | The line of our own door, per hand of notes (base: 0) | No, stricter |
| `say=G:2`, `G:0.5`, and the same for `T`, `D`, `R` | One of the four kinds counts twice, or half, when we guess who sits there | No |
| `margin=0.35`, `hedge=0`, `door=0.01`, two by two and all three | The three best thin dials of the lab, crossed | All four |

**Who sits at the tables:** the exam's three weak kinds (people of 1,316,651), the folk's open people in the mood of their evening (1,317,853) and `gut` (1,323,251), tables 9,000 on, where nobody has played. Cards 1,323,241 to 245. Evenings of 300 hands.

**How many:** 110 evenings at each of the five tables, 100 deals a price: about 57 core hours, 50 minutes for 17 machines of 4 cores. In the lab 100 deals instead of 200 cost a sixth more evenings and save a third of the time. The error should be 0.3 to 0.8 at the weak kinds, by the lab's swings; the real file may swing more.

## The rule, read once

1. **First the figure we know.** `margin=1` has to come out within 2 errors of -4.8 ± 0.5. If not, nothing else is believed until somebody knows why.
2. **A form goes on** if it is ahead of the base bot by **2.5 errors** in the mean of the three weak kinds, by at least **+1 bb/100**, and isn't 2 errors behind at the folk or at `gut`.
3. **The winners are asked again** on fresh evenings (tables 9,500 on, cards 1,323,246 to 250), 70 at each table, about 24 core hours: the best of them, its parts that went on by themselves, and the next best until there are four. A cross counts as a winner only if it is also 2 errors ahead of each part of it that goes on. If the best margin and the best hedge both go on and nobody has asked their cross yet, it sits there as a fifth. The reader prints the words.
4. **Only the second figure counts.** With twenty forms asked, luck alone sends one on in up to one of eight such pages, and the best of many always looks better than it is. In the second look a form holds if it is ahead by 2 errors and at least +1, and again not 2 errors behind at the folk or at `gut`. Of those that hold, one goes to an exam: the one that wins most, a cross again only if it is 2 errors ahead of its parts.
5. **Going on is not a change of the bot.** The ruler misses a braver form's own later moves, and it says nothing about strong players, mixed tables or cheats. Whoever loosens the safety goes to the owner with the cheats' price beside it, and is taken by nobody else.

**Counted by maker too, no bar:** the players of the three weak kinds were made by those who made our council's models; the folk and `gut` were made blind by others. The reader prints both means.

**What the pages have about the cheats, for each form that loosens something:**

| Form | What is known | What isn't |
| --- | --- | --- |
| `margin=0.5`, `0.35` | Both words of the base bot gave no cheat clearly more: at most +0.9 ± 1.9 over `next` ([dice](../../alone/told_cheat/dice/README.md)) | Less than 0.7 was never asked |
| `hedge=0`, `0.15` | Twice the brake took 2.4 ± 1.2 and three times of it 3.6 ± 1.4 off the 14.9 that an attacker who knows our file wins ([PLAN.md](../../PLAN.md), 484 to 509), and cost us 0.9 to 2.6 at the weak kinds | Less than 0.3 was never asked |
| `fits=10:0.3` | Played live at this line, the clever cheat keeps +2.8 ± 0.7 (upper worth +4.5), in the exam's told form +4.8 (+7.6), 5 and 7.5 allowed: he stands on the bar. By the sum 10 + 0.2 leaves him about 0.7 of it ([fits](../../alone/told_cheat/fits/README.md)) | The line 10 + 0.2, played live |
| `door=0.01` | At a strong stranger's table a flat line of this kind lost 0.52 ± 0.31, and 0.02 lost 0.09 ± 0.29 ([STRONG_TABLES.md](../../alone/STRONG_TABLES.md)) | 0.01, and every cheat |

## For the machines

One line in the queue's list, as for the night kit ([play.sh](play.sh) fetches nothing: it needs `five`, its mend and its cards, which the machines have, and builds the cards if they are missing):

```
dials | all | b655d59b9d669a588ac5f2fd78226a8aae5ad0d7 | MACHINE={N}/17 COMMIT={COMMIT} kit docs/research/runs/council/rest/dials/play.sh
```

**The second look** is a second line with the same commit, once the first is read; the reader prints what stands for the dots:

```
dials-again | all | b655d59b9d669a588ac5f2fd78226a8aae5ad0d7 | MACHINE={N}/17 COMMIT={COMMIT} SECOND=... kit docs/research/runs/council/rest/dials/play.sh
```

- Before the first counted hand every machine plays 40 hands of practice at each table: the base bot asked by itself has to play the base bot's moves, and the check numbers of all machines have to be the same, or nothing is read.
- The rows go unread to `rows/machine-K-of-17.tar.xz` on the machine's own branch, every 15 minutes and at the end. Stopped or lost: the same line goes on, at most four evenings are played anew. In the lab it was played under `queue.sh`, killed in the middle with the queue, and went on.
- **Reading:** all packs in one folder, `python3 dials.py read FOLDER` ([dials.py](dials.py)), once, by whoever wrote this page. Before everything is there it shows no figure.
- **If it costs more than planned:** both looks together are 81 core hours, 85 are allowed. The times are the lab's with a third on top for the bigger file. If the first look takes more than 60, the second gets fewer evenings, written here before it starts.
