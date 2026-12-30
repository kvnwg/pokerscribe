# Better corrections for the braver council ($0, on a lab file)

**Status, 30 December 2026, 11:58 UTC: CLOSED. `pull=1:1:0.03` stays. The comparison with strangers was stopped at 109 of its 125 tables on the manager's word, because the climb (`../../rest/climb/README.md`) had answered the question on the real file: corrections twice as far win +1.8 ± 0.9, too little to go on.** On our own practice players they had won 5.8 ± 1.7. Nothing here adopts anything.

**Like you're five.** Our robot asks four advisers how a player plays. While it plays, it corrects the advisers: "this one folds more than you say". The robot with corrected advisers wins the most from weak players. We never asked how strongly it should correct them now that it dares more. We try some ways on players of our own, and then test the best one on others.

**The question: how much more do the fitted models win if they are set for the braver rule?** `pull=1:1:0.03` was chosen in `../../reading/` for a careful council, mostly by how well it foretells. On the real file it is the best thing in the table of forms: +14.8 ± 0.9 over today's council, where the same braver rule without it has +9.1 ± 0.8 (`../rented/` on `claude/bold-rented-1`).

## What is turned

All forms play the braver way that V2 plays (`agree=off&bluffs=agree`: the average of the kinds decides, extra bluffs only if all agree). `forms-a.txt` has the words.

| Form | Words | What it asks |
| --- | --- | --- |
| `none` | | The plain average |
| **`as-now`** | `pull=1:1:0.03` | What everything is measured against |
| `wider`, `narrower` | 2:2, 0.5:0.5 | Corrections twice or half as large before they count as unusual |
| `wider-after` | 1:2 | Wider after the flop only |
| `lower-floor` | floor 0.01 | Models may be surer of what a player never does |
| `more-models` | `fitted=200` | Up to 200 models of a kind are fitted instead of 64 |
| `softer-within` | `within=15` | Models of a kind keep more of an equal say |
| `kinds-by-fit` | `between=15&keep=0.5` | Half of the say goes to the kinds that foretold this player best |
| **`shared`** | `pull=1:1:0.03:0.5:0` | New: what a player does on the flop is half expected of it on the turn and the river |
| **`shared-by-size`** | `pull=1:1:0.03:0.5:0.75` | New: the same, and staying in against a bet of more than 0.75 of the pot is learned on its own |

**Not tried again, because `reading/` settled it:** a floor of 0.05 or more (it won less at our own players, and 0.1 lost at the exam's tuning kinds) and saying more by fit without a floor for the kinds (it lost up to 286).

**The new shape.** Until now each of 13 questions (does it bet the flop, does it stay in on the river, ...) learned alone. The river comes up seldom, so there the models hardly learn, and that is where the most chips go in. And a cheap fold taught as much about a dear bet as a dear one. The word `pull=` may have two more numbers now, `SHARE` and `CUT` (`engine/crates/council/src/fitted.rs`).
With both at 0 it plays as before: on practice sessions the program of before and this one wrote the same rows to the last digit. An agent's name may hold `pull=` since 29 December 2026, to measure it, and such a name can't sit an exam (`NOT_IN_AN_EXAM` in `tools/exam/make_config.py`).

## Step 1: tuning on our own practice players

The makers G, T, D and R, each table without the kind of model that made its players (TDR, GDR, GTR, GTD), so that they are strangers. **Open accounts** (`credit=900`). 300 hands a session, all forms on the same cards, priced against the very players.

- **Round A:** all eleven forms, 40 sessions a maker. An error of about 2.6 bb/100 in the mean of the four, so it only sorts out.
- **Round B:** on fresh players and cards, `none`, `as-now` and the three forms with the highest means in A, 200 sessions a maker. An error of about 1.2. **If two of the three turn different things, the two together play too, as a sixth form.** Only B counts for what follows, because the best of eleven looks better than it is.
- **The stop:** if in B no form is ahead of `as-now` by 2 bb/100 or more in the mean of the four makers, it ends here and `pull=1:1:0.03` stays.
- Otherwise the form with the highest mean in B goes on, alone.

### Round A, read at 00:57 UTC

40 sessions a maker, 0 failures. bb/100 less `as-now`, with one standard error (`reading-a.txt` has the whole table, `rows-a.tar.xz` the rows):

| | G | T | D | R | Mean of the four |
| --- | ---: | ---: | ---: | ---: | ---: |
| `none` | -30.0 ± 9.9 | -9.2 ± 5.9 | -5.0 ± 3.4 | -9.5 ± 10.7 | **-13.5 ± 4.0** |
| **`wider-after`** | +32.1 ± 9.6 | +5.9 ± 5.1 | -4.9 ± 3.9 | -4.6 ± 7.3 | **+7.1 ± 3.4** |
| **`softer-within`** | +15.8 ± 9.5 | +11.3 ± 7.1 | +1.0 ± 3.6 | -1.4 ± 9.9 | **+6.7 ± 4.0** |
| **`shared-by-size`** | +17.6 ± 10.0 | +4.6 ± 4.5 | +0.7 ± 2.5 | -11.1 ± 8.9 | **+2.9 ± 3.6** |
| `shared` | +22.7 ± 8.8 | +2.4 ± 5.3 | -1.9 ± 2.8 | -12.6 ± 7.8 | +2.6 ± 3.3 |
| `wider` | +20.1 ± 12.2 | -2.2 ± 5.7 | +1.5 ± 3.4 | -10.3 ± 9.0 | +2.3 ± 4.1 |
| `more-models` | +10.1 ± 9.1 | -6.9 ± 5.4 | -3.1 ± 3.3 | +4.0 ± 8.5 | +1.0 ± 3.5 |
| `lower-floor` | +8.1 ± 9.4 | -8.9 ± 4.5 | -3.9 ± 2.9 | -2.5 ± 9.2 | -1.8 ± 3.6 |
| `kinds-by-fit` | -8.3 ± 9.9 | +2.3 ± 5.2 | +2.0 ± 2.7 | -6.8 ± 8.0 | -2.7 ± 3.5 |
| `narrower` | -11.1 ± 9.0 | +1.9 ± 5.2 | -0.5 ± 3.3 | -19.2 ± 10.0 | -7.2 ± 3.7 |

- **Correcting the models at all is worth a lot here too** (`none` is behind by 3.3 errors). That any other way is better than `as-now` isn't shown: the best of ten stands at 2.1 errors, and chance alone gives the best of ten that much about one time in six.
- The errors are larger than the plan guessed (3.3 to 4.1, not 2.6), so round B's will be about 1.6 to 1.8.
- What leads does so at G, whose players give the most away. At R nearly everything is a little behind.
- **Into round B go `wider-after`, `softer-within` and `shared-by-size`.** The third was close: `shared` and `wider` were 0.3 and 0.6 behind.
- **The sixth form, `after-and-within`** (`pull=1:2:0.03&within=15`): all three turn different things, which the plan didn't foresee. The two highest play together, fixed here before round B's first hand.

### Round B, read at 06:10 UTC: `wider-after` goes on

Fresh players and cards, 200 sessions a maker, 0 failures. bb/100 less `as-now` (`reading-b.txt`, `rows-b.tar.xz`):

| | G | T | D | R | Mean of the four | Errors |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `none` | -49.8 ± 5.4 | -12.2 ± 2.6 | -1.8 ± 1.5 | -10.9 ± 4.8 | -18.7 ± 2.0 | -9.6 |
| **`wider-after`** | +15.4 ± 4.8 | -1.9 ± 2.3 | +3.6 ± 1.4 | +6.2 ± 4.3 | **+5.8 ± 1.7** | **+3.3** |
| `shared-by-size` | +3.1 ± 4.5 | +0.5 ± 2.4 | +1.4 ± 1.3 | +0.4 ± 4.9 | +1.3 ± 1.8 | +0.7 |
| `after-and-within` | +1.4 ± 5.2 | +3.2 ± 2.5 | +0.6 ± 1.5 | -1.6 ± 5.0 | +0.9 ± 2.0 | +0.4 |
| `softer-within` | -5.3 ± 4.1 | +1.8 ± 2.5 | +0.0 ± 1.4 | -8.1 ± 4.6 | -2.9 ± 1.7 | -1.7 |

- **The stop doesn't hold:** `wider-after` is 5.8 ahead, 2 were asked. It has the highest mean of A and of B, and goes on alone.
- **Two thirds of its lead comes from G's players**, who give the most away. The bar of step 2 is a mean over kinds that nobody tuned on, so it will show whether that carries over.
- **The new shape (`SHARE`, `CUT`) isn't worth its words:** +1.3 ± 1.8. It stays off.
- `softer-within` was second in A and last in B: with 40 sessions a maker the order is mostly chance.

## Step 2: one fair comparison

`none`, `as-now` and the best, at `formula`, `amateur`, `learned`, `gut` and the open folk, all four kinds of model seated, 200 sessions a kind on cards nobody has seen. Twice on the same cards: with open accounts, and as fielded (`pays=0.19&credit=60&copies=2&counts=now`). An error of about 1.2 in the mean of the five.

**Changed at 23:03 UTC, on the manager's word, during round A, before any of its rows was read and before any hand of step 2:** "as fielded" was `pays=0.19&credit=5` in the first plan. A new way of charging (`copies=2`: a hand costs the price times the square of the number of councils that there may be, `../../alone/README.md`) leaves the accounts of a council alone among weak players open nearly all evening, so that is what would be fielded. The bar stays.

**The bar:** ahead of `as-now` by 3 bb/100 or more in the mean of the five, that lead at least 2.5 errors, and at no kind behind by 2 errors. **It has to hold in both ways of keeping accounts.** Both are shown, whatever comes out. Read once, when it is whole.

**The price of 0.19 doesn't hold** since tonight (the rented page asks 0.26). All forms here pay the same, so their order is fair. What each wins would be less at 0.26.

### Stopped at 11:53 UTC, with 109 of 125 tables

`wider-after` was not on its way over the bar. All 109 finished tables are read here (22 of 25 at each kind, 21 at the folk; `reading-c-stopped.txt`, `rows-c-stopped.tar.xz`). The other 16 have no rows: one was cut off in the middle and thrown away, 15 were never begun. Less `as-now`, `wider-after` has -1.0 ± 1.4 bb/100 in the mean of the five with open accounts and -2.5 ± 1.3 as fielded, where the bar asked for +3. At `gut` it is behind by 10.6 ± 4.2 and by 17.0 ± 3.9, which alone fails the bar; at the other four kinds it is level (-1.8 to +3.3, none beyond 1.2 errors). So what won on our own makers' players, mostly at G's, didn't carry over to strangers. The fitted models as they are stay ahead of the plain average (+5.9 ± 1.6 and +7.6 ± 1.6), but not everywhere: at the folk the plain average wins 11.5 ± 3.2 and 5.6 ± 3.1 more. The reading came before the planned end, on a stop that somebody else's result called for, so it is a description and not a test that was passed or failed as planned.

## Step 3: can a cheat teach it? (only if step 2 passes; not played)

A council that corrects its models believes what it sees. The strikes of `../safety/` (`trap6` and `trap-all`, after 40 and after 100 hands of acting weak, notes made with the same `pull=`; `trap-all` first, it is the worst one on the real file) at the best form and at `as-now`, on the same deals. The rule for it is written here before the first counted deal.

## Choices that may hide something

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| A lab file: `five`'s tree, 60 card groups, one hour of training | Another file leaves other mistakes to win from | It ranked the five braver forms as the real file does (`../fielded/README.md`) |
| Our own makers choose | What helps against them may not help against strangers | Step 2, on kinds that nobody tuned on. `gut` and the folk are nobody's relatives |
| All five players of a table come from one maker | None for these forms: no player teaches the council about another | |
| Open accounts in step 1 | A form may win in hands that the accounts would shut | Step 2 as fielded |
| One value each for `SHARE` and `CUT` | A better pair may exist | Nothing here. A second try would be a new plan |

## Seeds and files

From `bold-fielded` (`docs/research/seeds.json`). The lab file is `../fielded/`'s (training seed 1,320,421).

| Seeds | For |
| --- | --- |
| 1,320,442 and 443 | Our own practice players: round A and round B |
| 1,320,451 to 454, 455 to 458 | Cards of round A and of round B: G, T, D, R |
| 1,320,461 to 465 | Cards of step 2: `formula`, `amateur`, `learned`, `gut`, folk |
| 1,320,471 to 480 | Practice that never counts |

The weak players of step 2 are the tuning players of 1,316,671 and the open people of 1,317,849, from session 80,000 on. The folk's sealed seeds are played by nobody. `run.sh` plays, `read.py` reads.

**Time:** about 6 seconds a form and session on 4 cores: 3 hours for A, 6 for B, 8 for step 2. Round A took 2:04.
