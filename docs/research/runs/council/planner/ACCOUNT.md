# A fairer account: the answer and the plan ($0, on the lab file)

## The answer, 25 December 2026, 17:52 UTC, read once

**V2 is V1b with the smaller credit: `salt=1&home=seat&pays=0.19&credit=5&agree=off&bluffs=agree`.** It has the highest plain mean of the four safe forms, so the rule takes it.

More than the plain file at the same seat, priced, bb/100, 80 sessions of 300 hands a kind (`reading-weak.txt`, rows in `weak/`):

| | formula | amateur | learned | gut | folk | **All five** |
| --- | --- | --- | --- | --- | --- | --- |
| **Credit 5, at 0.19: chosen** | +27.1 ± 3.7 | +4.2 ± 3.6 | +2.6 ± 1.7 | +68.9 ± 7.1 | +27.9 ± 3.8 | **+26.1 ± 2.0** |
| As it is, at 0.20 | +25.4 ± 3.9 | +4.4 ± 3.8 | +3.1 ± 1.8 | +59.2 ± 6.7 | +28.0 ± 3.6 | +24.0 ± 1.9 |
| Both, at 0.16 | +28.9 ± 3.7 | +2.6 ± 2.6 | +3.6 ± 1.8 | +58.8 ± 6.7 | +22.6 ± 3.8 | +23.3 ± 1.8 |
| Debts, at 0.17 | +29.2 ± 3.8 | +3.0 ± 2.8 | +4.4 ± 2.0 | +50.8 ± 6.7 | +23.1 ± 3.5 | +22.1 ± 1.8 |
| *V1b as it is at 0.15, not safe* | +29.9 ± 4.0 | +5.3 ± 3.5 | +5.2 ± 2.2 | +58.2 ± 6.7 | +30.7 ± 4.0 | +25.9 ± 1.9 |
| *V0, today's council, at 0.06* | +21.2 ± 2.1 | +9.1 ± 3.0 | +8.5 ± 2.3 | +32.9 ± 4.3 | +19.6 ± 1.9 | +18.3 ± 1.3 |

**What to know about it**

1. **At the exam's three kinds V2 isn't better than today's council: -1.6 ± 1.9 for `formula`, `amateur` and `learned` together.** Its whole lead of +7.9 ± 2.0 over the five kinds comes from `gut` (+36.0 ± 7.2) and `folk` (+8.3 ± 3.5), the two kinds that were written blind and that no model of the council was made from. All V1b forms are like that, V1b at 0.15 too (+0.5 ± 1.8 at the exam's three).
2. **At `learned` V2 is 5.9 ± 2.2 behind today's council, 2.7 errors.** The test that comes now has a rule against just that (`V2_TEST.md`, rule 1: at no kind behind by 2.5 errors). So V2 may fail there. Nearly all of the gap comes from the first 40 sessions (-12.8 ± 3.4; the other 40: +1.0 ± 2.2). The rule stays as written.
3. **The choice is a close one.** V2 is 2.1 ± 1.1 ahead of "as it is" at 0.20, and that comes from `gut`. Over the other four kinds all four forms are the same: +15.4, +15.2, +14.9 and +14.4, each ± 1.5 to 1.7. As the best of four its figure is a little too good.
4. **Debts don't help.** They were my idea, and the lower price doesn't make up for the hands they keep shut: 4.0 ± 1.3 behind the smaller credit.
5. **The safety costs nothing we can see:** V2 is +0.3 ± 1.3 beside V1b at 0.15, whose bound is above our bar.
6. **Today's council isn't as safe as V2.** Its bound is +10.9 at 0.06, where the bar is +5, and it would need a price of 0.12. So this comparison is kind to it. **At 0.12, on the same cards (this machine's 8 of the 10 blocks, 18:48 UTC, decides nothing), it wins +15.3 ± 1.3 and V2 is 11.8 ± 2.3 ahead of it,** at the exam's three kinds 3.7 ± 2.3. So the safe price costs today's council 3.6 ± 0.7, everywhere about the same.

Points 1, 2 and 6 were looked at after the reading. By lab file nothing is out of line (`reading-weak-files.txt`: at most 1.9 errors between the blocks). Block 0 of `folk` and `formula` is the helper's, on its own lab file, everything else this machine's.

# The plan

**Written on 25 December 2026, 15:58 to 16:16 UTC, before any weak-table figure.** It chooses the account of the next version, V2, and adopts nothing.

**The question.** Somebody who knows everything about our council wins +4.7 bb/100 more from five live V1b at 0.15 than from five plain files, and the upper 95% bound is above our bar of +5 (`README.md`). A higher price mends that, and so does a fairer account. Which of the two costs less at weak tables?

## The shapes

| Shape | Words | What it means |
| --- | --- | --- |
| As it is | `pays=P&credit=7.5` | The account never goes below 0: good luck counts, bad luck is forgotten |
| **Debts** | `pays=P&credit=7.5&debts=on` | The account may go below 0, so nothing is forgotten. New today, off by default |
| Smaller credit | `pays=P&credit=5` | A smaller gift at the start |
| Both | `pays=P&credit=5&debts=on` | |

All of them with V1b's rule (`agree=off&bluffs=agree`). Without the word `debts=on` the council plays the very same hands as before (`engine/crates/council/tests/pays.rs`; and see "Checks").

## The rule

1. **Each shape gets its lowest safe price:** the lowest cent at which the upper 95% bound of this attacker is under +5 bb/100 over a session of 300 hands.
2. **Among the four, the one that wins most at weak tables is V2's account:** the highest plain mean of the five kinds of table, priced, 80 sessions a kind, read once.
3. If no shape is safe at 0.25 or less, nothing is chosen.

**One change to the manager's list, said before any figure.** The manager's prices (0.20; 0.15 and 0.16; 0.18; about 0.13) came from my table of 15:33 UTC, which was too kind: it let the attacker only play their best. If a strike is worth two errors more than measured, paying on purpose starts to pay, and that raises the bound at low prices.
So the bound now counts every way of paying, with the error of what each costs. The rule is the same, only the prices move.

**The bound of a form** is worked out on paper from the payers' sessions (`read.py shapes`):

- the attacker plays `trap6` all session, or the bookkeeper with M = 0.5 or 1 (`README.md`, part 1), and strikes whenever the account covers a hand, with the gate always open;
- what they win more: the share of hands that is open, times what a strike wins, less what paying costs;
- the error holds both the strike's (V1b, `trap6`, now 16 sessions: +0.623 ± 0.077 a hand, `reading-strikes16.txt`) and that of what paying costs (now 600 sessions). **The form's bound is the highest of the plans' bounds.** That is on the safe side.
- The dynamic program over the account and the hands left did no better than these plans, also with the higher strike.

**The prices, fixed at 16:23 UTC (`forms.txt`), before any of the four forms played a weak table: 0.20 as it is, 0.17 with debts, 0.19 with a credit of 5, 0.16 with both.** Every one has an upper bound of +4.6 or +4.7, and one cent less is above +5 (`reading-shapes.txt`).

## The weak tables

| Kind | Models that sit out, because they are its relatives | Players | Cards |
| --- | --- | --- | --- |
| `folk`, single real people (the open ones) | none | 1,317,849 | 1,318,605 |
| `formula` | G | 1,316,671 | 1,318,601 |
| `amateur` | R | 1,316,671 | 1,318,602 |
| `learned` | T, D | 1,316,671 | 1,318,603 |
| `gut`, the blind kind | none | 1,316,671 | 1,318,604 |

- **Six councils in the same seat on the same cards:** the four forms, and beside them today's (V0) and V1b at 0.15 as it is. V1b at 0.15 shows what the safety costs. It can't be chosen, unless its own bound comes out under +5; then it is the first shape's form.
- **Priced:** every move that isn't the file's is played out 60 times against the very players at the table. The chips really won stand beside it.
- **How many sessions tell 3 bb/100 apart.** One session's difference between two prices of today's council jumped by 5 to 11 bb/100, and between two different councils by 16 to 56. I expect 10 to 25 between two of these forms.
  80 sessions at each of five kinds then give an error of 0.5 to 1.2. 3 bb/100 would be 2.5 errors or more, even at the wide end. **So 80 sessions a kind, fixed.** Differences below about 2 will stay open, and then the rule still takes the highest one, because all four are equally safe.
- **The chosen one's figure will be a little too good,** as the best of four. That is what the next test on fresh cards is for.

## Checks

- Without `debts=on`: the same hands to the last digit. Held by the tests, and by today's council and V1 at `formula` and `gut` with this morning's build (07:18 UTC, long before the word) and with this one.
- Every machine's block has the same cards. The reader refuses a session that came twice, and says if a form is missing somewhere.

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| Debts: who paid little for a while has to catch up | Open hands at weak tables, after bad luck in the bookings | These tables |
| A higher price | The same | These tables |
| The attacker's bound is on paper | Live, the gate isn't always open, so the truth should be lower | The live sessions of V1b, and of V2 when it is put together |
| Two lab files, if a second machine has its own | A little more noise between blocks, none between forms | Every difference is taken on one file |

## Two machines

`weak.sh` plays in blocks of 40 sessions. This machine plays block 40; block 0 is shared (below). Practice was on sessions 900 and 901 and on cards 1,318,590: two to four sessions, looked at, never counted.

**Changed at 17:18 UTC, before any figure was read: both machines share block 0 by kind of player.** The helper had to train its lab file first, so it starts late.

- This machine plays `gut`, `learned` and `amateur`, in this order, as soon as block 40 is done.
- The helper plays `folk` and `formula`: `KINDS="folk formula" bash $W fixed`, then `KINDS="folk formula" bash $W forms` (new word in `weak.sh`, pull first).
- When this machine is through and `formula` or `folk` isn't in yet, it goes on with `formula`, then `folk`.
- **A kind of block 0 counts whole, from one machine: all six councils on one lab file.** So at `gut`, `learned` and `amateur` this machine plays today's council and V1b at 0.15 again, and the helper's `fixed` rows at those three kinds don't count (17:25 UTC; the helper found it).
- If a whole kind was played twice, the rows count that were pushed first, whatever they say.

**For the helper** (4 cores, 14 GB of memory, 10 GB of disk; about an hour, and 50 minutes more if a lab file has to be trained first). Nothing else heavy should run beside it.

```
git fetch origin claude/outside-base-1 && git checkout -B weak-part origin/claude/outside-base-1      # nothing of it is pushed back there
export OUT=$HOME/account TARGET=$HOME/account/target BIN=$HOME/account/target/release BLOCKS="0"
W=docs/research/runs/council/planner/weak.sh
bash $W build
bash $W train          # only if there is no lab file of the tree six-mwi with 60 card groups on the machine
export FILE=$OUT/mwi-1.bps TABLES=$OUT/k60      # or your own, for example pair-lab/lab/mwi-2.bps and pair-lab/lab/k60
bash $W fixed
git pull origin claude/outside-base-1      # forms.txt is there since 16:23 UTC
bash $W forms
```

- Then copy `$OUT/weak/*.csv` and `$OUT/weak-steps.txt` to `docs/research/runs/council/planner/weak/` and push them to **your own** branch, with "ACCOUNT, block 0" at the start of the commit. Say there which file it was. Please don't read the figures: they are read once, together.
- When block 0 is in and there is time, nothing more is needed: the size is fixed at 80 sessions a kind.
