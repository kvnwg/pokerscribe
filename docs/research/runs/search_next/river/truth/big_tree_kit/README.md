# For whoever finishes the kit council_2

Two steps more at the end of the rented job: is search on the river worth anything on our best bot's own file? The page is `../BIG_TREE.md`. **About 6 minutes and $0.15. The $4 cap doesn't move, and the council's job is a success without them.**

**How to put it in,** on a branch that has `council_2` as in commit `5addb76f1`:

```
git merge origin/claude/where-b-leads-3        # the page, the player, the reader, their tests, and a small change in the program `truth`
patch -p1 < docs/research/runs/search_next/river/truth/big_tree_kit/for_council_2.diff
python3 -m pytest tools/council/tests/test_council_2.py tools/exam/tests/test_river_truth_big_tree.py
```

**The merge has to come first.** Without the change in `truth` the program doesn't know the words `learned:1316700`, and the first step fails.

| Where | What is new |
| --- | --- |
| `steps.json` | `river-truth` and `river-truth-b`, last in the order, with their own kit folder `../big_tree/` |
| `cloud-council-2.env.example` | `DISK_SIZE_GB=120`, not 80. **Don't leave this out:** the outside bot's file (28.3 GB) comes down beside the council's steps, and a full disk would hurt them |
| `prepare.py` | `result DIR` prints the river's page under the council's. If it can't be read, the council's answer still stands |
| `dry_run.py` | Both kit folders, 8 table numbers a table. The step with the outside bot is off there, unless `--b` names its files |
| `LAUNCH.md` | "The seven steps" in place of five |
| `test_council_2.py` | Two new tests: the river never hides the council's answer, and the steps play what the page says. The rule "every step at its limit still fits under the cap" now holds for the council's own five steps. The river's two are left out of that sum on purpose: without the time they don't start |

No known reading: everything is compared inside the job.

**Not in the patch: `council_2/README.md`,** because it was being changed while this was written. For its table of steps, before "The end":

```
| 6. `river-truth` | **Not the council's:** what search on the river could win on our best bot's file, at five kinds of table (`docs/research/runs/search_next/river/truth/BIG_TREE.md`) | 1,318,641, players 1,316,700 | 4 | 8 | $0.10 |
| 7. `river-truth-b` | The same among five of the outside bot's file. It comes down beside the other steps, and only this one waits for it | 1,318,641 | 2 | 5 | $0.05 |
```

The sum becomes 95 minutes and $2.42 with four forms.

**Checked** by these three commands on commit `5addb76f1`: all 48 tests of `test_council_2.py` pass, and the 15 of the player and the reader. The dry run hasn't been played with the two steps. Only its config was made, with `--b` and without.

**If the kit has moved on and a piece doesn't fit:** only `steps.json`, the disk and the piece in `prepare.py` are needed to play and read it.
