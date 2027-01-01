# The folk have moods, and the ruler forgot them

**Status, 31 December 2026, 23:48 UTC:** the mend and its test are done; the real file's evenings wait for a machine that has `five`, the lab's for the machine that played them. $0.

**Like you're five:** our ruler asks each player "what would you do here?". Some real people play otherwise when their evening goes badly. The ruler asked them as if they had just sat down. So what it says about them is a little off.

**What was wrong.** The folk's network hears how the evening has gone. At the table the people played in their mood, so no move and no evening is wrong. But [more_price.rs](more_price.rs) asked them, and let them play on, as if every hand were the first of their evening. In a practice evening, 9 of 299 moves of people who were 30 big blinds down or more come out otherwise. `formula`, `amateur` and `learned` have no moods: their figures stand. **No rule on these pages was decided by the folk alone.**

**The mend.** Every person leaves a copy at the start of each hand, and the ruler asks that copy. The test is in the program (`who_has_lost_is_asked_in_that_mood`): with the mend all moves of an evening come out again, without it 9 don't and it fails. On main it needs one line more, `test = true` under `name = "more_price"` in `engine/crates/exam/Cargo.toml`, or the engine's tests don't run it.

**Pricing anew.** `more_price again ROWS ...` takes the moves from the rows, thinks nothing through again and prices them with the right people. Proof on three practice evenings played and priced here: 494 rows, 155 of them priced, the same to the last digit but for the time. With another file than that of the rows it stops at once.

## What to run

**MORE_DICE_REAL.md,** on a machine with `five`, its mend and `k200`, about 2 hours with 4 cores (or `MACHINE=1/4` to `4/4` before `bash`, half an hour each):

```
git fetch origin claude/bold-safety-1 claude/council-judge-1 3553ebe4dbabffdca506133fd1dc766401f5f945 && git worktree add --detach ~/again-tree 3553ebe4dbabffdca506133fd1dc766401f5f945 && cd ~/again-tree && git checkout origin/claude/council-judge-1 -- docs/research/runs/council/rest/more_dice_real && git checkout origin/claude/bold-safety-1 -- docs/research/runs/council/rest/more_dice_real/again.sh docs/research/runs/council/rest/more_planning/more_price.rs
bash docs/research/runs/council/rest/more_dice_real/again.sh
bash docs/research/runs/council/rest/more_dice_real/again.sh read ~/more-dice-again/again-*.tar.xz
```

It begins with an evening of each of the three kinds and stops if they don't come out the same to the last digit.

**MORE_DICE.md and MORE_PLANNING.md,** only on the machine that played them: every machine trained its own lab file, with four threads, and no two are the same (mine stops at the first evening). About 50 and 25 minutes with 4 cores, in a tree of today's main with [more_price.rs](more_price.rs) and [again.sh](again.sh) from claude/bold-safety-1:

```
LAB='.../mwi-1.bps?tables=.../k60' bash docs/research/runs/council/rest/more_planning/again.sh dice      # then: plan
```

It prints the folk's reading as it stands on the page and the new one below it.

**DARING.md can't be priced anew.** Its rows follow each council on its own way, and which way that is hangs on what the others do there, so the councils would have to think again. Its folk evenings have to be played with the mended program from the start; the three kinds' stay.

**Who does what (the manager's word, 31 December, 23:57 UTC):** the manager runs MORE_DICE_REAL's folk evenings with `again.sh` on the exam's machines and reads them; claude/council-judge-1 does MORE_DICE and MORE_PLANNING on its own machine; DARING.md has a note on its page. So the empty column below is filled there, not here. What the same fault was worth on this branch, where it could be put right ([../../alone/told_cheat/fits/README.md](../../alone/told_cheat/fits/README.md)): the price of a tighter line at the folk went from -0.33 ± 0.15 to -0.33 ± 0.14 and from -0.08 ± 0.37 to +0.02 ± 0.38, so nearly nothing.

## Old and new, bb/100 at the folk

| Page | Form | As it stood | In the mood of the evening |
| --- | --- | ---: | ---: |
| MORE_DICE_REAL, 64 evenings, over our best bot | `deals=2` | +3.4 ± 1.0 | |
| | `margin=0.7` | -0.1 ± 0.7 | |
| | both | +2.9 ± 1.1 | |
| | no plan | -14.3 ± 1.6 | |
| MORE_DICE, 38 evenings, over `12:2` | no plan | -7.8 ± 1.6 | |
| | `deals=2` | +0.7 ± 1.1 | |
| | `margin=0.7` | +0.3 ± 0.9 | |
| | no plan, `deals=2` | -9.7 ± 1.6 | |
| MORE_PLANNING, 19 evenings, over `12:2` | no plan | -8.9 ± 1.6 | |
| | `24:2` | -1.4 ± 1.0 | |
| | `12:4` | -1.1 ± 0.9 | |
| | `24:4` | +0.6 ± 0.9 | |
| | `deals=2` | +0.8 ± 1.6 | |
