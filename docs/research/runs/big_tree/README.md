# The bigger tree at full size (step 4.3 of the audit's plan)

One full-size training of `six-mwi`: today's tree, plus limps from every seat, a pot-size raise in pots of three or more, and
raises that grow with the limpers. The lab picked this tree (`../tree_choice/`). Nothing here is launched without the plan, its
free check and an independent review.

**Status, 24 December 2026: stopped by its free check, nothing launched, nothing spent.** `PLAN.md` begins with why. The check is asked again with longer
files, for $0: `free_check/AT_256M.md`. **The same tree with the new trainer and 128 hands a deal** has a plan and a test of its own: `../trainer_hands/full_size/` and `../trainer_hands/pairs/`.

The tree is in the code as the table menu `six-mwi` (`engine/crates/abstract_game/README.md`), exactly the lab's
`../audit_2026_12_23/programs/x21/specs/MWI.json`: 19,325,402 decision points and 8.25 billion slots at 200 card groups
(`engine/crates/blueprint/tests/big_tree.rs`).

**Seeds:** 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree", with the use of each).

## Files

| File | What it is |
| --- | --- |
| `PLAN.md` | The plan, in two pages: what the money buys, train it or not, the chances, the run, the four safeguards, the review's findings answered |
| `DETAILS.md` | The sums and the reasons behind it |
| `free_check/` | Safeguard 2, at lab scale and $0: questions and rules first, then the results |
| `length.py` | The sums behind the length and the price |
| `LAUNCH.md` | The manager's steps, in order, and what can go wrong |
| `big-tree.json` | The run's config, written by `tools/big_tree/make_config.py` |
| `cloud-big-tree.env.example` | The machine, the disk and the cap; the account lines are empty |
| `prepare.py` | `LAUNCH.md`'s small steps: the settings, the check of the sources, the result in words |
| `dry_run/` | The whole job at $0 on a small game, with a stop in the middle |
| `chances.py` | How likely the new file is adopted, and by which question |
