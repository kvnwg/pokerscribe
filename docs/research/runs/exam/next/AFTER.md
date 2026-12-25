# What goes to main once the exam has started

**Nothing of this may reach main before the exam runs.** It changes the code that the exam's mark covers (`council's code` in `settings.json`), and the launch would then stop by itself. This page is the text of the pull request, prepared on 25 December 2026. $0.

**No new version, nothing adopted.** Every new way of playing is off unless a measuring program asks for it, and no agent's name can ask.

## What is in it

| Branch | Merged at | What it brings |
| --- | --- | --- |
| `claude/council-room-1` | 10174e0f, finished | How much is left at weak tables, and which step leaves it. The four kinds may vote instead of agree, as a trial only |
| `claude/outside-small-1` | 47a63c14, finished | The outside bot's file in 4.2 GB instead of 28.3, every answer the same |
| `claude/outside-base-1` | 1f0fab3b, still running | Can the new council be milked? `strike`, and `trap6`, an attacker who waits |
| `claude/better-reading-1` | 2d518eee, still running | Models that are corrected to a player during a session, as a trial only. Without caution the repeat on fresh cards didn't pass; with today's caution the lead was repeated |
| `claude/trainer-average-1` | a7f4f2f4, still running | Can a training go on from a strategy file alone? |
| `claude/trap-on-b-1` | 96ef298c, read | `trap6` against the safer council on the outside bot's file: exactly on the line. Pages only |

## The frozen council still plays its very hands

**The new mark: `6deb0706a1846d94`.** All 14 tables, 528 sessions, are the same to the last digit as with the build the council was frozen in (`same_council.py`). In 373 of them it plays otherwise than the file alone.

- **`settings.json` keeps the old mark here.** It belongs to the exam that is running. Whoever prepares the exam after it writes the new one there.
- **What this doesn't cover:** the outside bot's tables, because the old build reads that file by another road. For them there is the small file's own proof: every entry, and 2.1 million decisions (`../../outside_bot/SMALL.md`).

## The clashes

- **`experiments.md` and `seeds.json`:** both sides stay. No heading and no name twice, no seeds that overlap.
- **Code: none.** No two branches changed the same lines with different aims, so there was nothing to choose between.
- **Seven files that `claude/trainer-average-1` never changed clashed anyway.** Parts of its old history came to main in another form. It was merged against the main it contains (9762a9fd), so exactly its own changes went in.

## The review

Read as somebody who hadn't seen the code: what could change play with the new words off, and what could crash at a table.

**Found and fixed**

1. **Two uses of seeds weren't written down.** The three of `claude/trap-on-b-1` weren't in the list, and the seeds' test would have failed; main has them now. The tuning seeds 1,316,693 and 1,316,694, which `claude/better-reading-1` uses, were still called unused in the exam's table; both rows are right now.
2. **Two changes of the trainer had never met.** Since #386 threads keep their own copies of the busiest rows. `edit_dense_sets` changes the shared rows between two stretches. That works, because all copies are read again after a stretch. A new test holds it there (`edited_numbers_reach_the_threads_copies`). It fails when that step is taken out.

**Found and left**

1. **Notes on paper know less than notes at the table.** A line of notes holds neither the hands counted nor the models fitted to a player. The council of `warm` and `strike` is rebuilt from such lines. So a faker's test of a council with `pull=`, or with `within=` or `between=` above 1, would meet another council than the one that sits. It must be solved before such a version is tested against fakers. Today's council and `agree=off` aren't touched.
2. **A damaged small file isn't noticed when it is opened,** only a cut one. A wrong byte in the middle could crash or change an answer. `get.sh` checks the sum, and whoever copies the file must do it too.
3. **"Known" players panic where nobody expects them:** `Model::Open` has no chances without the whole hand. Only the measuring programs make one, and no name leads there.
4. **`exam_play` takes a table called "loose".** It is no table of the exam and takes tuning seeds only.
5. **Two new style hints of clippy,** in a test of `small.rs` and in `bits.rs`. Main has many of that kind.
6. **Older than these branches:** the tests in `tools/big_tree`, `tools/hands_file` and `tools/many_cores` aren't in `pytest.ini`, so GitHub never runs them.
7. **The lab build of `runs/council/room_safety/` can't be made from the merged code.** Its patch `softer.diff` changes the same lines as `claude/better-reading-1`. It works from its own branch at 1f0fab3b, so its running tests aren't touched. Whoever repeats them later must start there.

**Read and found right:** the frozen way of weighing is the same arithmetic (`margin` 1, the usual number of deals). The new step in `models.rs` rolls its dice in the same order. The exam's weak players are drawn from the same dice. The reader of the outside bot asks the same keys.

## The checks

| Check | Result |
| --- | --- |
| All Rust tests that `rust.yml` runs | 1,365 passed, none failed. 51 slow ones left out, as there |
| All Python tests that `python.yml` runs | 2,966 ran and passed, none skipped (Python 3.13) |
| The 14 tables again | the same to the last digit |
| Seeds | 9,712 uses, none outside its allocation |
| clippy | two new style hints, nothing else (see above) |

- **Both test runs are from 25 December, 06:17 to 06:52 UTC,** with every branch as it stood then. Later pushes (`claude/better-reading-1` twice, `claude/outside-base-1` and `claude/trainer-average-1` once) changed pages, two reading programs and their tests, and no engine code. The tests in `tools/council` and those of the seeds ran again afterwards, and the mark is the same.
- **Not run here:** the slow Rust tests and Python 3.12. GitHub runs 3.12 on the pull request, and the slow ones at night.
- **Formatting:** main isn't formatted by `rustfmt` throughout, and GitHub's checks run neither `rustfmt` nor clippy. Nothing was reformatted.
