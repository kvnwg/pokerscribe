# The exam of `four-flopturn` with council, thinking and guess: no better than today's best bot. Don't adopt

**Status, 29 December 2026, 15:08 UTC: read once, with every row there.** By itself the new file is clearly better than `five`. The whole bot isn't better than today's best: the thinking adds less to the better file, and that takes the whole lead back. No limit is broken, and nothing is won clearly. A second program, written before a hand was played, gives the same figures. **Our best bot stays `five` with the council, `D`'s thinking and its own mend** ([`FROZEN_FIVE.md`](FROZEN_FIVE.md)). $9.64 for the rented part, $0 for the rest.

**Like you're five.** Our robot has a book and a head that thinks. We bought it a better book. With the head switched off, the better book wins more. With the head switched on, both books win the same: the head had already been mending the very mistakes that the new book no longer makes.

| | The new bot over today's best, bb/100 | What the rule asks | |
| --- | ---: | --- | --- |
| Strong files, all four | **-0.01 ± 0.19** (-0.30 ± 0.27, again +0.28 ± 0.27) | A clear win here or at the weak tables: 2.5 errors in both tests | **No win** |
| The three strangers alone | +0.36 ± 0.22 | | 1.6 errors, not clear |
| Copies of `five` | -1.11 ± 0.33 | | Behind |
| Weak tables, all three | **-0.02 ± 0.35** (+0.54 ± 0.49, again -0.57 ± 0.49) | | **No win** |
| `formula`, `amateur`, `learned` | -0.12 ± 0.60, +0.50 ± 0.64, -0.44 ± 0.57 | None down to -2, error included | All hold |
| What one strong file wins more alone among five of it | -0.06 ± 0.32, strangers -0.37 ± 0.35 | At most +0.75, error included | Holds |
| fcpa6, more than from the same bot without its thinking | -9.22 ± 1.65 | At most +5 | Holds: he wins less |
| wide-T, more than from the same bot without its thinking | -27.39 ± 3.23 | At most +20 | Holds: he wins less |
| The file's own check for holes (28 December) | 5.06 more than from R+ | At most 5 | Fails by a hair |

So of the three questions: the file by itself **no** (the hole, by a hair), the thinking by itself **yes** (+2.86 ± 0.10 among strong files, +1.23 ± 0.19 at the weak tables, clear in both tests), the whole bot **no**. The near miss of the hole check decides nothing any more.

## Where the lead went

| bb/100 | The file's lead over `five`, both with the council | The thinking adds to `five` | It adds to `four-flopturn` |
| --- | ---: | ---: | ---: |
| The three strangers | +1.03 ± 0.22 | +3.44 ± 0.12 | **+2.65 ± 0.12** |
| ... on the flop | | +0.54 ± 0.02 | **+0.22 ± 0.03** |
| ... on the turn | | +1.30 ± 0.04 | **+1.00 ± 0.05** |
| ... on the river | | +1.60 ± 0.10 | +1.42 ± 0.11 |
| The three weak kinds | +0.43 ± 0.32 | +1.42 ± 0.20 | +1.24 ± 0.18 |

Looked at after the reading (`results/FOUR/by_street.py`), so it decides nothing. The columns don't add up to the first table to the last digit: at the weak tables half of what the council adds comes from the rented rows.

- **The new file's extra practice and finer cards are on the flop and the turn, and there the thinking has less left to mend.** It changes as many moves as before (18 in 100 hands among the strangers, with either file), but a change is worth less.
- **`five`'s own lead over `big-tree` had lasted:** +1.56 without thinking, +1.22 with it (`RESULTS_FIVE.md`). That file had brought new bet sizes. `four-flopturn` has the same sizes, only more practice and finer cards. One comparison of each kind: an explanation, not a proof.

## What follows from it (the manager's working rule, no gate)

1. **No full-size training is proposed any more on a plain file's lead alone.** First a small pair of files has to show, for free, that the lead lasts when both think. That holds for the card test too (`../../shared_tree/finer_still/`): its yes alone buys nothing.
2. **The next gain has to come from where the bot doesn't think yet** (before the flop, pots of three and more), **from the thinking itself, or from the weak players' habits.**

## What to know

- **The plan had this wrong.** It gave 84 chances in 100 if the thinking added as much as on `five`, and 68 if it added 0.15 less (`FOUR.md`). It added 0.8 less among strangers. `five`'s exam had shown the same thing in small, 0.3 less than on `big-tree`, and the plan didn't price it in.
- **How the reading went.** Its first start was ended by the computer for lack of memory before it had printed anything. The second refused: the line about the check for holes had come in with the launched commit among other changes, and the reader wants each such line in a commit of its own. It was committed once more by itself, before anybody had read a row. The third start printed the page.
- **The second program** stumbled over the Mac's shadow files (`._...`) in the archive of the fifth exam. Its search pattern was corrected after the first page had been printed, nothing else in it.
- **Try number 4 of a thinking bot,** the first that isn't taken. `tiny`, people who bet the least, wasn't played whole, so it isn't read. It decides nothing.
- **Not played, and not needed now:** the last question of the new file's mend, somebody who fools this bot's notes, the hole finder on this very bot.

**Where everything lies:** the page as it was printed: `results/FOUR/reading.txt`. The second reading: `results/FOUR/second.txt`, its program `second.py`. The rows: `kit/rows-FOUR/`; `five`'s are on `claude/exam-thinker-1` (0d6220fc7), `kit/rows-FIVE/`. The rule, the sizes and who played what: `FOUR.md` and `rented/README.md`.

```text
git worktree add --detach ~/four-read f12450cb4; cd ~/four-read       # the reader looks at the history of the settings, so it wants this commit
EXAM=FOUR python3 docs/research/runs/exam/thinker/kit/new_file.py read   # about 80 seconds, 10 GB of memory
python3 docs/research/runs/exam/thinker/results/FOUR/second.py docs/research/runs/exam/thinker/kit/rows-FOUR docs/research/runs/exam/thinker/kit/rows-FIVE
```
