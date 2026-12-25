# Notes on paper are now the council at the table

**Ready, 25 December 2026, $0.** The fakers' programs can now be used on a council with fitted models or counted hands (`pull=`, `within=`, `between=`). Nothing is adopted, and no version was tested against fakers here: this is only the tool.

## What was wrong

A test against somebody who fakes weakness has two parts. `warm` plays the faking and writes down what each council knows. `strike` reads that and rebuilds the councils, and an attacker who can read them strikes.

**The paper left out two things:** how many hands were seen, and the models that were fitted to the player. So `strike` would have met another council than the one that sat there, without a word. Today's council and the plain average (`agree=off`) use neither, so their old results stand.

## What it does now

- **The paper holds the fitted models too,** to the last digit: which ones are asked, their corrections, and how well each foretold the player. The number of hands was on every line already and is now used.
- **A council takes only models that were fitted in its own way.** With other words in `pull=`, `fitted=`, `asked=` or `set=`, or with old notes, the program stops and says why. A council that fits nothing leaves those models out.
- **`warm`, `strike` and `lone` take the words of a trial,** as `faker` did. An agent's name still can't ask for one, so no such version can sit an exam.
- **`faker --again N`** looks at the councils' notes again after every N hands of a strike. Off by default.

## The proof

**The test** (`engine/crates/council/tests/paper.rs`) plays sessions at a table, writes the notes down, reads them back and makes every move of the next hand again. One other move and it fails. It does the same with the old notes, and there it finds other moves for each version that needs the new ones. I also broke the code on purpose three times: one hand counted too many, corrections cut to four digits, the models in another order. It failed each time.

**On our lab file of the bigger tree** (`paper`, 20 sessions, the hand after 3, 10, 40 and 150 hands; three ways of being weak: limping cheaply, calling everything, the `formula` kind):

| The council's words after `salt=1&home=seat` | Moves made again | Differ from the table's | With the old notes |
| --- | --- | --- | --- |
| Today's: `pays=0.06&credit=7.5` | 2,090 | **0** | 0 |
| The plain average: the same with `agree=off` | 2,047 | **0** | 0 |
| Fitted: also `pull=1:1:0.03` | 2,044 | **0** | 44 |
| Fitted, no account | 2,038 | **0** | 54 |
| Fitted, also `within=15&between=15` | 2,042 | **0** | 50 |
| One pot: `pool=on&within=15&between=0.3` and the account | 2,041 | **0** | 27 |

**44 of 2,044 sounds like little.** But a council that knew nobody at all would have made only 92 other moves there.

**Today's council and `agree=off` are the same to the last digit:**
- The 14 tables of the exam's frozen council, 528 sessions, against the build it was frozen in (`exam/next/same_council.py`). The mark of this code: `b0a56a51c4d635de`.
- The old programs and the new ones on the same cards: notes, strikes, fakers and the weak tables, every file the same.

## Before a version is tested against fakers

1. Run `paper` with the version's exact words. It ends with an error if one move differs:
   ```
   paper --file 'FILE?tables=DIR&map=1' --council 'WORDS' --weak small:1 --tables 1316627 --seed 1317937 --sessions 20
   ```
2. Use the same words for `warm` and for `strike`.
3. **What `strike` can't show:** its councils keep the notes they had when the strike began. At a table they go on learning, and fitted models learn fast. `faker` has live councils, and with `--again 1` the faker sees their newest notes in every hand. For a version with fitted models, that is the test to believe.

**What it costs** on four cores, for the fitted council on the lab file: a strike of 40 deals 40 to 60 seconds, against about 20 for today's council. Four `faker` sessions of 60 hands 25 seconds, with `--again 1` no more. A line of notes is 24 KB instead of 10.

## Seeds

Cards 1,317,936 to 1,317,940, of this folder's own range ("council-reading"), and 1,317,111 for the comparisons with the old programs. Weak players 1,316,627. No result was read from any of them.
