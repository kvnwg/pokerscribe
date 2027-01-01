# A crowd remembered from earlier evenings

**Like you're five:**

1. Our bot watches each player at the table and learns how they play, but at the start of every evening it knows nobody.
2. Now it may write a small card about the whole crowd of earlier evenings: "people here call too much", never a word about one person.
3. In a small game with one bet that card helped clearly. Whether it helps in whole evenings nobody knows yet, and this page says how we find out.
4. It gets five cards, one for each of five crowds, and has to notice by itself in the first hands which one fits tonight, or that none does.
5. It counts only if it wins at least 5 big blinds in a hundred hands more than today's bot and loses at no table. **Before such a bot is used or sits in an exam, the owner has to say yes: it remembers a crowd from one evening to the next.**

*Everything here is played by programs against programs. No hand of a real table, no key, no money. The plan of the whole evenings (part B) was written on 1 January 2027 before a counted hand was played.*

- **Part A** is the study as it was handed in (01:59 UTC): what a crowd's table is, and what it wins in the one-bet game.
- **Part B** is the plan: what is built, who plays, what counts, what we expect.
- **The reading** comes under part C, once, when all packs are there.

---

# Part A: the study

*The study as it was handed in. The programs and folders it names lie with the study and not in the repository; what is needed to go on is here: the model (`engine/crates/council/src/crowd.rs`), the rows (`examples/lesson.rs`), the learner (`tools/council/crowd/learn.py`), the tables (`tables/`).*

# Can a crowd be learned honestly, from earlier evenings?

The coordinator's question of 00:10 UTC, 1 January 2027. Plan, choice and both readings with their times: `SHAPES_PLAN.txt` (from 00:17 UTC on). Everything here is the **one-bet game** of `REPORT.md` (section 9): our decisions after the flop against one opponent, priced by the player's own open book, bb/100 hands, lab file, practice cards. It is no whole evening and no exam.

## The answer

**Yes, a part of it, in this game: about two fifths, from ten evenings, with the third way only.** By the rule's letter the one reading it allowed said "not yet".

- **Ways 1 and 2 are dead:** -1.8 ± 1.3 and -2.9 ± 1.8 (under +5).
- **Way 3, the small table of answers, mixed with today's average.** First reading +9.0 ± 1.6, where +10 was asked: not passed, not dead, behind nowhere. It had one plain fault (it stretched what it had learned to bets it had hardly seen). Repaired, written down and read once more on evenings nobody had used: **+12.7 ± 1.8** (formula +26.8 ± 5.8, learned +19.0 ± 2.2, folk +4.7 ± 1.8, **amateur +0.2 ± 3.2**). That it is above +10 isn't shown: 1.5 errors.
- **How much of (a) is left:** the right crowd's open books win +30.9 ± 2.8 on the same fresh evenings. The table gets 41 of 100 of that: about half at formula, 60 at learned, 30 at the folk, nothing at amateur.
- **K:** 1, 3, 10, 30 evenings give +5.8, +9.0, +12.7, +14.8 (each ± 1.4 to 1.9). One evening loses 7 at the folk.
- **Wrong crowd:** -3.6 in the mean, -22 at worst. With a brake that watches tonight's first 100 hands +0.2, and the right crowd keeps +11.7. A library of all four, where nobody says which crowd it is: **+10.1 ± 1.8.**
- **It lives from cards shown at the showdown.** Without any: +4.5 instead of +14.6 (choosing set).
- **Worth a test in whole evenings in the measuring room, not yet worth a place in the bot.** I expect half of these figures there (hypothesis, section 6).

## What the bot may know

- K earlier evenings of 300 hands, five other people of the same crowd each, the plain file in our chair (our council's chair is a check below). Every person of a later evening is newly drawn: nobody comes twice.
- Seen: folds, checks, calls, raises, sizes, the board, our own two cards, and the cards of whoever is still in at the showdown. No names, nobody kept: only sums over all people of the K evenings.
- Measured against **today's average of our four kinds after 100 hands of notes on the evening itself.** What the right crowd's open books win there is the ceiling: +28.1 ± 2.7 in the mean on the choosing set, +30.9 ± 2.8 on the fresh one.

| Set | Test evenings (150 decided hands each) | Earlier evenings | Used for |
| --- | --- | --- | --- |
| Choosing (C) | formula 700300-323, amateur 700200-223, learned 700400-423, folk 700200-227 | 800000-029 | every form was chosen here |
| Reading (R) | 700900-923, 701000-023, 700800-823, 701100-127 | 800030-059 | read once at 01:34 UTC, open since |
| Fresh (S) | 702000-023, 702100-123, 702200-223, 702300-327 | 800060-089 | read once, after the repair |

K = 10: three pools of ten evenings a set and a table. Errors: by evening and by pool, the larger one counts.

## 1. The pool as one more correction: no

Every model starts the evening with the corrections that the earlier people, taken as one player, would have given it; the person's own notes go on from there. Choosing set, K = 10 (council in the chair, two pools):

| Less today's average | formula | amateur | learned | folk | Mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Way 1, today's pull | -6.5 | -3.3 | +1.8 | +0.7 | **-1.8 ± 1.3** |
| Way 1, half the pull (the pool is believed more) | -5.4 | -3.9 | +3.2 | +1.4 | -1.2 ± 1.5 |
| Way 1, centre and spread learned over people | -8.4 | -0.1 | +2.3 | +0.4 | -1.5 ± 1.2 |
| Way 2, weights of models and kinds | -6.8 | +0.4 | +15.8 | -21.0 | **-2.9 ± 1.8** |
| Ways 1 and 2 | -9.2 | -0.7 | +15.7 | -8.6 | -0.7 ± 1.7 |
| Ways 1 and 2, half and half with today's | -7.0 | +1.4 | +8.8 | +1.9 | +1.3 ± 1.2 |

Checked: an unchanged start gives today's council back to the last digit (93 decisions, largest difference 0.0).

- **Demonstrated:** both are dead by the rule (under +5). Whole evenings had said the same of way 1 with the folk's folds (`start=1`, -1.6 ± 0.8, `docs/research/runs/council/rest/climb/README.md`).
- **Why way 1 fails (demonstrated for formula):** the correction has one fixed shape: a player who folds more lets go of the worst hands first, and the best hands never change their mind (`fitted.rs:57`). So the corrected models still foretell 0.60 folds to bets of 0.5 to 0.9 pots where 0.69 is true, and 0.05 raises where 0.006 is true.
- **Why way 2 fails:** the shares go where the actions are foretold best, 0.92 to the doubles at the folk, and exactly that loses 21 bb/100. Bits don't tell who wins, as in the first report. At the learned crowd the same step wins 15.8, probably because kind T is made of the same sort of table as that crowd.

## 2. A small table of answers: yes in this game, with a cap and a brake

**What it is.** The average of our four kinds on a blank page (the first 12 models each), corrected by a few numbers. Six questions: staying in against a bet, raising it, betting when nobody has, each after the flop and before it. 37 numbers a question: street, price, how many are in, whether he has bet or led, all in, how good the hand is (a stretched scale, so that the top hands differ), 11 kinds of hand, the average's own odds, and how much more than the average each of our four kinds is heard. Learned by likelihood; a hidden hand is averaged over what he may hold, a hand that was turned up counts as itself. A ridge pulls every number to "the average is right"; how hard is chosen by the earlier people themselves (a fifth of them foretold from the others). The table reads his hand by itself from the first move on.

**What counted on the way** (choosing set, K = 10, half table and half today's average, mean of the four): first form with the average's ranges +8.7; its own reading after the flop, betting too +11.0; from the first move on +11.5; ridges chosen +12.4; each kind heard apart **+14.6 ± 1.7**. No gain: finer words for price and hand, a second round of learning with its own ranges, each of the 48 models heard apart, less optimism. So about ten forms were tried there, and the choosing set flatters the winner.

**The reading, once, by the rule (01:34 UTC):**

| K = 10, less today's average after 100 hands | formula | amateur | learned | folk | Mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| Choosing set | +24.2 ± 4.6 | +15.3 ± 3.4 | +13.9 ± 3.1 | +4.8 ± 1.8 | +14.6 ± 1.7 |
| **Reading set** | +22.8 ± 4.2 | +0.9 ± 3.3 | +7.9 ± 2.3 | +4.5 ± 2.7 | **+9.0 ± 1.6** |

**Not passed (under +10), not dead (over +5), behind nowhere.** 5.6 errors above nothing.

**Why it missed, and the repair.** One of amateur's three pools had taught a table that stretches: for bets over 3 pots it foretold 0.97 to 0.99 folds where 0.71 to 0.86 is true. Ten evenings with the plain file in the chair hold only 2 to 14 answers to such bets at the exam's three (61 to 84 at the folk). By itself that table loses 188 bb/100; half and half it still cost the lead. The repair: **no correction is stretched beyond the biggest bet that was answered often enough** (60 answers as big or bigger: 1.0 to 1.8 pots at the exam's three, 3.1 to 4.2 at the folk); beyond it the average's own odds go on alone. On both open sets together: half and half +13.2 ± 1.1, share 0.6 +14.5 ± 1.3, the table alone +12.4 ± 2.2 (without the repair -3.5); no table of the eight under +2.9 at share 0.6. Shares from 0.5 to 0.8 are alike.

**The second reading, on evenings nobody had used (share 0.6, written down at 01:41 UTC before any figure):**

| K = 10 | formula | amateur | learned | folk | Mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Share 0.6 (the form that was written down)** | +26.8 ± 5.8 | +0.2 ± 3.2 | +19.0 ± 2.2 | +4.7 ± 1.8 | **+12.7 ± 1.8** |
| Half and half | +22.0 ± 5.0 | +0.6 ± 3.7 | +17.7 ± 2.3 | +4.6 ± 1.8 | +11.2 ± 1.7 |
| The table alone | +24 ± 18 | -5 ± 13 | +12 ± 8 | +0 ± 4 | +8 ± 6 |

**Passed by the rule as I read it:** at least +10, seven errors above nothing, behind nowhere by 2. Whoever asks that +10 itself is shown by 2.5 errors has to say no: the mean less 2.5 errors is +8.2. It is the second reading, after a repair that the first one taught; that is why it was made on evenings nobody had used.

**Two fifths of the ceiling (a) are left** when the crowd is learned honestly from ten evenings. Fresh evenings, less today's average after 100 hands (`left.py`):

| | formula | amateur | learned | folk | Mean |
| --- | ---: | ---: | ---: | ---: | ---: |
| The person's own open book | +81.4 ± 9.9 | +66.4 ± 7.5 | +33.3 ± 2.8 | +25.2 ± 2.0 | +51.6 |
| The right crowd's open books (40 other people) | +57.1 ± 8.9 | +18.6 ± 5.9 | +31.7 ± 2.7 | +16.0 ± 2.1 | **+30.9 ± 2.8** |
| The table from ten evenings | +26.8 ± 5.8 | +0.2 ± 3.2 | +19.0 ± 2.2 | +4.7 ± 1.8 | **+12.7 ± 1.8** |

41 of 100 (37 to 45 by evenings alone; on the choosing set it was 56, which flatters). By table the three sets say: formula +25, +23, +27; learned +18, +14, +19; folk +3, +4, +5; **amateur +16, +12, 0**: there I am not sure of anything. The project's whole evenings say that too: the crowd's usual answers brought +2.2 ± 2.9 at amateur, where one has to see who is who.

## 3. How many evenings

The repaired form, share 0.6, mean of the four tables less today's average after 100 hands (errors by evening or by pool, the larger; with K = 30 there is one pool a set, so its luck isn't in the error):

| Earlier evenings | Choosing | Reading | **Fresh** | The folk alone (three sets) |
| ---: | ---: | ---: | ---: | --- |
| 1 | +5.0 ± 1.6 | +5.1 ± 1.8 | **+5.8 ± 1.4** | -6, -5, **-7.4 ± 2.3** |
| 3 | +11.0 ± 2.0 | +9.8 ± 2.0 | **+9.0 ± 1.9** | 0, 0, +1.6 ± 1.9 |
| 10 | +15.6 ± 1.8 | +13.3 ± 1.9 | **+12.7 ± 1.8** | +3, +4, **+4.7 ± 1.8** |
| 30 | +17.0 ± 1.7 | +14.0 ± 1.8 | **+14.8 ± 1.8** | +6, +4, **+7.7 ± 1.8** |

Three evenings bring most of it, ten nearly all. One evening is too little among people who differ much: it is clearly behind at the folk, on all three sets. Thirty add only 1 to 2: what this form still misses to the ceiling doesn't come with more evenings of the same kind.

## 4. The wrong crowd: it needs a brake, and the brake is easy

The repaired form, K = 10, share 0.6, **fresh evenings.** Row: whose table; column: where it plays.

| | formula | amateur | learned | folk |
| --- | ---: | ---: | ---: | ---: |
| Formula's table | **+26.8** | -8.0 ± 5.0 | -1.6 ± 3.1 | -16.9 ± 4.3 |
| Amateur's | -2.5 ± 3.7 | **+0.2** | -1.1 ± 5.3 | -3.4 ± 5.5 |
| Learned's | +7.6 ± 5.6 | -21.9 ± 15.9 | **+19.0** | -0.4 ± 4.3 |
| The folk's | +1.0 ± 6.8 | -9.2 ± 2.7 | +13.8 ± 1.9 | **+4.7** |

- Wrong crowd: -3.6 in the mean of the twelve pairs against +12.7 at the right one, but single pairs lose more than half of what the table wins at home (formula's at the folk, learned's and the folk's at amateur). **So it needs a brake.**
- **The brake:** the table's share is 0.6 times the chance that it, and not the average, is right, by how well both foretold what the five did after the flop in the first 100 hands of tonight. With it **right crowd +11.7, wrong crowd +0.2, worst pair -3.6 ± 1.8.** The signal is strong: a right table foretells a hundred hands by 6 to 20 bits better than the average, formula's table at the folk 69 bits worse.
- **Nobody has to say which crowd it is:** all four tables in one library, and tonight's first 100 hands pick: **+10.1 ± 1.8** (+20.9, 0.0, +16.7, +2.8). With only the three other crowds in the library: +1.1 ± 1.5, no harm.
- If each person picks for himself by his own 100 hands it is +4.9 ± 1.7, with a third of what the others said +9.5 ± 1.7. So at a mixed table less of it is left.

**The same on all three sets** (share 0.6, K = 10; the two open ones were used to choose the form, but not for this):

| | Choosing | Reading | **Fresh** |
| --- | ---: | ---: | ---: |
| Right crowd | +15.6 | +13.3 | **+12.7** |
| Wrong crowd, mean of twelve (worst pair) | -4.7 (-17.1) | -5.4 (-18.8) | **-3.6 (-21.9)** |
| Right crowd, with the brake | +15.0 | +12.8 | **+11.7** |
| Wrong crowd, with the brake (worst pair) | +0.2 (-2.6) | +0.1 (-4.4) | **+0.2 (-3.6)** |
| Library of all four, the evening picks | +15.0 ± 1.8 | +11.6 ± 1.8 | **+10.1 ± 1.8** |
| Library without tonight's crowd | +0.4 ± 1.3 | +0.5 ± 1.1 | **+1.1 ± 1.5** |

**One pair slips past the brake:** learned's table among the amateurs, -1.9, -4.4 and -3.6 on the three sets, together **-3.3 ± 1.2.** Small beside the +12, but real. In the library, where amateur's own table sits beside it, this isn't seen.

## 5. What it lives from

- **Cards that were shown.** The same table without a single card ever turned up: +4.5 ± 2.3 instead of +14.6 ± 1.7 (choosing set); behind at the folk (-3.8). Demonstrated. At a place where losers hide their cards, expect a part of it (not tested).
- **Who sits in our chair doesn't matter** in the mix with today's average: the same 20 evenings with our council in the chair +13.7 ± 1.6, with the plain file +14.1 ± 1.6 (choosing set, no cap). For the table alone the council's evenings are better (+11.9 ± 2.1 against +5.2 ± 3.2): they hold 237 answers to bets over 3 pots where the plain file's hold 51 (the same six pools of the exam's three). With the cap the plain file's evenings are enough.
- **Folds first, then with what he calls.** An earlier form, half and half, won +11.0. With the right crowd's folds put in it wins +18.8, with its folds and its worth when called +25.7, of a ceiling of +28.1 (choosing set). True raises are worth nothing.

## 6. What isn't shown

- **Whole evenings.** The game has one bet and no later street. The crowd's usual answers were worth +17.6 ± 1.6 in whole evenings on the real file (mean of the exam's three, over B) and +33 (choosing) and +36 (fresh) here: about half. So I expect **+5 to +8** of this in whole evenings, and only 2 or 3 at the folk. Hypothesis. Today's bot also plans its later moves, B didn't: some of it may be taken already.
- **That it beats +10.** See above: 1.5 errors. And that it does anything at amateur: +0.9 ± 3.3 and +0.2 ± 3.2 on the two sets that weren't used for choosing when they were read.
- **The real file.** All of this is on the lab file, which is smaller.
- **The first hundred hands of an evening.** Everything here has 100 hands of notes behind it (and counts hands 301 to 450). What the table's share should be before the brake has seen anything isn't tested.
- **Tables of mixed crowds.** Each person picking for himself wins less here (see section 4). **Strong tables, attackers:** not asked. With the table we play another move than today in 27 (amateur) to 51 (formula) of 100 decisions: not more bluffs (bets with the weaker half of hands 27 of 100 against 25) but bigger ones (bets of 0.9 to 1.6 pots 18 of 100 against 8). Who holds the table's numbers can use that. That is the other reviewer's ground.
- **The project's own try, `by=100`** (a full table of 119 kinds of spot by 25 kinds of hand from 100 evenings, in the place of the four kinds' answers) brought +24.7 ± 10.7 without caution, with -39 at amateur (`rest/README.md`, 07:15 UTC). What is different here: it corrects our average by 222 numbers instead of filling a whole table from nothing, it is mixed with the average, it isn't stretched beyond what was seen, and 10 evenings do.

## 7. The smallest change in the engine

**One more kind of model, asked of everybody** (`Model`, `council/src/models.rs:77`): its chances of folding and raising are the mean of the first 12 models of each kind without notes, corrected by the numbers of a small file (6 questions of 37 numbers, and two biggest bets). It is asked for by a trial only, as `Kind::People` is today, so no bot's name changes. What is there already:

- `Followed::range` (`fixed.rs:130`) reads his hand by it as by any other model.
- Its part of the average: `Trial::voice` (`agent.rs:238` and `905`, today only for the kind of single people). `voice` 0.6 gives it 0.6 and the four others 0.1 each, which is exactly the form read here.
- **The brake:** that part times the chance that the table is right rather than the average, by how well both foretold the answers and bets after the flop of all five so far in the evening. The council keeps such figures by kind today.
- The learner is a tool, not a part of the bot: rows from played evenings and the table as a player (`small.rs`, 510 lines with all the measuring around it) and the fit (142 lines of Python: `learn3.py`, `small.py`, `stack.py`, `cap.py`; ten evenings in 5 seconds on one core).
- **To decide when it is built:** whether the new kind also gets a say in the council's caution. I would leave that to the four as today, because the tests against cheats were made with them.

**How to test it in whole evenings**

1. **The measuring room can't play this form yet.** Its `told=answers&by=` puts somebody's answers in the place of all our kinds' answers and leaves the reading of his hand to them (`fitted.rs:461`). Here it is a mix, 0.6 to 0.4, and the table reads his hand by itself. So the kind comes first, as a trial; then `council/examples/room.rs` plays whole evenings with it beside `by=mean`, the known ceiling.
2. Thirty earlier evenings a crowd on practice cards, three pools of ten (minutes, $0). Then paired whole evenings on the real file, the same cards for five lines: the bot as it is; with the right crowd's table; with a library of all crowds' tables and the brake; with the other crowds' tables only and the brake; `by=mean`.
3. At formula, amateur, learned, folk **and `gut`**, taught on ten earlier evenings with `gut`: nobody who built this has looked into that crowd, so it is the fairest judge.
4. About 250 evenings a table and line gave errors of 1.6 in the climb. A line to write down before: the library with the brake at least +5 in the mean by 2.5 errors, behind at none; the other crowds' tables with the brake not under -2.
5. Then no loss at strong tables, at mixed ones, and against somebody who holds the file with the table's numbers.

**One warning about the exam:** a table taught on the exam's own crowds is teaching to the exam. In the exam such a bot may only learn from the evenings it has played there itself, and then its evenings hang together: the error has to be taken over whole chains of evenings, not over single ones.

**Not measured:** what it costs in time. 48 models have to be asked once more without notes at every decision.

## Files

`learn3.py`, `small.py`, `stack.py`, `cap.py` (the learner), `e/c/look/src/pool.rs`, `small.rs` (rows, the table as a player, prices), `learn12.py`, `way12.py`, `half12.py` (ways 1 and 2), `read4.py`, `read5.py`, `harm_read.py`, `both.py` (readers), `left.py` (the ceiling), `out/crowd/READ_R.txt`, `READ_R_harm.txt`, `READ_S.txt`, `READ_S_harm.txt`, `READ_S_left.txt`, `READ_C60_harm.txt`, `READ_R60_harm.txt` (the readings as printed).

The rows of the earlier evenings (1.2 GB) are deleted, because the disk is 92 of 100 full. `crowd_day.sh` and `freshtables.sh` make them again in a few minutes. The learned tables (`out/crowd/*.npy`), the decisions and all prices are still there.

---

# Part B: the plan of the whole evenings

Written on 1 January 2027, before a counted hand. What is decided here isn't changed after the first one.

## B1. What is built (a trial, nothing that a bot's name leads to)

`engine/crates/council/src/crowd.rs`: one more kind of model beside the four. Words of a trial only (`Trial::split`), like the kind of single people: `crowd=FILE+FILE...`, and if somebody wants other numbers `crowd-part=` and `crowd-first=`. Without them everything is the same to the last digit: an evening of 120 hands at each of two tables (formula, amateur; today's council and tonight's candidate) came out byte for byte as with the program before the change, every row and every priced move.

- **The model:** the blank average of the first 12 models of each of our four kinds, corrected by a table of 222 numbers and two biggest bets (section 7 of part A). It reads everybody's hand by itself from the first move on, and plays everybody in the play-outs by itself, with the sizes of our own models.
- **Its part of the average** is 0.6 times the chance that one of its tables is right rather than the blank average. Tonight says so: how well each table, and the average, foretold what all five did after the flop so far. The same chances pick among the tables. Every deal of a play-out takes one table for all five players.
- **The four kinds stay as they are**, notes, corrections and all, with the rest of the average.
- **No say in the caution:** not in the gate, not in the accounts, not in the surprise, not in `trust=`, and not where every kind has to agree (a bet size that isn't the file's).
- **Checked against the program that measured part A** (`tests/crowd.rs`): 599 decisions, each chance within 0.00002, each range within 0.02 of 100, each hand's evidence; the learner's rows are the same numbers too.

**Decided the careful way, because the order left it open:**

- **Our later moves in a play-out** (`ahead=12:2`) are planned with the four kinds only, as today. The crowd is asked about the move in question, not about the plans behind it. It may cost a part of the lead; it costs no time and changes no tested part.
- **The reading puts only the board's cards aside**, not ours, where a decision is made: nobody at the table may see from our move what our reading hung on. For the evidence of a hand that is over, ours are put aside too.
- **The teachers are tuning people, never judging ones.** So the learned crowd's table comes from other recorded files than the learned players it is counted against: harder than it will be in life, where the same people's pool comes back, and honest. Nobody is ever both: every player is drawn anew. At the folk and at `gut` both come from the one open crowd there is, as different people.
- **Every pack has tables of its own**, each from ten evenings of its own (17 times five tables). So the luck of the ten evenings is in the error, and not a single draw that decides everything.
- **A small file sits in our chair while the tables are taught** (`other`, as in part A), not `five`: it needs a gigabyte instead of two and no other program has to wait. Who sits there hardly matters. Taught with another file in the chair (`coarse`, the tree of `five` with 12 card groups) six tables each of formula, learned and folk foretold 12 practice evenings as well as their twins: the lead differs by +0.03, -0.10 and +0.35 in the mean (natural logarithms, a whole evening) and by 1.2, 0.8 and 1.4 in size. Ten other evenings with the same file in the chair change it by 4.6, 1.8 and 4.4.
- **`by=mean` is no ceiling to the letter:** its 200 open books are tuning people too, and it only changes how the four kinds answer. Only at the exam's three; nobody opens a book of the folk or of `gut` for this.

## B2. What its part is before it has seen anything (decided on practice evenings, before any counted hand)

**The evidence rule gives it by itself:** each table is as likely as the average. So with five tables together the part is 0.6 x 5/6 = 0.5, with four 0.48, with one 0.3.

The stored practice evenings of part A (all three sets, 300 evenings, the one-bet game), without any evidence yet, less today's average with the same notes:

| Notes of | What | Part 0.15 | **Part 0.3** | **Part 0.48** | Part 0.6 |
| --- | --- | ---: | ---: | ---: | ---: |
| 0 hands | the library of four, all alike | +3.2 ± 0.6 | +5.5 ± 0.7 | **+8.2 ± 1.1** | +9.2 ± 1.3 |
| 0 hands | without tonight's crowd | +1.5 ± 0.5 | +2.9 ± 0.8 | **+2.7 ± 1.0** | +1.5 ± 1.1 |
| 0 hands | the right table alone | +6.2 ± 0.6 | **+12.2 ± 1.1** | +16.3 ± 1.3 | +17.6 ± 1.4 |
| 0 hands | one wrong table (worst pair) | +1.2 (-7.7) | **+1.7 (-11.6)** | -0.2 (-17.4) | -2.5 (-21.7) |
| 30 hands | the library of four, all alike | +2.0 ± 0.4 | +4.1 ± 0.6 | **+6.1 ± 0.9** | +6.7 ± 1.2 |
| 30 hands | without tonight's crowd | +0.8 ± 0.4 | +1.7 ± 0.7 | **+1.4 ± 1.0** | +0.4 ± 1.1 |
| 30 hands | the right table alone | +4.4 ± 0.7 | **+9.3 ± 1.0** | +13.7 ± 1.3 | +15.0 ± 1.4 |
| 30 hands | one wrong table (worst pair) | +0.6 (-5.4) | **+0.5 (-10.1)** | -1.1 (-15.8) | -3.2 (-22.3) |

- Nothing (0) gives away 6 to 8 in the hands where our own notes are still empty. The full 0.6 wins one more with the library and doubles what a wrong table costs. The rule's own number takes nearly all of the first and avoids most of the second.
- **Its weak spot, known before:** with no crowd of tonight in the library the amateurs lose 4 to 7 ± 3 until the evidence comes (part 0.48). Some of that will be seen in whole evenings: there the bot as it is makes about five moves of its own in the first twenty hands and seven in every ten after that (three practice evenings of 100 hands, counts only).

**Who is heard as the evening goes on.** The stored tables (line 18) on 24 practice evenings of each crowd, with the small lab file in the chair (`examples/lesson.rs`, `--heard`). Each number says how much of the full part a table or the library has, out of 100; what is missing goes to the blank average, which means today's council:

| Tonight's crowd | The right table, after 30 / 100 / 300 hands | The library together | Without tonight's crowd: together | Evenings of 24 in which nobody is heard then |
| --- | ---: | ---: | ---: | ---: |
| formula | 86 / 92 / 92 | 98 / 99 / 100 | 58 / 44 / 29 | 0 / 4 / 13 |
| amateur | 71 / 99 / 100 | 87 / 100 / 100 | 45 / 20 / 3 | 0 / 12 / 19 |
| learned | 55 / 83 / 98 | 86 / 92 / 100 | 67 / 51 / 56 | 0 / 2 / 4 |
| folk | 43 / 65 / 71 | 84 / 92 / 94 | 66 / 59 / 48 | 0 / 3 / 9 |
| `gut` | 69 / 87 / 96 | 88 / 100 / 100 | 61 / 65 / 81 | 2 / 3 / 2 |

So the right table is found within a hundred hands at four crowds, and mostly at the folk, whose nearest relatives are the learned. Where tonight's crowd isn't in the library, a relative may stay on all evening (the folk's table at `gut`, the learned people's at the folk): it foretells them better than the blank average does. Whether that also wins is what line 4 asks.

## B3. Who plays

| | |
| --- | --- |
| Our bot | File `five` in its small form with its mend (`big-raises.patch`, from 1.6) and the cards k200. Council: the words of [`FROZEN_NEXT.md`](../../exam/told/FROZEN_NEXT.md) with `deals=2&margin=0.7`, tonight's candidate. **Without the thinking**, because at weak tables the council moves alone |
| Lines | **1** as it is; **2** with the right crowd's table; **3** with the library of all five and the brake (**the one that is judged**); **4** with the library without tonight's crowd; **5** with the usual answers of 200 open books (`told=answers&by=mean`), only at the exam's three |
| Tables | Five weak players of one crowd: formula, amateur, learned, folk, `gut`. Nobody who built this has looked into `gut`; its tables are taught only from what is seen at the table |
| Evenings | **12 a pack, 204 a table and line**, 300 hands each, paired. 250 were asked for if they cost at most 250 core hours, else as many as 250 hours give. With the real file one round (an evening at each of the five tables, all lines) took about 67 minutes of one thread on practice evenings (formula 20, amateur 19, learned 18, folk 7, `gut` 4), so 204 are 229 core hours. A thread counts as a core, as on our other pages, and twelve fill a machine's four threads evenly |
| Cards | 1,323,401 (formula), 402 (amateur), 403 (learned), 404 (folk), 405 (gut). The same cards, people and dice for all lines |
| People | Judging people 1,316,746, the folk's open 1,317,854. Their books stay shut (the program refuses) |
| Teachers | Tuning people 1,316,697, the folk's open 1,317,856; cards 1,323,421 to 425, evenings 500,000 to 500,179. In the chair the small known file `other` without a council, as in part A. 18 times ten evenings a crowd: line K of `tables/CROWD.txt` is pack K's, line 18 is for practice |
| Practice | Tuning people 1,316,698, the folk's open 1,317,858, cards 1,323,431 to 435. Never counted |
| Held | People 1,316,747 to 755, cards 1,323,406 to 420, for a repeat |

The folk's sealed people stay shut.

## B4. What is measured

- **Each line plays its own evening.** Every move that isn't the file's is priced by 60 play-outs against the very players with the cards they really hold, new cards on the board, and the plain file playing on for us (`examples/room.rs`, `priced`). A line's lead at a table is what its moves won in an evening less what those of line 1 won in the same evening, in bb/100.
- **The figure** is the mean of the five tables' leads.
- **The error** is taken by evenings and by packs (each has tables of its own), the larger counts.
- **How large it will be: about ±2.** By the scatter of single hands in the practice rows ±2.1: an evening's lead scatters by 41 bb/100 at formula, 104 amateur, 44 learned, 62 folk, 61 `gut` (only 300 to 600 hands each, and one pot makes 40% of the amateurs' number; no mean was looked at). The rows of an older, more careful council say ±1.4. So the two bars for GOES ON are about equally high, and "harmless" needs a figure of its own of +1 to +2.
- **Twice the evenings** (24 a pack) would give ±1.0 to ±1.5 for twice the hours. The manager's word, 1 January 2027, 05:49 UTC, before the first counted hand: **two looks.** The first is at the 12 evenings a pack of B3. Only if it says "neither" (B5), each pack plays 12 evenings more (`SHIFT=17`: the same tables of the crowd, new cards and new people, evenings 204 to 407), and all 24 are read together, once, as the last word.

## B5. The rule

- **GOES ON** if the library with the brake (line 3) has a figure of at least +5 **and** at least 2.5 errors over nothing (at the first look 3), and is behind by 2 errors at no table.
- **DEAD** if the figure plus 2 errors (at the first look 2.5) is under +5.
- Anything else is **neither**: after the first look the second one is played; after the second it stays neither, and there are no more evenings.
- **Without tonight's crowd** (line 4) it is **harmless** if the figure less 2 errors is over -2. If not, it isn't shown to be harmless; that doesn't say that it does harm.
- GOES ON means the next tests (strong tables, mixed ones, somebody who holds the file with the tables' numbers), not a place in the bot.

**Also shown, without a bar:** the first 100 hands alone; the lead by thirds of the evening; lines 2 and 5.

**Each look is read once**, by `read.py`, when all its 17 packs are there, by nobody before. `read.py noise` says only how large the errors are.

## B6. What I expect (written before)

From part A: whole evenings show about half of the one-bet game, and tonight's candidate already plans its later moves and trusts itself more, so a piece of it may be taken.

| Line, less the bot as it is | What I expect | Why |
| --- | --- | --- |
| **The library with the brake (judged)** | **+5, somewhere between +1 and +9** | +10 in the one-bet game, half of it |
| By table | formula +9, learned +8, `gut` +5 (a guess, nobody has seen it), folk +2, amateur 0 | The same order as in part A |
| The right crowd's table | +6 | One point more: nothing to pick |
| Without tonight's crowd | 0 to +1. "Harmless" will be shown only one time in three: with this error the figure itself would have to be over +1 to +2 | The brake held on all three sets |
| 200 open books (mean of three) | +12 | It was +17.6 over an older council |
| The first 100 hands | about as much as later, +5, with nearly twice the error | The gate opens after ten to thirty hands already (practice evenings at formula, amateur, folk, `gut`, counts only). Our own notes are thin there, and so is the evidence which table is right |

So by my own numbers GOES ON and NEITHER are about equally likely (45 and 40 of 100), DEAD 15. If it is dead, I expect it to be because the four kinds' own corrections have caught up by hand 100, and then the first 100 hands should still show a lead.

## B7. What this test can't say

- **Strong tables, mixed tables, attackers:** not asked. Line 3 makes other moves than today in many spots, and bigger bets.
- **Places where losers hide their cards:** the tables live from cards that were shown (part A, section 5). Here everybody who goes to the end shows them.
- **A crowd that changes** between the evenings that taught and tonight, more than one recorded file differs from another.
- **The thinking:** it is off. At weak tables the council moves alone in nearly every open hand, so little is missing, but nothing here says how the two go together.
- **The exam.** A bot with such tables may not sit it with tables that were taught on the exam's judging people. These were not; but the exam's three crowds are made by the same makers, so a good figure there would still be half homework. That question, and the owner's yes to a bot that remembers a crowd, come before any exam.

## B8. What saves time at a cost (safeguard 1)

| Choice | What it may cost | Where it is seen |
| --- | --- | --- |
| Our later moves planned without the crowd | Unknown, a part of the lead. Not over today's bot: that is how it plays now | Only by a test of its own |
| 48 models for the average instead of all | Nothing here: part A was measured with the same 48 | Part A |
| One look at a hand a street in a play-out (80 random hands on later streets) | Small noise in the play-outs, no lean | The lead itself |
| Ten evenings a crowd instead of thirty | 1 to 2 in the one-bet game, 3 at the folk | Part A, section 3 |
| 204 evenings a table instead of 250 | The error is then a tenth larger | B3 |

## B9. The job

`docs/research/runs/queue/jobs/crowd.sh`, called `@crowd K/17` in a tree of the commit that holds this page: 17 packs, each with every table and every line. It finds the file, the mend and the cards by their sha256, plays 60 practice hands a table first (**check number** `114e49053db59e0de9b453a569816bc684a08715ea6a41acf00fdc8cbe0b6d0b`), then its pack with `play.sh`. Nothing is learned there: the tables lie in `tables/` as numbers. **Time:** a pack is about 810 minutes of one thread, so about 200 on a machine's four, and 220 with building, the practice hands and loading. Twice that to be safe: **440 minutes.** 2.5 GB of memory.

**Time of a decision** (reported, never a gate): the crowd costs none that can be seen. One practice evening each with the real file, one thread of a busy machine, in milliseconds: the middle one, 95%, 99%, the slowest.

| | As it is | With the library |
| --- | ---: | ---: |
| formula | 295 / 1,266 / 1,594 / 2,257 | 289 / 1,232 / 1,643 / 2,840 |
| amateur | 228 / 1,027 / 1,291 / 1,718 | 223 / 1,175 / 1,572 / 2,334 |

`teach.sh` makes the tables anew. $0.

# Part C: the reading

Not yet.
