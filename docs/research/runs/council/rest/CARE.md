# Two kinds of care for our next bot, on its real file ($0, free machines; the rule stands here before the first counted hand)

**Status, 31 December 2026: ready to start** (the commit and the start line are in the headline and below). No counted hand is played. A first start line (88dc3d66, 18:17 UTC) was called back three minutes later; I know of nobody who had begun: its ruler swung too much.

**Like you're five:** our robot tries a move in its head before it dares it. When it asks "should I call?", what counts is which cards the other one holds, and about that it knows a lot. When it asks "should I raise?", what counts is how the other one answers, and against people it knows that badly. So: a little care for calls, more care for raises? And for all raises, or only when the others look like people?

[WHERE_DARING_PAYS.md](WHERE_DARING_PAYS.md) found it in old rows: with less care the robot wins by calling wherever it sits, but by raising only against players of our own making and those the taught network knows. The manager asked for the word on 31 December, 17:06 UTC.

## The word

`push=X`: a margin of X errors for a move that raises more than the file's, whatever `margin=` says for the others. Off unless named, and no bot's name can hold it ([push.rs](../../../../../engine/crates/council/src/push.rs), 4 tests). Three forms, all on top of **both** (`deals=2&margin=0.7`), all with X = 1, the care of today's bot:

| Form | For whom is the old care meant? |
| --- | --- |
| `push=1` | Everybody |
| `push=1:people` | As far as a kind made of people (doubles, amateurs) foretold somebody who is still in the hand better than the invented kind and the taught network did |
| `push=1:stays` | As that; or as far as he seldom gives up when somebody bets after the flop, and isn't one whom the taught network foretells best |

**Why the third one.** In practice evenings (lab file, cards 1,322,521, 12 tables of each kind; nothing about winning was looked at) I asked how far the notes say "people" of a player after 300 hands:

| | `formula` | `learned` | `amateur` | The folk |
| --- | ---: | ---: | ---: | ---: |
| `:people` | 0.01 | 0.34 | **0.14** | 0.83 |
| `:stays` | 0.35 | 0.34 | **0.56** | 0.84 |

So `:people` knows the folk, but not `amateur`: those are of our own making, and the invented kind foretells them best. But they give up as seldom as people do (53 times in 100; `formula` 68). "More than the old care" (1.3 errors) isn't played: it would cost a sixth more time, and only says something once the old care has won.

**What the old rows foretell, so that nobody is surprised:** `push=1` everywhere would win about 1.5 at `amateur` and at the folk, and lose about 2.5 at `formula` and 1.2 at `learned`. So it will hardly pass the rule's second half. `:people` would win about 0.7 in the mean where it is meant to, less than the 1 asked for. `:stays` has the best chance, and not a big one.

## The ruler, mended first

The ruler of MORE_DICE_REAL.md priced every council's move at the hands that today's bot played, and the council without its plan played on. A council that stays in more hands wins something there later, and that was never counted ([THE_EXAMS_RULER.md](THE_EXAMS_RULER.md)). For a question about raising that would lean to the side of care. So here **each council goes its own way through each hand** (`1+8` in [more_price.rs](more_planning/more_price.rs)). Where a form leaves the way of **both**, the two ways are played on over the same eight deals, each by its own council, and at each decision there its move is priced against that of the council without a plan. What comes out is right to the letter in the mean, whoever plays on in the prices. The notes are one book for all, written from the hands that **both** played at the table.

## How it is played

- The real file `five`, its mend, 200 deals a price, evenings of 300 hands. At each table sit, as columns: the council without its plan (it plays on in the prices), **both** (it moves at the table), and the three forms.
- **A round is six evenings:** two at `amateur`, two at the folk, one at `formula`, one at `learned`. New tables from number 7,200 on, people 1,316,651 and 1,317,853 (both open for tuning), cards 1,322,562 to 1,322,565 (practice 1,322,561).
- **32 rounds** (192 evenings, 16 for each of twelve machines). If then a form's error in the mean of `amateur` and the folk is over 0.4, the first 48, 64 or 80 rounds are read instead: the fewest whole ones at which all three are 0.4 or less, at the latest 80. By the old rows and the practice it will be about 0.45 after 32 rounds and 0.38 after 48, so 48 is what I expect. The machines play on until somebody stops them, `UNTIL` comes or all 80 are over. The reader shows errors and counts before that, and no figure. The clock decides nothing.

## The rule, read once

1. **A form holds** if it wins at least **1 bb/100** more than **both** in the mean of `amateur` and the folk, with **2.5 errors**, and isn't behind it in the mean of `formula` and `learned` by more than 1 error.
2. **If several hold,** the simplest goes on (`push=1`, then `:people`, then `:stays`). A later one takes its place only if it is ahead of it by 2 errors in the mean of all four tables.
3. **If none holds,** `both` stays as it is, and the word stays off.
4. **Going on means** the next exam, not a change of the bot. Attackers, strong players and mixed tables are the exam's to read.
5. **Beside it, no bar:** each table, by street, and what the rulers before would have said on the same rows.

With three forms there are three chances: by luck alone one of them passes line 1 in about 1 of 60 such pages.

## For the free machines

A tree of its own, then one line. Each machine takes its own K of 12 and its own branch, and keeps both.

```
git fetch origin a81eae2f72ddd6ea3db37a4e4907056f2622478d && git worktree add --detach ~/care-tree a81eae2f72ddd6ea3db37a4e4907056f2622478d && cd ~/care-tree
COMMIT=a81eae2f72ddd6ea3db37a4e4907056f2622478d MACHINE=K/12 BRANCH=claude/its-own UNTIL=2026-12-31T21:30Z bash docs/research/runs/council/rest/care/play.sh
```

- **The first five minutes tell:** `look` says STOPPED and why if a file is missing. Otherwise it says "it plays until".
- It comes back at once. `... play.sh look` says how far it is, `... play.sh stop` ends it; the same start line (with a new `UNTIL`) goes on where it stopped.
- It looks for `five` (8853ca44...), its mend (53f720e7...) and `k200` (its `river.abs` 2f5dad0a...) by sha256 in the usual places and says so if one is missing. It builds the cards if they aren't there (about 20 minutes). A machine that played MORE_DICE_REAL has all of it.
- The number of machines may be 6, 12 or 18. Four evenings at a time. No evening begins that wouldn't end before `UNTIL`.
- **The clock:** an evening takes about 22 minutes of a core (reckoned from the practice here and the seconds of MORE_DICE_REAL). So twelve machines have 32 rounds after about 1 hour 30 minutes and 48 after 2 hours 15. A process takes 1.1 GB on the lab's file, four stand beside each other.
- Every 15 minutes, and at the end, its rows go unread to `care/rows/machine-K-of-12.tar.xz` on its own branch. No figure stands on any screen, and nobody opens the rows.
- Reading them: all packs in one folder, `python3 -I read.py FOLDER` ([read.py](care/read.py)).

## Trade-offs

- **The care is decided by the notes of the one it is meant for most.** With one of the folk and four others in, a raise gets the old care. That costs raises against the four.
- **The two numbers in `:stays`** (who gives up 66 times in 100 gets none, 54 all) come from 12 practice tables on the lab file. On the real file the players are the same, the hands a little different.
- **The books are one,** written from what **both** plays. A form that raises less would see a little less of how the others answer. Unmeasured, and small beside the 1 bb/100 that is asked.
