# For whoever makes the kit council_2

**The rented job has to set its price by two rules, not one.** council_1 takes the price that the strikes ask for (the loss and two errors, divided by five). On the lab file that gives 0.16 for V1b, and at 0.16 somebody who plans a whole session may win up to +7.5 bb/100. So the job must also find the lowest cent that holds against this attacker, on the real file, and take the higher of the two.

`for_council_2.diff` does that. It belongs on a copy of `council_1` as repaired in commit `f735048a4`, with every `council-1` and `council_1` renamed. From the repository's root: `patch -p1 < docs/research/runs/council/planner/kit/for_council_2.diff`. All 28 tests of the copy pass with it, on stand-ins for the programs.

| Where | What is new |
| --- | --- |
| `kit/play.py`, step `price` | After the strikes the program `planner` plays three plans for 600 sessions, about 3 minutes on 64 cores (155 core-minutes here, on the lab file). A new form's price is the higher one of the two rules. V0 keeps 0.06 and gets the same reading |
| `kit/sums.py` | The shares of open hands for every shape of the account (`credit=`, `debts=on`), the bound of every plan, the lowest cent that holds. The best trick now counts with the form's own credit |
| `kit/play.py`, notes | One set of notes for all forms with the same models. A form with other models (`shy=`, `voice=`, P) gets notes of its own. This was the catch in `exam/fourth/PLAN.md` |
| `read.py` | The price table shows both rules, and a second table what each plan wins |
| `steps.json` | Step `price`: 14 minutes expected, limit 34, and the program `planner` in the build. With every step at its limit the cap still ends the machine later |
| Seeds | 1,318,571 to 1,318,581, from this page's own block (`council-planner`). Take them or others |

The forms are still council_1's (V0, V1, V1b). V2's words go into `steps.json`, "forms", and then `prepare.py known` plays the known reading again.

**Checked against the page:** the kit's sums give the same four prices as `../read.py shapes` on the same rows (300 sessions of each plan: 0.22, 0.18, 0.20 and 0.16).
